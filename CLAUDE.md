CLAUDE.md

Guidance for Claude Code when working in this repository.

Project

Clothing & footwear e-commerce store. Portfolio project — code quality and UX matter as much as feature count. No real payment gateway: checkout uses a simulated payment step that mimics a real gateway flow (payment intent → processing → paid/failed).

Stack

Backend (/backend)

Python 3.12, FastAPI, Pydantic v2
SQLAlchemy 2.0 (async, Mapped[] typing style) + Alembic
PostgreSQL
Auth: JWT in httpOnly cookies (access + refresh), passlib/bcrypt
Tests: pytest + httpx AsyncClient

Frontend (/frontend)

React 18 + Vite, plain JavaScript — no TypeScript
React Router, TanStack Query for server state, Zustand for cart
Tailwind CSS
No component library unless asked
Layout
backend/
  app/
    api/v1/          # routers, one file per resource
    models/          # SQLAlchemy models
    schemas/         # Pydantic schemas
    services/        # business logic — routers stay thin
    core/            # config, security, db session
    main.py
  alembic/
  tests/
  scripts/seed.py
frontend/
  src/
    api/             # fetch wrappers, one file per resource
    components/      # reusable, dumb
    features/        # cart/, catalog/, auth/, checkout/, admin/
    pages/
    store/
Rules
One task = one feature = one commit. Do not touch files outside the scope of the current task.
Plan first. Before writing code, list the files you will create or change and the approach. Wait for approval.
Never run alembic upgrade, drop tables, or edit existing migrations without asking. New migrations are fine to generate, not to apply.
Business logic lives in services/. Routers only validate, call a service, and return a schema.
Prices are stored as integers in cents (price_cents), never floats.
Order line items snapshot the product name, size, and price at purchase time — orders must not change when a product is edited later.
Stock is tracked per variant (size + color), not per product.
Every new endpoint gets at least one pytest test (happy path + one auth or validation failure).
Every list endpoint is paginated. No unbounded queries.
Frontend: every data-fetching view handles loading, empty, and error states. No blank screens.
Do not add new dependencies without asking first.
Do not write comments that restate the code. Comment only non-obvious decisions.
Conventions
Snake_case in Python, camelCase in JS, kebab-case for routes and slugs.
API is versioned under /api/v1.
Env vars via pydantic-settings; never hardcode secrets or URLs.
Money in responses: price_cents (int) + currency (ISO code). Formatting is the frontend's job.
Commands
bash
# backend
uvicorn app.main:app --reload
alembic revision --autogenerate -m "msg"
pytest -q
python scripts/seed.py

# frontend
npm run dev
npm run build
Out of scope

Multi-vendor, real payments, i18n, live chat, recommendation engine, server-side rendering. Do not suggest or scaffold these.
