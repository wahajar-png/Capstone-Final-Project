# Cloud Security

Each item is marked as:
**Implemented and tested** · **Implemented, not separately tested** · **Remaining work**

## Implemented and tested

| Measure | How it works | Evidence |
|---|---|---|
| Internal agent authentication | Helper agent endpoints require the `X-Agent-Token` header to match `AGENT_SHARED_TOKEN`. | Live test, Dec 6, 2026: calls to `/agents/advising` with **no token** and with a **wrong token** both returned `{"code": -32001, "message": "Unauthorized agent request"}`. |
| Secret stored in Secret Manager | `AGENT_SHARED_TOKEN` is stored in Secret Manager as `agent-shared-token` and given to Cloud Run with `--set-secrets`. | Secret created and listed; the live Coordinator successfully authenticates to all three agents, which only works if the secret reached the app. |
| No secrets in GitHub or the image | `.env`, `.venv`, `*.db` are in `.gitignore`; `.env`, `.venv`, `.git`, `*.db`, `*.csv` are in `.dockerignore`. Files were committed by name. | `git status` checked before every commit; `.env` was never staged or pushed. |
| Least-privilege service account | The app runs as `campus-support-run`, not the default Compute service account. Its only permission is `roles/secretmanager.secretAccessor` on the single secret `agent-shared-token`. | IAM policy output showed that one binding only. |
| HTTPS | Cloud Run serves the app on a `*.run.app` HTTPS address with a Google-managed certificate. | All cloud tests were sent over `https://`. |
| Sensitive data filter | The Safety Checker blocks messages containing an SSN pattern, a credit-card-like number, or `password: <value>` before any agent sees them, and hides the original message in the reply. | Live test: an SSN message was blocked (`"status": "Blocked"`, `"original_message": "[Hidden for privacy]"`). |
| Input validation | FastAPI/Pydantic rejects malformed requests. | Live tests: missing `message` field and broken JSON both returned HTTP 422, no server errors. |

## Implemented, not separately tested

- **Request logging.** The app logs method, path, status and duration for each
  request. On Cloud Run these logs go to Cloud Logging automatically; the
  logs were not reviewed as part of testing.
