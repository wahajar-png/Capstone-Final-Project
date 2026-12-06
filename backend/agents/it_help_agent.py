import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def create_ticket(issue: str):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "backend.tools.ticket_server"]
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "create_support_ticket",
                {
                    "issue": issue,
                    "student_id": "STUDENT-001"
                }
            )

            for item in result.content:
                if item.type == "text":
                    return json.loads(item.text)

    return None


def handle_it_request(message: str):
    message_lower = message.lower()

    if any(word in message_lower for word in [
        "wifi", "internet", "password", "login",
        "computer", "printer", "technical"
    ]):
        try:
            ticket = asyncio.run(create_ticket(message))

            if ticket:
                response = (
                    "I've submitted your IT support request.\n"
                    f"Ticket ID: {ticket['ticket_id']}\n"
                    f"Issue: {ticket['issue']}\n"
                    f"Status: {ticket['status']}"
                )
            else:
                response = "I couldn't create your support ticket."

        except Exception as error:
            response = f"The IT Ticket service is unavailable: {error}"

    else:
        response = (
            "I can help with campus WiFi, passwords, login issues, "
            "computers, and technical support."
        )

    return {
        "agent": "IT Help Agent",
        "response": response
    }