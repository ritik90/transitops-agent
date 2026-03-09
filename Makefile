run-api:
	uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

up:
	docker compose -f docker/docker-compose.yml up -d

down:
	docker compose -f docker/docker-compose.yml down