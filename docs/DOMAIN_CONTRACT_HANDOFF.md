# F02-A domain contract handoff

The local Python contracts implement the specialist slice of [CONTRACTS.md](CONTRACTS.md). FL01, AC01 and SI01 owners can use the examples in review and for offline normalizer tests. Tech Lead and domain-owner review is required before parallel teams rely on the provisional fields.

## Imports and ownership

| Python module | Shared types and responsibilities |
| --- | --- |
| `travel_planner.domain.common` | `Mode`, `Component`, `ComponentStatus`, `Availability`, `InterestCategory`, `GeoPoint`, `Warning`, bounded IDs and collections |
| `travel_planner.domain.trip` | `TripRequest`, `TripContext`, `CityReference`, `AirportReference`, `Pace`, `StayPreference`. Resolved city and airport identities, IANA zones, original request, and explicit local search dates |
| `travel_planner.domain.money` | `Money`, `MoneyRange`, `PriceQuote`, `QuoteCoverage`, `QuoteKind`, `QuoteBasis`, `QuoteScope`, `TaxStatus`, `DerivedCost`. Keep observed and estimated quotes in their original currency and units |
| `travel_planner.domain.evidence` | `SourceEvidence`, `EvidenceKind`, `FactEvidence`. Field-level provenance, separate permissions, expiry and reference validation |
| `travel_planner.domain.flights` | `FlightCandidate`, `FlightSegment`, `FlightCompleteness`. Matching route legs and source timestamps |
| `travel_planner.domain.accommodation` | `AccommodationCandidate`, `EffectiveStay`, `StayTimingStatus`, `StaySelection`. Original search and quote coverage, derived stay and eligibility |
| `travel_planner.domain.sightseeing` | `AttractionCandidate`, `OpeningInterval`, `ItineraryVisit`, `VisitTimingStatus`. Grounded attractions, date-specific hours and suggested local visit slots |
| `travel_planner.domain.results` | `ComponentResult` (discriminated by `component`), `FlightResult`, `AccommodationResult`, `SightseeingResult`. Status, bounded candidate sets and authorized references |

Python inputs use concrete dates, offset-aware datetimes, enum members and tuples. Money accepts `Decimal` or a fixed-point decimal string and serializes to a decimal string in JSON. Unknown price is null at the amount level and distinct from an evidence-backed zero. Validate external observations and model decisions through validated constructors, `model_validate` or `model_validate_json`. Never use `model_construct` or `model_copy(update=...)` to accept those inputs. Use separate validated selection records to change decisions.

Each populated fact has its own declared path and evidence IDs. For example, `outbound_segments.0.arrival`, `price.coverage.covered_rooms`, `coordinates.lat` and `opening_intervals.0.closes_at` can reference different observations. Null source facts and unknown enum values have no fact path. Call `validate_evidence` on context and normalized results with the applicable evidence records before using them. In live mode, actual flight schedule fields and observed flight or accommodation quotes require applicable `LIVE` or `CACHED` evidence at each fact path. `STATIC` can substantiate catalog facts such as identity, geography, or applicable published attraction hours and admission. Availability requires its own field-level evidence of inventory status. Retrieval or a price alone leaves availability unknown. The caller supplies verified catalog identities and approved source policies, checks expiry and permissions for each intended use, and controls host approval and public projection. `model_dump` is internal serialization.

## Offline examples

The files under [tests/domain/fixtures](../backend/tests/domain/fixtures) use synthetic facts and `demo` mode. From `backend/` with `src` on the Python import path, load the shared context and evidence once.

```python
from pathlib import Path
from pydantic import TypeAdapter
from travel_planner.domain.evidence import SourceEvidence
from travel_planner.domain.trip import TripContext

fixtures = Path("tests/domain/fixtures")
context = TripContext.model_validate_json((fixtures / "demo_trip.json").read_bytes())
evidence = TypeAdapter(tuple[SourceEvidence, ...]).validate_json(
    (fixtures / "demo_evidence.json").read_bytes()
)
context.validate_evidence(evidence)
```

**FL01** preserves source offsets and each segment's actual airports. Validate search dates in the origin airport zone for outbound and destination airport zone for return. A complete round trip requires both matching legs. A one-way quote may describe an original price without covering a round trip. If the source only establishes historical route information, return a warned `indicative` candidate in a partial result and leave unsupported dated schedule and observed-price fields unknown. Defensible estimated price ranges retain their method evidence.

```python
from travel_planner.domain.flights import FlightCandidate

flight = FlightCandidate.model_validate_json((fixtures / "demo_flight.json").read_bytes())
flight.validate_context(context)
flight.validate_evidence(evidence, mode=context.request.mode)
```

**AC01** keeps requested counts, verified occupancy, availability and quote coverage independent. A dated search uses the effective destination-local dates. Keep the original quote on a partial result when its dates are incompatible, and omit its derived cost. Emit `STAY_DATES_SHIFTED` for changed query dates or `PRICE_DATES_MISMATCH` when the query dates agree and a known dated quote is incompatible. A catalog property can still be selected with an unknown price.

