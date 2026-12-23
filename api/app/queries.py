"""All SQL used by the API. Each function takes a Database and returns plain Python data."""
from __future__ import annotations

FLAGS = {
    "top_supplier": "One supplier received 25% or more of all payments",
    "concentrated": "Payments are concentrated in few suppliers (HHI 0.15 or higher)",
    "december_spike": "20% or more of the year's payments were made in December",
    "opaque_payees": "30% or more of the money went to payees without a published tax id",
}

SCORE_COLUMNS = """
  s.org_uid AS uid, s.municipality AS name, s.area, s.year, s.total_paid, s.payments, s.suppliers,
  s.top1_share, s.top5_share, s.hhi, s.december_share, s.unknown_payee_share, s.months_with_data,
  s.awards, s.awarded, s.award_top1_share, s.size_band, s.flags, s.score
"""


def is_ready(db) -> bool:
    return bool(db.value("SELECT to_regclass('public.municipality_score') IS NOT NULL AS ready"))


def meta(db) -> dict:
    return {
        "years": [r["year"] for r in db.all("SELECT DISTINCT year FROM municipality_score ORDER BY year DESC")],
        "municipalities": db.value("SELECT count(DISTINCT org_uid)::int AS n FROM municipality_score"),
        "last_run": db.one(
            "SELECT id, settings, finished_at::text AS finished_at FROM ingest_run "
            "WHERE finished_at IS NOT NULL ORDER BY id DESC LIMIT 1"
        ),
        "flags": FLAGS,
        "areas": [r["area"] for r in db.all(
            "SELECT DISTINCT area FROM municipality_score WHERE area IS NOT NULL ORDER BY area")],
    }


def latest_year(db) -> int | None:
    return db.value("SELECT max(year) AS y FROM municipality_score")


def ranking(db, year: int) -> list[dict]:
    return db.all(
        f"""
        SELECT {SCORE_COLUMNS}, p.score AS prev_score
        FROM municipality_score s
        LEFT JOIN municipality_score p ON p.org_uid = s.org_uid AND p.year = s.year - 1
        WHERE s.year = %(year)s
        ORDER BY s.score, s.municipality
        """,
        {"year": year},
    )


def areas(db, year: int) -> list[dict]:
    """One row per regional unit: how many municipalities, their median score, money and flags."""
    return db.all(
        """
        SELECT area,
               count(*) AS municipalities,
               round(percentile_cont(0.5) WITHIN GROUP (ORDER BY score)::numeric, 0) AS median_score,
               min(score) AS min_score,
               sum(total_paid) AS total_paid,
               count(*) FILTER (WHERE jsonb_array_length(flags) > 0) AS flagged
        FROM municipality_score
        WHERE year = %(year)s AND area IS NOT NULL
        GROUP BY area
        ORDER BY median_score, area
        """,
        {"year": year},
    )


