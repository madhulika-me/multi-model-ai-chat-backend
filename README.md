# Week 02 – Multi-Model AI Chat Backend

A beginner-friendly Python CLI that can select `mock`, `openai`, or `gemini`. It defaults to **offline mock mode**, so the full test suite runs without credentials or network access.

## Requirements
- Python 3.10+
- `pytest` for tests
- For optional live mode: OpenAI Python SDK (`openai`) and/or Google Gen AI SDK (`google-genai`)

## Setup and exact execution commands

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m src.main
```

Choose `mock` at the prompt and chat. Type `exit` to quit. Blank and oversized prompts are rejected locally. The CLI catches normal input/provider errors and exits cleanly.

## Optional live provider mode
1. Set `CHAT_MODE=live` in your environment.
2. Set only the provider key you have permission to use (`OPENAI_API_KEY` or `GEMINI_API_KEY`). Never paste keys into source files or commit `.env`.
3. Run `python -m src.main`, choose the configured provider, and send one harmless short prompt.

The program checks the selected provider's key before constructing its SDK client. Missing credentials produce a local message and no network request. The example model identifiers in `providers.py` may need updating to models enabled for your account; verify model availability in the provider's current documentation before a live run. Live mode was not used for this offline evaluation.

## Architecture and API-key boundary

```text
[CLI / learner device]
        | user prompt
        v
[Application server / Python backend] ----> [Provider API: OpenAI or Gemini]
        |                                         ^
        | normalized ChatResult                    |
        +-----------------------------------------+

API key: held by the application server environment, never by the end user,
never returned in a response, and never committed to source control.
```

For this local practical, the CLI and application server run in one Python process. In a deployed system, the application server should be a separately hosted trusted backend. The browser/client must not contain provider secrets.

## Implemented lab requirements
1. Interactive CLI and provider selector.
2. Normalized result shape: provider, text, status, error, latency, usage estimate.
3. Client/server/provider boundary and API-key location documented above.
4. Credentials checked locally before SDK client creation/network use.
5. Strict provider selection; unknown names raise an error.
6. Valid, empty and exception fixtures with UI statuses tested.
7. Conversation objects are isolated and retain at most five user/assistant turns.
8. Async generator emits three chunks; collection and interruption are tested.
9. One valid tool call and an unknown tool are tested; only the first call is dispatched.
10. 401, 429 and 503 failures are classified with appropriate next steps.
11. Token usage/cost is illustrative only, using explicitly hypothetical prices.

## Evaluation evidence
See `evaluation.csv` and `outputs/sample_output.txt`. Actual results are written after running the offline tests. Test inputs include independent prompts and edge cases (blank, oversized, unknown provider, isolated conversations, and interrupted stream).

## Execution mode, latency and known limitations
- Evaluation execution mode: offline mock mode; no live provider request was made.
- Latency: local simulated calls; the test output records aggregate test duration. Individual result latency is measured locally and is not provider latency.
- Known limitations: no persistent conversation database; tool calling is a local dispatcher demonstration rather than provider-native function calling; hypothetical prices are not current provider prices; live model availability depends on the user's account and may change.

## Key observations
- Provider selection and credential validation happen before any live request.
- A normalized result keeps CLI output consistent across providers.
- Mock mode makes regression tests reproducible and avoids exposing credentials.
