"""Tests for the optional AI checker. The real Claude API is never called."""

from types import SimpleNamespace

import pytest

anthropic = pytest.importorskip("anthropic")  # skip if requirements-ai.txt is not installed

from english_app import ai_checker, create_app  # noqa: E402
from english_app.ai_checker import AICorrection, AIResult  # noqa: E402


class FakeMessages:
    def __init__(self, response):
        self.response = response
        self.kwargs = None

    def parse(self, **kwargs):
        self.kwargs = kwargs
        return self.response


def fake_client(response):
    messages = FakeMessages(response)
    client = SimpleNamespace(beta=SimpleNamespace(messages=messages))
    return client, messages


def test_ai_check_maps_the_response(monkeypatch):
    parsed = AIResult(
        corrected="I went home.",
        corrections=[
            AICorrection(
                title="Past tense",
                before="go",
                after="went",
                explanation_en="Finished time.",
                explanation_th="อดีต",
            )
        ],
        natural="I headed home.",
    )
    client, messages = fake_client(SimpleNamespace(stop_reason="end_turn", parsed_output=parsed))
    monkeypatch.setattr(anthropic, "Anthropic", lambda: client)

    result = ai_checker.ai_check_grammar("I go home yesterday.")

    assert result.source == "ai"
    assert result.corrected == "I went home."
    assert result.natural == "I headed home."
    assert result.corrections[0].explanation_th == "อดีต"
    assert messages.kwargs["model"] == ai_checker.MODEL


def test_ai_check_refusal_raises(monkeypatch):
    client, _ = fake_client(SimpleNamespace(stop_reason="refusal", parsed_output=None))
    monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
    with pytest.raises(ai_checker.AICheckerError):
        ai_checker.ai_check_grammar("text")


@pytest.fixture
def ai_client(monkeypatch):
    monkeypatch.setenv("ENABLE_AI_CHECKER", "1")
    return create_app({"TESTING": True, "SECRET_KEY": "test"}).test_client()


def test_app_falls_back_to_rules_when_ai_fails(monkeypatch, ai_client):
    def broken(text):
        raise ai_checker.AICheckerError("Could not connect to the Claude API.")

    monkeypatch.setattr(ai_checker, "ai_check_grammar", broken)
    page = ai_client.post("/grammar", data={"text": "She don't like it", "use_ai": "on"})
    html = page.get_data(as_text=True)
    assert "Could not connect to the Claude API." in html
    assert "basic rules" in html
    assert "Use AI check" in html
