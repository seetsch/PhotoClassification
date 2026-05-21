# Kubernetes deployment strategy

## Topology

- **Namespace**: `photo-platform` isolates all workloads.
- **Deployments**: `auth-service`, `submission-service`, `frontend` (2 replicas each for HA).
- **Services**: ClusterIP for APIs; LoadBalancer (or Ingress) for frontend.
- **Data layer**: Run managed Postgres + S3 (or MinIO operator) outside these manifests, or add Helm charts for CNPG/MinIO.

Manifests assume images are pushed to `ghcr.io/<org>/photo-classification-platform/<service>:<tag>`.

## Applying

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
# Create real secret from secret.example.yaml — do not commit
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/auth-service.yaml
kubectl apply -f k8s/submission-service.yaml
kubectl apply -f k8s/frontend.yaml
```

## Scaling

| Workload | Scale signal | Notes |
|----------|--------------|-------|
| submission-service | CPU / request rate | Heavier (image IO, Pillow) |
| auth-service | Request rate | Light JWT traffic |
| frontend | Static | CDN + horizontal pods |

Use **HPA** on CPU/memory for submission-service; consider **KEDA** if queue-based classification is added later.

## Secrets

- Store `JWT_SECRET`, DB URLs, MinIO keys in **Kubernetes Secrets** (or External Secrets Operator → Vault/AWS SM).
- Rotate `JWT_SECRET` with coordinated rollout of auth + submission deployments.
- `secret.example.yaml` is a template only.

## Observability

- **Liveness/readiness**: HTTP `/health` on each Python service (included in manifests).
- **Metrics**: Add Prometheus `ServiceMonitor` (request latency, 4xx/5xx, submission count).
- **Tracing**: OpenTelemetry FastAPI instrumentation (trace auth → submission via `user_id`).
- **Logs**: JSON structured logs to stdout → cluster collector (Loki/CloudWatch).
- **Alerts**: Rate-limit 429 spikes, MinIO errors, DB connection pool exhaustion.

## Ingress (recommended)

Terminate TLS at Ingress; route:

- `/` → frontend
- `/api/auth` → auth-service (path rewrite)
- `/api/submissions` → submission-service

Alternatively expose three hostnames (`app.`, `auth.`, `api.`).

## CI/CD integration

`.github/workflows/ci.yml` builds images on `main` and applies `k8s/` when `KUBE_CONFIG` is configured.