def municipality(db, uid: str, year: int) -> dict | None:
    row = db.one(f"SELECT {SCORE_COLUMNS} FROM municipality_score s WHERE s.org_uid = %(uid)s AND s.year = %(year)s",
                 {"uid": uid, "year": year})
    if not row:
        return None
    months = {r["month"]: r for r in db.all(
        "SELECT month, paid, payments FROM municipality_month WHERE org_uid = %(uid)s AND year = %(year)s",
        {"uid": uid, "year": year})}
    row["months"] = [
        {"month": m, "paid": (months.get(m) or {}).get("paid", 0), "payments": (months.get(m) or {}).get("payments", 0)}
        for m in range(1, 13)
    ]
    row["top_suppliers"] = db.all(
        """
        SELECT payee_afm AS afm, payee_name AS name, paid, payments,
               round(paid / nullif(%(total)s::numeric, 0), 4) AS share
        FROM supplier_year
        WHERE org_uid = %(uid)s AND year = %(year)s AND payee_afm <> ''
        ORDER BY paid DESC LIMIT 15
        """,
        {"uid": uid, "year": year, "total": row["total_paid"]},
    )
    row["largest_payments"] = db.all(
        """
        SELECT l.ada, l.issue_date::text AS date, l.payee_afm AS afm, l.payee_name AS name, l.amount,
               d.subject, d.document_url
        FROM money_line l JOIN decision d ON d.ada = l.ada
        WHERE l.org_uid = %(uid)s AND l.type_id = 'Β.2.2'
          AND l.issue_date >= make_date(%(year)s, 1, 1) AND l.issue_date < make_date(%(year)s + 1, 1, 1)
        ORDER BY l.amount DESC LIMIT 10
        """,
        {"uid": uid, "year": year},
    )
    row["top_contractors"] = db.all(
        """
        SELECT contractor_afm AS afm, contractor_name AS name, awarded, awards,
               round(awarded / nullif(%(total)s::numeric, 0), 4) AS share
        FROM award_contractor_year
        WHERE org_uid = %(uid)s AND year = %(year)s AND contractor_afm <> ''
        ORDER BY awarded DESC LIMIT 10
        """,
        {"uid": uid, "year": year, "total": row["awarded"]},
    )
    row["peers"] = db.all(
        """
        SELECT org_uid AS uid, municipality AS name, score, total_paid, top1_share, december_share, flags
        FROM municipality_score
        WHERE year = %(year)s AND org_uid <> %(uid)s
        ORDER BY abs(total_paid - %(total)s::numeric), municipality
        LIMIT 5
        """,
        {"uid": uid, "year": year, "total": row["total_paid"]},
    )
    row["years"] = [r["year"] for r in db.all(
        "SELECT year FROM municipality_score WHERE org_uid = %(uid)s ORDER BY year DESC", {"uid": uid})]
    return row


def history(db, uid: str) -> list[dict]:
    """One row per year for a municipality: score, totals and flags."""
    return db.all(
        """
        SELECT year, score, total_paid, payments, suppliers, top1_share, december_share, flags
        FROM municipality_score WHERE org_uid = %(uid)s ORDER BY year
        """,
        {"uid": uid},
    )


def top_suppliers(db, year: int, limit: int = 50) -> list[dict]:
    """Largest suppliers across all loaded municipalities for a year."""
    return db.all(
        """
        SELECT payee_afm AS afm, max(payee_name) AS name, sum(paid) AS paid, sum(payments)::int AS payments,
               count(DISTINCT org_uid)::int AS municipalities
        FROM supplier_year
        WHERE year = %(year)s AND payee_afm <> ''
        GROUP BY payee_afm
        ORDER BY sum(paid) DESC
        LIMIT %(limit)s
        """,
        {"year": year, "limit": limit},
    )


def payments(db, uid: str, year: int) -> list[dict]:
    """Every payment line of a municipality in a year, for export."""
    return db.all(
        """
        SELECT l.issue_date::text AS date, l.ada, l.payee_afm AS afm, l.payee_name AS supplier, l.amount, d.subject
        FROM money_line l JOIN decision d ON d.ada = l.ada
        WHERE l.org_uid = %(uid)s AND l.type_id = 'Β.2.2'
          AND l.issue_date >= make_date(%(year)s, 1, 1) AND l.issue_date < make_date(%(year)s + 1, 1, 1)
        ORDER BY l.issue_date, l.ada
        """,
        {"uid": uid, "year": year},
    )


