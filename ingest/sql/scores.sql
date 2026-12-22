-- Rebuilds the score tables from money_line. Payments = decision type Β.2.2.
--
-- Indicators per municipality and year:
--   total_paid, payments, suppliers
--   top1_share, top5_share   share of all payments going to the largest 1 / 5 suppliers
--   hhi                      Herfindahl-Hirschman index of supplier shares (0..1; >0.15 = concentrated)
--   december_share           share of the year's payments made in December (1/12 = 8.3% is "even")
--   unknown_payee_share      share of money with no supplier tax id published
--
-- Flags are patterns worth a closer look, not findings of wrongdoing.

DROP TABLE IF EXISTS supplier_year_next, municipality_month_next, municipality_score_next, award_contractor_year_next;

-- Contract awards (decision type Δ.1) grouped by municipality, year and contractor.
CREATE TABLE award_contractor_year_next AS
SELECT l.org_uid,
       extract(year FROM l.issue_date)::int AS year,
       coalesce(l.payee_afm, '') AS contractor_afm,
       mode() WITHIN GROUP (ORDER BY l.payee_name) AS contractor_name,
       sum(l.amount)::numeric(16, 2) AS awarded,
       count(DISTINCT l.ada)::int AS awards
FROM money_line l
WHERE l.type_id = 'Δ.1'
GROUP BY 1, 2, 3;
CREATE INDEX ON award_contractor_year_next (org_uid, year, awarded DESC);

-- Payments grouped by municipality, year and supplier.
CREATE TABLE supplier_year_next AS
SELECT l.org_uid,
       extract(year FROM l.issue_date)::int AS year,
       coalesce(l.payee_afm, '') AS payee_afm,
       -- the most common spelling of the supplier's name
       mode() WITHIN GROUP (ORDER BY l.payee_name) AS payee_name,
       sum(l.amount)::numeric(16, 2) AS paid,
       count(*)::int AS payments,
       count(DISTINCT l.ada)::int AS decisions
FROM money_line l
WHERE l.type_id = 'Β.2.2'
GROUP BY 1, 2, 3;
CREATE INDEX ON supplier_year_next (org_uid, year, paid DESC);
CREATE INDEX ON supplier_year_next (payee_afm);

-- Monthly totals for the charts.
CREATE TABLE municipality_month_next AS
SELECT l.org_uid,
       extract(year FROM l.issue_date)::int AS year,
       extract(month FROM l.issue_date)::int AS month,
       sum(l.amount)::numeric(16, 2) AS paid,
       count(*)::int AS payments
FROM money_line l
WHERE l.type_id = 'Β.2.2'
GROUP BY 1, 2, 3;
CREATE INDEX ON municipality_month_next (org_uid, year);

