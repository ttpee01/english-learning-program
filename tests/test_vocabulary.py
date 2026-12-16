import re
from datetime import date, timedelta

from english_app.vocabulary import (
    CHOICES_PER_QUESTION,
    WORDS_PER_DAY,
    blank_out,
    build_quiz,
    daily_words,
    grade_quiz,
    load_words,
)

DAY = date(2026, 12, 16)


def test_word_list_is_valid():
    words = load_words()
    assert len(words) >= 50
    assert len({w.word for w in words}) == len(words), "duplicate words"
    for w in words:
        assert w.word and w.thai and w.example and w.pos
        # The fill-in-the-blank quiz needs the word inside its example sentence.
        assert re.search(rf"\b{re.escape(w.word)}\b", w.example, re.IGNORECASE), w.word


def test_daily_words_are_stable_for_a_day():
    assert daily_words(DAY) == daily_words(DAY)
    assert len(daily_words(DAY)) == WORDS_PER_DAY


def test_every_word_appears_before_repeating():
    group_count = len(load_words()) // WORDS_PER_DAY
    seen = set()
    for i in range(group_count):
        seen.update(w.word for w in daily_words(DAY + timedelta(days=i)))
    assert len(seen) == group_count * WORDS_PER_DAY


def test_blank_out():
    assert blank_out("I prefer tea to coffee.", "prefer") == "I _____ tea to coffee."


def test_quiz_questions_have_the_answer_in_choices():
    quiz = build_quiz(DAY)
    assert len(quiz) == WORDS_PER_DAY
    for q in quiz:
        assert q.answer in q.choices
        assert len(q.choices) == CHOICES_PER_QUESTION
        assert len(set(q.choices)) == CHOICES_PER_QUESTION
    assert {q.kind for q in quiz} == {"meaning", "blank"}


def test_quiz_is_the_same_when_rebuilt():
    assert [q.choices for q in build_quiz(DAY)] == [q.choices for q in build_quiz(DAY)]


def test_grade_quiz():
    quiz = build_quiz(DAY)
    answers = {f"q{i}": q.answer for i, q in enumerate(quiz)}
    answers["q0"] = "wrong answer"
    result = grade_quiz(quiz, answers)
    assert result.score == len(quiz) - 1
    assert result.details[0]["correct"] is False
    assert result.percent == 80
