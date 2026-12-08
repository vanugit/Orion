# ORION

ORION is a Google Agent Development Kit (ADK) research agent that answers questions using Google Search.

## Run locally

Use Python 3.12 or newer.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and provide your Google Cloud project and credentials. Never commit your real `.env` file or service-account key.

Run the production API locally:

```bash
ORION_API_TOKEN=replace-with-a-long-random-token uvicorn main:app --host 0.0.0.0 --port 8000
```

On Windows PowerShell, set the token first:

```powershell
$env:ORION_API_TOKEN = "replace-with-a-long-random-token"
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API server exposes the ADK REST endpoints. It is not a browser chat UI.

## Deploy on Render

This repository includes a Render Blueprint in `render.yaml`.

1. In Render, choose **New + → Blueprint** and connect this repository.
2. Select the `fix/render-production-deploy` branch to test this pull request, or select `main` after the fix is merged.
3. In the service's Environment settings, set `GOOGLE_CLOUD_PROJECT` to your Google Cloud project ID.
4. Add a Render Secret File containing your Google Cloud service-account JSON. Set its mount path to `/etc/secrets/google-service-account.json`. The Blueprint configures `GOOGLE_APPLICATION_CREDENTIALS` to that path.
5. Set `ORION_API_TOKEN` to a long, random secret value. Keep it private; clients must send it as a Bearer token.
6. Confirm the service has the required Vertex AI / Gemini permissions and that the Google Cloud project has the necessary APIs enabled.
7. Deploy and wait for the health check to pass.

The Blueprint uses:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check: `/health`

Do not expose a service-account key or API token in Git, logs, screenshots, or client-side code.

## API authentication

All API routes require:

```http
Authorization: Bearer YOUR_ORION_API_TOKEN
```

The `/health` endpoint is intentionally unauthenticated so Render can check service health. The ADK development UI is not enabled.

## Project layout

```text
.
├── agents/
│   └── orion/
│       └── __init__.py
├── main.py
├── agent.py
├── plugins.py
├── cached_responses.py
├── callback_logging.py
├── requirements.txt
└── render.yaml
```
