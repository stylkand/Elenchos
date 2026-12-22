-- Elenchos schema. Idempotent: safe to run on every ingest.

CREATE OR REPLACE FUNCTION fs_fold(t text) RETURNS text
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
  SELECT translate(lower(coalesce(t, '')), 'άέήίόύώϊϋΐΰς', 'αεηιουωιυιυσ')
$$;

-- Public bodies as listed on Diavgeia. Only municipalities are loaded for now.
CREATE TABLE IF NOT EXISTS organization (
  uid        text PRIMARY KEY,
  label      text NOT NULL,
  name_norm  text GENERATED ALWAYS AS (fs_fold(label)) STORED,
  category   text,
  vat        text,
  raw        jsonb NOT NULL DEFAULT '{}'::jsonb
);
-- Grouping used by the dashboard, e.g. Attica's regional units ("North Athens").
ALTER TABLE organization ADD COLUMN IF NOT EXISTS area text;

-- One row per published decision we downloaded.
CREATE TABLE IF NOT EXISTS decision (
  ada           text PRIMARY KEY,           -- Diavgeia's unique id (ΑΔΑ)
  org_uid       text NOT NULL REFERENCES organization(uid),
  type_id       text NOT NULL,
  issue_date    date NOT NULL,
  subject       text,
  document_url  text,
  status        text,
  amount_total  numeric(16, 2),             -- sum of extracted lines, for convenience
  raw           jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS decision_org_date_idx ON decision (org_uid, issue_date);
CREATE INDEX IF NOT EXISTS decision_type_idx ON decision (type_id);

-- Money lines extracted from a decision: who gets paid, how much.
-- A decision can pay several suppliers, so it can have several lines.
CREATE TABLE IF NOT EXISTS money_line (
  id          bigserial PRIMARY KEY,
  ada         text NOT NULL REFERENCES decision(ada) ON DELETE CASCADE,
  org_uid     text NOT NULL,
  type_id     text NOT NULL,
  issue_date  date NOT NULL,
  payee_afm   text,                          -- supplier tax id (ΑΦΜ), when published
  payee_name  text,
  amount      numeric(16, 2) NOT NULL CHECK (amount >= 0)
);
CREATE INDEX IF NOT EXISTS money_line_org_idx ON money_line (org_uid, type_id, issue_date);
CREATE INDEX IF NOT EXISTS money_line_afm_idx ON money_line (payee_afm);

-- How far each (organisation, decision type, year) has been downloaded, so reruns are incremental.
CREATE TABLE IF NOT EXISTS sync_state (
  org_uid     text NOT NULL,
  type_id     text NOT NULL,
  year        int  NOT NULL,
  synced_to   date NOT NULL,
  decisions   int  NOT NULL DEFAULT 0,
  updated_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (org_uid, type_id, year)
);

-- Simplified municipality borders (GeoJSON MultiPolygon in WGS84) for the map.
CREATE TABLE IF NOT EXISTS municipality_shape (
  org_uid      text PRIMARY KEY REFERENCES organization(uid) ON DELETE CASCADE,
  source_name  text,
  geojson      jsonb NOT NULL,
  updated_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ingest_run (
  id           serial PRIMARY KEY,
  started_at   timestamptz NOT NULL DEFAULT now(),
  finished_at  timestamptz,
  settings     jsonb,
  counts       jsonb
);
