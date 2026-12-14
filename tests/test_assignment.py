import asyncio
import pytest
from src.config import Settings, ConfigurationError
from src.providers import MockProvider, select_provider, classify_provider_error
from src.chat import validate_prompt, send_message
from src.models import Conversation
from src.streaming import collect_stream
from src.tools import dispatch_tool_calls


def test_provider_selection_rejects_unknown():
    with pytest.raises(ValueError, match="Unknown provider"):
        select_provider("not-a-provider", Settings())


def test_blank_and_oversized_prompts_rejected():
    with pytest.raises(ValueError, match="blank"):
        validate_prompt("  \n")
    with pytest.raises(ValueError, match="too long"):
        validate_prompt("x" * 2001)
    assert validate_prompt("hi") == "hi"


def test_missing_openai_key_fails_locally_before_network():
    settings = Settings(openai_api_key=None, mode="live")
    with pytest.raises(ConfigurationError, match="No network request was made"):
        select_provider("openai", settings)


def test_fixture_valid_empty_and_exception_ui_results():
    provider = MockProvider("Fixture reply")
    valid = send_message(provider, "hello")
    assert valid.normalized()["text"] == "Fixture reply"
    assert valid.status == "ok"
    empty = send_message(provider, "__EMPTY__")
    assert empty.status == "empty"
    assert empty.text == ""
    error = send_message(provider, "__RAISE__")
    assert error.status == "error"
    assert "Simulated provider failure" in error.error


def test_conversations_are_isolated_and_capped_at_five_turns():
    first = Conversation("A")
    second = Conversation("B")
    for i in range(7):
        first.add("user", f"first-{i}")
        first.add("assistant", f"answer-{i}")
    second.add("user", "only-second")
    assert len(first.messages) == 10
    assert len(second.messages) == 1
    assert all("first-" in m["content"] or "answer-" in m["content"] for m in first.messages)
    assert second.messages[0]["content"] == "only-second"


def test_stream_three_chunks_and_interruption():
    assert asyncio.run(collect_stream()) == "Hello, world!"
    with pytest.raises(ConnectionError, match="interrupted"):
        asyncio.run(collect_stream(interrupt_after=2))


def test_dispatch_only_first_tool_call_and_unknown_name_rejected():
    calls = [
        {"name": "get_weather", "arguments": {"city": "Guntur"}},
        {"name": "unknown_tool", "arguments": {}},
    ]
    result = dispatch_tool_calls(calls)
    assert len(result) == 1
    assert result[0]["city"] == "Guntur"
    with pytest.raises(ValueError, match="Unknown tool"):
        dispatch_tool_calls([{"name": "unknown_tool", "arguments": {}}])


@pytest.mark.parametrize("status,expected", [
    (401, "check API key"),
    (429, "retry with backoff"),
    (503, "temporary provider failure"),
])
def test_http_error_classification(status, expected):
    class FakeHTTPError(Exception):
        status_code = status
    assert expected in classify_provider_error(FakeHTTPError("simulated"))


def test_usage_estimate_is_explicitly_hypothetical():
    result = send_message(MockProvider("ok"), "independent test input")
    assert "hypothetical" in result.usage_estimate["pricing_note"]
    assert result.usage_estimate["estimated_cost_usd"] >= 0
