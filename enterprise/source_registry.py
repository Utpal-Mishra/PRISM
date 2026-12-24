"""Operator-controlled registry for the existing public editorial source."""
from __future__ import annotations

from dataclasses import dataclass

from enterprise.source_knowledge import SOURCE_EDITION, SOURCE_URL


@dataclass(frozen=True)
class SourcePolicy:
    source_id: str
    url: str
    publisher: str
    jurisdiction: str
    edition: str
    refresh_interval_days: int
    live_fetch_enabled: bool = False


APPROVED_EDITORIAL_SOURCE = SourcePolicy(
    source_id="EU-2024-1781",
    url=SOURCE_URL,
    publisher="European Union",
    jurisdiction="EU",
    edition=SOURCE_EDITION,
    refresh_interval_days=7,
)


def validate_source_record(record: dict) -> None:
    policy = APPROVED_EDITORIAL_SOURCE
    expected = {
        "source_id": policy.source_id,
        "source_url": policy.url,
        "publisher": policy.publisher,
        "jurisdiction": policy.jurisdiction,
        "source_edition": policy.edition,
        "classification": "public",
        "content_kind": "editorial_summary",
        "applicability_status": "not_assessed",
    }
    if any(record.get(key) != value for key, value in expected.items()):
        raise ValueError("Record outside registered editorial source policy.")
    for key in ("section_id", "locator", "title", "summary", "catalogue_version"):
        value = record.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > 4000:
            raise ValueError("Invalid source metadata.")
