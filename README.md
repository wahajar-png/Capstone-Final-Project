# Capstone-Final-Project
Final Project/ Presentation
# Autonomous Multi-Agent Campus Support System

## INFO 520 – Capstone Project

### Project Overview

The Autonomous Multi-Agent Campus Support System is a web application that helps students get support with common campus requests. Students can send a message through a chat interface, and a Coordinator Agent directs the request to the appropriate helper agent.

The system is built with Python, FastAPI, MCP, and a simple HTML/CSS/JavaScript frontend.

## My Contributions – Main Application and AI Coordination

### 1. Student Chat Interface

- Built a simple web-based chat interface.
- Connected the frontend to the FastAPI backend.
- Added message submission and response display.
- Added Enter-to-send functionality.
- Tested communication between the frontend and backend.

### 2. Coordinator Agent

- Built the Coordinator Agent to receive student messages.
- Added keyword-based request routing.
- Connected the Coordinator to the helper agent endpoints.
- Added error handling for unavailable or failed agent requests.

The Coordinator routes messages to:

- Advising Agent
- IT Help Agent
- Library and Events Agent

### 3. Agent-to-Agent Communication

- Implemented JSON-RPC 2.0 message communication.
- Used HTTP requests to connect the Coordinator to helper agents.
- Added shared-token authentication for internal agent requests.
- Created Agent Card endpoints to describe the agents.

### 4. Backend API

Built the application using FastAPI.

Main endpoints include:

| Endpoint | Purpose |
|---|---|
| `/` | Main API information |
| `/health` | Health check |
| `/chat` | Receives student chat messages |
| `/a2a` | Handles A2A JSON-RPC requests |
| `/chat/stream` | Streaming chat response |
| `/agents/advising` | Advising agent endpoint |
| `/agents/it-help` | IT Help agent endpoint |
| `/agents/library-events` | Library and Events agent endpoint |

Agent Card endpoints are also available under `/.well-known/agent-card.json` for the Coordinator and each helper agent.

### 5. Basic Security and Error Handling

- Added a shared agent token using an environment variable.
- Protected internal agent endpoints with token authentication.
- Added basic input checks for JSON-RPC requests.
- Added a basic safety checker for sensitive information.
- Added CORS configuration for local frontend development.

### 6. Logging and Performance Testing

- Added request logging for HTTP method, endpoint, response status, and duration.
- Created a performance testing script.
- Tested 20 requests successfully.
- Recorded request results and performance summaries in CSV files.
- Tested invalid JSON-RPC methods, invalid versions, and missing messages.

## Technologies Used

- Python
- FastAPI
- HTML
- CSS
- JavaScript
- HTTPX
- MCP
- JSON-RPC 2.0
- SQLite
- Uvicorn

## Project Structure

```text
Capstone-Final-Project/
├── frontend/
│   └── index.html
│
├── backend/
│   ├── agents/
│   │   ├── coordinator.py
│   │   ├── advising_agent.py
│   │   ├── it_help_agent.py
│   │   ├── library_events_agent.py
│   │   └── safety_checker.py
│   │
│   ├── tools/
│   │   ├── ticket_server.py
│   │   ├── calendar_server.py
│   │   └── tickets.db
│   │
│   ├── config/
│   ├── main.py
│   └── performance_test.py
│
├── docs/
├── .gitignore
└── README.md
```

## Running the Application Locally

### 1. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 2. Install the required packages

Install the tested versions from `requirements.txt`:

```bash
python3 -m pip install -r requirements.txt
```

Do not pin `starlette==0.46.2`; it conflicts with `mcp==1.28.1`. Letting pip choose a compatible Starlette works.

### 3. Configure the environment

Create a `.env` file in the project root with the shared agent token:

```text
AGENT_SHARED_TOKEN=your_generated_token
```

Use the same token configured for the application. Do not upload this file to GitHub.

### 4. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

### 5. Open the frontend

Open `frontend/index.html` in a browser.

The frontend sends student messages to the local FastAPI backend at:

```text
http://127.0.0.1:8000/chat
```

## Testing Completed

The following local tests have been completed:

- Student messages successfully reach the backend.
- Coordinator correctly routes advising requests.
- Coordinator correctly routes IT support requests.
- Coordinator correctly routes library and campus event requests.
- MCP ticket creation was tested.
- MCP campus event search was tested.
- Agent authentication was tested.
- Basic sensitive-information filtering was tested.
- Agent Cards were accessed.
- Streaming responses were tested.
- Invalid JSON-RPC requests were tested.
- Performance testing completed with 20 successful requests.

## Remaining Group Project Work

The following items still need to be completed or verified by the group:

- Final integration with all group member components.
- GCP deployment.
- Cloud security configuration and verification.
- Cloud logging and monitoring, as required by the assignment.
- Final network measurements and failure testing.
- Final report and presentation.

**Note:** The application has been tested locally. GCP deployment and cloud-level security have not yet been confirmed.

**Update (Dec 6, 2026):** The application is deployed on Google Cloud Run and was tested live: https://campus-support-966625959836.us-east1.run.app/app. See:

- [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md): GCP deployment guide
- [`docs/SECURITY.md`](docs/SECURITY.md): implemented security measures and remaining work
- [`docs/TESTING.md`](docs/TESTING.md): local and cloud test results, response times, failure scenarios

## Project Goal

The goal is to demonstrate how a Coordinator Agent can receive student requests, route them to specialized agents, and use MCP tools to support common campus services.
