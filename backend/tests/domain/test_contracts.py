import json
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from types import MappingProxyType

import pytest
from pydantic import TypeAdapter, ValidationError

from travel_planner.domain.accommodation import (
    AccommodationCandidate,
    EffectiveStay,
    StaySelection,
    StayTimingStatus,
)
from travel_planner.domain.common import (
    ComponentStatus,
    DomainRecord,
    GeoPoint,
    Mode,
    Warning,
)
from travel_planner.domain.evidence import EvidenceKind, SourceEvidence
from travel_planner.domain.flights import FlightCandidate
from travel_planner.domain.money import DerivedCost, Money, MoneyRange, PriceQuote
from travel_planner.domain.results import (
    AccommodationResult,
    ComponentResult,
    FlightResult,
    SightseeingResult,
)
from travel_planner.domain.sightseeing import (
    AttractionCandidate,
    ItineraryVisit,
    VisitTimingStatus,
)
from travel_planner.domain.trip import TripContext, TripRequest


def update_record[T: DomainRecord](record: T, **updates: object) -> T:
    return type(record).model_validate_json(
        json.dumps(record.model_dump(mode="json") | updates)
    )


@pytest.mark.parametrize(
    "change",
    [
        {"end_date": "2027-02-11"},
        {"end_date": "2027-02-12"},
        {"end_date": "2027-02-26"},
        {"start_date": "2027-02-30"},
        {"origin_airport_code": None},
        {"origin_airport_code": "opo"},
        {"components": []},
        {"components": ["flights", "flights"]},
        {"adults": True},
        {"adults": "3"},
        {"adults": 5},
        {"rooms": 0},
        {"rooms": None},
        {"arrival_time": "2027-02-12T10:00:00+01:00"},
        {"budget": {"amount": "0", "currency": "EUR"}},
        {"preferences_text": "x" * 501},
        {"destination_city_id": "é"},
        {"unexpected": True},
    ],
)
def test_invalid_trip_request(trip: TripContext, change: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        update_record(trip.request, **change)


def test_request_defaults_and_live_date(trip: TripContext) -> None:
    stay = TripRequest.model_validate_json(
        '{"schema_version":"1.0","mode":"demo","destination_city_id":"fixture_rome",'
        '"start_date":"2027-02-12","end_date":"2027-02-25","components":["accommodation"]}'
    )
    assert (stay.adults, stay.rooms, stay.budget) == (1, 1, None)
    trip.validate_start_date(date(2027, 2, 13))
    live_request = update_record(trip.request, mode="live")
    live_context = update_record(trip, request=live_request.model_dump(mode="json"))
    live_context.validate_start_date(date(2027, 2, 12))
    with pytest.raises(ValueError, match="destination"):
        live_context.validate_start_date(date(2027, 2, 13))


def test_resolved_catalog_route(
    trip: TripContext, evidence: tuple[SourceEvidence, ...]
) -> None:
    trip.validate_evidence(evidence)
    assert trip.origin_airport is not None
    assert (trip.origin_airport.airport_code, trip.origin_airport.timezone) == (
        "OPO",
        "Europe/Lisbon",
    )
    assert trip.destination_airport is not None
    assert (trip.destination_airport.airport_code, trip.destination_city.timezone) == (
        "FCO",
        "Europe/Rome",
    )
    assert trip.outbound_departure_date == trip.request.start_date
    assert trip.return_departure_date == trip.request.end_date
    with pytest.raises(ValidationError, match="both airports"):
        update_record(trip, origin_airport=None)
    with pytest.raises(ValidationError, match="submitted codes"):
        update_record(
            trip,
            origin_airport=trip.origin_airport.model_dump(mode="json")
            | {"airport_code": "LIS"},
        )
    with pytest.raises(ValidationError, match="IANA"):
        update_record(
            trip,
            origin_airport=trip.origin_airport.model_dump(mode="json")
            | {"timezone": "Mars/OPO"},
        )
    with pytest.raises(ValidationError, match="date labels"):
        update_record(trip, outbound_departure_date="2027-02-13")


def test_user_times_require_destination_offset(trip: TripContext) -> None:
    request = update_record(
        trip.request,
        components=["sightseeing"],
        rooms=None,
        origin_airport_code=None,
        destination_airport_code=None,
        start_date="2027-03-28",
        end_date="2027-03-29",
        arrival_time="2027-03-28T02:30:00+01:00",
    )
    values = {
        "outbound_departure_date": "2027-03-28",
        "return_departure_date": "2027-03-29",
        "origin_airport": None,
        "destination_airport": None,
    }
    with pytest.raises(ValidationError, match="destination zone"):
        update_record(trip, **values, request=request.model_dump(mode="json"))
    request = update_record(request, arrival_time="2027-03-28T03:30:00+02:00")
    update_record(trip, **values, request=request.model_dump(mode="json"))


@pytest.mark.parametrize(
    ("amount", "currency"),
    [
        (1.1, "EUR"),
        (1, "EUR"),
        ("NaN", "EUR"),
        ("-1", "EUR"),
        ("1E2", "EUR"),
        ("1.001", "EUR"),
        ("1.01", "JPY"),
        ("1", "eur"),
        ("1", "ZZZ"),
        (True, "EUR"),
        ("1000000000000", "EUR"),
    ],
)
def test_invalid_money(amount: object, currency: str) -> None:
    with pytest.raises(ValidationError):
        Money.model_validate_json(json.dumps({"amount": amount, "currency": currency}))


def test_exact_money_and_unknown_vs_free(attraction: AttractionCandidate) -> None:
    admission = attraction.price
    assert admission is not None and admission.amount is not None
    assert admission.amount.amount == Decimal("0.00")
    assert admission.amount.model_dump(mode="json") == {
        "amount": "0.00",
        "currency": "EUR",
    }
    assert Money(amount=Decimal("0.001"), currency="KWD").amount == Decimal("0.001")
    unknown = PriceQuote.model_validate_json(
        '{"kind":"unknown","basis":"unknown","coverage":{"scope":"unknown"}}'
    )
    assert unknown.amount is None and unknown.range is None
    with pytest.raises(ValidationError, match="single currency"):
        MoneyRange(
            low=admission.amount, high=Money(amount=Decimal("8"), currency="USD")
        )


@pytest.mark.parametrize(
    "change",
    [
        {"kind": "observed", "amount": None},
        {"kind": "unknown"},
        {"kind": "estimated", "amount": None},
        {"basis": "unknown"},
        {"evidence_ids": []},
        {"coverage": {"scope": "room", "check_in": "2027-02-12"}},
        {"coverage": {"scope": "person"}},
        {"coverage": {"scope": "party", "covered_rooms": 0}},
    ],
)
def test_invalid_quote(
    hotel: AccommodationCandidate, change: dict[str, object]
) -> None:
    with pytest.raises(ValidationError):
        PriceQuote.model_validate_json(
            json.dumps(hotel.price.model_dump(mode="json") | change)
        )


@pytest.mark.parametrize(
    "coords", [(91, 0), (0, -181), ("0", 0), (True, 0), (float("nan"), 0)]
)
def test_invalid_coordinates(coords: tuple[object, object]) -> None:
    with pytest.raises(ValidationError):
        GeoPoint.model_validate({"lat": coords[0], "lon": coords[1]})


def test_overnight_uses_destination_date_and_preserves_quote(
    trip: TripContext, flight: FlightCandidate, hotel: AccommodationCandidate
) -> None:
    hotel.validate_context(trip)
    flight.validate_context(trip)
    arrival = flight.outbound_segments[-1].arrival
    assert arrival is not None and arrival.astimezone(UTC).date() == date(2027, 2, 12)
    stay = EffectiveStay.from_flight(trip, flight)
    assert (stay.timing_status, stay.check_in, stay.check_out, stay.nights) == (
        StayTimingStatus.CHECKED,
        date(2027, 2, 13),
        date(2027, 2, 16),
        3,
    )
    assert stay.flight_candidate_id == flight.candidate_id
    assert stay.warnings[0].code == "STAY_DATES_SHIFTED"
    assert hotel.check_in == hotel.price.coverage.check_in == date(2027, 2, 12)
    selection = StaySelection(
        candidate_id=hotel.candidate_id,
        effective_stay=stay,
        rate_valid_for_effective_dates=False,
    )
    result = AccommodationResult(
        status=ComponentStatus.PARTIAL,
        candidates=(hotel,),
        selected_ids=(hotel.candidate_id,),
        stay_selection=selection,
        warnings=stay.warnings,
    )
    assert (
        result.stay_selection is not None and result.stay_selection.derived_cost is None
    )
    with pytest.raises(ValidationError, match="original query and quote dates"):
        AccommodationResult(
            status=result.status,
            candidates=result.candidates,
            selected_ids=result.selected_ids,
            stay_selection=StaySelection(
                candidate_id=hotel.candidate_id,
                effective_stay=stay,
                rate_valid_for_effective_dates=True,
            ),
            warnings=result.warnings,
        )


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"departure": "2027-02-12T21:15:00"}, "timezone"),
        ({"arrival": "2027-02-12T22:00:00+01:00"}, "after departure"),
        ({"destination_airport_code": "CIA"}, "endpoints"),
    ],
)
def test_invalid_flight(
    flight: FlightCandidate, change: dict[str, object], message: str
) -> None:
    segment = flight.outbound_segments[0].model_dump(mode="json") | change
    with pytest.raises(ValidationError, match=message):
        update_record(flight, outbound_segments=[segment])


