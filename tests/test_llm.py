"""Tests for provider selection, both chats, error messages and the chat loop.

They use fake clients, so they need no API key and make no network calls. Run: uv run pytest
"""
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2
import openai
import pytest

import chat
import claude
import llm


# ---- fakes ----

class FakeClaudeAPI:
    """Stands in for anthropic.Anthropic(): records each request and returns a set response."""

    def __init__(self, response=None, error=None):
        self.calls, self.response, self.error = [], response, error
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        if self.error:
            raise self.error
        return self.response


def claude_response(*texts, stop_reason="end_turn"):
    blocks = [SimpleNamespace(type="thinking", thinking="")]
    blocks += [SimpleNamespace(type="text", text=text) for text in texts]
    return SimpleNamespace(content=blocks, stop_reason=stop_reason)


class FakeQwenAPI:
    def __init__(self, reply="hi", error=None):
        self.calls, self.reply, self.error = [], reply, error
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        message = SimpleNamespace(content=self.reply)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def http_error(cls, status):
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls("error", response=httpx2.Response(status, request=request), body=None)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in ("LLM_PROVIDER", "CLAUDE_MODEL", "CLAUDE_FALLBACKS"):
        monkeypatch.delenv(name, raising=False)


# ---- choosing a provider ----

def test_provider_defaults_to_qwen():
    assert llm.provider_name() == "qwen"


def test_provider_from_env_and_argument(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", " Claude ")
    assert llm.provider_name() == "claude"
    assert llm.provider_name("qwen") == "qwen"  # --provider wins over .env


def test_unknown_provider_is_a_clear_error():
    with pytest.raises(llm.LLMError, match="Unknown provider 'gpt'"):
        llm.provider_name("gpt")


# ---- Qwen (unchanged behaviour) ----

def test_qwen_sends_system_and_only_recent_messages():
    api = FakeQwenAPI(reply="ok")
    qwen_chat = llm.QwenChat("Be brief.", api=api, model="qwen-test")
    for number in range(6):
        assert qwen_chat.send(f"message {number}") == "ok"
    sent = api.calls[-1]["messages"]
    assert sent[0] == {"role": "system", "content": "Be brief."}
    assert len(sent) == 10 and sent[-1]["content"] == "message 5"


def test_qwen_failure_forgets_the_message():
    api = FakeQwenAPI(error=openai.APIConnectionError(request=httpx2.Request("POST", "http://x")))
    qwen_chat = llm.QwenChat("Be brief.", api=api, model="qwen-test")
    with pytest.raises(llm.LLMError, match="Qwen request failed"):
        qwen_chat.send("hello")
    assert qwen_chat.messages == []


# ---- Claude ----

def test_claude_chat_sends_whole_history_and_returns_text():
    api = FakeClaudeAPI(claude_response("Hello", " there"))
    claude_chat = llm.ClaudeChat("Be brief.", api=api)
    assert claude_chat.send("hi") == "Hello there"
    claude_chat.send("again")
    request = api.calls[-1]
    assert request["model"] == "claude-opus-5-5"
    assert request["system"] == "Be brief."
    assert request["fallbacks"] == "default" and request["betas"] == [claude.FALLBACK_BETA]
    assert [m["role"] for m in request["messages"]] == ["user", "assistant", "user"]
    # The reply is kept exactly as Claude sent it, thinking block included.
    assert request["messages"][1]["content"][0].type == "thinking"


def test_claude_model_and_fallbacks_come_from_env(monkeypatch):
    monkeypatch.setenv("CLAUDE_MODEL", "claude-sonnet-5-5")
    monkeypatch.setenv("CLAUDE_FALLBACKS", "off")
    api = FakeClaudeAPI(claude_response("ok"))
    llm.ClaudeChat("s", api=api).send("hi")
    assert api.calls[0]["model"] == "claude-sonnet-5-5"
    assert "fallbacks" not in api.calls[0] and "betas" not in api.calls[0]


def test_claude_refusal_is_reported_and_forgotten():
    claude_chat = llm.ClaudeChat("s", api=FakeClaudeAPI(claude_response("", stop_reason="refusal")))
    with pytest.raises(llm.LLMError, match="declined"):
        claude_chat.send("hi")
    assert claude_chat.messages == []


def test_claude_cut_off_reply_says_so():
    claude_chat = llm.ClaudeChat("s", api=FakeClaudeAPI(claude_response("Long", stop_reason="max_tokens")))
    assert claude_chat.send("hi").startswith("Long\n[The reply was cut off")


@pytest.mark.parametrize("error, expected", [
    (http_error(anthropic.AuthenticationError, 401), "rejected your credentials"),
    (http_error(anthropic.NotFoundError, 404), "Check CLAUDE_MODEL"),
    (http_error(anthropic.RateLimitError, 429), "Too many requests"),
    (http_error(anthropic.InternalServerError, 500), "API error 500"),
    (anthropic.APIConnectionError(request=httpx2.Request("POST", "https://x")), "internet connection"),
    (TypeError("Could not resolve authentication method."), "No Claude credentials found"),
])
def test_claude_errors_become_plain_messages(error, expected):
    claude_chat = llm.ClaudeChat("s", api=FakeClaudeAPI(error=error))
    with pytest.raises(llm.LLMError, match=expected):
        claude_chat.send("hi")
    assert claude_chat.messages == []


def test_unexpected_errors_are_not_hidden():
    with pytest.raises(ZeroDivisionError):
        llm.explain_claude_error(ZeroDivisionError())


def test_empty_key_does_not_hide_a_sign_in(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "  ")
    monkeypatch.setattr(anthropic, "Anthropic", lambda: "client")
    assert claude.client() == "client"
    assert "ANTHROPIC_API_KEY" not in __import__("os").environ


# ---- the terminal chat ----

def test_chat_loop_keeps_going_after_an_error(monkeypatch, capsys):
    class FlakyChat:
        label, model = "Claude", "claude-test"
        replies = iter([llm.LLMError("boom"), "fine"])

        def send(self, text):
            reply = next(self.replies)
            if isinstance(reply, Exception):
                raise reply
            return reply

    monkeypatch.setattr(llm, "open_chat", lambda provider: FlakyChat())
    typed = iter(["one", "two", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(typed))
    assert chat.main(["--provider", "claude"]) == 0
    output = capsys.readouterr().out
    assert "Request failed: boom" in output and "Claude: fine" in output


# ---- keys stay out of Git ----

def test_template_has_no_keys():
    root = Path(__file__).resolve().parent.parent
    for line in (root / ".env.example").read_text().splitlines():
        if line.endswith("_API_KEY=") or line.startswith("#") or "=" not in line:
            continue
        assert "KEY" not in line.split("=")[0], f"a key has a value in .env.example: {line.split('=')[0]}"
