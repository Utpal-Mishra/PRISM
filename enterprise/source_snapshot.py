"""Offline public-source snapshot builder; no network or tenant data."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from enterprise.source_knowledge import CATALOGUE_VERSION, list_sections


def build_snapshot() -> dict:
    """Build a deterministic, integrity-checked editorial catalogue snapshot."""
    sections = sorted(list_sections(), key=lambda row: row["section_id"])
    seen = set()
    for row in sections:
        if row["classification"] != "public" or row["content_kind"] != "editorial_summary":
            raise ValueError("Only public editorial records are permitted.")
        if row["section_id"] in seen:
            raise ValueError("Duplicate section identifier.")
        seen.add(row["section_id"])
        payload = {key: value for key, value in row.items() if key != "record_sha256"}
        encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        if hashlib.sha256(encoded).hexdigest() != row["record_sha256"]:
            raise ValueError("Record integrity failure.")
    body = {
        "schema_version": 1,
        "catalogue_version": CATALOGUE_VERSION,
        "classification": "public",
        "content_kind": "editorial_summary",
        "sections": sections,
    }
    encoded = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return {**body, "snapshot_sha256": hashlib.sha256(encoded).hexdigest()}


def persist_snapshot(directory: Path) -> Path:
    """Persist an immutable content-addressed snapshot in an operator-owned directory."""
    snapshot = build_snapshot()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / (snapshot["snapshot_sha256"] + ".json")
    payload = json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode("utf-8")
    try:
        with target.open("xb") as handle:
            handle.write(payload)
    except FileExistsError:
        if target.read_bytes() != payload:
            raise ValueError("Existing snapshot integrity failure.") from None
    return target
