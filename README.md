# platform-demo

Minimal FastAPI service used as the sample application for the [Multi-Environment AWS Delivery Platform](https://github.com/NeelKhatri12345/multi-env-aws-delivery-platform).

This repository owns the **application** (source, tests, Dockerfile) and its **GitHub Actions CI/CD**. Infrastructure (VPC, EC2, ECR, IAM, SSM deploy documents, CloudWatch) lives in the platform repository — not here.

There is **no** reusable workflow call into the infrastructure repository. Workflows in this repo are self-contained and authenticate to AWS with OIDC.

## What the app does

Exposes health and metadata endpoints only — no database, caches, authentication, or AWS SDKs in the application code.

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Application name and welcome message |
| `GET` | `/health` | Liveness: `{"status": "ok"}` |
| `GET` | `/version` | `{"version": "<APP_VERSION>"}` (default `dev`) |

## Local setup

Requirements: Python 3.12+

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
# source .venv/bin/activate

pip install -r requirements.txt
```

| Variable | Description | Default |
|---|---|---|
| `APP_VERSION` | Value returned by `/version` | `dev` |

## Run locally

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) or docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Tests

```bash
pytest
```

## Docker

Build:

```bash
docker build -t platform-demo:local .
```

Run (maps host 8000 → container 8000). On AWS hosts the SSM deploy document binds the published port to **loopback only** (`127.0.0.1:8000:8000`); local demos may use a normal host publish as below:

```bash
docker run --rm -p 8000:8000 -e APP_VERSION=local platform-demo:local
```

Image details (as built):

- Base: `python:3.12-slim`
- Non-root `app` user
- `uvicorn` listens on `0.0.0.0:8000` inside the container

## CI/CD (as implemented)

| Workflow | Trigger | Behavior |
|---|---|---|
| `ci.yml` | Push / PR to `main` | `pytest`, Docker build, Docker `/health` smoke test. On **push to `main` only**: OIDC → push image tagged with **full commit SHA** to ECR → automatic **Development** deploy via SSM Run Command |
| `promote-prod.yml` | Manual `workflow_dispatch` | Operator supplies image tag + expected `sha256:` digest; workflow verifies the actual ECR digest, then deploys **Production** via SSM only on match |
| `aws-oidc-test.yml` | Manual | Verifies OIDC can assume the platform GitHub Actions role |
| `build-rollback-test-image.yml` | Manual | Publishes a disposable unhealthy image used to exercise Development rollback |

### Delivery notes

- AWS auth uses **GitHub OIDC** and temporary credentials — no long-lived access keys in the repo.
- Development deploy is **automatic** after a successful main-branch publish.
- Production promotion is **manual** and is **not** an automatic stage of `ci.yml`.
- Digest verification confirms the operator-provided expected digest matches the ECR image for the supplied tag; it does **not** independently query Development deployment history.
- On-instance deploy logic (pull-before-replace, health checks, restore previous container) is in the platform repository’s SSM documents.
- Gitleaks, Trivy, and Checkov are **not** part of these workflows.
- Rollback was deliberately tested in **Development** only.

## Platform relationship

| Concern | This repo | Infrastructure repo |
|---|---|---|
| FastAPI app, tests, Dockerfile | Yes | No |
| GitHub Actions for build/deploy | Yes | Empty Terraform workflow placeholders only |
| Terraform, ECR repo, EC2, SSM documents | No | Yes |

See the infrastructure repository’s [`docs/architecture.md`](https://github.com/NeelKhatri12345/multi-env-aws-delivery-platform/blob/main/docs/architecture.md) and [`docs/pipeline-design.md`](https://github.com/NeelKhatri12345/multi-env-aws-delivery-platform/blob/main/docs/pipeline-design.md) for the as-built platform design.
