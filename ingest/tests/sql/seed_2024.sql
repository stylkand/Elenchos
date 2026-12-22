-- A previous year for T1 so history and year-over-year change can be checked.
INSERT INTO decision (ada, org_uid, type_id, issue_date, raw)
SELECT 'T1P-' || g, 'T1', 'Β.2.2', make_date(2024, 1 + (g % 12), 10), '{}' FROM generate_series(1, 120) g;
INSERT INTO money_line (ada, org_uid, type_id, issue_date, payee_afm, payee_name, amount)
SELECT ada, 'T1', 'Β.2.2', issue_date, lpad((n % 60 + 500000000)::text, 9, '0'), 'ΠΑΛΙΟΣ ΠΡΟΜΗΘΕΥΤΗΣ', 800
FROM (SELECT ada, issue_date, row_number() OVER (ORDER BY ada) n FROM decision WHERE ada LIKE 'T1P-%') d;
