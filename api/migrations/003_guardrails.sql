CREATE TABLE IF NOT EXISTS decision_evidence (
    id bigserial PRIMARY KEY,
    subject_table text NOT NULL,
    subject_id bigint NOT NULL,
    source text NOT NULL,
    summary text NOT NULL,
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    consumed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS decision_evidence_subject_idx
ON decision_evidence (subject_table, subject_id, created_at DESC)
WHERE consumed_at IS NULL;

CREATE OR REPLACE FUNCTION require_fresh_transaction_evidence()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    evidence_id bigint;
BEGIN
    IF OLD.status IS NOT DISTINCT FROM NEW.status THEN
        RETURN NEW;
    END IF;

    SELECT id
    INTO evidence_id
    FROM decision_evidence
    WHERE subject_table = 'transactions'
      AND subject_id = NEW.id
      AND consumed_at IS NULL
      AND created_at >= now() - interval '5 minutes'
    ORDER BY created_at DESC, id DESC
    LIMIT 1
    FOR UPDATE;

    IF evidence_id IS NULL THEN
        RAISE EXCEPTION 'transaction status updates require fresh decision evidence';
    END IF;

    UPDATE decision_evidence
    SET consumed_at = now()
    WHERE id = evidence_id;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS transactions_evidence_before_status_mutation ON transactions;
CREATE TRIGGER transactions_evidence_before_status_mutation
BEFORE UPDATE ON transactions
FOR EACH ROW
EXECUTE FUNCTION require_fresh_transaction_evidence();

CREATE OR REPLACE FUNCTION approve_transaction_with_evidence(
    p_transaction_id bigint,
    p_source text,
    p_summary text
)
RETURNS transactions
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    updated_transaction transactions;
BEGIN
    INSERT INTO decision_evidence (subject_table, subject_id, source, summary)
    VALUES ('transactions', p_transaction_id, p_source, p_summary);

    UPDATE transactions
    SET status = 'approved',
        write_path = 'assistant',
        updated_at = now()
    WHERE id = p_transaction_id
    RETURNING * INTO updated_transaction;

    IF updated_transaction.id IS NULL THEN
        RAISE EXCEPTION 'transaction not found';
    END IF;

    INSERT INTO decisions_audit (subject_table, subject_id, decision, actor, reason, write_path)
    VALUES ('transactions', p_transaction_id, 'approved', 'assistant', p_summary, 'assistant');

    RETURN updated_transaction;
END;
$$;
