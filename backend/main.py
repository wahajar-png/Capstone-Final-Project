
import json
import logging
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from backend.agents.coordinator import coordinator_response
from backend.agents.advising_agent import handle_advising_request
from backend.agents.it_help_agent import handle_it_request
from backend.agents.library_events_agent import handle_library_request


load_dotenv()

AGENT_SHARED_TOKEN = os.getenv("AGENT_SHARED_TOKEN", "")

FRONTEND_FILE = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("campus_support")


app = FastAPI(
    title="Campus Support Multi-Agent System",
    description="INFO 520 Capstone Project API",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)

# Allow the local frontend to communicate with the backend.
# This is for local development only.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class StudentRequest(BaseModel):
    message: str


class A2ARequest(BaseModel):
    jsonrpc: str = "2.0"
    method: str
    params: dict
    id: str


@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)
        duration = time.perf_counter() - start_time

        logger.info(
            "Request: %s %s | Status: %s | Duration: %.4f seconds",
            request.method,
            request.url.path,
            response.status_code,
            duration
        )

        return response

    except Exception:
        duration = time.perf_counter() - start_time

        logger.exception(
            "Request failed: %s %s | Duration: %.4f seconds",
            request.method,
            request.url.path,
            duration
        )

        raise


@app.get("/")
def home():
    return {"message": "Campus Support System is running!"}


@app.get("/app")
def student_chat_page():
    # Serves the student chat page from the same server as the API.
    return FileResponse(FRONTEND_FILE)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


def process_agent_request(
    request: A2ARequest,
    handler,
    agent_token: str
):
    if not AGENT_SHARED_TOKEN or agent_token != AGENT_SHARED_TOKEN:
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32001,
                "message": "Unauthorized agent request"
            }
        }

    if request.jsonrpc != "2.0":
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32600,
                "message": "Invalid JSON-RPC version"
            }
        }

    if request.method != "message/send":
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32601,
                "message": "Method not found"
            }
        }

    message = request.params.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32602,
                "message": "A valid message is required"
            }
        }

    return {
        "jsonrpc": "2.0",
        "id": request.id,
        "result": handler(message)
    }


@app.post("/chat")
async def chat(request: StudentRequest):
    return await coordinator_response(request.message)


@app.post("/a2a")
async def a2a_endpoint(request: A2ARequest):
    if request.jsonrpc != "2.0":
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32600,
                "message": "Invalid JSON-RPC version"
            }
        }

    if request.method != "message/send":
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32601,
                "message": "Method not found"
            }
        }

    message = request.params.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {
                "code": -32602,
                "message": "Message is required"
            }
        }

    return {
        "jsonrpc": "2.0",
        "id": request.id,
        "result": await coordinator_response(message)
    }


@app.post("/agents/advising")
def advising_endpoint(
    request: A2ARequest,
    x_agent_token: str = Header(default="")
):
    return process_agent_request(
        request,
        handle_advising_request,
        x_agent_token
    )


@app.post("/agents/it-help")
def it_help_endpoint(
    request: A2ARequest,
    x_agent_token: str = Header(default="")
):
    return process_agent_request(
        request,
        handle_it_request,
        x_agent_token
    )


@app.post("/agents/library-events")
def library_events_endpoint(
    request: A2ARequest,
    x_agent_token: str = Header(default="")
):
    return process_agent_request(
        request,
        handle_library_request,
        x_agent_token
    )


@app.get("/.well-known/agent-card.json")
def coordinator_agent_card():
    return {
        "name": "Campus Support Coordinator",
        "description": "Routes student requests to specialized campus support agents.",
        "url": "http://127.0.0.1:8000/chat",
        "version": "1.0.0",
        "capabilities": {"streaming": True},
        "skills": [
            {
                "id": "request-routing",
                "name": "Campus Request Routing",
                "description": "Routes advising, IT, and library requests."
            }
        ]
    }


@app.get("/agents/advising/.well-known/agent-card.json")
def advising_agent_card():
    return {
        "name": "Advising Agent",
        "description": "Handles academic advising and registration requests.",
        "url": "http://127.0.0.1:8000/agents/advising",
        "version": "1.0.0",
        "capabilities": {"streaming": False},
        "skills": [
            {
                "id": "academic-advising",
                "name": "Academic Advising",
                "description": "Helps with courses, registration, and degree requirements."
            }
        ]
    }


@app.get("/agents/it-help/.well-known/agent-card.json")
def it_help_agent_card():
    return {
        "name": "IT Help Agent",
        "description": "Handles campus technical support requests.",
        "url": "http://127.0.0.1:8000/agents/it-help",
        "version": "1.0.0",
        "capabilities": {"streaming": False},
        "skills": [
            {
                "id": "it-support",
                "name": "IT Support",
                "description": "Creates and retrieves campus IT support tickets."
            }
        ]
    }


@app.get("/agents/library-events/.well-known/agent-card.json")
def library_events_agent_card():
    return {
        "name": "Library and Events Agent",
        "description": "Finds campus events and library information.",
        "url": "http://127.0.0.1:8000/agents/library-events",
        "version": "1.0.0",
        "capabilities": {"streaming": False},
        "skills": [
            {
                "id": "campus-events",
                "name": "Campus Events",
                "description": "Searches campus events and activities."
            }
        ]
    }


@app.post("/chat/stream")
async def chat_stream(request: StudentRequest):

    async def generate_response():
        result = await coordinator_response(request.message)
        response_text = json.dumps(result)

        for i in range(0, len(response_text), 40):
            chunk = response_text[i:i + 40]
            yield f"data: {chunk}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream"
    )
