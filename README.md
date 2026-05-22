# Photo Classification Platform

**Repository:** https://github.com/seetsch/PhotoClassification

A cloud-deployable, web-based platform built as **two Python microservices** (auth + submissions), a React frontend, Docker Compose for local runs, Kubernetes manifests, and GitHub Actions CI/CD.

## Architecture overview

| Component | Role | Port (local) |
|-----------|------|----------------|
| **auth-service** | Registration, login, JWT, admin seed | 8001 |
| **submission-service** | Photo upload, metadata, classification, admin API | 8002 |
| **frontend** | User + admin UI | 3000 |
| **postgres-auth** | Auth DB (isolated) | internal |
| **postgres-submission** | Submissions DB (isolated) | internal |
| **MinIO** | S3-compatible photo storage | 9000 / console 9001 |

Open [`docs/architecture.drawio`](docs/architecture.drawio) in [draw.io](https://app.diagrams.net/) for the block diagram.

## Quick start (Docker)

```bash
cp .env.example .env
# Edit JWT_SECRET and ADMIN_PASSWORD before production use
make up
```

| URL | Description |
|-----|-------------|
| http://localhost:3000 | Web UI |
| http://localhost:8001/docs | Auth Swagger |
| http://localhost:8002/docs | Submission Swagger |
| http://localhost:9001 | MinIO console (`minioadmin` / `minioadmin`) |

**Default admin** (from `.env`): `admin@example.com` / value of `ADMIN_PASSWORD`.

## User journey

1. **Register / login** at `/auth`.
2. **Submit profile** at `/submit`: photo + name, age, place of living, gender, country of origin, optional description.
3. Receive **classification** (`label`, `confidence`, `details`) stored with the record.
4. View your submissions on the home page.

## Admin panel

1. Sign in as admin.
2. Open **Admin** — filter by age range, gender, place of living (partial), country (partial).
3. View metadata, photo link, classification, timestamps.

## API endpoints

### Auth service (`/api/v1/auth`)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/register` | — | Create user |
| POST | `/login` | — | JWT access token |
| GET | `/me` | Bearer | Current user |

### Submission service

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/v1/submissions` | User | Multipart submit + classify |
| GET | `/api/v1/submissions/me` | User | Own submissions |
| GET | `/api/v1/admin/submissions` | Admin | Filtered list |
| GET | `/api/v1/admin/submissions/{id}` | Admin | Single record |
| GET | `/api/v1/safety/config` | — | Active safety limits |

Interactive docs: **Swagger UI** at `/docs` on each service.

## Safety rules

Configurable via environment variables (see [docs/SAFETY_RULES.md](docs/SAFETY_RULES.md)):

- **Rate limit** (`SAFETY_RATE_LIMIT`) — SlowAPI on submission POST
- **Max photo size** (`SAFETY_MAX_PHOTO_BYTES`)
- **MIME allowlist** (`SAFETY_ALLOWED_MIME_TYPES`)
- **Daily cap per user** (`SAFETY_MAX_SUBMISSIONS_PER_DAY`)
- **Age bounds** (`SAFETY_MIN_AGE`, `SAFETY_MAX_AGE`)
- **Description length** (`SAFETY_MAX_DESCRIPTION_LENGTH`)

Public endpoint: `GET /api/v1/safety/config`.

## Database choices

PostgreSQL 16 per service (database-per-service pattern). Rationale and indexing: [docs/DATABASE.md](docs/DATABASE.md).

## Security

- **bcrypt** password hashing
- **JWT** (HS256) with shared `JWT_SECRET` for submission-service validation
- **Role-based** admin routes (`role=admin`)
- **CORS** restricted via `CORS_ORIGINS`
- **Secrets** via env / K8s Secrets (never commit `.env`)

## Kubernetes

Manifests under `k8s/`. Strategy, scaling, secrets, observability: [docs/KUBERNETES.md](docs/KUBERNETES.md).

## CI/CD

GitHub Actions workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

1. Ruff lint + pytest per Python service
2. Build & push images to `ghcr.io` (on `main`)
3. Deploy to cluster when `KUBE_CONFIG` secret is set

## Local development (without Docker)

```bash
# Auth
cd services/auth-service && pip install -r requirements.txt
export AUTH_DATABASE_URL=postgresql+asyncpg://auth:auth_secret@localhost:5432/auth_db
alembic upgrade head && uvicorn app.main:app --reload --port 8001

# Submission (requires MinIO + Postgres)
cd services/submission-service && pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002

# Frontend
cd services/frontend && npm install && npm run dev
```

## Project layout

```
├── docker-compose.yml
├── .env.example
├── k8s/
├── docs/
├── services/
│   ├── auth-service/
│   ├── submission-service/
│   └── frontend/
└── .github/workflows/ci.yml
```

## License

MIT — use freely for coursework or demos.
