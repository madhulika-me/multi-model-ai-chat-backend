from time import perf_counter
from .models import ChatResult, Conversation
from .providers import ProviderError

MAX_PROMPT_CHARS = 2000


def validate_prompt(prompt: str) -> str:
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Message cannot be blank.")
    if len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"Message is too long (maximum {MAX_PROMPT_CHARS} characters).")
    return prompt.strip()


def estimate_usage(prompt: str, response: str, input_price=0.15, output_price=0.60) -> dict:
    """Illustrative only: hypothetical USD price per million tokens."""
    input_tokens = max(1, (len(prompt) + 3) // 4)
    output_tokens = (len(response) + 3) // 4
    cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    return {
        "input_tokens_approx": input_tokens,
        "output_tokens_approx": output_tokens,
        "estimated_cost_usd": round(cost, 8),
        "pricing_note": "Illustrative hypothetical rates: $0.15/M input and $0.60/M output tokens; not live pricing.",
    }


def send_message(provider, prompt: str) -> ChatResult:
    clean_prompt = validate_prompt(prompt)
    start = perf_counter()
    try:
        result = provider.complete(clean_prompt)
        result.latency_ms = result.latency_ms or (perf_counter() - start) * 1000
        result.usage_estimate = estimate_usage(clean_prompt, result.text)
        return result
    except ProviderError as exc:
        return ChatResult(getattr(provider, "name", "unknown"), "", status="error",
                          error=str(exc), latency_ms=(perf_counter() - start) * 1000)
