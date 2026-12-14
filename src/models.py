from dataclasses import dataclass, field
from time import time


@dataclass
class ChatResult:
    provider: str
    text: str
    status: str = "ok"
    error: str | None = None
    latency_ms: float = 0.0
    usage_estimate: dict = field(default_factory=dict)

    def normalized(self) -> dict:
        return {
            "provider": self.provider,
            "text": self.text,
            "status": self.status,
            "error": self.error,
            "latency_ms": round(self.latency_ms, 2),
            "usage_estimate": self.usage_estimate,
        }


@dataclass
class Conversation:
    conversation_id: str
    messages: list[dict] = field(default_factory=list)
    max_turns: int = 5

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        # A turn is one user message and one assistant message; retain at most 5 pairs.
        self.messages = self.messages[-(self.max_turns * 2):]
