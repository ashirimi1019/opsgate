from __future__ import annotations

from api.app.db import get_connection, run_migrations


COMPANIES = ["Acme", "Globex", "Initech", "Umbrella", "Stark"]


def main() -> int:
    run_migrations()

    with get_connection() as conn:
        company_ids: dict[str, int] = {}
        for name in COMPANIES:
            company_ids[name] = conn.execute(
                """
                INSERT INTO companies (name, website, notes)
                VALUES (%s, %s, %s)
                ON CONFLICT (name) DO UPDATE
                SET website = EXCLUDED.website,
                    notes = EXCLUDED.notes,
                    updated_at = now()
                RETURNING id
                """,
                (name, f"https://{name.lower()}.example.com", "Seed company"),
            ).fetchone()["id"]

        for index, name in enumerate(COMPANIES, start=1):
            conn.execute(
                """
                INSERT INTO contacts (company_id, name, email, role)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (email) DO UPDATE
                SET company_id = EXCLUDED.company_id,
                    name = EXCLUDED.name,
                    role = EXCLUDED.role,
                    updated_at = now()
                """,
                (
                    company_ids[name],
                    f"Contact {name}",
                    f"contact-{name.lower()}@example.com",
                    "Operations",
                ),
            )

        transactions = [
            ("Acme", "INV-1001", 120000, "draft"),
            ("Globex", "INV-1002", 245000, "pending"),
            ("Initech", "INV-1003", 98000, "draft"),
            ("Umbrella", "WIRE-2001", 500000, "pending"),
            ("Stark", "WIRE-2002", 750000, "draft"),
        ]
        for company, reference, amount_cents, status in transactions:
            conn.execute(
                """
                INSERT INTO transactions (company_id, reference, amount_cents, currency, status, write_path)
                VALUES (%s, %s, %s, 'USD', %s, 'seed')
                ON CONFLICT (reference) DO UPDATE
                SET company_id = EXCLUDED.company_id,
                    amount_cents = EXCLUDED.amount_cents,
                    currency = EXCLUDED.currency,
                    write_path = EXCLUDED.write_path,
                    updated_at = now()
                """,
                (company_ids[company], reference, amount_cents, status),
            )

        for company in COMPANIES:
            conn.execute(
                """
                INSERT INTO tasks (company_id, title, status)
                SELECT %s, %s, 'open'
                WHERE NOT EXISTS (
                    SELECT 1 FROM tasks WHERE company_id = %s AND title = %s
                )
                """,
                (company_ids[company], f"Review {company} account", company_ids[company], f"Review {company} account"),
            )

        approval_cards = [
            ("companies", company_ids["Acme"], "Review Acme account", "Approve a seeded follow-up task after checking source rows."),
            ("transactions", 2, "Confirm Globex transaction", "Evidence packet proposes a status change and requires attestation."),
        ]
        for subject_table, subject_id, title, body in approval_cards:
            conn.execute(
                """
                INSERT INTO approval_cards (subject_table, subject_id, title, body, write_path)
                SELECT %s, %s, %s, %s, 'assistant'
                WHERE NOT EXISTS (
                    SELECT 1 FROM approval_cards WHERE subject_table = %s AND subject_id = %s AND title = %s
                )
                """,
                (subject_table, subject_id, title, body, subject_table, subject_id, title),
            )
            conn.execute(
                """
                UPDATE approval_cards
                SET status = 'pending', updated_at = now()
                WHERE subject_table = %s AND subject_id = %s AND title = %s
                """,
                (subject_table, subject_id, title),
            )

    print("Seed data loaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
