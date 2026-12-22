DO $$
DECLARE r record;
BEGIN
  SELECT awards, awarded, award_top1_share INTO r FROM municipality_score WHERE org_uid = 'T1' AND year = 2025;
  IF r.awards <> 4 OR r.awarded <> 100000 OR r.award_top1_share <> 0.75 THEN
    RAISE EXCEPTION 'awards wrong: % % %', r.awards, r.awarded, r.award_top1_share;
  END IF;
  IF (SELECT awards FROM award_contractor_year WHERE org_uid = 'T1' AND contractor_afm = '111111111') <> 3 THEN
    RAISE EXCEPTION 'per-contractor award count wrong';
  END IF;
  -- awards must not leak into payment indicators
  IF (SELECT count(*) FROM supplier_year WHERE payee_afm = '333333333') <> 0 THEN
    RAISE EXCEPTION 'awards counted as payments';
  END IF;
  RAISE NOTICE 'award checks passed';
END $$;
