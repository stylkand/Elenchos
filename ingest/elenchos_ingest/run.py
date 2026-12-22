"""Ingest: municipalities and their decisions from Diavgeia -> money lines -> scores.

    python -m elenchos_ingest.run              # incremental download, then scores
    python -m elenchos_ingest.run --score-only       # recompute scores only
    python -m elenchos_ingest.run --boundaries-only  # (re)load municipality borders for the map
"""
from __future__ import annotations

import datetime as dt
import sys
import time
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from . import boundaries
from .config import PRESETS, Settings
from .diavgeia import REVOKED, Client, month_windows, parse_issue_date, select_targets
from .extract import money_lines

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def log(msg: str) -> None:
    print(msg, flush=True)


def run_sql_file(conn, name: str) -> None:
    conn.execute((SQL_DIR / name).read_text(encoding="utf-8"))


def upsert_orgs(conn, orgs: list[dict]) -> None:
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO organization (uid, label, category, vat, area, raw)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (uid) DO UPDATE SET label = EXCLUDED.label, category = EXCLUDED.category,
                                            vat = EXCLUDED.vat, raw = EXCLUDED.raw,
                                            area = coalesce(EXCLUDED.area, organization.area)
            """,
            [(o["uid"], o.get("label") or o["uid"], o.get("category"), o.get("vatNumber"), o.get("area"),
              Jsonb({k: v for k, v in o.items() if k != "area"})) for o in orgs],
        )


def store_decisions(conn, org_uid: str, type_id: str, decisions: list[dict]) -> tuple[int, int]:
    """Upsert decisions and replace their money lines. Returns (decisions stored, lines stored)."""
    n_dec = n_lines = 0
    with conn.transaction(), conn.cursor() as cur:
        for d in decisions:
            ada = d.get("ada")
            issue = parse_issue_date(d.get("issueDate")) or parse_issue_date(d.get("publishTimestamp"))
            if not ada or not issue:
                continue
            status = str(d.get("status") or "").upper() or None
            lines = [] if status in REVOKED else money_lines(d.get("extraFieldValues"))
            total = sum((l["amount"] for l in lines), start=0) if lines else None
            cur.execute(
                """
                INSERT INTO decision (ada, org_uid, type_id, issue_date, subject, document_url, status,
                                      amount_total, raw)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (ada) DO UPDATE SET status = EXCLUDED.status, subject = EXCLUDED.subject,
                  document_url = EXCLUDED.document_url, amount_total = EXCLUDED.amount_total, raw = EXCLUDED.raw
                """,
                (ada, org_uid, d.get("decisionTypeId") or type_id, issue, d.get("subject"),
                 d.get("documentUrl") or d.get("url"), status, total, Jsonb(d)),
            )
            cur.execute("DELETE FROM money_line WHERE ada = %s", (ada,))
            if lines:
                cur.executemany(
                    """
                    INSERT INTO money_line (ada, org_uid, type_id, issue_date, payee_afm, payee_name, amount)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    [(ada, org_uid, type_id, issue, l["afm"], l["name"], l["amount"]) for l in lines],
                )
            n_dec += 1
            n_lines += len(lines)
    return n_dec, n_lines


def sync_one(conn, client: Client, org: dict, type_id: str, year: int, today: dt.date) -> tuple[int, int]:
    row = conn.execute(
        "SELECT synced_to FROM sync_state WHERE org_uid = %s AND type_id = %s AND year = %s",
        (org["uid"], type_id, year),
    ).fetchone()
    # Re-read the last 7 days each run: decisions are often published a few days after issue.
    start = dt.date(year, 1, 1) if not row else max(dt.date(year, 1, 1), row[0] - dt.timedelta(days=7))
    end = min(dt.date(year, 12, 31), today - dt.timedelta(days=1))
    if start > end:
        return 0, 0
    n_dec = n_lines = 0
    for a, b in month_windows(year, start, end):
        batch = list(client.search_all(org["uid"], type_id, a, b))
        d, l = store_decisions(conn, org["uid"], type_id, batch)
        n_dec += d
        n_lines += l
        conn.execute(
            """
            INSERT INTO sync_state (org_uid, type_id, year, synced_to, decisions, updated_at)
            VALUES (%s, %s, %s, %s, %s, now())
            ON CONFLICT (org_uid, type_id, year) DO UPDATE
              SET synced_to = EXCLUDED.synced_to, decisions = sync_state.decisions + EXCLUDED.decisions,
                  updated_at = now()
            """,
            (org["uid"], type_id, year, b, d),
        )
    return n_dec, n_lines


