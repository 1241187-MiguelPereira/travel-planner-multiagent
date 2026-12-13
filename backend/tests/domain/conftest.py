from pathlib import Path

import pytest
from pydantic import TypeAdapter

from travel_planner.domain.accommodation import AccommodationCandidate
from travel_planner.domain.evidence import SourceEvidence
from travel_planner.domain.flights import FlightCandidate
from travel_planner.domain.sightseeing import AttractionCandidate
from travel_planner.domain.trip import TripContext

_FIXTURES = Path(__file__).with_name("fixtures")


@pytest.fixture
def trip() -> TripContext:
    return TripContext.model_validate_json((_FIXTURES / "demo_trip.json").read_bytes())


@pytest.fixture
def flight() -> FlightCandidate:
    return FlightCandidate.model_validate_json(
        (_FIXTURES / "demo_flight.json").read_bytes()
    )


@pytest.fixture
def hotel() -> AccommodationCandidate:
    return AccommodationCandidate.model_validate_json(
        (_FIXTURES / "demo_accommodation.json").read_bytes()
    )


@pytest.fixture
def attraction() -> AttractionCandidate:
    return AttractionCandidate.model_validate_json(
        (_FIXTURES / "demo_attraction.json").read_bytes()
    )


@pytest.fixture
def evidence() -> tuple[SourceEvidence, ...]:
    return TypeAdapter(tuple[SourceEvidence, ...]).validate_json(
        (_FIXTURES / "demo_evidence.json").read_bytes(), strict=True
    )
