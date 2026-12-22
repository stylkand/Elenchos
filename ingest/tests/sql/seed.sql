-- Synthetic data for the scoring check: one concentrated municipality, one healthy one.
INSERT INTO organization (uid, label, category, area) VALUES
  ('T1', 'ΔΗΜΟΣ ΔΟΚΙΜΗΣ', 'MUNICIPALITY', 'West Attica'),
  ('T2', 'ΔΗΜΟΣ ΙΣΟΡΡΟΠΙΑΣ', 'MUNICIPALITY', 'North Athens');

-- T1: every third payment goes to one big supplier, plus 40 larger payments bunched into December.
INSERT INTO decision (ada, org_uid, type_id, issue_date, raw)
SELECT 'T1-' || g, 'T1', 'Β.2.2', make_date(2025, 1 + (g % 12), 10), '{}' FROM generate_series(1, 240) g;
INSERT INTO decision (ada, org_uid, type_id, issue_date, raw)
SELECT 'T1D-' || g, 'T1', 'Β.2.2', make_date(2025, 12, 15), '{}' FROM generate_series(1, 40) g;
INSERT INTO money_line (ada, org_uid, type_id, issue_date, payee_afm, payee_name, amount)
SELECT d.ada, 'T1', 'Β.2.2', d.issue_date,
       CASE WHEN d.n % 3 = 0 THEN '111111111' ELSE lpad((d.n % 40 + 200000000)::text, 9, '0') END,
       CASE WHEN d.n % 3 = 0 THEN 'ΜΕΓΑΛΗ ΑΕ' ELSE 'ΠΡΟΜΗΘΕΥΤΗΣ ' || (d.n % 40) END,
       CASE WHEN d.ada LIKE 'T1D-%' THEN 6000 WHEN d.n % 3 = 0 THEN 9000 ELSE 1000 END
FROM (SELECT ada, issue_date, row_number() OVER (ORDER BY ada) n FROM decision WHERE org_uid = 'T1') d;

-- T2: 600 equal payments spread over 150 suppliers and all twelve months.
INSERT INTO decision (ada, org_uid, type_id, issue_date, raw)
SELECT 'T2-' || g, 'T2', 'Β.2.2', make_date(2025, 1 + (g % 12), 5), '{}' FROM generate_series(1, 600) g;
INSERT INTO money_line (ada, org_uid, type_id, issue_date, payee_afm, payee_name, amount)
SELECT ada, 'T2', 'Β.2.2', issue_date, lpad((n % 150 + 300000000)::text, 9, '0'), 'ΣΥΝΕΡΓΑΤΗΣ', 500
FROM (SELECT ada, issue_date, row_number() OVER (ORDER BY ada) n FROM decision WHERE org_uid = 'T2') d;

-- Contract awards for T1: three to one contractor, one to another.
INSERT INTO decision (ada, org_uid, type_id, issue_date, raw) VALUES
  ('T1A-1', 'T1', 'Δ.1', '2025-03-01', '{}'), ('T1A-2', 'T1', 'Δ.1', '2025-05-01', '{}'),
  ('T1A-3', 'T1', 'Δ.1', '2025-07-01', '{}'), ('T1A-4', 'T1', 'Δ.1', '2025-09-01', '{}');
INSERT INTO money_line (ada, org_uid, type_id, issue_date, payee_afm, payee_name, amount) VALUES
  ('T1A-1', 'T1', 'Δ.1', '2025-03-01', '111111111', 'ΜΕΓΑΛΗ ΑΕ', 30000),
  ('T1A-2', 'T1', 'Δ.1', '2025-05-01', '111111111', 'ΜΕΓΑΛΗ ΑΕ', 30000),
  ('T1A-3', 'T1', 'Δ.1', '2025-07-01', '111111111', 'ΜΕΓΑΛΗ ΑΕ', 15000),
  ('T1A-4', 'T1', 'Δ.1', '2025-09-01', '333333333', 'ΑΛΛΗ ΕΠΕ', 25000);
