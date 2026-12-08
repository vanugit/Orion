"""ORION Google ADK agent package."""

from . import agent

root_agent = agent.root_agent
app = agent.app

__all__ = ["app", "root_agent"]
