# Demo Script

Target length: 30 seconds.

Recorded artifact: `docs/assets/opsgate-demo.gif`.

1. Run `docker compose up -d db api ui`.
2. Run `make seed`.
3. Run `make demo`.
4. Open `http://localhost:3000`.
5. Select `Review Acme account` from the approval queue.
6. Show the evidence JSON and pending status.
7. Click `Approve`.
8. Show the returned receipt ID.
9. In chat, run `Give me a company brief`.
10. Show the visible tool-run message and AI online/offline banner.

Record only seeded data in a clean browser profile.

If `make` is unavailable, run `docker compose run --rm api python seed/seed.py`,
`python scripts/check_sanitize.py`, and `docker compose ps` instead.
