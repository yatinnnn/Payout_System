# Affiliate Sales & Payout Management Backend

A production-inspired backend for managing affiliate sales, advance payouts, reconciliation, wallet balances, and withdrawals. Built with **FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, Docker, and Pytest** using a clean layered architecture.

---

## Tech Stack

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic
- Docker & Docker Compose
- Pydantic
- Pytest
- Uvicorn

---

## Features

- User & Sale Management
- 10% Advance Payout Processing
- Admin Reconciliation
- Ledger-based Wallet
- Withdrawal Management (24-hour rule)
- REST APIs with Swagger
- Dockerized Setup
- Automated Testing

---

## API Workflow

```text
Create User
    │
Create Sale (Pending)
    │
Run Advance Payout Job
    │
Wallet Updated
    │
Admin Reconciliation
(Approve / Reject)
    │
Wallet Updated
    │
Create Withdrawal
    │
Mark Success / Failed
    │
View Withdrawal History
```

---

## Quick Start

### Clone Repository

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### Run with Docker (Recommended)

```bash
cp .env.example .env
docker compose up --build
```

Application URLs

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

Run tests

```bash
docker compose run --rm api pytest -v
```

---

## Local Setup

```bash
python -m venv .venv
```

Windows

```bash
.venv\Scripts\activate
```

Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Configure database

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/payouts
```

Run migrations

```bash
alembic upgrade head
```

Start server

```bash
uvicorn app.main:app --reload
```

Open Swagger

```
http://localhost:8000/docs
```

---

## Project Structure

```text
alembic/
app/
├── api/
├── core/
├── db/
├── models/
├── repositories/
├── schemas/
├── services/
├── main.py
│
tests/
docker-compose.yml
Dockerfile
README.md
```

---

## Domain Model

- **User** – Affiliate account.
- **Sale** – Tracks affiliate sales (`pending`, `approved`, `rejected`).
- **AdvancePayout** – Stores advance payouts with one record per sale.
- **Withdrawal** – Tracks withdrawal requests and payment status.
- **WalletLedger** – Append-only ledger used to calculate wallet balance.

---

## Database Highlights

- Indexed sales by status.
- Composite index on `(user_id, status)`.
- `UNIQUE(sale_id)` prevents duplicate advance payouts.
- Indexed withdrawals for the 24-hour validation.
- Indexed wallet ledger for efficient balance calculation.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/users` | Create user |
| GET | `/api/v1/users/{id}` | Get user |
| POST | `/api/v1/sales` | Create sale |
| GET | `/api/v1/sales` | List sales |
| POST | `/api/v1/advance-payouts/run` | Run advance payout job |
| POST | `/api/v1/admin/reconcile` | Reconcile sales |
| GET | `/api/v1/users/{id}/balance` | Get wallet balance |
| POST | `/api/v1/withdrawals` | Create withdrawal |
| POST | `/api/v1/withdrawals/{id}/mark-success` | Mark successful |
| POST | `/api/v1/withdrawals/{id}/mark-failed` | Mark failed and refund |
| GET | `/api/v1/users/{id}/withdrawals` | Withdrawal history |
| GET | `/health` | Health check |

---

## Key Design Decisions

- Money stored as integer (minor units) to avoid floating-point precision errors.
- Ledger-based wallet ensures auditability and consistency.
- `UNIQUE(sale_id)` guarantees idempotent advance payouts.
- Transaction-safe reconciliation prevents inconsistent state.
- Service layer enforces the 24-hour withdrawal rule.
- Docker provides a consistent development environment.

---

## Edge Cases Covered

- Duplicate advance payout requests
- Concurrent payout jobs
- Duplicate reconciliation
- Withdrawal exceeding available balance
- Second withdrawal within 24 hours
- Failed withdrawal refund
- Retry-safe state transitions

---

## Testing

Run all tests:

```bash
pytest -v
```

Test coverage includes:

- Advance payout idempotency
- Reconciliation flow
- Withdrawal validation
- Failed withdrawal refund
- Edge cases

---

## Production Improvements

- JWT Authentication
- Role-Based Access Control (RBAC)
- Celery + Redis for background jobs
- Outbox Pattern
- OpenTelemetry
- CI/CD Pipeline

---

## Assignment Coverage

✅ Sale Management

✅ Advance Payout

✅ Admin Reconciliation

✅ Wallet Ledger

✅ Withdrawal Management

✅ Edge Case Handling

✅ Docker Support

✅ Swagger Documentation

✅ Automated Tests
