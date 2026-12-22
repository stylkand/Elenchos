# Data sources

| Data | Source | Access | Licence / terms |
|---|---|---|---|
| Municipalities (ids, names) | Diavgeia `organizations.json` | Open API, no key | Public under law 3861/2010 |
| Payments (Β.2.2) and awards (Δ.1) | Diavgeia `search.json` | Open API, no key, paged by month | Public under law 3861/2010 |
| Municipality borders | OpenStreetMap, `admin_level=7` relations, via Overpass | Open API, no key | © OpenStreetMap contributors, ODbL |
| Basemap | OpenFreeMap (OpenMapTiles schema) | Public tiles | © OpenStreetMap contributors |

## Decision types used

| Code | Name | Used for |
|---|---|---|
| Β.2.2 | Οριστικοποίηση πληρωμής | Payments: supplier, amount, date |
| Δ.1 | Ανάθεση / Κατακύρωση | Contract awards (stored; counted per year) |

Other useful types for later: Β.1.3 (Ανάληψη υποχρέωσης, commitments) and Β.2.1 (Έγκριση δαπάνης).

## Being polite to public servers

- Diavgeia: one request every 0.3 s by default (`REQUEST_DELAY`), retries with back-off on 429/5xx.
- Overpass: one query for the whole Attica area, retried with back-off when busy.
- Downloads are incremental, so routine runs only fetch the last few days.
