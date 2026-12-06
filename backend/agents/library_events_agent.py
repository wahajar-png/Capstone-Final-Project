import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def search_events(keyword: str):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "backend.tools.calendar_server"]
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "search_campus_events",
                {"keyword": keyword}
            )

            events = []

            for item in result.content:
                if item.type == "text":
                    events.append(json.loads(item.text))

            return events


def handle_library_request(message: str):
    try:
        events = asyncio.run(search_events(message))

        if events:
            response = "Here are the matching campus events:\n"

            for event in events:
                response += (
                    f"\n- {event['name']}"
                    f"\n  Category: {event['category']}"
                    f"\n  Location: {event['location']}"
                    f"\n  Date: {event['date']}\n"
                )
        else:
            response = "I couldn't find any matching campus events."

    except Exception as error:
        response = f"The Calendar service is currently unavailable: {error}"

    return {
        "agent": "Library & Events Agent",
        "response": response
    }