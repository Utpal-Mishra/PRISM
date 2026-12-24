import pytest

from enterprise.source_snapshot import build_snapshot, persist_snapshot


def test_snapshot_is_deterministic():
    first = build_snapshot()
    assert first == build_snapshot()
    assert first["classification"] == "public"
    assert len(first["sections"]) == 4


def test_persistence_is_idempotent(tmp_path):
    first = persist_snapshot(tmp_path)
    assert first == persist_snapshot(tmp_path)
    assert len(list(tmp_path.iterdir())) == 1


def test_corrupt_snapshot_is_rejected(tmp_path):
    first = persist_snapshot(tmp_path)
    first.write_text("corrupt", encoding="utf-8")
    with pytest.raises(ValueError, match="integrity"):
        persist_snapshot(tmp_path)
