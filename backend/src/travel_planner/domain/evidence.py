"""Internal source evidence and field-level references."""

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from types import MappingProxyType
from typing import Annotated, Self
from urllib.parse import urlsplit

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BeforeValidator,
    Field,
    PlainSerializer,
    ValidationInfo,
    model_validator,
)

from .common import (
    Availability,
    Component,
    DomainRecord,
    EvidenceIDs,
    Mode,
    OpaqueID,
    Text,
    Warnings,
)
from .money import PriceQuote, QuoteBasis, QuoteKind, QuoteScope


class EvidenceKind(StrEnum):
    LIVE = "LIVE"
    CACHED = "CACHED"
    STATIC = "STATIC"
    ESTIMATED = "ESTIMATED"
    SYNTHETIC = "SYNTHETIC"
    UNKNOWN = "UNKNOWN"


_DYNAMIC_EVIDENCE = {EvidenceKind.LIVE, EvidenceKind.CACHED}
_DESCRIPTIVE_EVIDENCE = _DYNAMIC_EVIDENCE | {EvidenceKind.STATIC}
_ESTIMATE_EVIDENCE = {EvidenceKind.ESTIMATED}


def safe_url_shape(value: str) -> str:
    parsed = urlsplit(value)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or any(char.isspace() or ord(char) < 33 for char in value)
        or any(char in value for char in ("@", "?", "#", "\\"))
    ):
        raise ValueError("source URL requires HTTPS and a clean, credential-free URL")
    return value


class SourceEvidence(DomainRecord):
    evidence_id: OpaqueID
    provider: Text
    kind: EvidenceKind
    source_ref: Text | None = None
    source_url: (
        Annotated[str, Field(max_length=2048), AfterValidator(safe_url_shape)] | None
    ) = None
    retrieved_at: AwareDatetime
    observed_at: AwareDatetime | None = None
    dataset_version: Text | None = None
    license_or_terms_ref: Text | None = None
    attribution: Text | None = None
    policy_id: OpaqueID | None = None
    expires_at: AwareDatetime | None
    model_transfer_allowed: bool = False
    display_allowed: bool = False
    retain_allowed: bool = False
    revision_reuse_allowed: bool = False
    exportable: bool = False

    @model_validator(mode="after")
    def check_evidence(self) -> Self:
        retrieved = self.retrieved_at.astimezone(UTC)
        if (
            self.observed_at is not None
            and self.observed_at.astimezone(UTC) > retrieved
        ):
            raise ValueError("observation cannot be later than retrieval")
        permissions = (
            self.model_transfer_allowed,
            self.display_allowed,
            self.retain_allowed,
            self.revision_reuse_allowed,
            self.exportable,
        )
        if self.expires_at is not None and self.expires_at.utcoffset() != timedelta(0):
            raise ValueError("expiry must be UTC")
        if self.policy_id is None and (self.expires_at is None or any(permissions)):
            raise ValueError(
                "permissions or non-expiring evidence require an approved policy ID"
            )
        if self.expires_at is None and not any(permissions):
            raise ValueError("non-expiring evidence requires an explicit permission")
        if self.kind == EvidenceKind.ESTIMATED and not (
            self.source_ref or self.source_url
        ):
            raise ValueError("estimated evidence requires a source or method reference")
        if self.kind == EvidenceKind.UNKNOWN and (self.source_ref or self.source_url):
            raise ValueError("unknown evidence cannot claim a source reference")
        return self

    def is_expired(self, at: datetime) -> bool:
        if at.utcoffset() is None:
            raise ValueError("expiry must be checked at an offset-aware instant")
        return self.expires_at is not None and at.astimezone(UTC) >= self.expires_at


def resolve_evidence(
    ids: EvidenceIDs, records: Sequence[SourceEvidence], *, mode: Mode
) -> dict[str, SourceEvidence]:
    by_id = {record.evidence_id: record for record in records}
    if len(by_id) != len(records):
        raise ValueError("evidence record IDs must be unique")
    resolved = {}
    for evidence_id in ids:
        record = by_id.get(evidence_id)
        if record is None:
            raise ValueError("evidence reference is missing")
        if mode == Mode.LIVE and record.kind == EvidenceKind.SYNTHETIC:
            raise ValueError("live facts cannot reference synthetic evidence")
        if mode == Mode.DEMO and record.kind not in (
            EvidenceKind.SYNTHETIC,
            EvidenceKind.UNKNOWN,
        ):
            raise ValueError("demo facts require synthetic evidence")
        resolved[evidence_id] = record
    return resolved


