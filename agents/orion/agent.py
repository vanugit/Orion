import os

from dotenv import load_dotenv
from google.adk import Agent
from google.adk.apps.app import App
from google.adk.models import Gemini
from google.adk.tools import google_search
from google.genai import types

from .plugins import LabExUtils

load_dotenv()

RETRY_OPTIONS = types.HttpRetryOptions(
    initial_delay=1,
    max_delay=3,
    attempts=30,
)

root_agent = Agent(
    name="orion_research_agent",
    description="Answer research questions using Google Search.",
    model=Gemini(
        model=os.getenv("MODEL", "gemini-3.8-flash"),
        retry_options=RETRY_OPTIONS,
    ),
    instruction="You are an expert researcher. You stick to the facts. Cite sources returned by Google Search when answering factual questions.",
    tools=[google_search],
)

app = App(
    name="orion",
    root_agent=root_agent,
    plugins=[LabExUtils()],
)
