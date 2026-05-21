# Safety rules

Safety limits are **applicant-configurable** through environment variables. They are enforced in **submission-service** and documented for operators and end users.

## Where implemented

| Rule | Location | Why |
|------|----------|-----|
| Rate limit | `app/routers/submissions.py` + `app/limiter.py` (SlowAPI) | Prevents abuse / burst uploads on POST |
| Photo size & MIME | `app/safety.py` → `validate_photo()` | Blocks oversized or non-image uploads before storage |
| Daily submission cap | `app/safety.py` → `check_daily_submission_limit()` | Per-user quota in DB window (24h) |
| Metadata validation | `app/safety.py` → `validate_metadata()` | Age bounds, gender enum, field lengths |
| Public config | `GET /api/v1/safety/config` in `app/main.py` | Transparency for UI and auditors |

Auth-service does not accept file uploads; separation reduces attack surface.

## Environment variables

| Variable | Default | Effect |
|----------|---------|--------|
| `SAFETY_RATE_LIMIT` | `10/minute` | SlowAPI limit on `POST /api/v1/submissions` |
| `SAFETY_MAX_PHOTO_BYTES` | `5242880` (5 MB) | HTTP 413 if exceeded |
| `SAFETY_ALLOWED_MIME_TYPES` | jpeg,png,webp | HTTP 415 otherwise |
| `SAFETY_MAX_SUBMISSIONS_PER_DAY` | `5` | HTTP 429 per user per rolling 24h |
| `SAFETY_MIN_AGE` / `SAFETY_MAX_AGE` | `13` / `120` | HTTP 400 |
| `SAFETY_MAX_DESCRIPTION_LENGTH` | `2000` | HTTP 400 |

## How to change limits

1. Edit `.env` (local) or Kubernetes `ConfigMap` `platform-config`.
2. Restart submission-service pods/containers.
3. Confirm via `GET http://localhost:8002/api/v1/safety/config`.

## Production recommendations

- Tighten rate limits behind an API gateway (per-IP + per-user).
- Add virus scanning on upload (ClamAV sidecar or cloud AV).
- Replace heuristic classifier with a vetted ML model + human review queue for edge labels.
- Use presigned URLs instead of public MinIO buckets.
