# AWS Delivery Platform API

Minimal FastAPI service for the multi-environment AWS delivery platform. It is intended to be containerized, published to ECR, and deployed to EC2 via GitHub Actions. The app exposes only health and metadata endpoints—no database, caches, auth, or cloud SDKs.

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

Optional environment variable:

| Variable     | Description              | Default |
|--------------|--------------------------|---------|
| `APP_VERSION` | Release label returned by `/version` | `dev` |

## Run locally

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) or the interactive docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Tests

```bash
pytest
```

## Docker

Build:

```bash
docker build -t delivery-platform-api .
```

Run:

```bash
docker run --rm -p 8000:8000 delivery-platform-api
```

With a custom version:

```bash
docker run --rm -p 8000:8000 -e APP_VERSION=1.0.0 delivery-platform-api
```

## API endpoints

| Method | Path     | Description |
|--------|----------|-------------|
| `GET`  | `/`      | Application name and welcome message. |
| `GET`  | `/health`| Liveness: `{"status": "ok"}`. |
| `GET`  | `/version` | `{"version": "<APP_VERSION>"}` (default `dev`). |

### Examples

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/version
```