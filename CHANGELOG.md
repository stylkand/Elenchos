# Changelog

## Unreleased

- CI: unit tests, syntax checks, and the scoring SQL run against PostgreSQL
- `make help`, `make backup`
- Page titles per view, favicon, data-coverage warning on municipality pages
- Docs: methodology, data sources, API, architecture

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
