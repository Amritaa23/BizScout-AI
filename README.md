# BizScout AI

Full-stack B2B opportunity discovery platform with an explainable AI matching engine.

- **Frontend:** React 18, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide React
- **Backend:** Python 3.13, FastAPI, SQLAlchemy, SQLite, Pydantic, JWT, bcrypt
- **AI engine:** scikit-learn TF-IDF + cosine similarity, pandas, NumPy, weighted explainable scoring

## Matching algorithm

| Factor | Weight | How it is scored |
|---|---|---|
| Product / service compatibility | 35% | TF-IDF cosine: my *needs* vs their *offerings*, and theirs vs mine (domain-normalised vocabulary) |
| Industry compatibility | 25% | Value-chain complement map (packaging <-> food = 100, same industry = 50 ...) |
| Location compatibility | 15% | Same city 100, same state 75, same country 50, otherwise 20 |
| Requirements compatibility | 15% | Concrete requirements (min years, location, size) verified; free text compared with TF-IDF |
| Business compatibility | 10% | Size, years operating and revenue proximity |

Each result returns the match %, five factor scores with weighted contributions, explanations, compatibility gaps, a relationship type and recommended next actions.

## Prerequisites

- Python 3.13, Node.js 18+ (tested with 22), npm

## Backend setup (port 8000)

**Windows CMD**
```bat
cd BizScout-AI\backend
py -3.13 -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

**Windows PowerShell**
```powershell
cd BizScout-AI\backend
py -3.13 -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```
If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

The database (`bizscout.db`) is created and seeded automatically on first start: the admin account, 38 sample businesses from `dataset/sample_businesses.csv`, and a demo business user.

- API docs (Swagger): http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Frontend setup (port 5173)

Open a **second** terminal.

**Windows CMD**
```bat
cd BizScout-AI\frontend
npm install
npm run dev
```

**Windows PowerShell**
```powershell
cd BizScout-AI\frontend
npm install
npm run dev
```

Open http://localhost:5173. In development Vite proxies `/api` to the backend, so no extra configuration is needed. For a production build set `VITE_API_URL` (see `frontend/.env.example`) and run `npm run build`.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Business | demo@bizscout.ai | Demo@12345 |
| Admin | admin@bizscout.ai | Admin@12345 |

Change the admin credentials in `backend/.env` before any real deployment, and set a strong `SECRET_KEY`.

## Running the tests

**CMD**
```bat
cd BizScout-AI\backend
venv\Scripts\activate.bat
python -m pytest -v
```
**PowerShell**
```powershell
cd BizScout-AI\backend
venv\Scripts\Activate.ps1
python -m pytest -v
```
26 tests: engine unit tests (`tests/test_engine.py`) and API tests (`tests/test_api.py`) covering auth, role-based access, business CRUD, AI discovery, saved items, inquiry lifecycle, admin CRUD, CSV validation and analytics. Tests use an isolated temporary database.

## Pages

Landing, Login, Business Registration, Dashboard, Business Profile, Edit Profile, Discover, AI Matches, Opportunity Details, Saved, Inquiries, Account, and for admins: Overview, Business Management, CSV Upload, Analytics. Business users cannot open admin pages and vice versa.

## API summary

All routes are under `/api`. Authenticate with `Authorization: Bearer <token>`.

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/token` (Swagger form) |
| User | `GET/PUT /users/me` |
| Business | `GET /businesses` (search, industry, city, size, page), `GET /businesses/{id}`, `GET/POST/PUT /businesses/me`, `GET /businesses/meta/filters` |
| AI | `GET /opportunities` (min_score, industry, city, q, sort, limit), `GET /opportunities/{business_id}` |
| Saved | `GET/POST /saved`, `DELETE /saved/{business_id}` |
| Inquiries | `POST /inquiries`, `GET /inquiries?box=sent|received&status=`, `PATCH /inquiries/{id}/status` |
| Dashboard | `GET /dashboard` |
| Admin | `GET/POST /admin/businesses`, `PUT/DELETE /admin/businesses/{id}`, `POST /admin/businesses/upload`, `GET /admin/stats`, `GET /admin/analytics` |

Full request/response schemas are in the interactive docs at `/docs`.

## CSV format

Required columns: `name`, `industry`. Optional: `description, products_offered, services_offered, needs, requirements, city, state, country, business_size, years_operating, annual_revenue_lakhs, website, contact_email, contact_phone`. Invalid rows (missing name, bad size, non-numeric years, bad email, duplicates) are skipped and returned with the CSV row number and reasons; valid rows are imported.

## Project structure

```
BizScout-AI/
  frontend/   React app (components, pages, layouts, services, context, hooks)
  backend/    FastAPI app (models, schemas, routes, services, ai, utils) + tests
  dataset/    sample_businesses.csv
  docs/       project_report.md
  screenshots/
```
