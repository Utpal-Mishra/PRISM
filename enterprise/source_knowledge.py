"""Read-only, versioned public-source retrieval baseline for PRISM.

This catalogue contains editorial summaries, not a current legal-text mirror.
No user data, model provider, external request or decision is involved.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass

CATALOGUE_VERSION = "2026-12-21.1"
SOURCE_URL = "https://eur-lex.europa.eu/eli/reg/2024/1781/oj/eng"
SOURCE_EDITION = "2024-06-28-oj"
MAX_QUERY_CHARS = 240
MAX_RESULTS = 5
LIMITATION = (
    "Historical original-edition editorial summaries only; amendments, "
    "product-specific delegated acts and current applicability are not verified. "
    "Consult the official source and a qualified reviewer before using for compliance."
)
STOP_WORDS = frozenset(
    "a an and are as at be by can do does for from how i in is it me of on or "
    "should that the this to was were what when where which who will with would you "
    "about tell please product data information requirements".split()
)


@dataclass(frozen=True)
class SourceSection:
    section_id: str
    locator: str
    title: str
    summary: str
    keywords: tuple[str, ...]

    def payload(self) -> dict:
        record = {
            **asdict(self),
            "source_id": "EU-2024-1781",
            "source_url": SOURCE_URL,
            "source_edition": SOURCE_EDITION,
            "catalogue_version": CATALOGUE_VERSION,
            "publisher": "European Union",
            "jurisdiction": "EU",
            "classification": "public",
            "content_kind": "editorial_summary",
            "applicability_status": "not_assessed",
        }
        encoded = json.dumps(record, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return {**record, "record_sha256": hashlib.sha256(encoded).hexdigest()}


SECTIONS = (
    SourceSection(
        "SRC-EU-2024-1781-ART9-1",
        "Article 9(1)",
        "Digital product passport framework",
        "Passport availability depends on the relevant delegated act; "
        "passport information must remain reliable and current.",
        ("DPP", "digital product passport", "delegated act", "accuracy", "market"),
    ),
    SourceSection(
        "SRC-EU-2024-1781-ART9-2",
        "Article 9(2)",
        "Product-group passport specifications",
        "Product-group measures specify the necessary information, carrier, "
        "placement, access and model, batch or item granularity.",
        ("DPP", "product group", "model", "batch", "item", "access", "data carrier"),
    ),
    SourceSection(
        "SRC-EU-2024-1781-ART9-4",
        "Article 9(4)",
        "Possible exemptions",
        "A product group may receive an exemption under specified circumstances; "
        "an exemption must not be inferred merely from missing information.",
        ("DPP", "exemption", "technical specification", "alternative system"),
    ),
    SourceSection(
        "SRC-EU-2024-1781-ART10-1",
        "Article 10(1)",
        "Passport identifier and data carrier",
        "The passport connects to a persistent product identifier through a carrier. "
        "The governing product measure determines the carrier placement.",
        ("DPP", "identifier", "unique identifier", "data carrier", "placement", "standard"),
    ),
)


def _terms(value: str) -> frozenset[str]:
    return frozenset(
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if token not in STOP_WORDS and len(token) > 1
    )


def list_sections() -> list[dict]:
    return [section.payload() for section in SECTIONS]


def get_section(section_id: str) -> dict | None:
    return next(
        (section.payload() for section in SECTIONS if section.section_id == section_id),
        None,
    )


def search_sections(query: str, top_k: int = 3) -> dict:
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= MAX_QUERY_CHARS:
        raise ValueError("Query length must be between 1 and 240 characters.")
    if len(query) > MAX_QUERY_CHARS:
        raise ValueError("Query length must be between 1 and 240 characters.")
    if type(top_k) is not int or not 1 <= top_k <= MAX_RESULTS:
        raise ValueError("top_k must be an integer between 1 and 5.")
    terms = _terms(query)
    matches = []
    for section in SECTIONS:
        indexed = _terms(
            " ".join((section.title, section.locator, section.summary, *section.keywords))
        )
        overlap = terms & indexed
        if not terms or not overlap or len(overlap) / len(terms) < 0.4:
            continue
        score = len(overlap) / len(terms)
        matches.append((score, section.section_id, section.payload()))
    matches.sort(key=lambda hit: (-hit[0], hit[1]))
    results = [
        {**record, "lexical_match_score": round(score, 4)}
        for score, _, record in matches[:top_k]
    ]
    return {
        "status": "retrieved" if results else "insufficient_evidence",
        "retrieval_mode": "bounded_lexical_baseline",
        "catalogue_version": CATALOGUE_VERSION,
        "results": results,
        "limitation": LIMITATION,
        "provider_invocation": False,
        "compliance_determination": False,
    }
