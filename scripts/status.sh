#!/usr/bin/env bash
# How far the download has got, per municipality, decision type and year.
set -euo pipefail
docker compose exec -T db psql -U elenchos -d elenchos -P pager=off -c "
SELECT o.label AS municipality, s.type_id AS type, s.year, s.synced_to, s.decisions,
       to_char(s.updated_at, 'YYYY-MM-DD HH24:MI') AS updated
FROM sync_state s JOIN organization o ON o.uid = s.org_uid
ORDER BY s.synced_to, o.label, s.type_id;"
docker compose exec -T db psql -U elenchos -d elenchos -P pager=off -c "
SELECT id, started_at::timestamp(0) AS started, finished_at::timestamp(0) AS finished,
       counts->'failed' AS failed
FROM ingest_run ORDER BY id DESC LIMIT 5;"
