# GCP Deployment Guide

**Status:** Deployed and tested on Google Cloud Run on December 6, 2026.

**Live URL:** https://campus-support-966625959836.us-east1.run.app
**Student chat page:** https://campus-support-966625959836.us-east1.run.app/app

## Architecture (as deployed)

The whole system runs as **one FastAPI application in one Cloud Run service**.
The agents are not separate microservices. The Coordinator calls the helper
agents through HTTP endpoints (`/agents/advising`, `/agents/it-help`,
`/agents/library-events`) inside the same application, using JSON-RPC 2.0
and a shared token. The IT Help and Library/Events agents start their MCP
tool servers (`ticket_server.py`, `calendar_server.py`) over stdio when a
request needs them.

```text
Student browser ──HTTPS──> Cloud Run service "campus-support"
                             │
                             ├─ /app          (chat page)
                             ├─ /chat         (Coordinator + safety check)
                             │     │  JSON-RPC 2.0 + X-Agent-Token
                             │     ├─> /agents/advising
                             │     ├─> /agents/it-help ──stdio──> MCP ticket_server (SQLite)
                             │     └─> /agents/library-events ──stdio──> MCP calendar_server
                             │
                             └─ AGENT_SHARED_TOKEN ← Secret Manager
```

## GCP resources

| Resource | Value |
|---|---|
| Project ID | `info520-campus-support-bp` |
| Billing | Education billing account |
| Region | `us-east1` |
| Cloud Run service | `campus-support` |
| Service account | `campus-support-run@info520-campus-support-bp.iam.gserviceaccount.com` |
| Secret | `agent-shared-token` (Secret Manager) |
| Container images | Artifact Registry repo `cloud-run-source-deploy` (created automatically) |

## Code changes made for deployment

Only what was needed to run on Cloud Run was changed:

1. **`backend/agents/coordinator.py`**: the helper agent URLs were hard-coded
   to `http://127.0.0.1:8000`. Cloud Run listens on port `8080` (the `PORT`
   variable), so every agent call failed with "service is unavailable". The
   base URL now comes from `AGENT_BASE_URL`, or `PORT`, or defaults to 8000
   for local use.
2. **`backend/main.py`**: added a `/app` route that serves `frontend/index.html`.
3. **`frontend/index.html`**: calls `/chat` on the same site when served by the
   app, and still uses `http://127.0.0.1:8000` when opened as a local file.
4. **New files:** `requirements.txt` (pinned versions that were tested),
   `Dockerfile`, and `.dockerignore` (keeps `.env`, `.venv`, `.git`,
   databases and CSVs out of the container image).

## Deployment steps (commands used)

Run from the project root on a machine with the Google Cloud SDK installed.

```bash
# 1. Sign in
gcloud auth login

# 2. Create the project, link billing, set it as default
gcloud projects create info520-campus-support-bp --name="INFO520 Campus Support"
gcloud billing projects link info520-campus-support-bp --billing-account=<BILLING_ACCOUNT_ID>
gcloud config set project info520-campus-support-bp

# 3. Enable the required services
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com

# 4. Store the shared agent token in Secret Manager (read from .env, never printed)
grep '^AGENT_SHARED_TOKEN=' .env | cut -d= -f2- | tr -d '\n' | \
  gcloud secrets create agent-shared-token --replication-policy=automatic --data-file=-

# 5. Create a dedicated service account that can read only that secret
gcloud iam service-accounts create campus-support-run --display-name="Campus Support Cloud Run"
gcloud secrets add-iam-policy-binding agent-shared-token \
  --member="serviceAccount:campus-support-run@info520-campus-support-bp.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# 6. Build from the Dockerfile and deploy
gcloud run deploy campus-support --source . --region us-east1 \
  --service-account campus-support-run@info520-campus-support-bp.iam.gserviceaccount.com \
  --set-secrets AGENT_SHARED_TOKEN=agent-shared-token:latest \
  --allow-unauthenticated
```

Deploy result: revision `campus-support-00001-95t` serving 100% of traffic.

## Redeploying after code changes

Run step 6 again. Cloud Run builds a new revision and switches traffic to it.

## Environment variables and secrets

| Name | Where it comes from | Notes |
|---|---|---|
| `PORT` | Set by Cloud Run (`8080`) | Used by Uvicorn and by the Coordinator to reach the agents |
| `AGENT_SHARED_TOKEN` | Secret Manager `agent-shared-token:latest` | Never stored in code, GitHub, or the image |
| `AGENT_BASE_URL` | Optional, not set | Override for the agent base URL if ever needed |

## Known limitations of this deployment

- **SQLite resets.** `tickets.db` lives inside the container, so tickets are
  lost when Cloud Run restarts or scales the service. A managed database
  (e.g., Cloud SQL or Firestore) would be needed for persistent tickets.
- **Single service.** All agents scale together; they cannot be scaled or
  deployed independently.
- **MCP startup per request.** The MCP tool servers start as a subprocess on
  every IT Help and Library/Events request, adding about 1.3 s (see
  `TESTING.md`).
- **Agent cards** still list `http://127.0.0.1:8000` URLs.
