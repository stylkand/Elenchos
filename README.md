# Elenchos

[![CI](https://github.com/stylkand/elenchos/actions/workflows/ci.yml/badge.svg)](https://github.com/stylkand/elenchos/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Financial health monitor for the municipalities of Attica.**

*Elenchos* (έλεγχος) is Greek for "audit". It reads every payment a municipality publishes on
[Diavgeia](https://diavgeia.gov.gr), the national transparency portal, and turns them into a health score
and a short list of patterns worth a closer look: one supplier taking most of the money, spending bunched
into December, payments with no identified supplier.

Built for journalists, auditors, lenders to municipalities, and suppliers deciding whether a municipality
pays its bills on time.

<img width="1887" height="1072" alt="1" src="https://github.com/user-attachments/assets/6a89f227-dd8b-4009-be54-e1e8340cb3c9" />

<img width="1887" height="751" alt="2" src="https://github.com/user-attachments/assets/177f8868-358f-4599-a5c9-8ee47fb7f80f" />

## What you get

- A map of Attica's municipalities coloured by health score; select one to open it
- A ranking of Attica's 66 municipalities by health score (worst first), filterable by regional unit
  (Central, North, West and South Athens, Piraeus, Islands, East and West Attica), with CSV export
- A page per municipality: score, key figures, flags, payments by month, largest suppliers,
  largest single payments (each linked to the original decision on Diavgeia)
- A page per supplier: which municipalities pay them, how much, and their share of each municipality's spending
- Search across municipalities and suppliers (by name or tax id, accent-insensitive)

## How the score works

Every finalised payment (Diavgeia decision type **Β.2.2**) carries the supplier's tax id (ΑΦΜ) and amount.
Per municipality and year Elenchos computes:

| Indicator | Meaning | Flag at |
|---|---|---|
| Top supplier share | Share of all payments going to the single largest supplier | 25% |
| HHI | Herfindahl-Hirschman concentration index of supplier shares (0 = spread, 1 = one supplier) | 0.15 |
| December share | Share of the year's payments made in December (even = 8.3%) | 20% |
| Unidentified payees | Share of money paid with no supplier tax id published | 30% |

The **health score** starts at 100 and loses up to 35 points for the top supplier share (10% → 40%),
25 for HHI (0.05 → 0.25), 25 for the December share (8.3% → 25%) and 15 for unidentified payees (5% → 50%).

Flags are prompts to look, not findings. Utilities, social benefits, loan repayments or a single large
public works contract can push these numbers up for legitimate reasons.

## Architecture

```
 Diavgeia OpenData API ──┐
                         ├► ingest job (Python) ──► PostgreSQL ──► API (Starlette) ──► Web (nginx, plain JS + MapLibre)
 OpenStreetMap borders  ┘
 (organisations,            incremental, per        decisions,      ranking, details,
  decisions by type)        month, resumable        money lines,    suppliers, search, CSV
                                                    scores
```

| Service | Role |
|---|---|
| `db` | PostgreSQL 17 |
| `ingest` | One-off job: downloads decisions month by month, extracts payee + amount, computes scores |
| `api` | JSON API on port 8000 (internal) |
| `web` | Dashboard on http://localhost:8081 |

Extraction doesn't hard-code Diavgeia's nested JSON layouts (they differ per decision type and have changed
over the years): it finds the smallest block holding both a tax id and an amount, so a payment to three
suppliers yields three money lines.

## Run it

Needs Docker and `make`; `jq` for the smoke test.

```bash
cp .env.example .env    # optional: choose municipalities and years
make up                 # start db, api, web
make probe              # look at a few real Diavgeia decisions first (no database writes)
make ingest             # download and score: Attica's 66 municipalities, year 2025 (1-2 hours)
make smoke              # end-to-end check
make map                # only if the map is missing: load municipality borders without re-downloading
```

Open http://localhost:8081.

**Choosing what to load** (in `.env`):

- `MUNICIPALITIES=attica` (default): all 66 municipalities of Attica, tagged with their regional unit
- `MUNICIPALITIES=pilot`: 8 large municipalities across Greece (Athens, Thessaloniki, Piraeus, Patras, Heraklion,
  Larissa, Volos, Ioannina)
- `MUNICIPALITIES=all`: every municipality in Greece (large download; run it overnight)
- `MUNICIPALITIES=Αθηναίων,Καλαμάτας,...`: your own list of names
- `YEARS=2025` or `YEARS=2023-2025`

Ingest is **incremental and resumable**: it records how far each municipality, decision type and year has
been downloaded, and rereads the last 7 days on each run to catch late publications. If it stops halfway,
run `make ingest` again. `make rescore` recomputes scores without downloading.

Other commands: `make logs`, `make psql`, `make down` (keeps data), `make reset` (deletes data), `make test`.

## API

| Endpoint | Description |
|---|---|
| `GET /api/health` | `{"ok": true, "data_loaded": bool}` |
| `GET /api/meta` | available years, regional units, last ingest, flag definitions |
| `GET /api/municipalities?year=` | ranking with all indicators |
| `GET /api/municipalities/{uid}?year=` | one municipality: indicators, monthly totals, top suppliers, largest payments |
| `GET /api/suppliers/{afm}?year=` | one supplier across municipalities, with recent payments |
| `GET /api/search?q=` | municipalities and suppliers by name or tax id |
| `GET /api/map?year=` | municipality borders with scores (GeoJSON) |
| `GET /api/export.csv?year=` | the ranking as CSV |

`year` defaults to the latest year with data.

## Roadmap

- Budget execution and arrears from the Interior Ministry's local government data
  (planned vs actual spending, income collection, overdue bills)
- Contract awards (Δ.1): direct-award share, awards just under legal thresholds
- Multi-year trends and peer comparison by municipality size

## The map

Municipality borders come from OpenStreetMap (municipalities are `admin_level=7` in Greece). One Overpass query
fetches every border in the Attica area; the ingest job joins the border segments into shapes, simplifies them to
about 30 m so the page stays light, and matches each one to a Diavgeia municipality by name. Borders are stored as
plain JSON, so the database needs no PostGIS. The map is optional: if borders can't be fetched, scores and pages
work as before. Borders and basemap © OpenStreetMap contributors (ODbL); basemap tiles by OpenFreeMap.

## Data and licence

Decisions are public under Greek law 3861/2010 (Diavgeia). Supplier names and tax ids appear because the
law requires them to be published for public payments. Elenchos only aggregates what is already public.

## Documentation

- [Methodology](docs/methodology.md): indicators, flags and the score formula, with a worked example
- [Data sources](docs/data-sources.md): where the data comes from and its licences
- [API](docs/api.md): every endpoint with example responses
- [Architecture](docs/architecture.md): services, tables and design choices
- [Operations](docs/operations.md): scheduled refreshes, backups and recovery
- [FAQ](docs/faq.md) and [glossary](docs/glossary.md): common questions and the terms used, in English and Greek
- [Contributing](CONTRIBUTING.md)

## Project layout

```
ingest/   Python ingest job (elenchos_ingest/), SQL schema + scores (sql/), tests
api/      Starlette API (app/), tests
web/      static dashboard (public/) + nginx config
scripts/  smoke.sh
```
