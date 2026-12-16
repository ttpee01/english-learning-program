"""Daily vocabulary cards and quizzes.

How the daily words are chosen
------------------------------
All words are shuffled once with a fixed seed, then split into groups of
``WORDS_PER_DAY``. Each calendar day uses the next group, so you see every
word before any word repeats. The same date always gives the same words,
which means the quiz can be rebuilt on the server when you submit answers.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path

WORDS_PER_DAY = 5
CHOICES_PER_QUESTION = 4
_SHUFFLE_SEED = 2024
_DATA_FILE = Path(__file__).parent / "data" / "words.json"


@dataclass(frozen=True)
class Word:
    """One vocabulary card."""

    word: str
    pos: str  # part of speech, e.g. "verb"
    thai: str
    example: str


@dataclass
class Question:
    """One quiz question with multiple-choice answers."""

    kind: str  # "meaning" (choose the Thai meaning) or "blank" (fill in the blank)
    prompt: str
    choices: list[str]
    answer: str
    word: Word


@dataclass
class QuizResult:
    """The result of checking a user's answers."""

    score: int
    total: int
    details: list[dict] = field(default_factory=list)

    @property
    def percent(self) -> int:
        return round(100 * self.score / self.total) if self.total else 0


@lru_cache(maxsize=1)
def load_words() -> tuple[Word, ...]:
    """Load the word list from ``data/words.json`` (cached after the first call)."""
    with _DATA_FILE.open(encoding="utf-8") as f:
        raw = json.load(f)
    return tuple(Word(**item) for item in raw)


def _shuffled_words() -> list[Word]:
    words = list(load_words())
    random.Random(_SHUFFLE_SEED).shuffle(words)
    return words


def daily_words(day: date | None = None) -> list[Word]:
    """Return the ``WORDS_PER_DAY`` words for the given day (default: today)."""
    day = day or date.today()
    words = _shuffled_words()
    group_count = max(1, len(words) // WORDS_PER_DAY)
    group = day.toordinal() % group_count
    start = group * WORDS_PER_DAY
    return words[start : start + WORDS_PER_DAY]


def blank_out(sentence: str, word: str) -> str:
    """Replace ``word`` in ``sentence`` with ``_____`` (whole word, any case)."""
    return re.sub(rf"\b{re.escape(word)}\b", "_____", sentence, count=1, flags=re.IGNORECASE)


def build_quiz(day: date | None = None) -> list[Question]:
    """Build a quiz for the day's words.

    Questions alternate between two kinds:
    * "meaning": pick the Thai meaning of an English word.
    * "blank": pick the missing English word in the example sentence.
    """
    day = day or date.today()
    todays = daily_words(day)
    all_words = list(load_words())
    rng = random.Random(day.toordinal())
    questions: list[Question] = []

    for i, w in enumerate(todays):
        others = [o for o in all_words if o.word != w.word]
        distractors = rng.sample(others, CHOICES_PER_QUESTION - 1)

        if i % 2 == 0:
            kind = "meaning"
            prompt = f'What does "{w.word}" mean?'
            answer = w.thai
            choices = [answer] + [d.thai for d in distractors]
        else:
            kind = "blank"
            prompt = blank_out(w.example, w.word)
            answer = w.word
            # Use words with the same part of speech when possible, so the
            # question is not too easy.
            same_pos = [o for o in others if o.pos == w.pos]
            pool = same_pos if len(same_pos) >= CHOICES_PER_QUESTION - 1 else others
            choices = [answer] + [d.word for d in rng.sample(pool, CHOICES_PER_QUESTION - 1)]

        rng.shuffle(choices)
        questions.append(Question(kind=kind, prompt=prompt, choices=choices, answer=answer, word=w))

    return questions


def grade_quiz(questions: list[Question], answers: dict[str, str]) -> QuizResult:
    """Check answers. ``answers`` maps ``"q0"``, ``"q1"``... to the chosen text."""
    result = QuizResult(score=0, total=len(questions))
    for i, q in enumerate(questions):
        chosen = answers.get(f"q{i}", "")
        correct = chosen == q.answer
        result.score += int(correct)
        result.details.append(
            {"question": q, "chosen": chosen or "(no answer)", "correct": correct}
        )
    return result
