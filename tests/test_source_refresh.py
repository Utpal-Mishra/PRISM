import hashlib
import json

import pytest

from enterprise.source_refresh import compare_snapshots
from enterprise.source_snapshot import build_snapshot


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def test_identical_snapshot_is_unchanged():
    snapshot = build_snapshot()
    result = compare_snapshots(snapshot, snapshot)
    assert result["status"] == "unchanged"
    assert result["automatic_promotion"] is False


def test_modified_record_requires_review():
    old = build_snapshot()
    new = build_snapshot()
    row = new["sections"][0]
    row["summary"] += " Synthetic test change."
    row.pop("record_sha256")
    row["record_sha256"] = digest(row)
    new.pop("snapshot_sha256")
    new["snapshot_sha256"] = digest(new)
    result = compare_snapshots(old, new)
    assert result["changed"] == [row["section_id"]]
    assert result["status"] == "review_required"


def test_tampered_snapshot_is_rejected():
    old = build_snapshot()
    new = build_snapshot()
    new["sections"][0]["summary"] = "tampered"
    with pytest.raises(ValueError, match="integrity"):
        compare_snapshots(old, new)


def test_unapproved_source_is_rejected_even_with_valid_hashes():
    old = build_snapshot()
    new = build_snapshot()
    row = new["sections"][0]
    row["source_url"] = "https://example.invalid"
    row.pop("record_sha256")
    row["record_sha256"] = digest(row)
    new.pop("snapshot_sha256")
    new["snapshot_sha256"] = digest(new)
    with pytest.raises(ValueError, match="scope"):
        compare_snapshots(old, new)