def test_flight_date_and_unknown_schedule(
    flight: FlightCandidate, trip: TripContext
) -> None:
    original = flight.outbound_segments[0].model_dump(mode="json")
    wrong_date = update_record(
        flight, outbound_segments=[original | {"departure": "2027-02-11T21:15:00Z"}]
    )
    with pytest.raises(ValueError, match="search date"):
        wrong_date.validate_context(trip)
    paths = dict(flight.field_evidence)
    del paths["outbound_segments.0.arrival"]
    with pytest.raises(ValidationError, match="explicit warning"):
        update_record(
            flight,
            outbound_segments=[original | {"arrival": None}],
            field_evidence=paths,
        )
    missing = update_record(
        flight,
        outbound_segments=[original | {"arrival": None}],
        field_evidence=paths,
        warnings=[
            {"code": "FLIGHT_TIMING_UNKNOWN", "message": "Fixture arrival unknown."}
        ],
    )
    stay = EffectiveStay.from_flight(trip, missing)
    assert stay.timing_status == StayTimingStatus.UNKNOWN and stay.nights is None
    same_day = update_record(
        flight, outbound_segments=[original | {"arrival": "2027-02-16T10:00:00+01:00"}]
    )
    assert (
        EffectiveStay.from_flight(trip, same_day).warnings[0].code
        == "NO_OVERNIGHT_STAY"
    )


