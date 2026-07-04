.PHONY: up down migrate seed demo test sanitize hooks

hooks:
	cp scripts/hooks/pre-commit .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit
	@echo "pre-commit sanitize gate installed"

up:
	docker compose up -d db api ui

down:
	docker compose down

migrate:
	docker compose run --rm api python -m api.app.db migrate

seed:
	docker compose run --rm api python seed/seed.py

demo:
	python scripts/check_sanitize.py
	docker compose ps
	@echo "Open http://localhost:3000 and follow docs/DEMO.md"

test:
	docker compose up -d db
	docker compose exec -T db sh -c 'createdb -U opsgate opsgate_test || true'
	docker compose run --rm api pytest api/tests/test_guardrails.py -q

sanitize:
	python scripts/check_sanitize.py
