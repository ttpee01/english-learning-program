import pytest

from english_app import create_app


@pytest.fixture
def app(monkeypatch):
    # Make sure tests never call the real Claude API.
    monkeypatch.setenv("ENABLE_AI_CHECKER", "0")
    return create_app({"TESTING": True, "SECRET_KEY": "test"})


@pytest.fixture
def client(app):
    return app.test_client()
