"""Grounded flight routes, original schedules, and search-context checks."""

from datetime import UTC
from enum import StrEnum
from typing import Annotated, Literal, Self
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, Field, model_validator

from .common import AirportCode, Component, DomainRecord, Text
from .evidence import Candidate
from .money import PriceQuote, QuoteBasis
from .trip import TripContext


class FlightCompleteness(StrEnum):
    ROUND_TRIP = "round_trip"
    OUTBOUND_ONLY = "outbound_only"
    INDICATIVE = "indicative"


class FlightSegment(DomainRecord):
    origin_airport_code: AirportCode
    destination_airport_code: AirportCode
    departure: AwareDatetime | None = None
    arrival: AwareDatetime | None = None
    carrier: Text | None = None
    flight_number: Text | None = None

    @model_validator(mode="after")
    def check_segment(self) -> Self:
        if self.origin_airport_code == self.destination_airport_code:
            raise ValueError("flight segment endpoints must differ")
        if self.departure is not None and self.arrival is not None:
            if self.departure.astimezone(UTC) >= self.arrival.astimezone(UTC):
                raise ValueError("segment arrival must be after departure")
        return self


Segments = Annotated[tuple[FlightSegment, ...], Field(max_length=6)]
_FLIGHT_BASES = {
    QuoteBasis.ROUND_TRIP_PARTY,
    QuoteBasis.ROUND_TRIP_PERSON,
    QuoteBasis.ONE_WAY_PARTY,
    QuoteBasis.ONE_WAY_PERSON,
}


class FlightCandidate(Candidate):
    domain: Literal[Component.FLIGHTS] = Component.FLIGHTS
    price: PriceQuote
    origin_airport_code: AirportCode
    destination_airport_code: AirportCode
    outbound_segments: Segments = ()
    return_segments: Segments = ()
    completeness: FlightCompleteness

    @model_validator(mode="after")
    def check_flight(self) -> Self:
        if self.origin_airport_code == self.destination_airport_code:
            raise ValueError("flight endpoints must differ")
        outbound, returning = self.outbound_segments, self.return_segments
        if self.completeness == FlightCompleteness.ROUND_TRIP and (
            not outbound or not returning
        ):
            raise ValueError("round trip requires both legs")
        if self.completeness == FlightCompleteness.OUTBOUND_ONLY:
            if not outbound or returning:
                raise ValueError("outbound-only flight requires just its outbound leg")
            if self.price.basis in {
                QuoteBasis.ROUND_TRIP_PARTY,
                QuoteBasis.ROUND_TRIP_PERSON,
            }:
                raise ValueError(
                    "outbound-only flight cannot assert a round-trip quote"
                )

        paths = {"origin_airport_code", "destination_airport_code"}
        for label, segments, origin, destination in (
            (
                "outbound_segments",
                outbound,
                self.origin_airport_code,
                self.destination_airport_code,
            ),
            (
                "return_segments",
                returning,
                self.destination_airport_code,
                self.origin_airport_code,
            ),
        ):
            if segments and (
                segments[0].origin_airport_code != origin
                or segments[-1].destination_airport_code != destination
            ):
                raise ValueError("leg endpoints do not match the candidate route")
            for previous, following in zip(segments, segments[1:]):
                if previous.destination_airport_code != following.origin_airport_code:
                    raise ValueError("connecting segments must form a continuous leg")
            for index, segment in enumerate(segments):
                for field in (
                    "origin_airport_code",
                    "destination_airport_code",
                    "departure",
                    "arrival",
                    "carrier",
                    "flight_number",
                ):
                    if getattr(segment, field) is not None:
                        paths.add(f"{label}.{index}.{field}")

        instants = tuple(
            instant.astimezone(UTC)
            for segment in outbound + returning
            for instant in (segment.departure, segment.arrival)
            if instant is not None
        )
        if any(
            previous >= following for previous, following in zip(instants, instants[1:])
        ):
            raise ValueError("known flight events must be in chronological order")
        if (
            not outbound
            or not returning
            or len(instants) != 2 * len(outbound + returning)
        ) and not self.warnings:
            raise ValueError("incomplete flight timing requires an explicit warning")
        self.check_facts(paths, _FLIGHT_BASES)
        return self

    def validate_context(self, context: TripContext) -> None:
        origin, destination = context.origin_airport, context.destination_airport
        if (
            origin is None
            or destination is None
            or (self.origin_airport_code, self.destination_airport_code)
            != (origin.airport_code, destination.airport_code)
        ):
            raise ValueError("flight candidate must match the resolved route")
        for segments, search_date, airport in (
            (self.outbound_segments, context.outbound_departure_date, origin),
            (self.return_segments, context.return_departure_date, destination),
        ):
            departure = segments[0].departure if segments else None
            if (
                departure is not None
                and departure.astimezone(ZoneInfo(airport.timezone)).date()
                != search_date
            ):
                raise ValueError("flight leg departure must match its search date")