@pytest.mark.parametrize(
    ("basis", "scope", "adults", "rooms", "total"),
    [
        ("stay_total", "party", 3, 2, "240.00"),
        ("stay_total", "party", 3, 1, None),
        ("stay_total", "room", 3, 1, None),
        ("stay_total", "party", None, 2, None),
        ("stay_total", "unknown", 3, 2, None),
        ("room_night", "room", 3, 2, "1920.00"),
        ("room_night", "room", 3, 1, None),
    ],
)
def test_stay_coverage(
    hotel: AccommodationCandidate,
    basis: str,
    scope: str,
    adults: int | None,
    rooms: int,
    total: str | None,
) -> None:
    paths = dict(hotel.field_evidence)
    if adults is None:
        del paths["price.coverage.covered_adults"]
    if scope == "unknown":
        del paths["price.coverage.scope"]
    quote = hotel.price.model_dump(mode="json")
    quote["basis"] = basis
    quote["coverage"].update(scope=scope, covered_adults=adults, covered_rooms=rooms)
    hotel = update_record(hotel, price=quote, field_evidence=paths)
    check_in, check_out = date(2027, 2, 12), date(2027, 2, 16)
    stay = EffectiveStay(
        check_in=check_in,
        check_out=check_out,
        nights=4,
        timing_status=StayTimingStatus.CHECKED,
    )
    assert hotel.price.covers_stay(check_in, check_out, 3, 2) is (total is not None)

    def result(amount: str | None, currency: str = "EUR") -> AccommodationResult:
        return AccommodationResult(
            status=ComponentStatus.PARTIAL,
            candidates=(hotel,),
            selected_ids=(hotel.candidate_id,),
            warnings=(
                Warning(
                    code="PRICE_SCOPE_UNKNOWN",
                    message="Coverage pending fixture review.",
                ),
            ),
            stay_selection=StaySelection(
                candidate_id=hotel.candidate_id,
                effective_stay=stay,
                rate_valid_for_effective_dates=True,
                derived_cost=DerivedCost(
                    amount=Money(amount=Decimal(amount), currency=currency),
                    derivation="Fixture rate with verified units",
                )
                if amount
                else None,
            ),
        )

    result(total)
    with pytest.raises(ValidationError, match="derived cost"):
        result("0.00")
    with pytest.raises(ValidationError, match="derived cost"):
        result(total or "240.00", currency="USD")


