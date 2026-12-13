"""Validated request and catalog-resolved trip context."""

from collections.abc import Sequence
from datetime import UTC, date
from enum import StrEnum
from typing import Annotated, Literal, Self
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import AfterValidator, AwareDatetime, Field, model_validator

from .common import (
    AirportCode,
    Component,
    CountryCode,
    DomainRecord,
    EvidenceIDs,
    Interests,
    Mode,
    OpaqueID,
    PartyCount,
    Text,
    nonblank,
    unique,
)
from .evidence import EvidenceKind, SourceEvidence, resolve_evidence
from .money import Money


class StayPreference(StrEnum):
    BUDGET = "budget"
    STANDARD = "standard"
    COMFORT = "comfort"
    CENTRAL = "central"
    ANY = "any"


class Pace(StrEnum):
    RELAXED = "relaxed"
    BALANCED = "balanced"
    BUSY = "busy"


class TripRequest(DomainRecord):
    schema_version: Literal["1.0"]
    mode: Mode
    destination_city_id: OpaqueID
    start_date: date
    end_date: date
    components: Annotated[
        tuple[Component, ...], Field(min_length=1, max_length=3), AfterValidator(unique)
    ]
    origin_airport_code: AirportCode | None = None
    destination_airport_code: AirportCode | None = None
    adults: PartyCount = 1
    rooms: PartyCount | None = Field(
        default_factory=lambda data: (
            1 if Component.ACCOMMODATION in data["components"] else None
        )
    )
    budget: Money | None = None
    interests: Interests = ()
    stay_preference: StayPreference | None = None
    pace: Pace = Pace.BALANCED
    arrival_time: AwareDatetime | None = None
    departure_time: AwareDatetime | None = None
    preferences_text: (
        Annotated[str, Field(max_length=500), AfterValidator(nonblank)] | None
    ) = None

    @model_validator(mode="after")
    def check_request(self) -> Self:
        if not 1 <= (self.end_date - self.start_date).days <= 13:
            raise ValueError("trip must span 2–14 inclusive days")
        if (Component.ACCOMMODATION in self.components) != (self.rooms is not None):
            raise ValueError("rooms are required only for accommodation")
        if Component.FLIGHTS in self.components:
            if self.origin_airport_code is None:
                raise ValueError("flights require an origin airport")
            if self.destination_airport_code == self.origin_airport_code:
                raise ValueError("flight endpoints must be distinct")
            if self.arrival_time is not None or self.departure_time is not None:
                raise ValueError("user times are only supported without flights")
        elif (
            self.origin_airport_code is not None
            or self.destination_airport_code is not None
        ):
            raise ValueError("airport codes are only supported with flights")
        if self.budget is not None and self.budget.amount <= 0:
            raise ValueError("budget must be positive")
        for instant, local_date in (
            (self.arrival_time, self.start_date),
            (self.departure_time, self.end_date),
        ):
            if instant is not None and instant.date() != local_date:
                raise ValueError(
                    "user times must fall on their corresponding local trip date"
                )
        return self


def known_zone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("timezone must be a recognized IANA zone") from None
    return value


ZoneName = Annotated[
    str, Field(min_length=1, max_length=128), AfterValidator(known_zone)
]
CatalogEvidenceIDs = Annotated[EvidenceIDs, Field(min_length=1)]


class CityReference(DomainRecord):
    city_id: OpaqueID
    name: Text
    country_code: CountryCode
    timezone: ZoneName
    evidence_ids: CatalogEvidenceIDs


class AirportReference(DomainRecord):
    airport_code: AirportCode
    city_id: OpaqueID
    timezone: ZoneName
    evidence_ids: CatalogEvidenceIDs


class TripContext(DomainRecord):
    request: TripRequest
    destination_city: CityReference
    origin_airport: AirportReference | None = None
    destination_airport: AirportReference | None = None
    outbound_departure_date: date = Field(
        default_factory=lambda data: data["request"].start_date
    )
    return_departure_date: date = Field(
        default_factory=lambda data: data["request"].end_date
    )

    @model_validator(mode="after")
    def check_context(self) -> Self:
        request = self.request
        if self.destination_city.city_id != request.destination_city_id:
            raise ValueError("resolved city must match the request")
        if (
            self.outbound_departure_date != request.start_date
            or self.return_departure_date != request.end_date
        ):
            raise ValueError("flight search dates must match the requested date labels")
        if Component.FLIGHTS in request.components:
            origin, destination = self.origin_airport, self.destination_airport
            if origin is None or destination is None:
                raise ValueError("both airports must be resolved for flights")
            if origin.airport_code != request.origin_airport_code or (
                request.destination_airport_code is not None
                and destination.airport_code != request.destination_airport_code
            ):
                raise ValueError("resolved airports must match the submitted codes")
            if destination.city_id != self.destination_city.city_id or (
                destination.airport_code == origin.airport_code
            ):
                raise ValueError(
                    "resolved destination airport must serve the trip city and differ from origin"
                )
        elif self.origin_airport is not None or self.destination_airport is not None:
            raise ValueError("airports are only resolved for flights")

        zone = ZoneInfo(self.destination_city.timezone)
        for instant in (request.arrival_time, request.departure_time):
            if instant is not None:
                local = instant.astimezone(UTC).astimezone(zone)
                if local.utcoffset() != instant.utcoffset():
                    raise ValueError(
                        "user time offset does not match the destination zone"
                    )
        return self

    def validate_start_date(self, destination_today: date) -> None:
        """Check live date eligibility with the destination date supplied by the caller."""
        if (
            self.request.mode == Mode.LIVE
            and self.request.start_date < destination_today
        ):
            raise ValueError(
                "live start date must be today or later at the destination"
            )

    def validate_evidence(self, records: Sequence[SourceEvidence]) -> None:
        for location in (
            self.destination_city,
            self.origin_airport,
            self.destination_airport,
        ):
            if location is not None:
                resolved = resolve_evidence(
                    location.evidence_ids, records, mode=self.request.mode
                )
                if any(
                    record.kind in (EvidenceKind.UNKNOWN, EvidenceKind.ESTIMATED)
                    for record in resolved.values()
                ):
                    raise ValueError(
                        "resolved locations require verified catalog evidence"
                    )
