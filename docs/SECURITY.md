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

## Remaining work

| Issue | Risk | Suggested fix |
|---|---|---|
| CORS allows all origins (`allow_origins=["*"]`) | Any website can call `/chat` from a browser. Low risk here (no user accounts or cookies), but too open for production. | Limit to the Cloud Run URL, or remove CORS because the chat page is now served from the same site (`/app`). |
| Public `/chat` endpoint has no user login or rate limiting | Anyone with the URL can send requests and use resources. | Add sign-in (e.g., Identity-Aware Proxy or Firebase Auth) and/or rate limiting; set a Cloud Run max-instances limit. |
| Shared token is a single static secret | If leaked, it would allow direct agent calls until rotated. | Rotate it by adding a new secret version; for real microservices use Google-signed identity tokens (service-to-service IAM). |
| Safety Checker is regex-based | Can miss other personal data or flag harmless numbers. Only the SSN case was tested. | Test more cases; consider Google Cloud Sensitive Data Protection (DLP). |
| Empty messages are not rejected | An empty message is routed and answered "I'm not sure which department can help." Harmless, but not validated. | Reject empty or whitespace-only messages with HTTP 422. |
| Tickets stored in container SQLite | Data is lost on restart; not encrypted or backed up separately. | Move to a managed database. |
| Agent cards show `127.0.0.1` URLs | Misleading metadata in the cloud. | Build card URLs from the request host or a configured base URL. |
