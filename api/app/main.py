"""Elenchos HTTP API (Starlette)."""
from __future__ import annotations

import csv
import io
import os
import re
from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from . import queries

UID_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,40}$")
AFM_RE = re.compile(r"^\d{9}$")
CSV_COLUMNS = ["name", "area", "year", "score", "total_paid", "payments", "suppliers", "top1_share", "top5_share",
               "hhi", "december_share", "unknown_payee_share", "awards", "awarded", "flags", "uid"]


# Scores only change when `make ingest` runs, so a short browser cache is safe and saves round-trips.
SHORT_CACHE = {"Cache-Control": "public, max-age=60"}


def error(status: int, message: str) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status)


def create_app(db) -> Starlette:
    def guard(handler):
        """Check data is loaded and resolve ?year= (defaults to the latest year)."""
        def wrapped(request: Request):
            try:
                if not queries.is_ready(db):
                    return error(503, "No data yet. Run: make ingest")
            except Exception as e:
                return error(503, f"database unavailable: {e.__class__.__name__}")
            raw = request.query_params.get("year")
            if raw:
                if not raw.isdigit() or not 2000 <= int(raw) <= 2100:
                    return error(400, "year must be a 4-digit year")
                year = int(raw)
            else:
                year = queries.latest_year(db)
                if year is None:
                    return error(503, "No scores yet. Run: make ingest")
            return handler(request, year)
        return wrapped

    def health(request):
        try:
            ready = queries.is_ready(db)
        except Exception as e:
            return error(503, f"database unavailable: {e.__class__.__name__}")
        return JSONResponse({"ok": True, "data_loaded": ready})

    def meta(request):
        if not queries.is_ready(db):
            return error(503, "No data yet. Run: make ingest")
        return JSONResponse(queries.meta(db), headers=SHORT_CACHE)

    def ranking(request, year):
        return JSONResponse({"year": year, "municipalities": queries.ranking(db, year)}, headers=SHORT_CACHE)

    def areas(request, year):
        return JSONResponse({"year": year, "areas": queries.areas(db, year)}, headers=SHORT_CACHE)

    def municipality(request, year):
        uid = request.path_params["uid"]
        if not UID_RE.match(uid):
            return error(400, "bad municipality id")
        row = queries.municipality(db, uid, year)
        return JSONResponse(row) if row else error(404, "no data for this municipality and year")

    def history(request, year):
        uid = request.path_params["uid"]
        if not UID_RE.match(uid):
            return error(400, "bad municipality id")
        rows = queries.history(db, uid)
        return JSONResponse({"uid": uid, "years": rows}) if rows else error(404, "no data for this municipality")

    def suppliers(request, year):
        return JSONResponse({"year": year, "suppliers": queries.top_suppliers(db, year)}, headers=SHORT_CACHE)

    def payments_csv(request, year):
        uid = request.path_params["uid"]
        if not UID_RE.match(uid):
            return error(400, "bad municipality id")
        rows = queries.payments(db, uid, year)
        if not rows:
            return error(404, "no payments for this municipality and year")
        buf = io.StringIO()
        buf.write("\ufeff")
        w = csv.DictWriter(buf, fieldnames=["date", "ada", "afm", "supplier", "amount", "subject"])
        w.writeheader()
        w.writerows(rows)
        return Response(buf.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="payments-{uid}-{year}.csv"'})

    def supplier(request, year):
        afm = request.path_params["afm"]
        if not AFM_RE.match(afm):
            return error(400, "a supplier tax id has 9 digits")
        row = queries.supplier(db, afm, year)
        return JSONResponse(row) if row else error(404, "no payments to this supplier in that year")

    def search(request, year):
        q = (request.query_params.get("q") or "").strip()[:80]
        if len(q) < 2:
            return JSONResponse({"municipalities": [], "suppliers": []})
        return JSONResponse(queries.search(db, q, year))

    def map_data(request, year):
        return JSONResponse(queries.map_features(db, year), headers={"Cache-Control": "public, max-age=300"})

    def export_csv(request, year):
        rows = queries.ranking(db, year)
        buf = io.StringIO()
        buf.write("\ufeff")  # BOM so Excel shows Greek correctly
        w = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({**r, "flags": " ".join(r.get("flags") or [])})
        return Response(buf.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="elenchos-{year}.csv"'})

    @asynccontextmanager
    async def lifespan(app):
        if hasattr(db, "open"):
            db.open()
        yield
        if hasattr(db, "close"):
            db.close()

    async def not_found(request, exc):
        # Keep API errors in the same JSON shape as the rest of the API.
        return error(exc.status_code, "not found" if exc.status_code == 404 else (exc.detail or "error"))

    return Starlette(lifespan=lifespan, exception_handlers={HTTPException: not_found}, routes=[
        Route("/api/health", health),
        Route("/api/meta", meta),
        Route("/api/municipalities", guard(ranking)),
        Route("/api/areas", guard(areas)),
        Route("/api/municipalities/{uid}", guard(municipality)),
        Route("/api/municipalities/{uid}/history", guard(history)),
        Route("/api/municipalities/{uid}/payments.csv", guard(payments_csv)),
        Route("/api/suppliers", guard(suppliers)),
        Route("/api/suppliers/{afm}", guard(supplier)),
        Route("/api/search", guard(search)),
        Route("/api/map", guard(map_data)),
        Route("/api/export.csv", guard(export_csv)),
    ])


def build_app() -> Starlette:
    """Factory used by uvicorn: `uvicorn --factory app.main:build_app`."""
    from .db import PgDatabase
    return create_app(PgDatabase(os.environ["DATABASE_URL"]))
