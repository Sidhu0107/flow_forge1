.PHONY: dev test lint db dashboard docker-up docker-down clean

dev:
	uvicorn api.server:app --reload --port 8000

test:
	pytest tests/ -q --tb=short --cov=flowforge --cov=agents --cov=graph --cov=api --cov=integrations --cov=storage --cov-minimum=55

lint:
	ruff check .
	mypy --strict .

db:
	alembic upgrade head

dashboard:
	cd dashboard && npm install && npm run dev

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

clean:
	rm -rf flowforge_checkpoints.db __pycache__ */__pycache__ */*/__pycache__