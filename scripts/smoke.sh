#!/usr/bin/env bash
# End-to-end check of the running stack. Usage: ./scripts/smoke.sh [base-url]
set -uo pipefail
BASE="${1:-http://localhost:${WEB_PORT:-8081}}"
pass=0; fail=0
check() {
  local name="$1"; shift
  if out=$("$@" 2>&1); then printf '  \033[32mok\033[0m    %s %s\n' "$name" "$out"; pass=$((pass + 1))
  else printf '  \033[31mFAIL\033[0m  %s %s\n' "$name" "$out"; fail=$((fail + 1)); fi
}
echo "Elenchos smoke test against $BASE"
check "web page loads" bash -c "curl -sf '$BASE/' | grep -q '<title>Elenchos'"
check "api healthy" bash -c "curl -sf '$BASE/api/health' | grep -q '\"ok\": *true'"
check "data loaded" bash -c "curl -sf '$BASE/api/health' | grep -q '\"data_loaded\": *true'"
[ "$fail" -eq 0 ] || { echo; echo "No data yet: run make ingest first, then make smoke again."; exit 1; }

check "ranking" bash -c "
  n=\$(curl -sf '$BASE/api/municipalities' | jq '.municipalities | length') && [ \"\$n\" -gt 0 ] && echo \"(\$n municipalities)\""
check "municipality page" bash -c "
  uid=\$(curl -sf '$BASE/api/municipalities' | jq -r '.municipalities[0].uid')
  curl -sf \"$BASE/api/municipalities/\$uid\" | jq -e '(.months | length) == 12 and (.top_suppliers | type == \"array\")' >/dev/null \
    && echo \"(\$uid)\""
check "supplier page" bash -c "
  uid=\$(curl -sf '$BASE/api/municipalities' | jq -r '.municipalities[0].uid')
  afm=\$(curl -sf \"$BASE/api/municipalities/\$uid\" | jq -r '.top_suppliers[0].afm // empty')
  [ -n \"\$afm\" ] || { echo '(no suppliers with a tax id)'; exit 1; }
  curl -sf \"$BASE/api/suppliers/\$afm\" | jq -e '.total_paid > 0' >/dev/null && echo \"(\$afm)\""
check "search" bash -c "curl -sf '$BASE/api/search?q=%CE%B4%CE%B7' | jq -e 'has(\"municipalities\")' >/dev/null"
check "csv export" bash -c "curl -sf '$BASE/api/export.csv' | head -1 | grep -q 'name,area,year,score'"
check "bad id rejected" bash -c "[ \"\$(curl -s -o /dev/null -w '%{http_code}' '$BASE/api/suppliers/123')\" = 400 ]"
echo; echo "$pass passed, $fail failed"; [ "$fail" -eq 0 ]
