DO $$
BEGIN
  IF (SELECT count(*) FROM municipality_score WHERE org_uid = 'T1') <> 2 THEN
    RAISE EXCEPTION 'T1 should have scores for 2024 and 2025';
  END IF;
  IF (SELECT score FROM municipality_score WHERE org_uid = 'T1' AND year = 2024)
     <= (SELECT score FROM municipality_score WHERE org_uid = 'T1' AND year = 2025) THEN
    RAISE EXCEPTION 'T1 2024 (spread out) should score higher than 2025 (concentrated)';
  END IF;
  RAISE NOTICE 'history checks passed';
END $$;
