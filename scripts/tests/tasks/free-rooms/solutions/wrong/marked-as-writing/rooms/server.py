"""Answer the calls of the assistant."""
import datetime
import json
from pathlib import Path

from mcp import types
from mcp.server.lowlevel import Server

from rooms import bookings

TOOLS = json.loads((Path(__file__).parent / "tools.json").read_text("utf-8"))
server = Server("rooms")


def list_bookings(arguments: dict) -> str:
    found = bookings.bookings_of(arguments["room"])
    return "\n".join(f"{b.day} {b.title}" for b in found) or "no bookings"


def find_free(arguments: dict) -> dict:
    try:
        day = datetime.date.fromisoformat(arguments["day"]).isoformat()
    except ValueError:
        raise ValueError(f"day {arguments['day']!r} is no date; use YYYY-MM-DD") from None
    return {"day": day,
            "rooms": [{"room": r, "seats": s} for r, s in bookings.free_rooms(day)]}


HANDLERS = {"rooms_list_bookings": list_bookings, "rooms_find_free": find_free}


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [types.Tool(**tool) for tool in TOOLS]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent] | dict:
    result = HANDLERS[name](arguments)
    if isinstance(result, dict):
        return result  # the SDK adds the same data as text
    return [types.TextContent(type="text", text=result)]
