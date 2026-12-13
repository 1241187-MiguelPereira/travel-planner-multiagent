"""Property observations and the separate stay derived for planning."""

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal, Self
from zoneinfo import ZoneInfo

from pydantic import Field, model_validator

from .common import (
    Component,
    DomainRecord,
    GeoPoint,
    OpaqueID,
    PartyCount,
    Text,
    Warning,
    Warnings,
)
from .evidence import Candidate
from .flights import FlightCandidate
from .money import DerivedCost, PriceQuote, QuoteBasis, QuoteKind
from .trip import TripContext


class StayTimingStatus(StrEnum):
    CHECKED = "checked"
    ASSUMED = "assumed"
    UNKNOWN = "unknown"


class EffectiveStay(DomainRecord):
    check_in: date | None = None
    check_out: date | None = None
    nights: Annotated[int, Field(ge=1, le=13)] | None = None
    timing_status: StayTimingStatus
    flight_candidate_id: OpaqueID | None = None
    warnings: Warnings = ()

    @model_validator(mode="after")
    def check_stay(self) -> Self:
        if self.timing_status == StayTimingStatus.UNKNOWN:
            if any(
                value is not None
                for value in (self.check_in, self.check_out, self.nights)
            ):
                raise ValueError("unknown stay timing cannot assert dates or nights")
        elif (
            self.check_in is None
            or self.check_out is None
            or self.nights != (self.check_out - self.check_in).days
        ):
            raise ValueError("known stay dates require a matching positive night count")
        if self.timing_status != StayTimingStatus.CHECKED and not self.warnings:
            raise ValueError("unchecked stay timing requires a warning")
        return self

    @classmethod
    def from_flight(cls, context: TripContext, flight: FlightCandidate) -> Self:
        """Derive stay dates from known flight endpoints in the city zone."""
        flight.validate_context(context)
        arrival = (
            flight.outbound_segments[-1].arrival if flight.outbound_segments else None
        )
        departure = (
            flight.return_segments[0].departure if flight.return_segments else None
        )
        if arrival is None or departure is None:
            return cls(
                timing_status=StayTimingStatus.UNKNOWN,
                flight_candidate_id=flight.candidate_id,
                warnings=(
                    Warning(
                        code="STAY_TIMING_UNKNOWN",
                        component=Component.ACCOMMODATION,
                        message="Flight arrival or departure time is unavailable.",
                    ),
                ),
            )
        zone = ZoneInfo(context.destination_city.timezone)
        check_in, check_out = (
            arrival.astimezone(zone).date(),
            departure.astimezone(zone).date(),
        )
        if check_out <= check_in:
            return cls(
                timing_status=StayTimingStatus.UNKNOWN,
                flight_candidate_id=flight.candidate_id,
                warnings=(
                    Warning(
                        code="NO_OVERNIGHT_STAY",
                        component=Component.ACCOMMODATION,
                        message="The selected flight leaves no overnight stay.",
                    ),
                ),
            )
        shifted = (
            check_in != context.request.start_date
            or check_out != context.request.end_date
        )
        return cls(
            check_in=check_in,
            check_out=check_out,
            nights=(check_out - check_in).days,
            timing_status=StayTimingStatus.CHECKED,
            flight_candidate_id=flight.candidate_id,
            warnings=(
                Warning(
                    code="STAY_DATES_SHIFTED",
                    component=Component.ACCOMMODATION,
                    message="Destination-local flight times changed the stay dates.",
                ),
            )
            if shifted
            else (),
        )


class AccommodationCandidate(Candidate):
    domain: Literal[Component.ACCOMMODATION] = Component.ACCOMMODATION
    price: PriceQuote
    name: Text
    city_id: OpaqueID
    address: Text | None = None
    coordinates: GeoPoint | None = None
    amenities: Annotated[tuple[Text, ...], Field(max_length=16)] = ()
    rating: Annotated[float, Field(ge=0, le=5, allow_inf_nan=False)] | None = None
    check_in: date | None = None
    check_out: date | None = None
    requested_adults: PartyCount
    requested_rooms: PartyCount
    verified_occupancy: PartyCount | None = None

    @model_validator(mode="after")
    def check_property(self) -> Self:
        if (self.check_in is None) != (self.check_out is None):
            raise ValueError("accommodation query dates must be supplied together")
        if self.check_in is not None and self.check_out is not None:
            if not 1 <= (self.check_out - self.check_in).days <= 13:
                raise ValueError("accommodation query must describe 1–13 nights")
        paths = {"name", "city_id"}
        for field in ("address", "rating", "verified_occupancy"):
            if getattr(self, field) is not None:
                paths.add(field)
        if self.coordinates is not None:
            paths |= {"coordinates.lat", "coordinates.lon"}
        paths.update(f"amenities.{index}" for index, _ in enumerate(self.amenities))
        self.check_facts(paths, {QuoteBasis.STAY_TOTAL, QuoteBasis.ROOM_NIGHT})
        return self

    def validate_context(self, context: TripContext) -> None:
        request = context.request
        if (
            self.city_id != context.destination_city.city_id
            or self.requested_adults != request.adults
            or self.requested_rooms != request.rooms
        ):
            raise ValueError(
                "accommodation must match the resolved city, requested adults and rooms"
            )

    def rate_matches_dates(self, stay: EffectiveStay) -> bool:
        return (
            self.check_in is not None
            and self.check_out is not None
            and self.check_in == stay.check_in == self.price.coverage.check_in
            and self.check_out == stay.check_out == self.price.coverage.check_out
            and self.price.kind != QuoteKind.UNKNOWN
        )


class StaySelection(DomainRecord):
    candidate_id: OpaqueID
    effective_stay: EffectiveStay
    rate_valid_for_effective_dates: bool
    derived_cost: DerivedCost | None = None

    @model_validator(mode="after")
    def check_rate(self) -> Self:
        if self.rate_valid_for_effective_dates and self.effective_stay.check_in is None:
            raise ValueError("rate validity requires effective dates")
        if self.derived_cost is not None and not self.rate_valid_for_effective_dates:
            raise ValueError("mismatched rate cannot contribute a derived cost")
        return self
