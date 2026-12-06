
import os
import httpx
from dotenv import load_dotenv

from backend.agents.safety_checker import check_safety


load_dotenv()

AGENT_SHARED_TOKEN = os.getenv("AGENT_SHARED_TOKEN", "")

# The coordinator calls the helper agents inside the same FastAPI app.
# Locally the app runs on port 8000; Cloud Run sets the PORT variable (8080).
AGENT_BASE_URL = os.getenv(
    "AGENT_BASE_URL",
    f"http://127.0.0.1:{os.getenv('PORT', '8000')}"
)

AGENT_URLS = {
    "advising": f"{AGENT_BASE_URL}/agents/advising",
    "it_help": f"{AGENT_BASE_URL}/agents/it-help",
    "library_events": f"{AGENT_BASE_URL}/agents/library-events"
}


def route_request(message: str):
    message_lower = message.lower()

    if any(word in message_lower for word in [
        "class", "course", "degree", "advisor", "registration",
        "register", "schedule", "major"
    ]):
        return "advising"

    elif any(word in message_lower for word in [
        "wifi", "password", "computer", "login", "internet",
        "technical", "printer"
    ]):
        return "it_help"

    elif any(word in message_lower for word in [
        "library", "event", "study room", "book",
        "campus activity"
    ]):
        return "library_events"

    return "unknown"


async def send_a2a_message(agent: str, message: str):
    if not AGENT_SHARED_TOKEN:
        raise RuntimeError("Internal agent authentication token is not configured.")

    payload = {
        "jsonrpc": "2.0",
        "method": "message/send",
        "params": {
            "message": message
        },
        "id": "coordinator-1"
    }

    headers = {
        "X-Agent-Token": AGENT_SHARED_TOKEN
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            AGENT_URLS[agent],
            json=payload,
            headers=headers
        )

        response.raise_for_status()
        return response.json()


async def coordinator_response(message: str):

    safety_result = check_safety(message)

    if not safety_result["safe"]:
        return {
            "original_message": "[Hidden for privacy]",
            "assigned_agent": "safety_checker",
            "status": "Blocked",
            "result": {
                "agent": "Safety Checker",
                "response": safety_result["reason"],
                "detected_items": safety_result["detected_items"]
            }
        }

    agent = route_request(message)

    if agent == "unknown":
        result = {
            "agent": "Coordinator",
            "response": "I'm not sure which department can help. Please provide more details."
        }
        status = "Request completed"

    else:
        try:
            a2a_response = await send_a2a_message(agent, message)

            if "error" in a2a_response:
                raise RuntimeError(a2a_response["error"]["message"])

            result = a2a_response["result"]
            status = "Request completed"

        except Exception as error:
            result = {
                "agent": "Coordinator",
                "response": f"The {agent} service is unavailable: {error}"
            }
            status = "Request failed"

    return {
        "original_message": message,
        "assigned_agent": agent,
        "status": status,
        "result": result
    }
