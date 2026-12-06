# Testing Results

All results below come from real test runs. Nothing is estimated.

## 1. Local tests (Bryan's Mac, Dec 6, 2026)

Environment: macOS, Python 3.14.6, fastapi 0.165.2, uvicorn 0.55.0,
httpx 0.29.0, mcp 1.28.1, starlette 1.10.0, python-dotenv 1.2.4.

| Test | Port | Result |
|---|---|---|
| "My wifi is not working" before any changes | 8000 | ✅ Routed to `it_help`, MCP ticket `TICKET-001` created |
| Advising: "What classes should I take next semester" | 8080 | ✅ `advising`, Request completed |
| IT: "My password is not working" | 8080 | ✅ `it_help`, MCP ticket `TICKET-002` created |
| Library: "What events are happening at the library this week" | 8080 | ✅ `library_events`, MCP calendar returned "Library Research Workshop" |
| Chat page `/app` | 8080 | ✅ HTTP 200 |

Port 8080 was tested because Cloud Run uses it. Before the coordinator fix,
every agent request on port 8080 failed with "service is unavailable: All
connection attempts failed".

Earlier local performance test (by the main-application author,
`backend/performance_test.py`): 20/20 advising requests succeeded
(`backend/performance_summary.csv`).

## 2. Cloud functional tests (live Cloud Run, Dec 6, 2026)

URL: `https://campus-support-966625959836.us-east1.run.app`

| Test | Result |
|---|---|
| Advising request | ✅ `advising`, Request completed |
| IT Help request | ✅ `it_help`, MCP ticket `TICKET-001` created (fresh cloud database) |
| Library/Events request | ✅ `library_events`, MCP calendar returned "Library Research Workshop" |
| Chat page `/app` | ✅ HTTP 200 |
| Direct agent call, **no token** | ✅ Refused: `Unauthorized agent request` (-32001) |
| Direct agent call, **wrong token** | ✅ Refused: `Unauthorized agent request` (-32001) |

## 3. Cloud performance (response times)

Method: 30 POST requests to `/chat` from a Mac in Virginia to Cloud Run
`us-east1`, 10 per agent, sent one at a time. Time is the full round trip
measured by `curl` (`time_total`), so it includes the network.
Raw data: `docs/cloud_perf_results.csv`.

| Agent | Success | Average | Min | Max |
|---|---|---|---|---|
| Advising | 10/10 | 0.105 s | 0.079 s | 0.173 s |
| IT Help (MCP ticket server) | 10/10 | 1.423 s | 1.319 s | 1.555 s |
| Library/Events (MCP calendar server) | 10/10 | 1.440 s | 1.326 s | 1.554 s |

**Finding:** the two agents that use MCP tools are about 1.3 s slower. Both
start their MCP server as a new stdio subprocess on every request
(`stdio_client` in `it_help_agent.py` and `library_events_agent.py`), and the
startup dominates the response time. Keeping the MCP servers running between
requests would be the main performance improvement.

Not measured: behavior under many simultaneous users (load testing) and
cold-start time after the service scales to zero.

## 4. Failure scenarios (live Cloud Run)

| Scenario | Input | Result | HTTP | Time |
|---|---|---|---|---|
| Unknown topic | "What is the weather on Mars" | ✅ Coordinator: "I'm not sure which department can help. Please provide more details." | 200 | 0.072–0.140 s |
| Sensitive data | Message with an SSN | ✅ Blocked by Safety Checker; original message hidden | 200 | 0.060 s |
| Empty message | `""` | ⚠️ Not rejected; answered "I'm not sure which department can help." | 200 | 0.148 s |
| Missing field | `{}` | ✅ Rejected: "Field required" | 422 | 0.066 s |
| Broken JSON | `{"message":` | ✅ Rejected: "JSON decode error" | 422 | 0.058 s |
| Agent unreachable | Port mismatch before the fix (local test, 8080) | ✅ Handled without crashing: "advising service is unavailable: All connection attempts failed" | n/a | n/a |

No test produced a server error (HTTP 500).

## 5. Not tested

- Load and concurrency testing
- Cold-start latency
- Cloud Logging review
- Credit-card and `password:` patterns of the Safety Checker
- Streaming endpoint (`/chat/stream`) and `/a2a` in the cloud