def test_effective_stay_rejects_mismatched_nights_and_unknown_dates() -> None:
    with pytest.raises(ValidationError, match="night count"):
        EffectiveStay(
            check_in=date(2027, 2, 12),
            check_out=date(2027, 2, 16),
            nights=3,
            timing_status=StayTimingStatus.CHECKED,
        )
    with pytest.raises(ValidationError, match="cannot assert"):
        EffectiveStay(
            check_in=date(2027, 2, 12), timing_status=StayTimingStatus.UNKNOWN
        )


def test_result_references_and_discriminator(flight: FlightCandidate) -> None:
    result = FlightResult(
        status=ComponentStatus.SUCCESS,
        candidates=(flight,),
        selected_ids=(flight.candidate_id,),
    )
    adapter = TypeAdapter(ComponentResult)
    assert adapter.validate_json(result.model_dump_json(), strict=True) == result
    assert adapter.json_schema()["discriminator"]["propertyName"] == "component"
    with pytest.raises(ValidationError, match="reference"):
        FlightResult(
            status=ComponentStatus.SUCCESS,
            candidates=(flight,),
            selected_ids=("invented",),
        )
    with pytest.raises(ValidationError, match="unique"):
        FlightResult(
            status=ComponentStatus.SUCCESS,
            candidates=(flight, flight),
            selected_ids=(flight.candidate_id,),
        )
    with pytest.raises(ValidationError, match="empty"):
        FlightResult(status=ComponentStatus.NOT_REQUESTED, candidates=(flight,))
    with pytest.raises(ValidationError, match="warning or failure"):
        FlightResult(status=ComponentStatus.UNAVAILABLE)
    with pytest.raises(ValidationError):
        adapter.validate_json(
            result.model_dump_json().replace(
                '"component":"flights"', '"component":"accommodation"'
            )
        )


def test_visits(
    attraction: AttractionCandidate, trip: TripContext, flight: FlightCandidate
) -> None:
    def visit(start: time, end: time) -> ItineraryVisit:
        return ItineraryVisit(
            candidate_id=attraction.candidate_id,
            local_date=date(2027, 2, 13),
            suggested_start=start,
            suggested_end=end,
            timing_status=VisitTimingStatus.CHECKED_KNOWN_HOURS,
        )

    def result(*visits: ItineraryVisit) -> SightseeingResult:
        return SightseeingResult(
            status=ComponentStatus.SUCCESS,
            candidates=(attraction,),
            selected_ids=(attraction.candidate_id,),
            visits=visits,
        )

    slot = visit(time(10), time(12))
    assert flight.outbound_segments[-1].arrival is not None
    result(slot, visit(time(12), time(13))).validate_window(
        trip, arrival=flight.outbound_segments[-1].arrival
    )
    with pytest.raises(ValueError, match="before destination arrival"):
        result(slot).validate_window(
            trip, arrival=datetime(2027, 2, 13, 11, tzinfo=UTC)
        )
    with pytest.raises(ValidationError, match="opening hours"):
        result(visit(time(7), time(10)))
    with pytest.raises(ValidationError, match="overlap"):
        result(slot, visit(time(11), time(13)))
    with pytest.raises(ValidationError, match="selected attraction"):
        result(
            ItineraryVisit(
                candidate_id="invented",
                local_date=slot.local_date,
                timing_status=VisitTimingStatus.FLEXIBLE_UNVERIFIED,
                warning_codes=("UNVERIFIED_HOURS",),
            )
        )


def test_fact_paths_and_immutable_candidates(flight: FlightCandidate) -> None:
    facts = flight.model_dump()
    facts["field_evidence"]["origin_airport_code"] = flight.evidence_ids
    original = FlightCandidate.model_validate(facts)
    facts["field_evidence"].pop("origin_airport_code")
    assert "origin_airport_code" in original.field_evidence
    assert isinstance(original.field_evidence, MappingProxyType)
    assert isinstance(original.field_evidence["origin_airport_code"], tuple)
    assert isinstance(original.outbound_segments, tuple)
    with pytest.raises(ValidationError, match="frozen"):
        setattr(original.outbound_segments[0], "arrival", None)
    with pytest.raises(ValidationError, match="frozen"):
        setattr(original.price.coverage, "covered_adults", 4)
    for paths in (
        facts["field_evidence"],
        dict(original.field_evidence)
        | {"return_segments.1.arrival": flight.evidence_ids},
        dict(original.field_evidence) | {"price.basis": ("invented",)},
    ):
        with pytest.raises(ValidationError, match="evidence"):
            FlightCandidate.model_validate(facts | {"field_evidence": paths})
    assert FlightCandidate.model_validate_json(original.model_dump_json()) == original


