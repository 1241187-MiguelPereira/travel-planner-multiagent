"""Grounded attraction facts and suggested destination-local visit slots."""

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .common import (
    Code,
    Component,
    DomainRecord,
    GeoPoint,
    Interests,
    LocalTime,
    OpaqueID,
    Text,
)
from .evidence import Candidate
from .money import QuoteBasis


class OpeningInterval(DomainRecord):
    local_date: date
    opens_at: LocalTime
    closes_at: LocalTime

    @model_validator(mode="after")
    def check_hours(self) -> Self:
        if self.opens_at >= self.closes_at:
            raise ValueError("opening interval must end later on the same local date")
        return self


class AttractionCandidate(Candidate):
    domain: Literal[Component.SIGHTSEEING] = Component.SIGHTSEEING
    name: Text
    city_id: OpaqueID
    categories: Interests
    coordinates: GeoPoint | None = None
    address: Text | None = None
    opening_intervals: (
        Annotated[tuple[OpeningInterval, ...], Field(max_length=28)] | None
    ) = None
    suggested_duration_minutes: Annotated[int, Field(ge=1, le=1440)] | None = None

    @model_validator(mode="after")
    def check_attraction(self) -> Self:
        if self.address is None and self.coordinates is None:
            raise ValueError("attraction requires a grounded address or location")
        paths = {"name", "city_id"}
        paths.update(f"categories.{index}" for index, _ in enumerate(self.categories))
        for field in ("address", "suggested_duration_minutes"):
            if getattr(self, field) is not None:
                paths.add(field)
        if self.opening_intervals is not None:
            if not self.opening_intervals:
                paths.add("opening_intervals")
            for index, _ in enumerate(self.opening_intervals):
                paths.update(
                    f"opening_intervals.{index}.{field}"
                    for field in ("local_date", "opens_at", "closes_at")
                )
        if self.coordinates is not None:
            paths |= {"coordinates.lat", "coordinates.lon"}
        self.check_facts(
            paths, {QuoteBasis.ADMISSION_PARTY, QuoteBasis.ADMISSION_PERSON}
        )
        return self


class VisitTimingStatus(StrEnum):
    CHECKED_KNOWN_HOURS = "checked_known_hours"
    FLEXIBLE_UNVERIFIED = "flexible_unverified"
    ESTIMATED = "estimated"


class ItineraryVisit(DomainRecord):
    candidate_id: OpaqueID
    local_date: date
    suggested_start: LocalTime | None = None
    suggested_end: LocalTime | None = None
    timing_status: VisitTimingStatus
    assumption_codes: Annotated[tuple[Code, ...], Field(max_length=16)] = ()
    warning_codes: Annotated[tuple[Code, ...], Field(max_length=16)] = ()

    @model_validator(mode="after")
    def check_slot(self) -> Self:
        start, end = self.suggested_start, self.suggested_end
        if (start is None) != (end is None) or (
            start is not None and end is not None and start >= end
        ):
            raise ValueError("visit times must be a paired, increasing local interval")
        if (
            self.timing_status == VisitTimingStatus.CHECKED_KNOWN_HOURS
            and start is None
        ):
            raise ValueError("checked visit requires a suggested interval")
        if self.timing_status != VisitTimingStatus.CHECKED_KNOWN_HOURS and not (
            self.assumption_codes or self.warning_codes
        ):
            raise ValueError("unchecked visit requires an assumption or warning code")
        return self
