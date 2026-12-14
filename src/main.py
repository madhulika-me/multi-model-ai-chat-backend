"""Interactive command-line chat. Default mode is offline mock mode."""
from .config import Settings, ConfigurationError
from .providers import select_provider
from .chat import send_message


def main():
    settings = Settings.from_env()
    print("Multi-Model AI Chat Backend")
    print("Providers: mock, openai, gemini | type 'exit' to quit")
    provider_name = input("Choose provider: ").strip().lower()
    try:
        provider = select_provider(provider_name, settings)
    except (ValueError, ConfigurationError) as exc:
        print(f"Local configuration error: {exc}")
        return

    while True:
        try:
            prompt = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if prompt.strip().lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        try:
            result = send_message(provider, prompt)
            print(f"Assistant [{result.status}]: {result.text or result.error or '(empty response)'}")
        except ValueError as exc:
            print(f"Input error: {exc}")
        except Exception as exc:  # Keep the CLI usable for unexpected provider failures.
            print(f"Chat error: {exc}")


if __name__ == "__main__":
    main()
