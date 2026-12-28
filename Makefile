.PHONY: install dev-backend dev-frontend build-frontend seed test

PYTHON ?= .venv/Scripts/python.exe

install:
	$(PYTHON) -m pip install -r backend/requirements.txt -r ml/requirements.txt
	cd frontend && npm install

seed:
	$(PYTHON) scripts/seed_demo_analyses.py

dev-backend:
	cd backend && ../$(PYTHON) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

build-frontend:
	cd frontend && npm run build

test:
	$(PYTHON) -m unittest discover -s ml/tests -v
	$(PYTHON) -m unittest discover -s backend/tests -v
