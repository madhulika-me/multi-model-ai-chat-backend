"""Configuration helpers. Secrets are read from environment variables only."""
from dataclasses import dataclass
import os


class ConfigurationError(RuntimeError):
    """Raised locally when provider credentials/configuration are missing."""


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    mode: str = "mock"

    @classmethod
    def from_env(cls) -> "Settings":
        mode = os.getenv("CHAT_MODE", "mock").strip().lower()
        if mode not in {"mock", "live"}:
            raise ConfigurationError("CHAT_MODE must be either 'mock' or 'live'.")
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            mode=mode,
        )

    def require_key(self, provider: str) -> str:
        """Validate credentials before constructing a client or making a request."""
        key = {
            "openai": self.openai_api_key,
            "gemini": self.gemini_api_key,
        }.get(provider)
        if not key:
            variable = "OPENAI_API_KEY" if provider == "openai" else "GEMINI_API_KEY"
            raise ConfigurationError(
                f"Missing credentials: set {variable} before using {provider}. "
                "No network request was made."
            )
        return key
