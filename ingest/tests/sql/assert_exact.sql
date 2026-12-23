-- Exact values: T2 has 150 suppliers paid equally across all twelve months, so every indicator is
-- known in advance. For T1 the indicators are recomputed from the raw money lines independently of
-- scores.sql and must agree.
DO $$
DECLARE r record; exp_top1 numeric; exp_hhi numeric; exp_dec numeric;
BEGIN
  SELECT * INTO r FROM municipality_score WHERE org_uid = 'T2' AND year = 2025;
  IF r.suppliers <> 150 OR r.payments <> 600 OR r.total_paid <> 300000 THEN
    RAISE EXCEPTION 'T2 totals wrong: % suppliers, % payments, % paid', r.suppliers, r.payments, r.total_paid;
  END IF;
  IF round(r.hhi, 4) <> round(1 / 150.0, 4) THEN RAISE EXCEPTION 'T2 hhi % should be 1/150', r.hhi; END IF;
  IF round(r.top1_share, 4) <> round(1 / 150.0, 4) THEN RAISE EXCEPTION 'T2 top1 % should be 1/150', r.top1_share; END IF;
  IF round(r.top5_share, 4) <> round(5 / 150.0, 4) THEN RAISE EXCEPTION 'T2 top5 % should be 5/150', r.top5_share; END IF;
  IF round(r.december_share, 4) <> round(1 / 12.0, 4) THEN RAISE EXCEPTION 'T2 december % should be 1/12', r.december_share; END IF;

  WITH p AS (
    SELECT payee_afm, sum(amount) AS paid, sum(sum(amount)) OVER () AS total
    FROM money_line
    WHERE org_uid = 'T1' AND type_id = 'Β.2.2' AND extract(year FROM issue_date) = 2025
    GROUP BY payee_afm
  )
  SELECT max(paid / total), sum((paid / total) ^ 2) INTO exp_top1, exp_hhi FROM p;
  SELECT sum(amount) FILTER (WHERE extract(month FROM issue_date) = 12) / sum(amount) INTO exp_dec
  FROM money_line WHERE org_uid = 'T1' AND type_id = 'Β.2.2' AND extract(year FROM issue_date) = 2025;

  SELECT * INTO r FROM municipality_score WHERE org_uid = 'T1' AND year = 2025;
  IF abs(r.top1_share - exp_top1) > 0.0001 THEN RAISE EXCEPTION 'T1 top1 % vs raw %', r.top1_share, exp_top1; END IF;
  IF abs(r.hhi - exp_hhi) > 0.0001 THEN RAISE EXCEPTION 'T1 hhi % vs raw %', r.hhi, exp_hhi; END IF;
  IF abs(r.december_share - exp_dec) > 0.0001 THEN RAISE EXCEPTION 'T1 december % vs raw %', r.december_share, exp_dec; END IF;
  RAISE NOTICE 'exact indicator checks passed';
END $$;
