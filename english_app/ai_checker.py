"""Optional AI grammar check with Claude.

The rule-based checker in ``grammar.py`` only knows a fixed list of mistakes.
This module asks Claude to check any sentence and explain each fix in English
and Thai, plus suggest how a native speaker would say it.

It is turned off by default. To turn it on:

1. ``pip install -r requirements-ai.txt``
2. Sign in: ``ant auth login`` (or set ``ANTHROPIC_API_KEY``).
3. Set ``ENABLE_AI_CHECKER=1`` in your ``.env`` file.
"""

from __future__ import annotations

import logging
import os

from pydantic import BaseModel, Field

from .grammar import Correction, GrammarResult

log = logging.getLogger(__name__)

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """\
You are a friendly, encouraging English tutor for a native Thai speaker.
Check the student's English text for grammar, spelling, word choice and
unnatural phrasing.

- corrected: the text with only the mistakes fixed. Keep the student's meaning
  and words wherever they are already correct.
- corrections: one item per fix. "before" and "after" are the short pieces of
  text that changed. Explain why in simple English (explanation_en) and in
  natural Thai (explanation_th). If it helps, say how Thai grammar causes the
  mistake. If the text has no mistakes, return an empty list.
- natural: how a native speaker would most naturally say the same thing.
"""


class AICorrection(BaseModel):
    title: str = Field(description="A short name for the rule, e.g. 'Past tense'")
    before: str
    after: str
    explanation_en: str
    explanation_th: str


class AIResult(BaseModel):
    corrected: str
    corrections: list[AICorrection]
    natural: str


class AICheckerError(RuntimeError):
    """Raised when the AI check cannot be done (not set up, network error...)."""


def ai_enabled() -> bool:
    """True when the user turned the AI checker on and the SDK is installed."""
    if os.environ.get("ENABLE_AI_CHECKER", "0").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        log.warning("ENABLE_AI_CHECKER is on, but the 'anthropic' package is not installed.")
        return False
    return True


def ai_check_grammar(text: str) -> GrammarResult:
    """Check ``text`` with Claude. Raises ``AICheckerError`` on any failure."""
    import anthropic

    try:
        client = anthropic.Anthropic()
        response = client.beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": text}],
            output_format=AIResult,
            output_config={"effort": "low"},
            # If the model declines a request, the API retries it on a
            # fallback model chosen by the server.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.AuthenticationError as exc:
        raise AICheckerError(
            "Claude API sign-in failed. Run `ant auth login` or set ANTHROPIC_API_KEY."
        ) from exc
    except anthropic.RateLimitError as exc:
        raise AICheckerError("Too many requests. Please wait a minute and try again.") from exc
    except anthropic.APIStatusError as exc:
        raise AICheckerError(f"The Claude API returned an error ({exc.status_code}).") from exc
    except anthropic.APIConnectionError as exc:
        raise AICheckerError("Could not connect to the Claude API.") from exc

    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise AICheckerError("The AI could not check this text. The basic checker was used.")

    result: AIResult = response.parsed_output
    return GrammarResult(
        original=text,
        corrected=result.corrected,
        corrections=[
            Correction(c.title, c.before, c.after, c.explanation_en, c.explanation_th)
            for c in result.corrections
        ],
        natural=result.natural,
        source="ai",
    )