def test_fixture_evidence_and_permissions(
    evidence: tuple[SourceEvidence, ...],
    flight: FlightCandidate,
    hotel: AccommodationCandidate,
    attraction: AttractionCandidate,
) -> None:
    for candidate in (flight, hotel, attraction):
        candidate.validate_evidence(evidence, mode=Mode.DEMO)
        with pytest.raises(ValueError, match="synthetic"):
            candidate.validate_evidence(evidence, mode=Mode.LIVE)
        with pytest.raises(ValueError, match="missing"):
            candidate.validate_evidence((), mode=Mode.DEMO)
    catalog = evidence[0]
    assert catalog.kind == EvidenceKind.SYNTHETIC and catalog.expires_at is not None
    assert catalog.display_allowed and catalog.revision_reuse_allowed
    assert not catalog.exportable and not catalog.model_transfer_allowed
    assert not catalog.is_expired(catalog.expires_at - timedelta(seconds=1))
    assert catalog.is_expired(catalog.expires_at)
    with pytest.raises(ValidationError, match="approved policy"):
        update_record(evidence[1], display_allowed=True)
    with pytest.raises(ValidationError, match="approved policy"):
        update_record(evidence[1], expires_at=None)
    with pytest.raises(ValidationError, match="UTC"):
        update_record(evidence[1], expires_at="2027-01-01T12:00:00+01:00")
    with pytest.raises(ValidationError, match="source or method"):
        update_record(evidence[1], kind="ESTIMATED", source_ref=None)
    for url in (
        "http://example.test",
        "https://example.test/?x=1",
        "https://user@example.test",
        "https://",
    ):
        with pytest.raises(ValidationError, match="source URL"):
            update_record(evidence[1], source_url=url)


def test_static_price_alone_cannot_confirm_availability(
    hotel: AccommodationCandidate, evidence: tuple[SourceEvidence, ...]
) -> None:
    static = update_record(evidence[2], kind="STATIC")
    hotel.validate_evidence((static,), mode=Mode.LIVE)
    candidate = update_record(
        hotel,
        availability="confirmed",
        field_evidence=dict(hotel.field_evidence)
        | {"availability": hotel.evidence_ids},
    )
    with pytest.raises(ValueError, match="availability"):
        candidate.validate_evidence((static,), mode=Mode.LIVE)


def test_estimated_range_has_compatible_method_evidence(
    hotel: AccommodationCandidate, evidence: tuple[SourceEvidence, ...]
) -> None:
    quote = hotel.price.model_dump(mode="json")
    quote.update(
        kind="estimated",
        amount=None,
        range={"low": {"amount": "200.00", "currency": "EUR"}, "high": quote["amount"]},
    )
    estimate_id = "fixture_estimate_method"
    quote["evidence_ids"] = (estimate_id,)
    paths = {
        path: (estimate_id,) if path.startswith("price.") else ids
        for path, ids in hotel.field_evidence.items()
        if not path.startswith("price.amount.")
    }
    for bound in ("low", "high"):
        for field in ("amount", "currency"):
            paths[f"price.range.{bound}.{field}"] = (estimate_id,)
    candidate = update_record(
        hotel,
        price=quote,
        field_evidence=paths,
        evidence_ids=(*hotel.evidence_ids, estimate_id),
    )
    static = update_record(evidence[2], kind="STATIC")
    estimate = update_record(
        evidence[2],
        evidence_id=estimate_id,
        kind="ESTIMATED",
        source_ref="documented_rate_range_method",
    )
    candidate.validate_evidence((static, estimate), mode=Mode.LIVE)
    observed = update_record(estimate, kind="LIVE")
    with pytest.raises(ValueError, match="price.range"):
        candidate.validate_evidence((static, observed), mode=Mode.LIVE)
