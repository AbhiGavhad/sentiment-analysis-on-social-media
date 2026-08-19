.PHONY: setup dev test e2e seed docker-up docker-down clean

setup:
	@chmod +x scripts/*.sh
	@./scripts/setup.sh

dev:
	@chmod +x scripts/start-dev.sh
	@./scripts/start-dev.sh

test:
	@cd backend && source venv/bin/activate && pip install -q -r requirements-dev.txt && pytest tests/ -v

e2e:
	@chmod +x scripts/e2e-test.sh
	@./scripts/e2e-test.sh

seed:
	@chmod +x scripts/seed-demo.sh
	@./scripts/seed-demo.sh

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

clean:
	rm -rf backend/venv backend/.pytest_cache backend/data/sentiment.db
	rm -rf frontend/node_modules frontend/dist
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
