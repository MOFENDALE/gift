BEGIN;
CREATE SCHEMA IF NOT EXISTS baifu;
REVOKE ALL ON SCHEMA baifu FROM PUBLIC;
CREATE TABLE IF NOT EXISTS baifu.yards(
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), owner text UNIQUE NOT NULL,
 name text NOT NULL DEFAULT '', revision bigint NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS baifu.gifts(
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), seq bigint GENERATED ALWAYS AS IDENTITY,
 yard uuid NOT NULL REFERENCES baifu.yards(id), sender text NOT NULL,
 ticket text NOT NULL, body jsonb, received timestamptz NOT NULL DEFAULT now(),
 status text NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','pass','rejected','removed')),
 slot smallint CHECK(slot BETWEEN 0 AND 49), opened boolean NOT NULL DEFAULT false,
 trace text UNIQUE, lease uuid, expires timestamptz, proof text,
 UNIQUE (yard,sender,ticket), UNIQUE(yard,slot) DEFERRABLE INITIALLY DEFERRED
);
CREATE INDEX IF NOT EXISTS album ON baifu.gifts(yard,seq) WHERE status='pass';
CREATE TABLE IF NOT EXISTS baifu.reports(
 gift uuid REFERENCES baifu.gifts(id), reporter text, filed timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(gift,reporter)
);
REVOKE ALL ON ALL TABLES IN SCHEMA baifu FROM PUBLIC;
DO $$
DECLARE t text;
BEGIN
 FOREACH t IN ARRAY ARRAY['yards','gifts','reports'] LOOP
  EXECUTE format('ALTER TABLE baifu.%I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('DROP POLICY IF EXISTS backend ON baifu.%I',t);
  EXECUTE format('CREATE POLICY backend ON baifu.%I TO baifu_service USING (true) WITH CHECK (true)',t);
 END LOOP;
END $$;
GRANT USAGE ON SCHEMA baifu TO baifu_service;
GRANT SELECT,INSERT,UPDATE ON baifu.yards,baifu.gifts TO baifu_service;
GRANT SELECT,INSERT ON baifu.reports TO baifu_service;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA baifu TO baifu_service;
COMMIT;
