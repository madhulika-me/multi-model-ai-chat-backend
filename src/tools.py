"""Minimal function/tool dispatcher: at most one tool call is accepted."""


def get_weather(city: str) -> dict:
    return {"city": city, "forecast": "Sunny (sample data)"}


TOOLS = {"get_weather": get_weather}


def dispatch_tool_calls(tool_calls: list[dict]) -> list[dict]:
    if not tool_calls:
        return []
    first = tool_calls[0]
    name = first.get("name")
    if name not in TOOLS:
        raise ValueError(f"Unknown tool name: {name}")
    arguments = first.get("arguments", {})
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be an object.")
    return [TOOLS[name](**arguments)]
