.PHONY: up down build test lint logs

up:
	cp -n .env.example .env 2>/dev/null || true
	docker compose up --build -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

test:
	cd services/auth-service && pytest -q
	cd services/submission-service && pytest -q

lint:
	cd services/auth-service && ruff check app tests
	cd services/submission-service && ruff check app tests