def freeze_fact_map(value: Mapping[str, EvidenceIDs]) -> Mapping[str, EvidenceIDs]:
    return MappingProxyType(dict(value))


def serialize_fact_map(value: Mapping[str, EvidenceIDs]) -> dict[str, EvidenceIDs]:
    return dict(value)


def prepare_fact_map(value: object, info: ValidationInfo) -> object:
    if isinstance(value, MappingProxyType):
        return dict(value)
    if info.mode == "json" and isinstance(value, dict):
        # The before validator receives materialized JSON arrays.
        return {
            key: tuple(refs) if isinstance(refs, list) else refs
            for key, refs in value.items()
        }
    return value


FactEvidence = Annotated[
    Mapping[OpaqueID, Annotated[EvidenceIDs, Field(min_length=1)]],
    Field(max_length=128),
    BeforeValidator(prepare_fact_map),
    AfterValidator(freeze_fact_map),
    PlainSerializer(serialize_fact_map),
]


class Candidate(DomainRecord):
    candidate_id: OpaqueID
    domain: Component
    evidence_ids: Annotated[EvidenceIDs, Field(min_length=1)]
    field_evidence: FactEvidence
    price: PriceQuote | None
    availability: Availability
    warnings: Warnings = ()

    def check_facts(self, paths: set[str], price_bases: set[QuoteBasis]) -> None:
        if self.availability != Availability.UNKNOWN:
            paths.add("availability")
        price_paths: set[str] = set()
        if self.price is not None:
            if self.price.basis not in price_bases | {QuoteBasis.UNKNOWN}:
                raise ValueError("price basis is incompatible with candidate domain")
            coverage = self.price.coverage
            if self.domain != Component.ACCOMMODATION and (
                coverage.covered_rooms is not None
                or coverage.check_in is not None
                or coverage.scope == QuoteScope.ROOM
            ):
                raise ValueError(
                    "room and stay coverage are exclusive to accommodation"
                )
            price_paths = self.price.fact_paths()

        if self.field_evidence.keys() != paths | price_paths:
            raise ValueError(
                "field_evidence must cover exactly the populated fact paths"
            )
        for path, refs in self.field_evidence.items():
            allowed = (
                self.price.evidence_ids
                if path in price_paths and self.price
                else self.evidence_ids
            )
            if not set(refs).issubset(allowed):
                raise ValueError(
                    "field evidence must reference evidence declared by its record"
                )
        if self.price is not None and not set(self.price.evidence_ids).issubset(
            self.evidence_ids
        ):
            raise ValueError("quote evidence must be declared by the candidate")

    def validate_evidence(
        self, records: Sequence[SourceEvidence], *, mode: Mode
    ) -> None:
        resolved = resolve_evidence(self.evidence_ids, records, mode=mode)
        for path, ids in self.field_evidence.items():
            kinds = {resolved[evidence_id].kind for evidence_id in ids}
            allowed = (
                {EvidenceKind.SYNTHETIC}
                if mode == Mode.DEMO
                else self._evidence_kinds(path)
            )
            if not kinds.issubset(allowed):
                raise ValueError(f"incompatible evidence kind for {path}")

    def _evidence_kinds(self, path: str) -> set[EvidenceKind]:
        if path.startswith("price.range.") or path == "suggested_duration_minutes":
            return _ESTIMATE_EVIDENCE
        if path in {"availability", "verified_occupancy"}:
            return _DYNAMIC_EVIDENCE
        if (
            self.domain == Component.FLIGHTS
            and path.startswith(("outbound_segments.", "return_segments."))
            and path.endswith((".departure", ".arrival", ".carrier", ".flight_number"))
        ):
            return _DYNAMIC_EVIDENCE
        if path.startswith("price.") and self.price is not None:
            if self.price.kind == QuoteKind.ESTIMATED:
                return _DESCRIPTIVE_EVIDENCE | _ESTIMATE_EVIDENCE
            if self.price.kind == QuoteKind.OBSERVED and self.domain in (
                Component.FLIGHTS,
                Component.ACCOMMODATION,
            ):
                return _DYNAMIC_EVIDENCE
        return _DESCRIPTIVE_EVIDENCE
