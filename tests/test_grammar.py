import pytest

from english_app.grammar import check_grammar, past_tense, third_person


@pytest.mark.parametrize(
    "wrong, right",
    [
        ("i am agree with you.", "I agree with you."),
        ("He is agree.", "He agrees."),
        ("There have many people in the park.", "There are many people in the park."),
        ("There has been a problem.", "There has been a problem."),
        ("I can to speak English.", "I can speak English."),
        ("She don't like spicy food.", "She doesn't like spicy food."),
        ("I doesn't know.", "I don't know."),
        ("I very like Thai food.", "I really like Thai food."),
        ("This is more better.", "This is better."),
        ("He gave me many informations.", "He gave me a lot of information."),
        ("Let's discuss about the plan.", "Let's discuss the plan."),
        ("I go to home at 6 pm.", "I go home at 6 pm."),
        ("We go to shopping on Sunday.", "We go shopping on Sunday."),
        ("Can you explain me?", "Can you explain to me?"),
        ("I listen music every day.", "I listen to music every day."),
        ("She is married with a doctor.", "She is married to a doctor."),
        ("It depends of the weather.", "It depends on the weather."),
        ("I live here since 3 years.", "I have lived here for 3 years."),
        ("She works here since 2020.", "She has worked here since 2020."),
        ("Please open the light.", "Please turn on the light."),
        ("Can you close the TV?", "Can you turn off the TV?"),
        ("It's same as before.", "It's the same as before."),
        ("People is very friendly.", "People are very friendly."),
        ("I very tired today.", "I am very tired today."),
        ("She happy.", "She is happy."),
        (
            "Yesterday I go to the market and buy some fruit.",
            "Yesterday I went to the market and bought some fruit.",
        ),
        ("Last week she is sick.", "Last week she was sick."),
        ("My friend live in Bangkok.", "My friend lives in Bangkok."),
        ("He study English every day.", "He studies English every day."),
        ("She watch TV at night.", "She watches TV at night."),
        ("I am boring at home.", "I am bored at home."),
        ("I ate a apple and an banana.", "I ate an apple and a banana."),
        ("It took a hour.", "It took an hour."),
        ("I shude go now.", "I should go now."),
        ("I want go to Japan.", "I want to go to Japan."),
        ("She doesn't like open the light.", "She doesn't like to turn on the light."),
        ("My mother very happy.", "My mother is very happy."),
        (
            "yesterday i go to home and my friend very tired.",
            "Yesterday I went home and my friend was very tired.",
        ),
        ("Last year my brother live in Chiang Mai.", "Last year my brother lived in Chiang Mai."),
        ("I know him for 5 years.", "I have known him for 5 years."),
        ("where do you live", "Where do you live?"),
        ("i like it", "I like it."),
    ],
)
def test_corrects_common_mistakes(wrong, right):
    assert check_grammar(wrong).corrected == right


@pytest.mark.parametrize(
    "sentence",
    [
        "I like it very much.",
        "You make me happy.",
        "Did he go to work?",
        "Can she swim?",
        "It works well.",
        "The same thing happened.",
        "She is a university student.",
        "It took an hour.",
        "He is an honest man.",
        "I stay in Japan for 2 weeks every year.",
        "I study for 2 hours every day.",
        "There has been a problem.",
        "I really want to improve my English.",
        "I need help.",
        "I need work.",
    ],
)
def test_leaves_correct_sentences_alone(sentence):
    result = check_grammar(sentence)
    assert result.corrected == sentence
    assert result.is_correct


def test_every_correction_has_english_and_thai_explanations():
    result = check_grammar("yesterday i go to home and she don't like it")
    assert result.corrections
    for c in result.corrections:
        assert c.explanation_en and c.explanation_th
        assert c.before != c.after


def test_empty_text():
    result = check_grammar("   ")
    assert result.corrected == ""
    assert result.is_correct


@pytest.mark.parametrize(
    "verb, third, past",
    [
        ("go", "goes", "went"),
        ("study", "studies", "studied"),
        ("watch", "watches", "watched"),
        ("like", "likes", "liked"),
        ("stop", "stops", "stopped"),
        ("have", "has", "had"),
        ("play", "plays", "played"),
    ],
)
def test_verb_forms(verb, third, past):
    assert third_person(verb) == third
    assert past_tense(verb) == past
