-- Fails (non-zero psql exit) if the scores don't come out as expected.
DO $$
DECLARE r record;
BEGIN
  SELECT * INTO r FROM municipality_score WHERE org_uid = 'T1' AND year = 2025;
  IF r IS NULL THEN RAISE EXCEPTION 'T1 has no score'; END IF;
  IF r.score > 30 THEN RAISE EXCEPTION 'T1 score % should be low', r.score; END IF;
  IF NOT (r.flags ? 'top_supplier' AND r.flags ? 'concentrated' AND r.flags ? 'december_spike') THEN
    RAISE EXCEPTION 'T1 flags wrong: %', r.flags;
  END IF;

  SELECT * INTO r FROM municipality_score WHERE org_uid = 'T2' AND year = 2025;
  IF r.score <> 100 OR jsonb_array_length(r.flags) <> 0 THEN
    RAISE EXCEPTION 'T2 should be healthy, got score % flags %', r.score, r.flags;
  END IF;
  IF r.area <> 'North Athens' THEN RAISE EXCEPTION 'area not carried into scores'; END IF;

  IF (SELECT count(*) FROM municipality_month WHERE org_uid = 'T1' AND year = 2025) <> 12 THEN
    RAISE EXCEPTION 'monthly totals missing';
  END IF;
  RAISE NOTICE 'scoring checks passed';
END $$;

DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM municipality_score WHERE size_band IS NULL
             OR size_band NOT IN ('small', 'medium', 'large')) THEN
    RAISE EXCEPTION 'every municipality-year needs a size band';
  END IF;
  RAISE NOTICE 'size band checks passed';
END $$;
