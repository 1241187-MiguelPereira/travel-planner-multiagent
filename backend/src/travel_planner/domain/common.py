"""Scalars and enums shared by the specialist contracts."""

from datetime import time
from enum import StrEnum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


class DomainRecord(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        validate_default=True,
        revalidate_instances="always",
        hide_input_in_errors=True,
    )


def nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("text must contain a non-whitespace character")
    return value


def local_time(value: time) -> time:
    if value.tzinfo is not None:
        raise ValueError("local time must have no offset")
    return value


def unique[T](values: tuple[T, ...]) -> tuple[T, ...]:
    if len(set(values)) != len(values):
        raise ValueError("values must be unique")
    return values


OpaqueID = Annotated[
    str, StringConstraints(pattern=r"^[ -~]{1,128}$"), AfterValidator(nonblank)
]
Text = Annotated[
    str, StringConstraints(min_length=1, max_length=200), AfterValidator(nonblank)
]
AirportCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$")]
CountryCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]
PartyCount = Annotated[int, Field(ge=1, le=4)]
LocalTime = Annotated[time, AfterValidator(local_time)]
EvidenceIDs = Annotated[
    tuple[OpaqueID, ...], Field(max_length=32), AfterValidator(unique)
]
Code = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9_]{0,63}$")]


class Mode(StrEnum):
    DEMO = "demo"
    LIVE = "live"


class Component(StrEnum):
    FLIGHTS = "flights"
    ACCOMMODATION = "accommodation"
    SIGHTSEEING = "sightseeing"


class ComponentStatus(StrEnum):
    SUCCESS = "success"
    PARTIAL = "partial"
    NO_MATCH = "no_match"
    UNAVAILABLE = "unavailable"
    NOT_REQUESTED = "not_requested"


class Availability(StrEnum):
    CONFIRMED = "confirmed"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"


class InterestCategory(StrEnum):
    CULTURE = "culture"
    HISTORY = "history"
    FOOD = "food"
    NATURE = "nature"
    OTHER = "other"


Interests = Annotated[
    tuple[InterestCategory, ...], Field(max_length=5), AfterValidator(unique)
]


class Warning(DomainRecord):
    code: Code
    component: Component | None = None
    message: Text


Warnings = Annotated[tuple[Warning, ...], Field(max_length=32)]


class GeoPoint(DomainRecord):
    lat: Annotated[float, Field(ge=-90, le=90, allow_inf_nan=False)]
    lon: Annotated[float, Field(ge=-180, le=180, allow_inf_nan=False)]
