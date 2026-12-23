import sys
from pathlib import Path

from starlette.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import queries  # noqa: E402
from app.main import create_app  # noqa: E402


class FakeDb:
    """Answers the readiness/latest-year checks; everything else is patched per test."""

    def __init__(self, ready=True, latest=2025):
        self.ready, self.latest = ready, latest

    def all(self, q, p=None):
        if "to_regclass" in q:
            return [{"ready": self.ready}]
        if "max(year)" in q:
            return [{"y": self.latest}]
        return []

    def one(self, q, p=None):
        r = self.all(q, p)
        return r[0] if r else None

    def value(self, q, p=None):
        r = self.one(q, p)
        return next(iter(r.values())) if r else None


def client(db=None):
    return TestClient(create_app(db or FakeDb()))


ROW = {"uid": "A", "name": "ΔΗΜΟΣ ΑΛΦΑ", "area": "North Athens", "year": 2025, "score": 21, "total_paid": 1024000.0, "payments": 280,
       "suppliers": 41, "top1_share": 0.8174, "top5_share": 0.84, "hhi": 0.669, "december_share": 0.21,
       "unknown_payee_share": 0.0, "awards": 1, "awarded": 24800.0, "flags": ["top_supplier", "december_spike"]}


def test_health_and_503_before_ingest():
    c = client(FakeDb(ready=False))
    assert c.get("/api/health").json() == {"ok": True, "data_loaded": False}
    for path in ["/api/meta", "/api/municipalities", "/api/municipalities/A", "/api/suppliers/123456789",
                 "/api/search?q=ab", "/api/export.csv"]:
        r = c.get(path)
        assert r.status_code == 503 and "make ingest" in r.json()["error"], path


def test_year_defaults_to_latest_and_is_validated(monkeypatch):
    seen = {}
    monkeypatch.setattr(queries, "ranking", lambda db, y: seen.setdefault("y", y) and [])
    c = client()
    assert c.get("/api/municipalities").json()["year"] == 2025 and seen["y"] == 2025
    for bad in ["20x5", "1999", "abcd"]:
        assert c.get(f"/api/municipalities?year={bad}").status_code == 400


def test_no_scores_yet_is_503():
    assert client(FakeDb(latest=None)).get("/api/municipalities").status_code == 503


def test_ids_are_validated_before_sql(monkeypatch):
    called = []
    monkeypatch.setattr(queries, "municipality", lambda *a: called.append(a))
    monkeypatch.setattr(queries, "supplier", lambda *a: called.append(a))
    c = client()
    assert c.get("/api/municipalities/bad%20id;drop").status_code == 400
    assert c.get("/api/suppliers/12345").status_code == 400
    assert c.get("/api/suppliers/abcdefghi").status_code == 400
    assert called == []


def test_not_found(monkeypatch):
    monkeypatch.setattr(queries, "municipality", lambda db, uid, y: None)
    monkeypatch.setattr(queries, "supplier", lambda db, afm, y: None)
    c = client()
    assert c.get("/api/municipalities/ZZ").status_code == 404
    assert c.get("/api/suppliers/123456789").status_code == 404


def test_detail_passes_year(monkeypatch):
    monkeypatch.setattr(queries, "municipality", lambda db, uid, y: {**ROW, "uid": uid, "year": y})
    body = client().get("/api/municipalities/A?year=2024").json()
    assert body["uid"] == "A" and body["year"] == 2024


def test_search_short_query_skips_db(monkeypatch):
    monkeypatch.setattr(queries, "search", lambda *a: (_ for _ in ()).throw(AssertionError("called")))
    assert client().get("/api/search?q=a").json() == {"municipalities": [], "suppliers": []}


def test_export_csv(monkeypatch):
    monkeypatch.setattr(queries, "ranking", lambda db, y: [ROW])
    r = client().get("/api/export.csv")
    text = r.content.decode("utf-8")
    assert r.headers["content-type"].startswith("text/csv")
    assert 'filename="elenchos-2025.csv"' in r.headers["content-disposition"]
    assert text.startswith("\ufeffname,area,year,score,total_paid")
    assert "North Athens" in text
    assert "ΔΗΜΟΣ ΑΛΦΑ" in text and "top_supplier december_spike" in text


def test_map_returns_feature_collection(monkeypatch):
    fc = {"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": {"type": "MultiPolygon",
          "coordinates": []}, "properties": {"uid": "A", "score": 21}}]}
    seen = {}
    monkeypatch.setattr(queries, "map_features", lambda db, y: seen.setdefault("y", y) and fc)
    r = client().get("/api/map?year=2024")
    assert r.json() == fc and seen["y"] == 2024
    assert "max-age" in r.headers["cache-control"]


def test_map_empty_when_shapes_table_missing():
    class NoShapes(FakeDb):
        def all(self, q, p=None):
            if "municipality_shape" in q:
                return [{"ok": False}]
            return super().all(q, p)
    assert queries.map_features(NoShapes(), 2025) == {"type": "FeatureCollection", "features": []}


def test_ranking_is_briefly_cacheable(monkeypatch):
    monkeypatch.setattr(queries, "ranking", lambda db, y: [])
    r = client().get("/api/municipalities")
    assert r.headers["cache-control"] == "public, max-age=60"


