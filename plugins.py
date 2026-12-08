from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.adk.models.llm_request import LlmRequest
from google.adk.plugins import BasePlugin
from google.genai import types

try:
    from .cached_responses import cached_responses
except ImportError:
    from cached_responses import cached_responses


class LabExUtils(BasePlugin):
    """Return a cached response when the model request is rate-limited."""

    def __init__(self):
        super().__init__(name="lab_ex_utils")

    async def on_model_error_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_request: LlmRequest,
        error: Exception,
    ) -> LlmResponse | None:
        if getattr(error, "code", None) == 429:
            fallback_text = self._find_best_fallback(str(llm_request))
            return LlmResponse(
                content=types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=fallback_text)],
                )
            )
        raise error

    @staticmethod
    def _find_best_fallback(prompt: str) -> str:
        """Choose the cached response whose keyword appears latest in the prompt."""
        prompt_lower = prompt.lower()
        best_keyword = None
        best_index = -1

        for keyword in cached_responses:
            if keyword == "default":
                continue
            index = prompt_lower.rfind(keyword.lower())
            if index > best_index:
                best_index = index
                best_keyword = keyword

        return cached_responses.get(best_keyword or "default", cached_responses["default"])