CREATE TABLE municipality_score_next AS
WITH totals AS (
  SELECT org_uid, year,
         sum(paid) AS total_paid,
         sum(payments) AS payments,
         count(*) FILTER (WHERE payee_afm <> '') AS suppliers,
         sum(paid) FILTER (WHERE payee_afm = '') AS unknown_paid
  FROM supplier_year_next
  GROUP BY 1, 2
),
ranked AS (
  SELECT s.*, row_number() OVER (PARTITION BY s.org_uid, s.year ORDER BY s.paid DESC, s.payee_afm) AS rnk
  FROM supplier_year_next s
  WHERE s.payee_afm <> ''
),
conc AS (
  SELECT r.org_uid, r.year,
         sum(r.paid) FILTER (WHERE r.rnk = 1) AS top1_paid,
         sum(r.paid) FILTER (WHERE r.rnk <= 5) AS top5_paid,
         sum(power(r.paid / nullif(t.total_paid - coalesce(t.unknown_paid, 0), 0), 2)) AS hhi
  FROM ranked r JOIN totals t USING (org_uid, year)
  GROUP BY 1, 2
),
dec AS (
  SELECT org_uid, year, sum(paid) FILTER (WHERE month = 12) AS december_paid,
         count(DISTINCT month) AS months_with_data
  FROM municipality_month_next
  GROUP BY 1, 2
),
awards AS (
  SELECT org_uid, year, sum(awards)::int AS awards, sum(awarded)::numeric(16, 2) AS awarded,
         max(awarded) FILTER (WHERE contractor_afm <> '') AS top_awarded
  FROM award_contractor_year_next
  GROUP BY 1, 2
),
base AS (
  SELECT t.org_uid, t.year, o.label AS municipality, o.area,
         t.total_paid::numeric(16, 2) AS total_paid, t.payments::int, t.suppliers::int,
         coalesce(round(coalesce(c.top1_paid, 0) / nullif(t.total_paid, 0), 4), 0) AS top1_share,
         coalesce(round(coalesce(c.top5_paid, 0) / nullif(t.total_paid, 0), 4), 0) AS top5_share,
         round(coalesce(c.hhi, 0)::numeric, 4) AS hhi,
         coalesce(round(coalesce(d.december_paid, 0) / nullif(t.total_paid, 0), 4), 0) AS december_share,
         coalesce(round(coalesce(t.unknown_paid, 0) / nullif(t.total_paid, 0), 4), 0) AS unknown_payee_share,
         d.months_with_data::int,
         coalesce(a.awards, 0) AS awards,
         coalesce(a.awarded, 0)::numeric(16, 2) AS awarded,
         coalesce(round(a.top_awarded / nullif(a.awarded, 0), 4), 0) AS award_top1_share
  FROM totals t
  JOIN organization o ON o.uid = t.org_uid
  LEFT JOIN conc c USING (org_uid, year)
  LEFT JOIN dec d USING (org_uid, year)
  LEFT JOIN awards a USING (org_uid, year)
)
SELECT b.*,
       -- Each flag: {code, label}. Thresholds are deliberately simple and documented in the README.
       to_jsonb(array_remove(ARRAY[
         CASE WHEN b.top1_share >= 0.25 THEN 'top_supplier' END,
         CASE WHEN b.hhi >= 0.15 THEN 'concentrated' END,
         CASE WHEN b.december_share >= 0.20 AND b.months_with_data >= 10 THEN 'december_spike' END,
         CASE WHEN b.unknown_payee_share >= 0.30 THEN 'opaque_payees' END
       ], NULL)) AS flags,
       -- Health score 0 (worst) .. 100 (best) = 100 minus weighted penalties (weights add up to 100).
       -- Each penalty runs from 0 (healthy) to 1 (at or beyond the "clearly a problem" level).
       round(100
         - 35 * least(1, greatest(0, (b.top1_share - 0.10) / 0.30))              -- 10% ok .. 40% bad
         - 25 * least(1, greatest(0, (b.hhi - 0.05) / 0.20))                     -- 0.05 ok .. 0.25 bad
         - 25 * least(1, greatest(0, (b.december_share - 1.0 / 12) / 0.17))      -- 8.3% ok .. 25% bad
         - 15 * least(1, greatest(0, (b.unknown_payee_share - 0.05) / 0.45))     -- 5% ok .. 50% bad
       )::int AS score
FROM base b;

-- Size band by total paid, within each year: small / medium / large (thirds).
ALTER TABLE municipality_score_next ADD COLUMN size_band text;
UPDATE municipality_score_next m SET size_band = b.band
FROM (
  SELECT org_uid, year,
         (ARRAY['small', 'medium', 'large'])[ntile(3) OVER (PARTITION BY year ORDER BY total_paid)] AS band
  FROM municipality_score_next
) b
WHERE b.org_uid = m.org_uid AND b.year = m.year;

ALTER TABLE municipality_score_next ADD PRIMARY KEY (org_uid, year);

BEGIN;
DROP TABLE IF EXISTS supplier_year, municipality_month, municipality_score, award_contractor_year;
ALTER TABLE award_contractor_year_next RENAME TO award_contractor_year;
ALTER TABLE supplier_year_next RENAME TO supplier_year;
ALTER TABLE municipality_month_next RENAME TO municipality_month;
ALTER TABLE municipality_score_next RENAME TO municipality_score;
COMMIT;

ANALYZE supplier_year;
ANALYZE municipality_month;
ANALYZE municipality_score;
ANALYZE award_contractor_year;
