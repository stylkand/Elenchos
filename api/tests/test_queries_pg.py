"""Run every API query against a real, seeded PostgreSQL.

Skipped unless TEST_DATABASE_URL points at a database loaded with ingest/sql/schema.sql, the seeds in
ingest/tests/sql and ingest/sql/scores.sql (the `sql` CI job does exactly that). The fake database used
by test_api.py can't catch SQL mistakes such as type errors; this can.
"""
import os

import pytest

from app import queries

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL not set")


@pytest.fixture(scope="module")
def db():
    from app.db import PgDatabase

    d = PgDatabase(URL)
    d.open()
    yield d
    d.close()


def check_ranking(db):
    rows = queries.ranking(db, 2025)
    assert [r["uid"] for r in rows] == ["T1", "T2"]  # worst first
    assert rows[0]["prev_score"] is not None


def check_municipality(db):
    m = queries.municipality(db, "T1", 2025)
    assert m["name"] and m["flags"]
    assert m["top_suppliers"][0]["afm"] == "111111111"
    assert 0 < m["top_suppliers"][0]["share"] <= 1
    assert len(m["months"]) == 12


def check_supplier(db):
    s = queries.supplier(db, "111111111", 2025)
    assert s["total_paid"] > 0 and s["awards"]
    act = s["activity"]
    assert act["first_payment"] <= act["last_payment"] and act["years"] >= 1


def check_other_queries(db):
    assert queries.latest_year(db) == 2025
    assert queries.meta(db)["years"]
    assert {a["area"] for a in queries.areas(db, 2025)} == {"West Attica", "North Athens"}
    assert len(queries.history(db, "T1")) == 2
    assert queries.top_suppliers(db, 2025)[0]["afm"] == "111111111"
    assert queries.payments(db, "T2", 2025)
    assert queries.search(db, "ΔΟΚΙΜ", 2025)["municipalities"]
    assert queries.map_features(db, 2025)["type"] == "FeatureCollection"


CHECKS = [check_ranking, check_municipality, check_supplier, check_other_queries]


@pytest.mark.parametrize("check", CHECKS, ids=lambda c: c.__name__)
def test_query(db, check):
    check(db)
