"""
Server-Sent Events (SSE) streaming endpoints.
"""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter()


@router.get("/events", response_class=StreamingResponse)
async def stream_events():
    """Stream live events via SSE."""

    async def event_generator():
        yield b"data: {\"message\": \"SSE stream connected\"}\n\n"
        yield b'data: {"mock": "event", "severity": "high"}\n\n'

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )
