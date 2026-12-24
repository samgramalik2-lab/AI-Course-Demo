"""Choose Qwen or Claude. Both give you a chat with the same .send(text) -> reply.

Pick one with LLM_PROVIDER=qwen or LLM_PROVIDER=claude in .env, or pass --provider to chat.py.
"""
import os
from pathlib import Path

import anthropic
import openai
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

PROVIDERS = ("qwen", "claude")


class LLMError(Exception):
    """A failure explained in plain words, safe to show the user."""


def provider_name(choice: str | None = None) -> str:
    name = (choice or os.getenv("LLM_PROVIDER", "") or "qwen").strip().lower()
    if name not in PROVIDERS:
        raise LLMError(f"Unknown provider {name!r}. Use one of: {', '.join(PROVIDERS)}.")
    return name


class QwenChat:
    """The original Qwen chat: OpenAI-style API, only recent messages sent."""
    label = "Qwen"

    def __init__(self, system: str, api=None, model: str | None = None):
        import qwen  # Imported here so Claude users do not need the Qwen settings.
        self.api, self.model = api or qwen.client(), model or qwen.model()
        self.system = {"role": "system", "content": system}
        self.messages: list[dict] = []

    def send(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        try:
            # Not streamed: some gateways in front of Qwen do not support stream=True.
            # Only recent messages are sent, so long chats fit a small (8,192 token) context window.
            response = self.api.chat.completions.create(
                model=self.model, messages=[self.system, *self.messages[-9:]], max_tokens=1000)
        except openai.OpenAIError as error:
            self.messages.pop()
            raise LLMError(f"Qwen request failed: {error}") from error
        reply = response.choices[0].message.content or ""
        self.messages.append({"role": "assistant", "content": reply})
        return reply


class ClaudeChat:
    """Chat with Claude. Claude has a large context window, so the whole chat is sent each time."""
    label = "Claude"

    def __init__(self, system: str, api=None):
        import claude
        self.claude, self.system = claude, system
        self.api, self.model = api, claude.model()
        self.messages: list = []

    def send(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        try:
            if self.api is None:
                self.api = self.claude.client()
            response = self.claude.create(self.messages, system=self.system, api=self.api)
        except Exception as error:
            self.messages.pop()
            raise LLMError(explain_claude_error(error)) from error
        if response.stop_reason == "refusal":
            self.messages.pop()
            raise LLMError("Claude declined to answer that request. Try rephrasing it.")
        # Keep Claude's reply exactly as it came back (thinking blocks too): the API checks them next turn.
        self.messages.append({"role": "assistant", "content": response.content})
        reply = self.claude.text_of(response)
        if response.stop_reason == "max_tokens":
            reply += "\n[The reply was cut off because it reached the length limit.]"
        return reply


def explain_claude_error(error: Exception) -> str:
    """Turn an SDK error into a message a beginner can act on. Most specific errors first."""
    if isinstance(error, anthropic.AuthenticationError):
        return "Claude rejected your credentials. Check ANTHROPIC_API_KEY in .env, or sign in again."
    if isinstance(error, anthropic.PermissionDeniedError):
        return "Your Claude credentials are not allowed to use this model or feature."
    if isinstance(error, anthropic.NotFoundError):
        return "Claude model not found. Check CLAUDE_MODEL in .env."
    if isinstance(error, anthropic.RateLimitError):
        return "Too many requests to Claude right now. Wait a minute and try again."
    if isinstance(error, anthropic.BadRequestError):
        return f"Claude could not accept the request: {error.message}"
    if isinstance(error, anthropic.APIStatusError):
        return f"Claude API error {error.status_code}. Try again in a moment."
    if isinstance(error, anthropic.APIConnectionError):
        return "Could not reach the Claude API. Check your internet connection."
    if isinstance(error, TypeError) and "authentication" in str(error):
        return "No Claude credentials found. Set ANTHROPIC_API_KEY in .env, or run `ant auth login`."
    raise error  # Not an API problem: a bug, so show the real error.


def open_chat(provider: str | None = None, system: str = "You are a helpful assistant."):
    return ClaudeChat(system) if provider_name(provider) == "claude" else QwenChat(system)
