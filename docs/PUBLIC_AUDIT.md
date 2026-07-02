# Public Audit Checklist

Run this before changing repository visibility.

## Automated Checks

```bash
python scripts/check_sanitize.py
pytest -q -rs
git log --format="%ae" | sort -u
```

Expected:

- Sanitization gate passes.
- Tests pass.
- Only Ashir's personal GitHub noreply email appears in git authorship.

## Manual Review

- `.env.example`, if added later, contains no real hostnames or credentials.
- Public files contain no real customer, employer, or private project names.
- Public files contain no internal filesystem paths.
- Public files contain no private doctrine language.
- Screenshots, GIFs, and videos use only seeded fake data.
- Docs avoid exact internal tool counts, private deployment URLs, and private CI identity.

## Visibility Gate

Only after the automated checks and manual review pass:

```bash
gh repo edit ashirimi1019/opsgate --visibility public --accept-visibility-change-consequences
```
