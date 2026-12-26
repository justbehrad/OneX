.PHONY: up down backend-test frontend-dev seed

up:
	docker compose -f infra/docker-compose.yml up --build

down:
	docker compose -f infra/docker-compose.yml down

backend-test:
	cd backend && python manage.py test

frontend-dev:
	cd frontend && npm install && npm run dev

seed:
	docker compose -f infra/docker-compose.yml exec backend python manage.py seed_demo
