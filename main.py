"""Production FastAPI server for the ORION Google ADK agent."""

from dotenv import load_dotenv
from google.adk.cli.fast_api import get_fast_api_app

load_dotenv()

app = get_fast_api_app(
    agents_dir="agents",
    web=False,
    bind_host="0.0.0.0",
    use_local_storage=False,
)
