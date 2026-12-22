#!/usr/bin/env bash
# Routine refresh: fetch new decisions, rescore, then back up. Meant for a weekly schedule.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== $(date '+%F %T') weekly refresh"
docker compose up -d db
docker compose run --rm ingest
./scripts/backup.sh
echo "== $(date '+%F %T') done"
