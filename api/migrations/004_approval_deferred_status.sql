ALTER TABLE approval_cards
DROP CONSTRAINT IF EXISTS approval_cards_status_check;

ALTER TABLE approval_cards
ADD CONSTRAINT approval_cards_status_check
CHECK (status IN ('pending', 'approved', 'rejected', 'deferred', 'cancelled'));
