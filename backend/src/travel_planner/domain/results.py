"""Component results and validation of selected candidate references."""

from collections.abc import Sequence
from datetime import datetime
from decimal import Context
from typing import Annotated, Literal, Self
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, Field, model_validator

from .accommodation import AccommodationCandidate, StaySelection
from .common import (
    Availability,
    Component,
    ComponentStatus,
    DomainRecord,
    Mode,
    OpaqueID,
    Warnings,
    unique,
)
from .evidence import Candidate, SourceEvidence
from .flights import FlightCandidate, FlightCompleteness
from .money import Money, QuoteBasis
from .sightseeing import AttractionCandidate, ItineraryVisit, VisitTimingStatus
from .trip import TripContext

FailureCode = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{0,63}$")]
SingleSelection = Annotated[tuple[OpaqueID, ...], Field(max_length=1)]


class ComponentResultFields[C: Candidate](DomainRecord):
    component: Component
    status: ComponentStatus
    candidates: Annotated[tuple[C, ...], Field(max_length=10)] = ()
    selected_ids: Annotated[
        tuple[OpaqueID, ...], Field(max_length=10), AfterValidator(unique)
    ] = ()
    warnings: Warnings = ()
    failure_code: FailureCode | None = None

    @model_validator(mode="after")
    def check_references(self) -> Self:
        candidates = {
            candidate.candidate_id: candidate for candidate in self.candidates
        }
        if len(candidates) != len(self.candidates):
            raise ValueError("candidate IDs must be unique within the component")
        if not set(self.selected_ids).issubset(candidates):
            raise ValueError("selected IDs must reference component candidates")
        if any(
            candidates[id_].availability == Availability.UNAVAILABLE
            for id_ in self.selected_ids
        ):
            raise ValueError("selected candidates cannot be known unavailable")
        if self.status == ComponentStatus.SUCCESS and (
            not self.selected_ids or self.failure_code
        ):
            raise ValueError(
                "successful result requires a selection and no failure code"
            )
        if self.status in {
            ComponentStatus.PARTIAL,
            ComponentStatus.UNAVAILABLE,
        } and not (self.failure_code or self.warnings):
            raise ValueError("degraded result requires a warning or failure code")
        if (
            self.status in {ComponentStatus.NO_MATCH, ComponentStatus.UNAVAILABLE}
            and self.selected_ids
        ):
            raise ValueError("no_match and unavailable results cannot have a selection")
        if self.status == ComponentStatus.NO_MATCH and self.failure_code is not None:
            raise ValueError("no_match denotes a completed search")
        if self.status == ComponentStatus.NOT_REQUESTED and (
            self.candidates or self.selected_ids or self.warnings or self.failure_code
        ):
            raise ValueError("not_requested result must be empty")
        return self

    def validate_evidence(
        self, records: Sequence[SourceEvidence], *, mode: Mode
    ) -> None:
        for candidate in self.candidates:
            candidate.validate_evidence(records, mode=mode)


class FlightResult(ComponentResultFields[FlightCandidate]):
    component: Literal[Component.FLIGHTS] = Component.FLIGHTS
    selected_ids: SingleSelection = ()

    @model_validator(mode="after")
    def check_complete(self) -> Self:
        if self.status == ComponentStatus.SUCCESS:
            selected = next(
                c for c in self.candidates if c.candidate_id in self.selected_ids
            )
            if selected.completeness != FlightCompleteness.ROUND_TRIP:
                raise ValueError("successful flights require a matching round trip")
        return self


def scaled_match(source: Money, derived: Money, multiplier: int) -> bool:
    # At most 12 integer digits, 3 fractional digits, and a two-digit multiplier.
    return source.currency == derived.currency and (
        Context(prec=18).multiply(source.amount, multiplier) == derived.amount
    )


