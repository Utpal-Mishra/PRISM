import json

from enterprise.source_ingestion import MAX_INPUT_BYTES, assess_candidate
from enterprise.source_snapshot import build_snapshot


def test_existing_snapshot_is_accepted_without_promotion():
    baseline = build_snapshot()
    result = assess_candidate(json.dumps(baseline).encode(), baseline)
    assert result["status"] == "unchanged"
    assert result["active_version_changed"] is False


def test_malformed_input_is_quarantined():
    assert assess_candidate(b"not json", build_snapshot())["status"] == "quarantined"


def test_oversized_input_is_quarantined():
    result = assess_candidate(b"x" * (MAX_INPUT_BYTES + 1), build_snapshot())
    assert result["status"] == "quarantined"


def test_tampered_record_is_quarantined():
    baseline = build_snapshot()
    candidate = build_snapshot()
    candidate["sections"][0]["publisher"] = "Unverified"
    result = assess_candidate(json.dumps(candidate).encode(), baseline)
    assert result["status"] == "quarantined"
