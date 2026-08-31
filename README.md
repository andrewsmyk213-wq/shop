# Shop

A full-stack clothing & footwear e-commerce store — browsing, cart, checkout, order history, and an admin panel for managing catalog and orders. Portfolio project; there is no real payment gateway, checkout runs a simulated payment flow (payment intent → processing → paid/failed) that mirrors how a real one behaves.

**Live demo:** https://frontend-umber-one-65.vercel.app

**Production API:** https://shop-backend-kappa-lac.vercel.app

## Screenshots

| Catalog | Product | Checkout | Admin |
|---|---|---|---|
| _placeholder_ | _placeholder_ | _placeholder_ | _placeholder_ |

## Tech stack

**Backend** — Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Alembic, PostgreSQL, JWT auth in httpOnly cookies, pytest + httpx

**Frontend** — React 18 + Vite (JavaScript, no TypeScript), React Router, TanStack Query, Zustand, Tailwind CSS

**Infra** — Vercel (frontend and FastAPI backend), Neon (Postgres)

## Features

- Catalog browsing with categories, product detail pages, per-variant (size + color) stock
- Cart with quantity management
- Auth: register/login/logout with JWT access + refresh tokens in httpOnly cookies
- Checkout: address selection, simulated payment (payment intent → processing → paid/failed)
- Order history with line-item snapshots (name/size/price frozen at purchase time)
- Admin panel: manage products, categories, and orders

## Demo credentials

```
email:    demo@demo.com
password: demo1234
```

## Test card numbers

Checkout payment is simulated — no real card is charged. The outcome is determined by the card number's last 4 digits:

| Card number | Result |
|---|---|
| `4242 4242 4242 4242` | Payment succeeds |
| `4242 4242 4242 0002` | Payment declined |

Any other field (expiry, CVC, name) just needs to pass basic format validation.

## Local setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # adjust DATABASE_URL if needed
alembic upgrade head
python scripts/seed.py
uvicorn app.main:app --reload
```

API runs at `http://localhost:8000`, docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App runs at `http://localhost:5173` and proxies `/api` to the backend.

### Tests

```bash
cd backend
pytest -q
```