A stay total counts once. Scale a room-night quote only when source evidence establishes that the same unit rate applies to every required room-night for the covered adult and room counts. Search parameters provide no evidence of applicability. Preserve variable or unverified nightly quotes, leave unsupported coverage unknown and omit the derived total.

```python
from travel_planner.domain.accommodation import AccommodationCandidate, EffectiveStay, StaySelection

hotel = AccommodationCandidate.model_validate_json((fixtures / "demo_accommodation.json").read_bytes())
hotel.validate_context(context)
hotel.validate_evidence(evidence, mode=context.request.mode)
stay = EffectiveStay.from_flight(context, flight)
selection = StaySelection(
    candidate_id=hotel.candidate_id,
    effective_stay=stay,
    rate_valid_for_effective_dates=hotel.rate_matches_dates(stay),
)
assert stay.nights == 3 and selection.rate_valid_for_effective_dates is False
```

**SI01** supplies verified city and airport references with evidence and IANA zone mappings. The attraction needs a verifiable location. Opening intervals are dated local facts when available, and suggested duration is an estimate. A successful sightseeing plan includes at least one valid visit referencing a selected attraction. A partial result can retain discovery results when there is no usable itinerary.

Call `validate_window` with the known trip endpoints. On a first or last day with an unknown corresponding boundary, use `flexible_unverified` and include `ARRIVAL_TIME_UNKNOWN` or `DEPARTURE_TIME_UNKNOWN` in the visit's assumptions or warnings. This applies even when the opening hours are verified. Flexible visits can omit both times. Timed visits must use destination-local wall times that resolve unambiguously, including on DST transition dates.

`opening_intervals=null` means hours are absent. An empty list means no verified intervals are available, and a date omitted from a nonempty list has no verified hours for that date. These shapes establish no date-specific closure. Keep visits unverified when date-specific hours are missing.

```python
from travel_planner.domain.common import ComponentStatus
from travel_planner.domain.results import SightseeingResult
from travel_planner.domain.sightseeing import AttractionCandidate, ItineraryVisit

attraction = AttractionCandidate.model_validate_json((fixtures / "demo_attraction.json").read_bytes())
visit = ItineraryVisit.model_validate_json(
    '{"candidate_id":"fixture_gallery","local_date":"2027-02-13",'
    '"suggested_start":"10:00:00","suggested_end":"11:00:00","timing_status":"checked_known_hours"}'
)
result = SightseeingResult(
    status=ComponentStatus.SUCCESS, candidates=(attraction,),
    selected_ids=(attraction.candidate_id,), visits=(visit,),
)
result.validate_evidence(evidence, mode=context.request.mode)
result.validate_window(context, arrival=flight.outbound_segments[-1].arrival)
```

## Decisions to review

| Owner | Provisional choices and open decisions |
| --- | --- |
| Tech Lead and all owners | Review dotted/indexed fact paths, collection and amount bounds, warning/failure code vocabulary, and result status rules. Approve the permitted source host/policy registry and public evidence projection separately. An explicit null expiry requires a policy reference and affirmative permission. |
| Tech Lead and money owners | The initial minor-unit table accepts EUR, GBP, JPY, KWD, PLN and USD. Review ISO currency coverage and precision, rounding and the EUR default at the request boundary. Source quotes always name their currency. |
| FL01 and SI01 | Review six segments per leg, nullable timing and catalogue reference shape. `TripRequest` can leave destination airport selection to verified resolution. `TripContext` requires the resolved pair for flights and preserves request date labels. Call `validate_start_date` with an injected current destination date for live eligibility. Confirm the verified lookup and ambiguity contract in SI01. |
| AC01 | Review optional query dates for static properties, occupancy as a verified adult count, source-normalized ratings on a 0–5 scale, and the 13-night MVP bound. Confirm that adapters can supply evidence of a uniform room-night rate across the requested units. Review representation of variable nightly rates and when a room-scoped stay total can cover the party. |
| SI01 and Tech Lead | Review a bounded, evidence-backed `closed_dates` collection before adding it. A verified date could then reject all visits that day, including untimed visits, and would conflict with an opening interval for the same date. The current schema has no closure field. Review paired times, the 32-slot bound, cross-midnight hours, DST disambiguation if required, and planning buffers before integration. |

Domain evidence covers T03 request rejection, T07 exact money/mixed-currency range and unknown cost, T08 reference integrity and immutable facts, T15 fixture provenance, T16 overnight dates, T17 exact room/party pricing coverage, T20 expiry and independent permission flags, and T21 fixture route/zone validation. Live lookup, ambiguity handling in the catalog, integration events, permission projection, expiry purge, budget aggregation and runtime behavior require later work. F02-B owns REST/SSE and generated frontend contracts.
