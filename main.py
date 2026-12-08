"""Production FastAPI server and public chat website for the ORION Google ADK agent."""

from collections import defaultdict, deque
import time

from dotenv import load_dotenv
from fastapi import Request
from fastapi.responses import FileResponse, JSONResponse
from google.adk.cli.fast_api import get_fast_api_app

load_dotenv()

app = get_fast_api_app(
    agents_dir="agents",
    web=False,
    bind_host="0.0.0.0",
    use_local_storage=False,
)


@app.get("/", include_in_schema=False)
async def chat_home():
    """Serve the ORION browser chat interface."""
    return FileResponse("static/index.html", media_type="text/html")


# The Gemini API key remains private on the server. Visitors do not need a key.
# This lightweight per-IP limit helps protect the public demo from accidental abuse.
_REQUESTS = defaultdict(deque)
_RATE_LIMIT = 30
_RATE_WINDOW_SECONDS = 60


@app.middleware("http")
async def limit_public_chat_requests(request: Request, call_next):
    """Apply a basic rate limit to public ADK chat endpoints."""
    path = request.url.path
    is_chat_api = path == "/run" or (path.startswith("/apps/") and path.endswith("/sessions"))
    if is_chat_api:
        forwarded_for = request.headers.get("x-forwarded-for", "")
        client_ip = forwarded_for.split(",")[0].strip() or (
            request.client.host if request.client else "unknown"
        )
        now = time.monotonic()
        recent = _REQUESTS[client_ip]
        while recent and now - recent[0] > _RATE_WINDOW_SECONDS:
            recent.popleft()
        if len(recent) >= _RATE_LIMIT:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please wait a minute and try again."},
            )
        recent.append(now)
    return await call_next(request)
