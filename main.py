"""Production FastAPI server and chat website for the ORION Google ADK agent."""

import hmac
import os

from dotenv import load_dotenv
from fastapi import Request
from fastapi.responses import FileResponse, JSONResponse
from google.adk.cli.fast_api import get_fast_api_app

load_dotenv()

API_TOKEN = os.getenv("ORION_API_TOKEN")
if not API_TOKEN:
    raise RuntimeError("ORION_API_TOKEN must be configured before starting ORION.")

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


@app.middleware("http")
async def require_api_token(request: Request, call_next):
    """Protect agent endpoints while allowing the website and health probes."""
    if (
        request.url.path in {"/", "/health", "/version", "/favicon.ico"}
        or request.method == "OPTIONS"
    ):
        return await call_next(request)

    authorization = request.headers.get("authorization", "")
    scheme, _, supplied_token = authorization.partition(" ")
    if (
        scheme.lower() != "bearer"
        or not supplied_token
        or not hmac.compare_digest(supplied_token, API_TOKEN)
    ):
        return JSONResponse(
            status_code=401,
            content={"detail": "A valid Bearer token is required."},
            headers={"WWW-Authenticate": "Bearer"},
        )

    return await call_next(request)
