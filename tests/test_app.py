from datetime import date

from english_app.vocabulary import build_quiz, daily_words


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Today's words" in response.data


def test_vocabulary_page_shows_todays_words(client):
    response = client.get("/vocabulary?day=2026-12-16")
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    for w in daily_words(date(2026, 12, 16)):
        assert w.word in page
        assert w.thai in page


def test_bad_date_redirects_home(client):
    response = client.get("/vocabulary?day=not-a-date")
    assert response.status_code == 302


def test_quiz_flow(client):
    day = date(2026, 12, 16)
    page = client.get(f"/quiz?day={day.isoformat()}").get_data(as_text=True)
    assert 'name="q0"' in page

    answers = {f"q{i}": q.answer for i, q in enumerate(build_quiz(day))}
    answers["day"] = day.isoformat()
    result = client.post("/quiz", data=answers).get_data(as_text=True)
    assert "Your score: 5 / 5" in result


def test_grammar_page(client):
    response = client.post("/grammar", data={"text": "She don't like it"})
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "She doesn&#39;t like it." in page
    assert "basic rules" in page


def test_grammar_empty_input(client):
    page = client.post("/grammar", data={"text": ""}).get_data(as_text=True)
    assert "Please type a sentence first." in page


def test_ai_checkbox_hidden_when_ai_is_off(client):
    page = client.get("/grammar").get_data(as_text=True)
    assert "Use AI check" not in page


def test_healthz(client):
    assert client.get("/healthz").get_json() == {"status": "ok"}
