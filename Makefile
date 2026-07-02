.PHONY: up down migrate seed test sanitize

up:
	docker compose up -d db api

down:
	docker compose down

migrate:
	docker compose run --rm api python -m api.app.db migrate

seed:
	docker compose run --rm api python seed/seed.py

test:
	docker compose up -d db
	docker compose exec -T db sh -c 'createdb -U opsgate opsgate_test || true'
	docker compose run --rm api pytest api/tests/test_guardrails.py -q

sanitize:
	python scripts/check_sanitize.py
