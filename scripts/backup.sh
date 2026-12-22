#!/usr/bin/env bash
# Dump the Elenchos database to ~/backups (custom format, restorable with pg_restore).
#   ./scripts/backup.sh            -> ~/backups/elenchos-YYYY-MM-DD.dump
#   ./scripts/backup.sh /some/dir
set -euo pipefail
DIR="${1:-$HOME/backups}"
mkdir -p "$DIR"
OUT="$DIR/elenchos-$(date +%F).dump"
docker compose exec -T db pg_dump -U elenchos -Fc elenchos > "$OUT"
echo "Backup written: $OUT ($(du -h "$OUT" | cut -f1))"
echo "Restore with:"
echo "  docker compose exec -T db pg_restore -U elenchos -d elenchos --clean --if-exists < $OUT"
