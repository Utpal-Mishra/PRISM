"""Offline version comparison for approved public editorial snapshots."""
from __future__ import annotations

import hashlib
import json

from enterprise.source_knowledge import SOURCE_URL


def _digest(value: dict) -> str:
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def validate_snapshot(snapshot: dict) -> dict[str, dict]:
    """Reject unsupported, corrupted or out-of-scope snapshots before comparison."""
    if snapshot.get("schema_version") != 1 or snapshot.get("classification") != "public":
        raise ValueError("Unsupported snapshot.")
    if snapshot.get("content_kind") != "editorial_summary":
        raise ValueError("Unsupported content kind.")
    body = {key: value for key, value in snapshot.items() if key != "snapshot_sha256"}
    if _digest(body) != snapshot.get("snapshot_sha256"):
        raise ValueError("Snapshot integrity failure.")
    sections = snapshot.get("sections")
    if not isinstance(sections, list) or not 1 <= len(sections) <= 1000:
        raise ValueError("Invalid section count.")
    indexed = {}
    for row in sections:
        if not isinstance(row, dict):
            raise ValueError("Invalid section.")
        section_id = row.get("section_id")
        if (
            not isinstance(section_id, str)
            or not section_id
            or section_id in indexed
            or row.get("source_url") != SOURCE_URL
            or row.get("classification") != "public"
            or row.get("content_kind") != "editorial_summary"
            or row.get("catalogue_version") != snapshot.get("catalogue_version")
        ):
            raise ValueError("Section outside approved scope.")
        record = {key: value for key, value in row.items() if key != "record_sha256"}
        if _digest(record) != row.get("record_sha256"):
            raise ValueError("Record integrity failure.")
        indexed[section_id] = row
    return indexed


def compare_snapshots(previous: dict, candidate: dict) -> dict:
    """Identify changes for human review; never automatically promote a version."""
    old = validate_snapshot(previous)
    new = validate_snapshot(candidate)
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = sorted(
        key for key in old.keys() & new.keys()
        if old[key]["record_sha256"] != new[key]["record_sha256"]
    )
    different = previous["snapshot_sha256"] != candidate["snapshot_sha256"]
    return {
        "previous_sha256": previous["snapshot_sha256"],
        "candidate_sha256": candidate["snapshot_sha256"],
        "added": added,
        "removed": removed,
        "changed": changed,
        "status": "review_required" if different else "unchanged",
        "automatic_promotion": False,
        "compliance_determination": False,
    }
