"""English Learning Program: a small Flask web app.

Run it with:  flask --app english_app run --debug
"""

from __future__ import annotations

import os
from datetime import date

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from .grammar import check_grammar
from .vocabulary import build_quiz, daily_words, grade_quiz

MAX_TEXT_LENGTH = 1000  # characters allowed in the grammar checker


def _ai_module():
    """Return the AI checker module if it is installed and turned on, else None."""
    try:
        from . import ai_checker
    except ImportError:  # 'anthropic' / 'pydantic' not installed
        return None
    return ai_checker if ai_checker.ai_enabled() else None


def _parse_day(value: str | None) -> date:
    """Read a date like 2026-12-16 from the URL or form (default: today)."""
    if not value:
        return date.today()
    try:
        return date.fromisoformat(value)
    except ValueError:
        abort(400, description="Invalid date. Use the format YYYY-MM-DD.")


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask app (the "application factory" pattern)."""
    try:
        from dotenv import load_dotenv

        load_dotenv()  # read settings from a .env file, if there is one
    except ImportError:
        pass

    app = Flask(__name__)
    app.config.from_mapping(SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"))
    if test_config:
        app.config.update(test_config)

    @app.context_processor
    def inject_globals():
        return {"ai_available": _ai_module() is not None}

    @app.route("/")
    def home():
        return render_template("index.html", words=daily_words(), today=date.today())

    @app.route("/vocabulary")
    def vocabulary():
        day = _parse_day(request.args.get("day"))
        return render_template("vocabulary.html", words=daily_words(day), day=day)

    @app.route("/quiz", methods=["GET", "POST"])
    def quiz():
        day = _parse_day(request.values.get("day"))
        questions = build_quiz(day)
        if request.method == "POST":
            result = grade_quiz(questions, request.form.to_dict())
            return render_template("quiz_result.html", result=result, day=day)
        return render_template("quiz.html", questions=questions, day=day)

    @app.route("/grammar", methods=["GET", "POST"])
    def grammar():
        text = ""
        result = None
        if request.method == "POST":
            text = request.form.get("text", "").strip()
            if not text:
                flash("Please type a sentence first.", "warning")
            elif len(text) > MAX_TEXT_LENGTH:
                flash(f"Please keep it under {MAX_TEXT_LENGTH} characters.", "warning")
            else:
                result = _check(text, use_ai=request.form.get("use_ai") == "on")
        return render_template("grammar.html", text=text, result=result)

    def _check(text: str, use_ai: bool):
        ai = _ai_module() if use_ai else None
        if ai is not None:
            try:
                return ai.ai_check_grammar(text)
            except ai.AICheckerError as exc:
                flash(str(exc), "warning")
        return check_grammar(text)

    @app.route("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.errorhandler(400)
    def bad_request(error):
        flash(getattr(error, "description", "Bad request."), "warning")
        return redirect(url_for("home"))

    return app