class AccommodationResult(ComponentResultFields[AccommodationCandidate]):
    component: Literal[Component.ACCOMMODATION] = Component.ACCOMMODATION
    selected_ids: SingleSelection = ()
    stay_selection: StaySelection | None = None

    @model_validator(mode="after")
    def check_selection(self) -> Self:
        selection = self.stay_selection
        if selection is None:
            if self.selected_ids:
                raise ValueError("accommodation selection requires its effective stay")
            return self
        if self.selected_ids != (selection.candidate_id,):
            raise ValueError("stay selection must reference the selected accommodation")

        candidate = next(
            c for c in self.candidates if c.candidate_id == selection.candidate_id
        )
        if (
            candidate.verified_occupancy is not None
            and candidate.verified_occupancy < candidate.requested_adults
        ):
            raise ValueError(
                "selected property does not have verified occupancy for the requested adults"
            )
        stay = selection.effective_stay
        if selection.rate_valid_for_effective_dates != candidate.rate_matches_dates(
            stay
        ):
            raise ValueError("rate validity must match original query and quote dates")
        if stay.check_in is None or stay.check_out is None or stay.nights is None:
            if self.status == ComponentStatus.SUCCESS:
                raise ValueError(
                    "successful accommodation requires effective stay dates"
                )
            return self

        codes = {warning.code for warning in self.warnings + stay.warnings}
        if candidate.check_in is not None and (
            candidate.check_in,
            candidate.check_out,
        ) != (stay.check_in, stay.check_out):
            if "STAY_DATES_SHIFTED" not in codes:
                raise ValueError(
                    "changed original stay dates require STAY_DATES_SHIFTED"
                )
            if self.status == ComponentStatus.SUCCESS:
                raise ValueError(
                    "successful accommodation cannot use shifted query dates"
                )

        quote = candidate.price
        covered = selection.rate_valid_for_effective_dates and quote.covers_stay(
            stay.check_in,
            stay.check_out,
            candidate.requested_adults,
            candidate.requested_rooms,
        )
        if (
            selection.rate_valid_for_effective_dates
            and not covered
            and "PRICE_SCOPE_UNKNOWN" not in codes
        ):
            raise ValueError(
                "unverified room or party coverage requires PRICE_SCOPE_UNKNOWN"
            )
        cost = selection.derived_cost
        if cost is not None:
            if not covered:
                raise ValueError(
                    "derived cost requires exact supported stay, party and room coverage"
                )
            multiplier = (
                stay.nights * candidate.requested_rooms
                if quote.basis == QuoteBasis.ROOM_NIGHT
                else 1
            )
            if quote.amount is not None:
                matches = cost.amount is not None and scaled_match(
                    quote.amount, cost.amount, multiplier
                )
            else:
                matches = (
                    quote.range is not None
                    and cost.range is not None
                    and (
                        scaled_match(quote.range.low, cost.range.low, multiplier)
                        and scaled_match(quote.range.high, cost.range.high, multiplier)
                    )
                )
            if not matches:
                raise ValueError(
                    "derived cost must preserve the matching quote currency, value and basis"
                )
        return self


class SightseeingResult(ComponentResultFields[AttractionCandidate]):
    component: Literal[Component.SIGHTSEEING] = Component.SIGHTSEEING
    visits: Annotated[tuple[ItineraryVisit, ...], Field(max_length=32)] = ()

    @model_validator(mode="after")
    def check_visits(self) -> Self:
        candidates = {
            candidate.candidate_id: candidate for candidate in self.candidates
        }
        scheduled = []
        for visit in self.visits:
            if visit.candidate_id not in self.selected_ids:
                raise ValueError("visit must reference a selected attraction")
            start, end = visit.suggested_start, visit.suggested_end
            if start is None or end is None:
                continue
            attraction = candidates[visit.candidate_id]
            intervals = tuple(
                interval
                for interval in attraction.opening_intervals or ()
                if interval.local_date == visit.local_date
            )
            if (
                intervals
                or visit.timing_status == VisitTimingStatus.CHECKED_KNOWN_HOURS
            ) and not any(
                interval.opens_at <= start and end <= interval.closes_at
                for interval in intervals
            ):
                raise ValueError("timed visit must fit applicable known opening hours")
            scheduled.append((visit.local_date, start, end))

        scheduled.sort()
        for previous, following in zip(scheduled, scheduled[1:]):
            if previous[0] == following[0] and previous[2] > following[1]:
                raise ValueError("suggested visits must not overlap")
        return self

    def validate_window(
        self,
        context: TripContext,
        *,
        arrival: datetime | None = None,
        departure: datetime | None = None,
    ) -> None:
        """Check dates and supplied trip endpoints in the destination city zone."""
        request = context.request
        zone = ZoneInfo(context.destination_city.timezone)
        arrival = arrival if arrival is not None else request.arrival_time
        departure = departure if departure is not None else request.departure_time
        if any(
            instant is not None and instant.utcoffset() is None
            for instant in (arrival, departure)
        ):
            raise ValueError("visit window endpoints must be offset-aware")
        first = arrival.astimezone(zone) if arrival is not None else None
        last = departure.astimezone(zone) if departure is not None else None
        for attraction in self.candidates:
            if attraction.city_id != context.destination_city.city_id:
                raise ValueError("attraction must match the resolved city")
        for visit in self.visits:
            if not request.start_date <= visit.local_date <= request.end_date:
                raise ValueError("visit date is outside the trip")
            if first is not None and (
                visit.local_date < first.date()
                or (
                    visit.local_date == first.date()
                    and visit.suggested_start is not None
                    and visit.suggested_start < first.time()
                )
            ):
                raise ValueError("visit is before destination arrival")
            if last is not None and (
                visit.local_date > last.date()
                or (
                    visit.local_date == last.date()
                    and visit.suggested_end is not None
                    and visit.suggested_end > last.time()
                )
            ):
                raise ValueError("visit is after destination departure")


ComponentResult = Annotated[
    FlightResult | AccommodationResult | SightseeingResult,
    Field(discriminator="component"),
]