def load_boundaries(conn, s: Settings, targets: list[dict]) -> int:
    """Attica municipality borders from OpenStreetMap. Failures only cost the map, never the scores."""
    feats = boundaries.fetch_attica(s.overpass_url)
    log(f"    {len(feats)} municipality shapes in the Attica area from OpenStreetMap")
    if not feats:
        raise RuntimeError("OpenStreetMap returned no municipality shapes")
    matched, missing = boundaries.match(feats, targets)
    with conn.transaction(), conn.cursor() as cur:
        for uid, f in matched.items():
            geom = boundaries.simplify_geometry(f["geometry"])
            if not geom:
                continue
            cur.execute(
                """
                INSERT INTO municipality_shape (org_uid, source_name, geojson, updated_at)
                VALUES (%s, %s, %s, now())
                ON CONFLICT (org_uid) DO UPDATE
                  SET source_name = EXCLUDED.source_name, geojson = EXCLUDED.geojson, updated_at = now()
                """,
                (uid, f["properties"]["name"], Jsonb(geom)),
            )
    log(f"    {len(matched)} of {len(targets)} municipalities matched to a shape")
    if missing:
        log(f"    no shape for: {', '.join(missing)}")
    return len(matched)


def select_and_store_targets(conn, client: Client, s: Settings) -> list[dict]:
    orgs = client.organizations()
    targets, missing = select_targets(orgs, s.municipalities, PRESETS)
    upsert_orgs(conn, targets)
    log(f"    {len(orgs)} organisations on Diavgeia, {len(targets)} municipalities selected")
    if missing:
        log(f"    WARNING: no municipality matched: {', '.join(missing)}")
    if not targets:
        raise RuntimeError("no municipalities selected; check MUNICIPALITIES")
    return targets


def main(argv: list[str]) -> int:
    s = Settings.from_env()
    score_only = "--score-only" in argv
    if "--boundaries-only" in argv:
        with psycopg.connect(s.database_url, autocommit=True) as conn:
            run_sql_file(conn, "schema.sql")
            log("[1/2] Organisations")
            targets = select_and_store_targets(conn, Client(s.diavgeia_url, s.delay, attempts=s.retries), s)
            log("[2/2] Municipality borders")
            load_boundaries(conn, s, targets)
        log("Done. Reload the dashboard to see the map.")
        return 0
    with psycopg.connect(s.database_url, autocommit=True) as conn:
        run_sql_file(conn, "schema.sql")
        if not score_only:
            log(f"Elenchos ingest: municipalities={s.municipalities} years={s.years} types={s.types}")
            run_id = conn.execute(
                "INSERT INTO ingest_run (settings) VALUES (%s) RETURNING id",
                (Jsonb({"municipalities": s.municipalities, "years": s.years, "types": s.types}),),
            ).fetchone()[0]
            client = Client(s.diavgeia_url, s.delay, attempts=s.retries)

            log("[1/4] Organisations")
            targets = select_and_store_targets(conn, client, s)
            for t in targets:
                log(f"      - {t['label']} ({t['uid']}){'  [' + t['area'] + ']' if t.get('area') else ''}")

            log("[2/4] Municipality borders (for the map)")
            try:
                load_boundaries(conn, s, targets)
            except Exception as exc:  # the map is optional; scores don't depend on it
                log(f"    skipped: {exc}")

            log("[3/4] Decisions")
            today = dt.date.today()
            totals = {"decisions": 0, "money_lines": 0, "failed": {}}
            t0 = time.time()
            for i, org in enumerate(targets, 1):
                for year in s.years:
                    for type_id in s.types:
                        try:
                            d, l = sync_one(conn, client, org, type_id, year, today)
                        except Exception as exc:  # keep going; rerun resumes where it stopped
                            totals["failed"][f"{org['label']} {type_id} {year}"] = str(exc)[:200]
                            log(f"    FAILED {org['label']} {type_id} {year}: {exc}")
                            continue
                        totals["decisions"] += d
                        totals["money_lines"] += l
                        log(f"  [{i}/{len(targets)}] {org['label']} {type_id} {year}: "
                            f"{d} decisions, {l} money lines")
            log(f"    {client.requests} requests in {time.time() - t0:.0f}s")
            conn.execute("UPDATE ingest_run SET finished_at = now(), counts = %s WHERE id = %s",
                         (Jsonb(totals), run_id))

        log("[4/4] Scores")
        run_sql_file(conn, "scores.sql")
        rows = conn.execute(
            "SELECT municipality, year, total_paid, suppliers, top1_share, december_share, score, flags "
            "FROM municipality_score ORDER BY year DESC, score"
        ).fetchall()
        for r in rows:
            log(f"    {r[0]} {r[1]}: €{r[2]:,.0f} paid to {r[3]} suppliers, top supplier {r[4]:.0%}, "
                f"December {r[5]:.0%}, score {r[6]} {r[7]}")
        if not rows:
            log("    No payments found. Run `make probe` to check what Diavgeia returns.")
    log("Done.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as exc:
        print(f"\nIngest failed: {exc}", file=sys.stderr)
        sys.exit(1)
