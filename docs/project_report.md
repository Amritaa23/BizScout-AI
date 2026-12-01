# BizScout AI: CIA-3 Project Report

**Project:** BizScout AI, an AI-powered B2B opportunity discovery platform
**Student:** Amritaa R L, B.Tech, SVYASA University
**Stack:** React + Vite + Tailwind (frontend), FastAPI + SQLAlchemy + SQLite (backend), scikit-learn (AI engine)

## 1. Problem statement

Small and medium businesses find partners, suppliers and customers through personal networks and keyword search. Directories list businesses but do not say *which* ones fit and *why*. BizScout AI ranks potential partners for a given business and explains each recommendation, so owners can act on it.

## 2. Objectives

1. Let businesses register a profile describing what they offer, what they need and their partnership requirements.
2. Discover and rank complementary businesses using NLP and business-relationship logic.
3. Make every score explainable: factor scores, reasons, gaps and next actions.
4. Support the full workflow: save opportunities, send inquiries, respond to inquiries.
5. Give administrators control of the directory, including validated CSV bulk upload and analytics.

## 3. System architecture

Separate single-page frontend and REST backend.

```
React SPA (Vite)  --Axios/JSON + JWT-->  FastAPI  -->  SQLAlchemy  -->  SQLite
                                           |
                                           +--> AI engine (TF-IDF, cosine, weighted scoring)
```

- **Frontend:** React Router with role-based protected routes; `AuthContext` stores the JWT; Axios interceptors attach the token and handle 401; Recharts for dashboards.
- **Backend layers:** routes (HTTP) -> services (business logic, CSV import, discovery) -> models (ORM) with Pydantic schemas for validation.
- **Security:** bcrypt password hashing, JWT (HS256, expiring), role checks via FastAPI dependencies (`require_admin`, `require_business_owner`), CORS allow-list, input validation and upload limits (5 MB, 5000 rows, .csv only).

## 4. Database design

| Table | Key columns |
|---|---|
| users | id, full_name, email (unique), hashed_password, role (business/admin), is_active |
| businesses | id, owner_id (FK users, nullable), name, industry, description, products_offered, services_offered, needs, requirements, city, state, country, business_size, years_operating, annual_revenue_lakhs, contact fields, is_active |
| saved_opportunities | id, user_id, business_id, match_score, notes; unique (user, business) |
| inquiries | id, sender_business_id, receiver_business_id, subject, message, match_score, status (pending/accepted/declined/completed), response_note |

Directory businesses added by admin or CSV have no owner; registered businesses are linked to their user.

## 5. AI matching engine

### 5.1 Text processing
A custom analyser lower-cases text, removes stop-words, stems plurals and suffixes, and maps domain vocabulary to canonical concepts (for example *cartons, boxes, pouches, corrugated* all become `packaging`). Unigrams and bigrams feed a `TfidfVectorizer` (sublinear TF, L2 norm) fitted over every business's offerings, needs, requirements and profile text.

### 5.2 Weighted factors

| Factor | Weight |
|---|---|
| Product / service compatibility | 35% |
| Industry compatibility | 25% |
| Location compatibility | 15% |
| Requirements compatibility | 15% |
| Business compatibility | 10% |

`Match % = sum(weight x factor score)`; each factor is 0-100 and its weighted contribution is reported.

**Product/service (complementary logic).** Cosine similarity between A's *needs* and B's *offerings* (forward) and B's *needs* and A's *offerings* (reverse), each mapped through `1 - exp(-6 x cos)` because raw cosine on short texts is small. Score = 0.7 x max + 0.3 x min, so a strong one-way supplier/customer link counts, and a mutual link counts more. Similar *offerings* are deliberately not rewarded: those are competitors.

**Industry.** A value-chain map of industry pairs (agriculture-food, food-packaging, packaging-printing, textiles-apparel, software-healthcare, ...). Complementary = 100, horizontal service industries (IT, marketing, finance, logistics) = 60, same industry = 50, unrelated = 15.

**Location.** Same city 100, same state 75, same country 50, otherwise 20.

**Requirements.** Verifiable clauses are parsed and checked against the other business: minimum years operating, required location, preferred size. Remaining free text is compared with the candidate's profile by TF-IDF. Failed checks become named gaps. If neither side states requirements the score is a neutral 70.

**Business.** 50% size proximity, 25% years-operating ratio, 25% revenue ratio.

### 5.3 Explanations
For each pair the engine reports the strongest shared terms behind the product match, the industry relationship, location relationship, a relationship type (mutual partner, potential supplier, potential customer, strategic partner, peer, exploratory), potential compatibility gaps (weak fit, competition, distance, unmet requirements, scale mismatch) and recommended next actions that depend on the score tier and the gaps.

## 6. Features implemented

Fifteen pages: Landing, Login, Registration (two-step), Dashboard (score distribution, industry mix and factor radar charts), Business Profile, Edit Profile, Discover (search, filters, pagination), AI Matches (ranked, minimum-score slider), Opportunity Details (factor bars, reasons, gaps, actions, save, send inquiry), Saved, Inquiries (accept, decline, complete), Admin Overview, Admin Business Management (add, edit, delete, search), Admin CSV Upload (row-level error report), Admin Analytics. All views read from live API responses; no values are hard-coded.

## 7. Testing

26 automated tests (pytest, isolated database), all passing:
- **Engine unit tests:** weights equal the specification and sum to 1; synonym-to-concept mapping; industry relationships; complementary ranks above competitor and unrelated; scores bounded and contributions sum to the total; location scoring; requirement checks produce gaps; explanations present; empty-profile robustness.
- **API tests:** registration, login, duplicate email, weak password, token-protected routes, role-based access (business vs admin), profile update and validation, listing and filters, ranked discovery, filters and detail, save/unsave, inquiry lifecycle and permission rules, dashboard data, admin CRUD, CSV validation (missing name, bad size, bad years, bad email, duplicate in file, duplicate in database, wrong columns, wrong extension, empty file), analytics.

A bug found by testing: the engine crashed when every profile contained only stop-words (empty TF-IDF vocabulary). It was fixed by guaranteeing a non-empty vocabulary. A manual smoke test found the requirements factor returned 40% for every candidate because free-text similarity was being applied to structured clauses like "minimum 3 years"; the scorer now verifies those clauses directly.

End-to-end browser testing (headless Chrome driving the running app) covered login, route protection, all pages, saving, sending an inquiry, CSV upload with invalid rows, and a mobile viewport, with no JavaScript errors or failed API calls.

## 8. Limitations and future work

- TF-IDF relies on vocabulary overlap; sentence embeddings would capture semantic similarity beyond the built-in concept lexicon.
- The industry complement map is hand-curated; it could be learned from transaction data.
- SQLite suits a single-server demo; PostgreSQL and Alembic migrations are the next step for production.
- Inquiries are in-app records; email notifications and a messaging thread are not included.
- Matching is recomputed per request, which is fast for hundreds of businesses; caching or a precomputed index would be needed at larger scale.

## 9. Conclusion

BizScout AI delivers a complete, working B2B discovery application whose recommendations are transparent: every percentage can be traced to five weighted factors, concrete reasons, flagged gaps and recommended next actions.
