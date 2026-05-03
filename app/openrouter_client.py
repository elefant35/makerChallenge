import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OpenRouterError(RuntimeError):
    """Raised when an OpenRouter request fails."""


class OpenRouterClient:
    """Small client for sending chat completion requests to OpenRouter."""

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str | None = None, timeout: int = 60) -> None:
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY must be set to call OpenRouter.")

    def send_message(self, message: str, model: str) -> str:
        """Send a user message to the requested model and return the text response."""
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": message}],
        }

        response = self._post(payload)

        try:
            return response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise OpenRouterError("OpenRouter response did not include message content.") from exc

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            self.BASE_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise OpenRouterError(f"OpenRouter request failed with {exc.code}: {error_body}") from exc
        except URLError as exc:
            raise OpenRouterError(f"Could not reach OpenRouter: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise OpenRouterError("OpenRouter returned invalid JSON.") from exc
