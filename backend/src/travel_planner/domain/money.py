"""Exact source quotes and their original applicability."""

import re
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Self

from pydantic import BeforeValidator, Field, field_serializer, model_validator

from .common import DomainRecord, EvidenceIDs, PartyCount, Text

# Provisional offline set. Unknown currency precision is rejected.
_MINOR_UNITS = {"EUR": 2, "GBP": 2, "JPY": 0, "KWD": 3, "PLN": 2, "USD": 2}


def decimal_amount(value: object) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,3})?", value):
        return Decimal(value)
    raise ValueError("amount must be a Decimal or a fixed-point decimal string")


class Money(DomainRecord):
    amount: Annotated[
        Decimal,
        BeforeValidator(decimal_amount, json_schema_input_type=str),
        Field(ge=0, lt=10**12, allow_inf_nan=False),
    ]
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]

    @model_validator(mode="after")
    def check_precision(self) -> Self:
        places = _MINOR_UNITS.get(self.currency)
        if places is None:
            raise ValueError("currency minor-unit precision is not configured")
        exponent = self.amount.as_tuple().exponent
        if isinstance(exponent, int) and exponent < -places:
            raise ValueError("amount exceeds currency minor-unit precision")
        return self

    @field_serializer("amount", when_used="json")
    def serialize_amount(self, amount: Decimal) -> str:
        return format(amount.copy_abs(), "f")


class MoneyRange(DomainRecord):
    low: Money
    high: Money

    @model_validator(mode="after")
    def check_range(self) -> Self:
        if (
            self.low.currency != self.high.currency
            or self.low.amount > self.high.amount
        ):
            raise ValueError("range must be ordered in a single currency")
        return self


class QuoteKind(StrEnum):
    OBSERVED = "observed"
    ESTIMATED = "estimated"
    UNKNOWN = "unknown"


class QuoteBasis(StrEnum):
    ROUND_TRIP_PARTY = "round_trip_party"
    ROUND_TRIP_PERSON = "round_trip_person"
    ONE_WAY_PARTY = "one_way_party"
    ONE_WAY_PERSON = "one_way_person"
    STAY_TOTAL = "stay_total"
    ROOM_NIGHT = "room_night"
    ADMISSION_PERSON = "admission_person"
    ADMISSION_PARTY = "admission_party"
    UNKNOWN = "unknown"


class QuoteScope(StrEnum):
    PARTY = "party"
    PERSON = "person"
    ROOM = "room"
    UNKNOWN = "unknown"


class TaxStatus(StrEnum):
    INCLUDED = "included"
    EXCLUDED = "excluded"
    UNKNOWN = "unknown"


_BASIS_SCOPES = {
    QuoteBasis.ROUND_TRIP_PARTY: {QuoteScope.PARTY},
    QuoteBasis.ROUND_TRIP_PERSON: {QuoteScope.PERSON},
    QuoteBasis.ONE_WAY_PARTY: {QuoteScope.PARTY},
    QuoteBasis.ONE_WAY_PERSON: {QuoteScope.PERSON},
    QuoteBasis.STAY_TOTAL: {QuoteScope.PARTY, QuoteScope.ROOM},
    QuoteBasis.ROOM_NIGHT: {QuoteScope.ROOM},
    QuoteBasis.ADMISSION_PERSON: {QuoteScope.PERSON},
    QuoteBasis.ADMISSION_PARTY: {QuoteScope.PARTY},
}


class QuoteCoverage(DomainRecord):
    scope: QuoteScope
    covered_adults: PartyCount | None = None
    covered_rooms: PartyCount | None = None
    check_in: date | None = None
    check_out: date | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if (self.check_in is None) != (self.check_out is None):
            raise ValueError("quote dates must be supplied together")
        if self.check_in is not None and self.check_out is not None:
            if not 1 <= (self.check_out - self.check_in).days <= 13:
                raise ValueError("quote dates must describe 1–13 nights")
        return self


class PriceQuote(DomainRecord):
    kind: QuoteKind
    amount: Money | None = None
    range: MoneyRange | None = None
    basis: QuoteBasis
    coverage: QuoteCoverage
    inclusions: Annotated[tuple[Text, ...], Field(max_length=16)] = ()
    exclusions: Annotated[tuple[Text, ...], Field(max_length=16)] = ()
    tax_status: TaxStatus = TaxStatus.UNKNOWN
    evidence_ids: EvidenceIDs = ()

    @model_validator(mode="after")
    def check_quote(self) -> Self:
        if self.kind == QuoteKind.OBSERVED and (
            self.amount is None or self.range is not None
        ):
            raise ValueError("observed quotes require an amount only")
        if self.kind == QuoteKind.ESTIMATED and (
            self.range is None or self.amount is not None
        ):
            raise ValueError("estimated quotes require a range only")
        if self.kind == QuoteKind.UNKNOWN and (
            self.amount is not None or self.range is not None
        ):
            raise ValueError("unknown price must have neither amount nor range")
        if self.kind != QuoteKind.UNKNOWN and self.basis == QuoteBasis.UNKNOWN:
            raise ValueError(
                "an observed or estimated quote requires a supported basis"
            )
        if self.coverage.scope != QuoteScope.UNKNOWN:
            expected_scopes = _BASIS_SCOPES.get(self.basis)
            if (
                expected_scopes is not None
                and self.coverage.scope not in expected_scopes
            ):
                raise ValueError("quote basis and coverage scope disagree")
        if self.fact_paths() and not self.evidence_ids:
            raise ValueError("known quote facts require evidence IDs")
        if set(self.inclusions) & set(self.exclusions):
            raise ValueError("an item cannot be both included and excluded")
        return self

    def fact_paths(self) -> set[str]:
        paths: set[str] = set()
        if self.amount is not None:
            paths |= {"price.amount.amount", "price.amount.currency"}
        if self.range is not None:
            paths |= {
                "price.range.low.amount",
                "price.range.low.currency",
                "price.range.high.amount",
                "price.range.high.currency",
            }
        if self.basis != QuoteBasis.UNKNOWN:
            paths.add("price.basis")
        if self.coverage.scope != QuoteScope.UNKNOWN:
            paths.add("price.coverage.scope")
        for field in ("covered_adults", "covered_rooms", "check_in", "check_out"):
            if getattr(self.coverage, field) is not None:
                paths.add(f"price.coverage.{field}")
        for field in ("inclusions", "exclusions"):
            paths.update(
                f"price.{field}.{index}" for index, _ in enumerate(getattr(self, field))
            )
        if self.tax_status != TaxStatus.UNKNOWN:
            paths.add("price.tax_status")
        return paths

    def covers_stay(
        self, check_in: date, check_out: date, adults: int, rooms: int
    ) -> bool:
        """Check exact applicability for a stay total or explicitly supported room-night rate."""
        coverage = self.coverage
        return (
            self.kind != QuoteKind.UNKNOWN
            and (self.basis, coverage.scope)
            in {
                (QuoteBasis.STAY_TOTAL, QuoteScope.PARTY),
                (QuoteBasis.ROOM_NIGHT, QuoteScope.ROOM),
            }
            and coverage.check_in == check_in
            and coverage.check_out == check_out
            and coverage.covered_adults == adults
            and coverage.covered_rooms == rooms
        )


class DerivedCost(DomainRecord):
    amount: Money | None = None
    range: MoneyRange | None = None
    derivation: Text

    @model_validator(mode="after")
    def check_value(self) -> Self:
        if (self.amount is None) == (self.range is None):
            raise ValueError("derived cost requires exactly one amount or range")
        return self
