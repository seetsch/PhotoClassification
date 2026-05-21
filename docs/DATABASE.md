# Database design

## Choice: PostgreSQL 16 (per microservice)

| Service | Database | Rationale |
|---------|----------|-----------|
| auth-service | `auth_db` | ACID users, unique email, small schema |
| submission-service | `submission_db` | Relational filters (age, gender, location), JSON details |

**Why not one shared DB?** Database-per-service keeps boundaries clear for independent deploy, scale, and schema migrations.

**Why PostgreSQL?**

- Native JSON for classification `details`
- Strong indexing for admin filters
- Mature async drivers (`asyncpg` + SQLAlchemy 2)
- Standard on Kubernetes (CloudNativePG, RDS, etc.)

## Schema

### `users` (auth-service)

| Column | Type | Notes |
|--------|------|-------|
| id | serial PK | |
| email | varchar(255) unique | `ix_users_email` |
| hashed_password | varchar(255) | bcrypt |
| role | varchar(32) | `user` or `admin`, indexed |
| is_active | boolean | |
| created_at | timestamptz | |

### `submissions` (submission-service)

| Column | Type | Notes |
|--------|------|-------|
| id | serial PK | |
| user_id | int | indexed |
| user_email | varchar | denormalized for admin display |
| name, age, place_of_living, gender, country_of_origin | | filter columns indexed |
| description | text nullable | |
| photo_key, photo_url | varchar | object storage reference |
| classification_* | varchar, float, json | |
| created_at | timestamptz | indexed DESC for listing |

## Migrations

Alembic in each service. Containers run `alembic upgrade head` on start.

```bash
cd services/auth-service && alembic upgrade head
cd services/submission-service && alembic upgrade head
```

## Indexing strategy

- **Equality filters**: `gender`, `age` (range uses `>=` / `<=`)
- **Partial text**: `ILIKE` on `place_of_living`, `country_of_origin` (consider `pg_trgm` GIN indexes at scale)
- **Timeline**: `created_at` for admin default sort

## Configuration (Docker Compose)

- Separate Postgres containers with dedicated volumes
- Healthchecks before app containers start
- Connection strings via env (`AUTH_DATABASE_URL`, `SUBMISSION_DATABASE_URL`)
