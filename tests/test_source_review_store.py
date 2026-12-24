import json
import sqlite3

from enterprise.source_review_store import initialize, record_assessment
from enterprise.source_snapshot import build_snapshot


def test_review_ledger_is_idempotent():
    with sqlite3.connect(":memory:") as db:
        initialize(db)
        baseline = build_snapshot()
        raw = json.dumps(baseline).encode()
        record_assessment(db, raw, baseline)
        record_assessment(db, raw, baseline)
        assert db.execute("SELECT COUNT(*) FROM source_reviews").fetchone()[0] == 1


def test_rejected_content_is_not_persisted():
    with sqlite3.connect(":memory:") as db:
        initialize(db)
        result = record_assessment(db, b"invalid", build_snapshot())
        assert result["status"] == "quarantined"
        assert db.execute("SELECT COUNT(*) FROM source_reviews").fetchone()[0] == 0
