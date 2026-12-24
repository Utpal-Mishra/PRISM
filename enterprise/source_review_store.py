"""Offline operator review ledger for public editorial candidates.

This is a local SQLite prototype, not an enterprise tenant database.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3

from enterprise.source_ingestion import assess_candidate


def initialize(db: sqlite3.Connection) -> None:
    db.execute(
        """CREATE TABLE IF NOT EXISTS source_reviews (
            candidate_sha256 TEXT NOT NULL,
            baseline_sha256 TEXT NOT NULL,
            assessment TEXT NOT NULL,
            PRIMARY KEY (candidate_sha256, baseline_sha256)
        )"""
    )


def record_assessment(db: sqlite3.Connection, raw: bytes, baseline: dict) -> dict:
    result = assess_candidate(raw, baseline)
    if result["status"] == "quarantined":
        return result
    candidate_hash = hashlib.sha256(raw).hexdigest()
    db.execute(
        """INSERT OR IGNORE INTO source_reviews
           (candidate_sha256, baseline_sha256, assessment) VALUES (?, ?, ?)""",
        (candidate_hash, result["previous_sha256"], json.dumps(result, sort_keys=True)),
    )
    return result
