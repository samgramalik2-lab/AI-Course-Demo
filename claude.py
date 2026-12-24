"""Shared connection to the Claude API from Anthropic. Import this from your app.

Your credentials never go in code. The Anthropic SDK finds them by itself, in this order:
ANTHROPIC_API_KEY (from .env or your terminal), then a sign-in made with `ant auth login`.
"""
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

DEFAULT_MODEL = "claude-opus-5-5"
# If Claude's safety checks decline a request, the API retries it on another Claude model
# inside the same call. Set CLAUDE_FALLBACKS=off in .env to turn this off.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


def model() -> str:
    return os.getenv("CLAUDE_MODEL", "").strip() or DEFAULT_MODEL


def client() -> anthropic.Anthropic:
    # An empty ANTHROPIC_API_KEY= line in .env would hide an `ant auth login` sign-in, so drop it.
    if not os.getenv("ANTHROPIC_API_KEY", "").strip():
        os.environ.pop("ANTHROPIC_API_KEY", None)
    return anthropic.Anthropic()


def create(messages: list, *, system: str | None = None, max_tokens: int = 16000,
           api: anthropic.Anthropic | None = None):
    """Send one request to Claude and return the full response."""
    extra = {"system": system} if system else {}
    if os.getenv("CLAUDE_FALLBACKS", "on").strip().lower() != "off":
        extra.update(betas=[FALLBACK_BETA], fallbacks="default")
    return (api or client()).beta.messages.create(
        model=model(), max_tokens=max_tokens, messages=messages, **extra)


def text_of(response) -> str:
    """Claude replies in blocks (text, thinking and others). Join the text ones."""
    return "".join(block.text for block in response.content if block.type == "text")


def ask(prompt: str, *, system: str | None = None, max_tokens: int = 16000) -> str:
    """One question, one answer. The simplest way to use Claude from your own code."""
    return text_of(create([{"role": "user", "content": prompt}], system=system, max_tokens=max_tokens))
