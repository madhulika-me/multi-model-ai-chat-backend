"""Provider adapters with lazy SDK imports and strict provider selection."""
from time import perf_counter
from .config import ConfigurationError, Settings
from .models import ChatResult


class ProviderError(RuntimeError):
    pass


class MockProvider:
    name = "mock"

    def __init__(self, fixture_text: str = "Mock response: message received."):
        self.fixture_text = fixture_text

    def complete(self, prompt: str) -> ChatResult:
        start = perf_counter()
        if prompt == "__RAISE__":
            raise ProviderError("Simulated provider failure (fixture).")
        text = "" if prompt == "__EMPTY__" else self.fixture_text
        return ChatResult(self.name, text, status="empty" if not text else "ok",
                          latency_ms=(perf_counter() - start) * 1000)


class OpenAIProvider:
    name = "openai"

    def __init__(self, settings: Settings):
        # Check configuration before importing/constructing SDK client or network use.
        api_key = settings.require_key("openai")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ConfigurationError("Install the OpenAI SDK: pip install openai") from exc
        self.client = OpenAI(api_key=api_key)

    def complete(self, prompt: str) -> ChatResult:
        start = perf_counter()
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.choices[0].message.content or ""
            return ChatResult(self.name, text, status="ok" if text else "empty",
                              latency_ms=(perf_counter() - start) * 1000)
        except Exception as exc:
            raise ProviderError(classify_provider_error(exc)) from exc


class GeminiProvider:
    name = "gemini"

    def __init__(self, settings: Settings):
        api_key = settings.require_key("gemini")
        try:
            from google import genai
        except ImportError as exc:
            raise ConfigurationError("Install the Gemini SDK: pip install google-genai") from exc
        self.client = genai.Client(api_key=api_key)

    def complete(self, prompt: str) -> ChatResult:
        start = perf_counter()
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash", contents=prompt
            )
            text = response.text or ""
            return ChatResult(self.name, text, status="ok" if text else "empty",
                              latency_ms=(perf_counter() - start) * 1000)
        except Exception as exc:
            raise ProviderError(classify_provider_error(exc)) from exc


def select_provider(name: str, settings: Settings, mode: str | None = None):
    """Return an explicitly selected provider; never silently fall back."""
    selected_mode = mode or settings.mode
    if selected_mode == "mock":
        if name == "mock":
            return MockProvider()
        if name in {"openai", "gemini"}:
            # In mock mode provider names remain selectable without credentials/network.
            return MockProvider(f"Mock {name} response: message received.")
    elif selected_mode == "live":
        if name == "openai":
            return OpenAIProvider(settings)
        if name == "gemini":
            return GeminiProvider(settings)
        if name == "mock":
            return MockProvider()
    raise ValueError(f"Unknown provider '{name}'. Choose mock, openai, or gemini.")


def classify_provider_error(exc: Exception) -> str:
    """Classify common HTTP status failures and state the appropriate action."""
    status = getattr(exc, "status_code", None)
    if status is None:
        status = getattr(exc, "status", None)
    if status == 401:
        return "401 Unauthorized: check API key and provider configuration; do not retry unchanged."
    if status == 429:
        return "429 Rate limited: wait, then retry with backoff."
    if status == 503:
        return "503 Service unavailable: temporary provider failure; retry later with backoff."
    return f"Provider error: {exc}"
