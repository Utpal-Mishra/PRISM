"""Bounded offline ingestion; candidates never become active automatically."""
from __future__ import annotations

import json

from enterprise.source_refresh import compare_snapshots, validate_snapshot
from enterprise.source_registry import validate_source_record

MAX_INPUT_BYTES = 2_000_000


def assess_candidate(raw: bytes, previous: dict) -> dict:
    """Return review metadata only; do not retain rejected document contents."""
    try:
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("Input limit exceeded.")
        candidate = json.loads(raw)
        if not isinstance(candidate, dict):
            raise ValueError("Expected a snapshot object.")
        for snapshot in (previous, candidate):
            for record in validate_snapshot(snapshot).values():
                validate_source_record(record)
        result = compare_snapshots(previous, candidate)
    except (ValueError, TypeError, RecursionError):
        return {"status": "quarantined", "reason": "invalid_candidate_or_baseline"}
    return {**result, "active_version_changed": False}
