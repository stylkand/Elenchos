# Changelog

## 0.4.0: comparisons, suppliers and Greek

Dashboard
- Greek interface with a ΕΛ/EN switch, remembered between visits; numbers, dates and months in Greek format
- Score trend over the years and ▲/▼ change against the previous year
- Contract awards panel, comparison with similar-sized municipalities, regional-unit summary table
- Largest suppliers page; supplier pages with payments by month, awards and how long they have been paid
- Ranking sortable by any column, filterable by name, regional unit and warning pattern, all kept in the address
- Largest payments show the decision subject and ΑΔΑ, and link payees to their supplier page
- Per-municipality payments CSV; print styles; skip link and keyboard focus handling; not-found page
- Map tooltip with money paid and flags; reduced-motion support

API
- `/api/municipalities/{uid}/history`, `/api/municipalities/{uid}/payments.csv`, `/api/areas`, `/api/suppliers`
- Supplier awards, monthly totals and activity span; previous-year score and peers in the ranking and detail
- JSON errors for unknown paths; short browser caching for ranking and meta

Ingest and operations
- Contract-award concentration and size bands in the scoring SQL
- `REQUEST_DELAY` validation and configurable `REQUEST_RETRIES`
- `make help`, `make backup`, `make status`, `make weekly`; scheduling and recovery guide
- Containers run as non-root, restart automatically and report health; security and cache headers in nginx

Quality
- CI: unit tests, SQL scoring checks with exact values, every API query against PostgreSQL, Docker image
  builds with `nginx -t`, translation and doc-link checks
- Docs: methodology (also in Greek), data sources, API, architecture, operations, FAQ, glossary; Greek README

## 0.3.0: map

- Map of Attica's municipalities coloured by health score, following the regional-unit filter
- Borders from OpenStreetMap (`make map`), matched to Diavgeia municipalities by name

## 0.2.0: Attica

- All 66 municipalities of Attica, grouped into eight regional units, as the default selection
- Name matching that ignores accents, hyphens and old genitive forms, and never confuses
  Heraklion of Attica with Heraklion of Crete

## 0.1.0: first version

- Incremental, resumable download of payments (Β.2.2) and awards (Δ.1) from Diavgeia
- Money-line extraction that does not depend on one fixed JSON layout
- Per-municipality indicators, flags and a 0-100 health score
- Ranking, municipality and supplier pages; search; CSV export
