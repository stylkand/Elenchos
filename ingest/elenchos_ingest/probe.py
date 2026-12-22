"""Check what Diavgeia actually returns before a full ingest. Writes nothing to the database.

    python -m elenchos_ingest.probe
"""
from __future__ import annotations

import datetime as dt
import json
import sys

from .config import KNOWN_TYPES, PRESETS, Settings
from .diavgeia import Client, is_municipality, parse_issue_date, select_targets
from .extract import money_lines


def short(obj, limit=1500) -> str:
    s = json.dumps(obj, ensure_ascii=False, indent=1, default=str)
    return s if len(s) <= limit else s[:limit] + "\n  ... (truncated)"


def main() -> int:
    s = Settings.from_env()
    c = Client(s.diavgeia_url, s.delay, attempts=s.retries)
    print("1. Organisations")
    orgs = c.organizations()
    munis = [o for o in orgs if is_municipality(o)]
    print(f"   {len(orgs)} organisations, {len(munis)} look like municipalities")
    if orgs:
        print("   sample organisation record:", short(orgs[0], 600))
    targets, missing = select_targets(orgs, s.municipalities, PRESETS)
    print(f"   selected by MUNICIPALITIES={s.municipalities!r}: {[t['label'] for t in targets]}")
    if missing:
        print(f"   no match for: {missing}")
    if not targets:
        return 1

    org = targets[0]
    year = s.years[-1]
    end = min(dt.date(year, 12, 31), dt.date.today() - dt.timedelta(days=1))
    start = end - dt.timedelta(days=30)
    for type_id in s.types:
        print(f"\n2. {type_id} ({KNOWN_TYPES.get(type_id, '?')}) for {org['label']}, {start} .. {end}")
        decisions, total = c.search(org["uid"], type_id, start, end, page=0, size=3)
        print(f"   total in window: {total}, returned: {len(decisions)}")
        for d in decisions[:2]:
            print(f"   - ADA {d.get('ada')}  issued {parse_issue_date(d.get('issueDate'))}  status {d.get('status')}")
            print(f"     subject: {(d.get('subject') or '')[:120]}")
            print(f"     top-level keys: {sorted(d.keys())}")
            print("     extraFieldValues:", short(d.get("extraFieldValues")))
            print(f"     => extracted money lines: {money_lines(d.get('extraFieldValues'))}")
    print("\nIf 'extracted money lines' look right (supplier tax id, name, amount), run: make ingest")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"\nProbe failed: {exc}", file=sys.stderr)
        sys.exit(1)