def supplier(db, afm: str, year: int) -> dict | None:
    rows = db.all(
        """
        SELECT s.org_uid AS uid, o.label AS municipality, s.payee_name AS name, s.paid, s.payments,
               round(s.paid / nullif(m.total_paid, 0), 4) AS share
        FROM supplier_year s
        JOIN organization o ON o.uid = s.org_uid
        LEFT JOIN municipality_score m ON m.org_uid = s.org_uid AND m.year = s.year
        WHERE s.payee_afm = %(afm)s AND s.year = %(year)s
        ORDER BY s.paid DESC
        """,
        {"afm": afm, "year": year},
    )
    awards = db.all(
        """
        SELECT a.org_uid AS uid, o.label AS municipality, a.contractor_name AS name, a.awarded, a.awards
        FROM award_contractor_year a JOIN organization o ON o.uid = a.org_uid
        WHERE a.contractor_afm = %(afm)s AND a.year = %(year)s
        ORDER BY a.awarded DESC
        """,
        {"afm": afm, "year": year},
    )
    if not rows and not awards:
        return None
    return {
        "afm": afm,
        "name": next((r["name"] for r in rows + awards if r["name"]), None),
        "year": year,
        "total_paid": round(sum(r["paid"] for r in rows), 2),
        "total_awarded": round(sum(a["awarded"] for a in awards), 2),
        "municipalities": rows,
        "awards": awards,
        "months": db.all(
            """
            SELECT extract(month FROM issue_date)::int AS month, sum(amount) AS paid, count(*)::int AS payments
            FROM money_line
            WHERE payee_afm = %(afm)s AND type_id = 'Β.2.2'
              AND issue_date >= make_date(%(year)s, 1, 1) AND issue_date < make_date(%(year)s + 1, 1, 1)
            GROUP BY 1 ORDER BY 1
            """,
            {"afm": afm, "year": year},
        ),
        # Across all downloaded years, not just this one: how long this supplier has been paid in Attica.
        "activity": db.one(
            """
            SELECT min(issue_date)::text AS first_payment, max(issue_date)::text AS last_payment,
                   count(DISTINCT extract(year FROM issue_date))::int AS years
            FROM money_line
            WHERE payee_afm = %(afm)s AND type_id = 'Β.2.2'
            """,
            {"afm": afm},
        ),
        "recent_payments": db.all(
            """
            SELECT l.ada, l.issue_date::text AS date, o.label AS municipality, l.amount, d.subject, d.document_url
            FROM money_line l JOIN decision d ON d.ada = l.ada JOIN organization o ON o.uid = l.org_uid
            WHERE l.payee_afm = %(afm)s AND l.type_id = 'Β.2.2'
              AND l.issue_date >= make_date(%(year)s, 1, 1) AND l.issue_date < make_date(%(year)s + 1, 1, 1)
            ORDER BY l.issue_date DESC, l.amount DESC LIMIT 20
            """,
            {"afm": afm, "year": year},
        ),
    }


def search(db, q: str, year: int) -> dict:
    return {
        "municipalities": db.all(
            """
            SELECT DISTINCT o.uid, o.label AS name FROM organization o
            JOIN municipality_score s ON s.org_uid = o.uid
            WHERE o.name_norm LIKE '%%' || fs_fold(%(q)s) || '%%'
            ORDER BY o.label LIMIT 8
            """,
            {"q": q},
        ),
        "suppliers": db.all(
            """
            SELECT payee_afm AS afm, max(payee_name) AS name, sum(paid) AS paid, count(DISTINCT org_uid)::int AS municipalities
            FROM supplier_year
            WHERE year = %(year)s AND payee_afm <> ''
              AND (payee_afm = %(q)s OR fs_fold(payee_name) LIKE '%%' || fs_fold(%(q)s) || '%%')
            GROUP BY payee_afm ORDER BY sum(paid) DESC LIMIT 8
            """,
            {"q": q, "year": year},
        ),
    }


def map_features(db, year: int) -> dict:
    """Municipality borders with this year's score, as a GeoJSON FeatureCollection."""
    if not db.value("SELECT to_regclass('public.municipality_shape') IS NOT NULL AS ok"):
        return {"type": "FeatureCollection", "features": []}
    rows = db.all(
        """
        SELECT o.uid, o.label AS name, o.area, sh.geojson, s.score, s.flags, s.total_paid
        FROM municipality_shape sh
        JOIN organization o ON o.uid = sh.org_uid
        LEFT JOIN municipality_score s ON s.org_uid = sh.org_uid AND s.year = %(year)s
        ORDER BY o.label
        """,
        {"year": year},
    )
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "id": i,
                "geometry": r["geojson"],
                "properties": {
                    "uid": r["uid"], "name": r["name"], "area": r["area"],
                    "score": r["score"], "flags": len(r["flags"] or []), "total_paid": r["total_paid"],
                },
            }
            for i, r in enumerate(rows)
        ],
    }
