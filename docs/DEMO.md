# Demo Script

Target length: 30 seconds.

1. Run `docker compose up -d db api ui`.
2. Run `docker compose run --rm api python seed/seed.py`.
3. Open `http://localhost:3000`.
4. Select `Review Acme account` from the approval queue.
5. Show the evidence JSON and pending status.
6. Click `Approve`.
7. Show the returned receipt ID.
8. In chat, run `Give me a company brief`.
9. Show the visible tool-run message and AI online/offline banner.

Record only seeded data in a clean browser profile.
