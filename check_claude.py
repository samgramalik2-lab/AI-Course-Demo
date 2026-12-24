"""Check that the Claude API works with your settings. Run: uv run check_claude.py"""
import os
import sys

import claude
import llm


def main() -> int:
    if os.getenv("ANTHROPIC_API_KEY", "").strip():
        print("OK    ANTHROPIC_API_KEY is set (not shown)")
    else:
        print("NOTE  ANTHROPIC_API_KEY is empty, so trying an `ant auth login` sign-in instead")
    name = claude.model()
    try:
        api = claude.client()
        found = api.models.retrieve(name)  # Free: checks your credentials and the model name.
        print(f"OK    Model found: {found.display_name} ({found.id})")
        response = claude.create([{"role": "user", "content": "Say hello in five words."}],
                                 max_tokens=2000, api=api)
    except Exception as error:
        print(f"FAIL  {llm.explain_claude_error(error)}")
        print("\nClaude: not ready.")
        return 1
    if response.stop_reason == "refusal":
        print("FAIL  Claude declined the test message.")
        return 1
    print(f"OK    Chat\n        Claude said: {claude.text_of(response)}")
    print("\nClaude: ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
