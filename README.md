# Wiremit Transfers Service

This repository contains a remittance transfer service built with Python, FastAPI, SQLAlchemy, and SQLite for the Wiremit Graduate Trainee (Engineering) take-home practical. It supports creating transfers with exact fee calculations, retrieving transfer details and customer transfer history, cancelling pending transfers, viewing API endpoints via Swagger UI (`/docs`), and interacting with a browser interface served at `/ui`.

## Where I Focused and Why

Following the brief's guidance to attempt every part at a basic level while putting stronger focus where I am strongest, I concentrated primarily on backend business rules and validation, database schema and SQL queries, and a practical web UI backed by the API. On the backend, transfer amounts are validated between `$10.00` and `$1,000.00` using `Decimal` arithmetic rather than floating-point numbers, applying a `3%` fee with a `$2.00` minimum (`total = amount + fee`) and enforcing `PENDING` to `CANCELLED` state transitions (returning a conflict error when a transfer is not `PENDING`). In the database layer, `schema.sql` defines the relational tables and seed data alongside analytical queries in `queries.sql`, while `app/static/index.html` provides a clean interface for creating transfers, looking up history, cancelling pending transfers, and inspecting seeded data.

## How to Start the Service

Create and activate a virtual environment, install the dependencies from `requirements.txt`, and start the FastAPI server using Uvicorn or the helper script:

~~~powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
~~~

You can also start the server directly with `.\run.ps1`. Once running, the service is available at:
- **Web UI:** `http://127.0.0.1:8000/ui`
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

Copy `.env.example` to `.env` for local environment configuration, and keep real passwords, API keys, and sensitive data out of version control.

## How to Run the Tests

With your virtual environment active, run the automated test suite with `pytest`:

~~~powershell
pytest
~~~

Tests are also configured to run automatically on pushes via GitHub Actions under `.github/workflows`.

## Assumptions, Docker Setup, and What Was Not Finished

To address the containerization and CI requirements in Task 4, I included a `Dockerfile`, `docker-compose.yml`, `.env.example`, and a GitHub Actions workflow. However, Docker is not installed on this local machine, so `docker compose` was not executed here; instead, I ran and verified the application locally using Python, Uvicorn, and `pytest` so my time went toward delivering a working, testable service within the assessment timebox rather than getting stuck on workstation container setup. For local execution, SQLite (`wiremit.db`) is used directly rather than a separate containerized database service, and external payment gateway integrations and user authentication were treated as out of scope for this practical.

Official documentation and AI assistance were used to help scaffold code, check syntax, and iterate efficiently, and I have reviewed and tested the implementation so I can explain how the system works.

## What I Would Do Next

1. Run and verify the full `docker compose` stack (including a containerized database service and schema/seed initialization) in a Docker-enabled environment.
2. Expand automated test coverage across all API endpoints, validation edge cases, and error states in both local `pytest` runs and CI.
3. Add pagination, richer transfer status history, and further UI polish to `/ui`.
