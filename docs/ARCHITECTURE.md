# Architecture

## Microservices

1. **auth-service** — Identity boundary: credentials, JWT issuance, roles.
2. **submission-service** — Domain boundary: profiles, photos, classification, admin queries.

The **frontend** is a separate deployable (static/nginx) but not counted as a backend microservice.

## Communication

```
Browser ──HTTPS──► Frontend (nginx)
   │                    │
   ├──── JWT ──────────► Auth :8001  (register/login/me)
   │
   └──── JWT ──────────► Submission :8002
                              │
                              ├──► PostgreSQL (submission_db)
                              ├──► MinIO (photos)
                              └──► JWT verify (local, shared secret)
```

- **Sync REST** between browser and services (CORS-enabled).
- **No direct DB** sharing between services.
- Submission-service validates JWT locally using the same `JWT_SECRET` as auth-service (typical for internal platforms; production may use OAuth2 introspection).

## Classification

`submission-service/app/classifier.py` runs a **heuristic** classifier (dimensions, aspect ratio, color mode). Swap for TensorFlow/Torch model served by a third service without changing the API contract.

## Diagram

See [`architecture.drawio`](architecture.drawio) — import into draw.io for editing.

## Cloud deployability

- Stateless app containers → horizontal scale
- Object storage (S3/MinIO) for blobs
- Managed Postgres per service
- CI builds immutable images; K8s rolls out with probes
