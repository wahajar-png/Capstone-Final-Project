
import re

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Campus Calendar Server")


EVENTS = [
    {
        "name": "Technology Career Fair",
        "category": "Career",
        "location": "Student Commons",
        "date": "2027-01-20"
    },
    {
        "name": "AI and Data Science Workshop",
        "category": "Workshop",
        "location": "Engineering Building",
        "date": "2027-01-22"
    },
    {
        "name": "Spring Welcome Event",
        "category": "Social",
        "location": "University Student Center",
        "date": "2027-01-25"
    },
    {
        "name": "Library Research Workshop",
        "category": "Academic",
        "location": "University Library",
        "date": "2027-01-28"
    }
]


@mcp.tool()
def get_campus_events():
    """Return all sample upcoming campus events."""
    return EVENTS


@mcp.tool()
def search_campus_events(keyword: str):
    """Search campus events using complete words."""

    stop_words = {
        "i", "want", "to", "find", "the", "a", "an",
        "on", "at", "in", "for", "me", "please",
        "events", "event", "campus", "show"
    }

    keywords = [
        word.lower()
        for word in re.findall(r"\b\w+\b", keyword)
        if word.lower() not in stop_words
    ]

    results = []

    for event in EVENTS:
        searchable_text = (
            event["name"] + " " +
            event["category"] + " " +
            event["location"]
        ).lower()

        event_words = set(re.findall(r"\b\w+\b", searchable_text))

        if any(word in event_words for word in keywords):
            results.append(event)

    return results


if __name__ == "__main__":
    mcp.run()
