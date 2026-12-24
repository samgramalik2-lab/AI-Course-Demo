"""Chat with Qwen or Claude in the terminal.

Run: uv run chat.py                    (uses LLM_PROVIDER from .env, or Qwen if it is not set)
     uv run chat.py --provider claude
"""
import argparse

import llm


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--provider", choices=llm.PROVIDERS, help="which model to chat with")
    args = parser.parse_args(argv)
    try:
        chat = llm.open_chat(args.provider)
    except llm.LLMError as error:
        print(error)
        return 1
    print(f"Chatting with {chat.model} ({chat.label}). Type 'exit' to stop.")
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if text.lower() in {"exit", "quit"}:
            return 0
        if not text:
            continue
        print(f"{chat.label}: ", end="", flush=True)
        try:
            print(chat.send(text) or "(no text in the reply)")
        except llm.LLMError as error:
            print(f"\nRequest failed: {error}")


if __name__ == "__main__":
    raise SystemExit(main())