def test_errors_are_not_cached():
    r = client(FakeDb(ready=False)).get("/api/municipalities")
    assert "cache-control" not in r.headers


def test_history(monkeypatch):
    rows = [{"year": 2024, "score": 80}, {"year": 2025, "score": 70}]
    monkeypatch.setattr(queries, "history", lambda db, uid: rows if uid == "A" else [])
    c = client()
    assert c.get("/api/municipalities/A/history").json() == {"uid": "A", "years": rows}
    assert c.get("/api/municipalities/ZZ/history").status_code == 404
    assert c.get("/api/municipalities/bad%20id/history").status_code == 400


def test_ranking_passes_prev_score_through(monkeypatch):
    monkeypatch.setattr(queries, "ranking", lambda db, y: [{**ROW, "prev_score": 30}])
    row = client().get("/api/municipalities").json()["municipalities"][0]
    assert row["prev_score"] == 30 and row["score"] == 21


def test_detail_includes_peers_and_size_band(monkeypatch):
    detail = {**ROW, "size_band": "medium", "peers": [{"uid": "B", "name": "ΔΗΜΟΣ Β", "score": 90}]}
    monkeypatch.setattr(queries, "municipality", lambda db, uid, y: detail)
    body = client().get("/api/municipalities/A").json()
    assert body["size_band"] == "medium" and body["peers"][0]["uid"] == "B"


def test_top_suppliers(monkeypatch):
    rows = [{"afm": "111111111", "name": "Α", "paid": 10.0, "payments": 2, "municipalities": 1}]
    monkeypatch.setattr(queries, "top_suppliers", lambda db, y, limit=50: rows)
    r = client().get("/api/suppliers?year=2025")
    assert r.json() == {"year": 2025, "suppliers": rows}
    assert r.headers["cache-control"] == "public, max-age=60"


def test_supplier_with_only_awards_is_found(monkeypatch):
    body = {"afm": "333333333", "name": "ΑΛΛΗ", "year": 2025, "total_paid": 0, "total_awarded": 25000.0,
            "municipalities": [], "awards": [{"uid": "T1", "awarded": 25000.0, "awards": 1}],
            "months": [], "recent_payments": []}
    monkeypatch.setattr(queries, "supplier", lambda db, afm, y: body)
    r = client().get("/api/suppliers/333333333")
    assert r.status_code == 200 and r.json()["total_awarded"] == 25000.0


def test_payments_csv(monkeypatch):
    rows = [{"date": "2025-01-10", "ada": "ΨΩ1", "afm": "111111111", "supplier": "Α", "amount": 10.5, "subject": "x"}]
    monkeypatch.setattr(queries, "payments", lambda db, uid, y: rows if uid == "A" else [])
    c = client()
    r = c.get("/api/municipalities/A/payments.csv?year=2025")
    assert r.status_code == 200 and 'filename="payments-A-2025.csv"' in r.headers["content-disposition"]
    assert r.content.decode("utf-8").startswith("\ufeffdate,ada,afm,supplier,amount,subject")
    assert c.get("/api/municipalities/ZZ/payments.csv").status_code == 404
    assert c.get("/api/municipalities/bad%20id/payments.csv").status_code == 400


def test_unknown_api_path_returns_json_404():
    r = client().get("/api/does-not-exist")
    assert r.status_code == 404
    assert r.json() == {"error": "not found"}


def test_wrong_method_returns_json_405():
    r = client().post("/api/municipalities")
    assert r.status_code == 405
    assert "error" in r.json()


def test_areas_endpoint(monkeypatch):
    rows = [{"area": "West Attica", "municipalities": 12, "median_score": 48, "min_score": 15,
             "total_paid": 1.2e8, "flagged": 7}]
    seen = {}
    monkeypatch.setattr(queries, "areas", lambda db, y: seen.setdefault("year", y) and rows)
    r = client().get("/api/areas?year=2024")
    assert r.status_code == 200
    assert r.json() == {"year": 2024, "areas": rows}
    assert seen["year"] == 2024
    assert r.headers["cache-control"] == "public, max-age=60"


def test_areas_rejects_bad_year():
    assert client().get("/api/areas?year=19").status_code == 400


def test_search_trims_and_caps_the_query(monkeypatch):
    seen = {}

    def fake(db, q, year):
        seen["q"] = q
        return {"municipalities": [], "suppliers": []}

    monkeypatch.setattr(queries, "search", fake)
    client().get("/api/search?q=" + "  " + "α" * 200 + "  ")
    assert seen["q"] == "α" * 80


def test_search_passes_greek_query_and_year(monkeypatch):
    seen = {}
    monkeypatch.setattr(queries, "search", lambda db, q, y: seen.update(q=q, y=y) or {"municipalities": [{"uid": "T1"}], "suppliers": []})
    r = client().get("/api/search", params={"q": "Αθηναίων", "year": "2024"})
    assert r.status_code == 200 and r.json()["municipalities"] == [{"uid": "T1"}]
    assert seen == {"q": "Αθηναίων", "y": 2024}
