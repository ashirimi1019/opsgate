CREATE TABLE IF NOT EXISTS assistant_jobs (
    id bigserial PRIMARY KEY,
    job_type text NOT NULL,
    status text NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')),
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    locked_at timestamptz,
    last_error text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS approval_cards (
    id bigserial PRIMARY KEY,
    subject_table text NOT NULL,
    subject_id bigint NOT NULL,
    title text NOT NULL,
    body text NOT NULL DEFAULT '',
    status text NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    write_path write_path NOT NULL DEFAULT 'manual',
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS receipts (
    id bigserial PRIMARY KEY,
    subject_table text NOT NULL,
    subject_id bigint NOT NULL,
    action text NOT NULL,
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS decisions_audit (
    id bigserial PRIMARY KEY,
    subject_table text NOT NULL,
    subject_id bigint NOT NULL,
    decision text NOT NULL,
    actor text NOT NULL DEFAULT 'system',
    reason text NOT NULL DEFAULT '',
    write_path write_path NOT NULL DEFAULT 'system',
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION prevent_audit_mutation()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_TABLE_NAME = 'receipts' THEN
        RAISE EXCEPTION 'receipts are immutable';
    END IF;

    RAISE EXCEPTION '% records are immutable', TG_TABLE_NAME;
END;
$$;

DROP TRIGGER IF EXISTS receipts_immutable_guard ON receipts;
CREATE TRIGGER receipts_immutable_guard
BEFORE UPDATE OR DELETE ON receipts
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();

DROP TRIGGER IF EXISTS decisions_audit_immutable_guard ON decisions_audit;
CREATE TRIGGER decisions_audit_immutable_guard
BEFORE UPDATE OR DELETE ON decisions_audit
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_mutation();
