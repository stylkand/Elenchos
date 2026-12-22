# Architecture

```mermaid
flowchart LR
  D[Diavgeia OpenData API] --> I[ingest job]
  O[OpenStreetMap / Overpass] --> I
  I --> P[(PostgreSQL)]
  P --> A[API - Starlette]
  A --> W[Web - nginx + plain JS]
  W --> B[Browser]
```

| Part | Runs | Role |
|---|---|---|
| `ingest` | on demand (`make ingest`, `make map`) | Downloads decisions month by month, extracts money lines, loads borders, computes scores |
| `db` | always (`make up`) | PostgreSQL 17, data in the `elenchos_dbdata` volume |
| `api` | always | Read-only JSON API over the precomputed tables |
| `web` | always | Serves the dashboard and proxies `/api/` |

## Data flow inside the database

```mermaid
flowchart TD
  org[organization] --> dec[decision]
  dec --> ml[money_line]
  ml --> sy[supplier_year]
  ml --> mm[municipality_month]
  sy --> ms[municipality_score]
  mm --> ms
  shp[municipality_shape] --> map[/api/map/]
  ms --> map
```

Raw tables (`organization`, `decision`, `money_line`, `sync_state`, `municipality_shape`) are filled by the
download. Computed tables (`supplier_year`, `municipality_month`, `municipality_score`) are rebuilt by every
scoring run into `*_next` tables and swapped in inside one transaction, so the API never sees a half-built state.

## Why these choices

- **No PostGIS.** The only geometry is ~66 simplified borders served as GeoJSON, so plain `jsonb` is enough.
- **No build step for the web.** Three static files; MapLibre from a CDN.
- **Incremental ingest.** `sync_state` records progress per municipality, decision type and year; each run
  re-reads the last 7 days to catch late publications.
