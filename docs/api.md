# API

Base URL through the dashboard: `http://localhost:8081`. All responses are JSON unless noted.
`year` defaults to the latest year with scores. Before the first ingest, data endpoints answer `503` with
`{"error": "No data yet. Run: make ingest"}`.

## `GET /api/health`

```json
{"ok": true, "data_loaded": true}
```

## `GET /api/meta`

Available years, regional units, last ingest run, and flag definitions.

```json
{"years": [2025], "municipalities": 66, "areas": ["Central Athens", "East Attica"],
 "last_run": {"id": 3, "finished_at": "2026-12-22 18:02:11"}, "flags": {"top_supplier": "..."}}
```

## `GET /api/municipalities?year=2025`

The ranking, lowest score first.

```json
{"year": 2025, "municipalities": [
  {"uid": "6114", "name": "ΔΗΜΟΣ ...", "area": "North Athens", "score": 90, "total_paid": 13762006.0,
   "payments": 9120, "suppliers": 538, "top1_share": 0.11, "top5_share": 0.31, "hhi": 0.03,
   "december_share": 0.15, "unknown_payee_share": 0.01, "awards": 120, "awarded": 4100000.0,
   "flags": []}
]}
```

## `GET /api/municipalities/{uid}?year=2025`

Everything above for one municipality, plus `months` (12 entries), `top_suppliers` (15) and
`largest_payments` (10, each with its Diavgeia `ada`). `404` if there is no data for that year.

## `GET /api/municipalities/{uid}/history`

One row per downloaded year: `year`, `score`, `total_paid`, `payments`, `suppliers`, `top1_share`,
`december_share`, `flags`. `404` if the municipality has no scores.

```json
{"uid": "6114", "years": [{"year": 2024, "score": 88, "...": "..."}, {"year": 2025, "score": 90, "...": "..."}]}
```

## `GET /api/suppliers/{afm}?year=2025`

`afm` must be 9 digits. Which municipalities paid this supplier, how much, and the supplier's share of each
municipality's total, plus the 20 most recent payments.

## `GET /api/search?q=...`

Municipalities by name and suppliers by name or tax id. Accent-insensitive; at least 2 characters.

## `GET /api/map?year=2025`

GeoJSON `FeatureCollection` of municipality borders with `uid`, `name`, `area`, `score`, `flags` (count).
Empty collection if borders have not been loaded (`make map`).

## `GET /api/export.csv?year=2025`

The ranking as CSV with a UTF-8 BOM so Excel shows Greek correctly.

## Errors

`400` for invalid input (bad year, malformed id or tax id), `404` when nothing matches, `503` when the
database is unreachable or empty. Error bodies are `{"error": "..."}`.
