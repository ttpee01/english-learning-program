"""A rule-based grammar checker for common mistakes made by Thai speakers.

Each ``Rule`` finds one kind of mistake with a regular expression, fixes it,
and explains the fix in English and in Thai.

The checker works offline and costs nothing, but it only knows the rules
below. For a smarter check of any sentence, see ``ai_checker.py``.

Adding a new rule
-----------------
1. Write a ``Rule(...)`` in ``RULES`` (order matters: rules run top to bottom).
2. Add a test in ``tests/test_grammar.py`` with a wrong and a right sentence.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field

# --------------------------------------------------------------------------
# Data types
# --------------------------------------------------------------------------

Replacement = str | Callable[[re.Match], str | None]


@dataclass
class Rule:
    """One grammar rule.

    ``replace`` is either a template like ``r"\\1 \\2"`` or a function that
    takes the regex match and returns the new text (or ``None`` to skip).
    ``condition`` is an optional regex: the rule only runs on sentences
    that contain it (for example, time words like "yesterday").
    """

    id: str
    title: str
    pattern: str
    replace: Replacement
    explanation_en: str
    explanation_th: str
    condition: str | None = None
    flags: int = re.IGNORECASE

    def __post_init__(self) -> None:
        self.regex = re.compile(self.pattern, self.flags)
        self.condition_regex = re.compile(self.condition, re.IGNORECASE) if self.condition else None


@dataclass
class Correction:
    """One fix that was made, with the reason."""

    title: str
    before: str
    after: str
    explanation_en: str
    explanation_th: str


@dataclass
class GrammarResult:
    """The full result of a check."""

    original: str
    corrected: str
    corrections: list[Correction] = field(default_factory=list)
    natural: str | None = None  # a more natural version (AI checker only)
    source: str = "rules"  # "rules" or "ai"

    @property
    def is_correct(self) -> bool:
        return not self.corrections


# --------------------------------------------------------------------------
# Word lists used by the rules
# --------------------------------------------------------------------------

MISSPELLINGS = {
    "shude": "should",
    "shoud": "should",
    "becuase": "because",
    "becasue": "because",
    "recieve": "receive",
    "untill": "until",
    "tommorow": "tomorrow",
    "tomorow": "tomorrow",
    "definately": "definitely",
    "wich": "which",
    "alot": "a lot",
    "beleive": "believe",
    "freind": "friend",
    "goverment": "government",
    "realy": "really",
    "begining": "beginning",
    "wierd": "weird",
    "neccessary": "necessary",
    "seperate": "separate",
    "occured": "occurred",
    "accomodation": "accommodation",
    "adress": "address",
    "busness": "business",
    "buisness": "business",
    "enviroment": "environment",
    "grammer": "grammar",
    "pronounciation": "pronunciation",
    "wanna": "want to",
    "gonna": "going to",
}

# Irregular past tense forms.
IRREGULAR_PAST = {
    "go": "went",
    "do": "did",
    "have": "had",
    "eat": "ate",
    "drink": "drank",
    "come": "came",
    "see": "saw",
    "buy": "bought",
    "make": "made",
    "take": "took",
    "get": "got",
    "read": "read",
    "write": "wrote",
    "speak": "spoke",
    "teach": "taught",
    "think": "thought",
    "say": "said",
    "know": "knew",
    "feel": "felt",
    "run": "ran",
    "sleep": "slept",
    "meet": "met",
    "leave": "left",
    "find": "found",
    "give": "gave",
    "tell": "told",
    "sit": "sat",
    "stand": "stood",
    "bring": "brought",
    "sing": "sang",
    "swim": "swam",
    "pay": "paid",
    "sell": "sold",
    "send": "sent",
    "spend": "spent",
    "lose": "lost",
    "forget": "forgot",
}

REGULAR_VERBS = [
    "like",
    "want",
    "need",
    "work",
    "live",
    "play",
    "study",
    "watch",
    "love",
    "use",
    "try",
    "help",
    "look",
    "cook",
    "walk",
    "stay",
    "finish",
    "wash",
    "miss",
    "fix",
    "visit",
    "call",
    "start",
    "stop",
    "travel",
    "clean",
    "talk",
    "listen",
    "open",
    "close",
    "wait",
    "plan",
    "shop",
    "learn",
    "practice",
    "enjoy",
    "arrive",
    "move",
    "dance",
    "ask",
    "answer",
]

BASE_VERBS = sorted(set(IRREGULAR_PAST) | set(REGULAR_VERBS))

ADJECTIVES = [
    "happy",
    "sad",
    "tired",
    "busy",
    "hungry",
    "thirsty",
    "sleepy",
    "hot",
    "cold",
    "good",
    "bad",
    "sick",
    "ill",
    "beautiful",
    "angry",
    "bored",
    "boring",
    "excited",
    "worried",
    "fine",
    "ready",
    "sorry",
    "late",
    "full",
    "free",
    "interesting",
    "important",
    "expensive",
    "cheap",
    "delicious",
    "difficult",
    "easy",
    "nervous",
    "afraid",
    "scared",
    "sure",
    "right",
    "wrong",
    "lucky",
    "kind",
    "handsome",
    "pretty",
    "smart",
    "lazy",
]

# Verbs that are (almost) never nouns, used by the "want to" rule.
TO_VERBS = [
    "go",
    "eat",
    "buy",
    "see",
    "learn",
    "speak",
    "make",
    "take",
    "get",
    "come",
    "write",
    "find",
    "give",
    "tell",
    "meet",
    "leave",
    "bring",
    "swim",
    "travel",
    "improve",
    "turn",
    "become",
    "listen",
    "talk",
    "live",
    "stay",
    "sing",
    "know",
    "understand",
    "ask",
    "send",
    "pay",
    "sell",
    "borrow",
    "lend",
    "explain",
    "visit",
    "watch",
    "cook",
    "be",
]

UNCOUNTABLE = [
    "information",
    "advice",
    "homework",
    "furniture",
    "luggage",
    "baggage",
    "equipment",
    "knowledge",
    "feedback",
    "news",
    "research",
    "software",
    "traffic",
    "weather",
]

# Words that come before a subject in a question or with "let/make", e.g.
# "Did he go?" or "Can she swim?". After these, the base verb is correct.
AUXILIARIES = {
    "do",
    "does",
    "did",
    "can",
    "could",
    "will",
    "would",
    "shall",
    "should",
    "may",
    "might",
    "must",
    "let",
    "make",
    "makes",
    "made",
    "help",
    "helps",
    "saw",
    "see",
    "watch",
    "watched",
    "hear",
    "heard",
    "why",
    "doesn't",
    "didn't",
    "won't",
    "can't",
}

# Words after which "you" / "it" is probably the subject of a new clause.
CLAUSE_STARTERS = {
    "",
    "and",
    "but",
    "because",
    "so",
    "when",
    "if",
    "that",
    "then",
    "now",
    "today",
    "tonight",
    "yesterday",
    "also",
    "maybe",
    "sometimes",
    "usually",
    "always",
    "often",
    "think",
    "hope",
    "know",
    "said",
    "says",
}

QUESTION_STARTERS = {
    "what",
    "where",
    "when",
    "why",
    "who",
    "whom",
    "whose",
    "which",
    "how",
    "can",
    "could",
    "do",
    "does",
    "did",
    "is",
    "are",
    "am",
    "was",
    "were",
    "will",
    "would",
    "should",
    "shall",
    "may",
    "might",
    "have",
    "has",
}

PAST_TIME_WORDS = (
    r"\b(yesterday|last\s+(night|week|weekend|month|year|monday|tuesday|wednesday|thursday|"
    r"friday|saturday|sunday|time)|\d+\s+\w+\s+ago|(a|one|two|three|four|five|many|few)\s+"
    r"\w+\s+ago|this\s+morning)\b"
)

SUBJECT_3RD = (
    r"he|she|it|(?:my|his|her|our|your|their)\s+(?:mother|father|mom|dad|friend|brother|"
    r"sister|boss|teacher|son|daughter|wife|husband|cat|dog)"
)


# --------------------------------------------------------------------------
# Helper functions
# --------------------------------------------------------------------------


def _alternation(words: list[str] | set[str]) -> str:
    """Build ``(?:a|b|c)`` from a list of words, longest first."""
    return "(?:" + "|".join(sorted((re.escape(w) for w in words), key=len, reverse=True)) + ")"


def _previous_word(m: re.Match) -> str:
    """Return the word just before the match, in lower case ("" if none)."""
    before = m.string[: m.start()]
    found = re.search(r"([\w']+)[\s,]*$", before)
    return found.group(1).lower() if found else ""


def third_person(verb: str) -> str:
    """go -> goes, study -> studies, like -> likes, have -> has."""
    verb = verb.lower()
    if verb == "have":
        return "has"
    if verb == "do":
        return "does"
    if verb == "go":
        return "goes"
    if re.search(r"(s|sh|ch|x|z|o)$", verb):
        return verb + "es"
    if re.search(r"[^aeiou]y$", verb):
        return verb[:-1] + "ies"
    return verb + "s"


def past_tense(verb: str) -> str:
    """go -> went, like -> liked, study -> studied, stop -> stopped."""
    verb = verb.lower()
    if verb in IRREGULAR_PAST:
        return IRREGULAR_PAST[verb]
    if verb in {"stop", "plan", "shop"}:
        return verb + verb[-1] + "ed"
    if verb.endswith("e"):
        return verb + "d"
    if re.search(r"[^aeiou]y$", verb):
        return verb[:-1] + "ied"
    return verb + "ed"


def _base_from_any(word: str) -> str | None:
    """Return the base verb for a base or 3rd-person form (goes -> go), else None."""
    word = word.lower()
    for base in BASE_VERBS:
        if word in (base, third_person(base)):
            return base
    return None


def _match_case(original: str, new: str) -> str:
    """Keep a capital first letter if the original text had one."""
    if original[:1].isupper() and new[:1].islower():
        return new[:1].upper() + new[1:]
    return new


# --------------------------------------------------------------------------
# Replacement functions for rules that need logic
# --------------------------------------------------------------------------


def _fix_spelling(m: re.Match) -> str:
    return MISSPELLINGS[m.group(0).lower()]


def _fix_agree(m: re.Match) -> str:
    subject = m.group(1)
    verb = "agrees" if subject.lower() in {"he", "she", "it"} else "agree"
    return f"{subject} {verb}"


def _fix_there_have(m: re.Match) -> str:
    return f"{m.group(1)} {'is' if m.group(2).lower() == 'has' else 'are'}"


def _fix_missing_be(m: re.Match) -> str | None:
    subject, rest = m.group(1), m.group(2)
    if subject.lower() in {"you", "it"} and _previous_word(m) not in CLAUSE_STARTERS:
        return None  # e.g. "make you happy", "found it easy"
    if subject.lower() == "i":
        be = "am"
    elif subject.lower() in {"you", "we", "they"}:
        be = "are"
    else:
        be = "is"  # he, she, it, my friend...
    return f"{subject} {be} {rest}"


def _fix_past(m: re.Match) -> str | None:
    if _previous_word(m) in AUXILIARIES:
        return None
    subject, verb = m.group(1), m.group(2)
    lower = verb.lower()
    if lower in {"am", "is"}:
        return f"{subject} was"
    if lower == "are":
        return f"{subject} {'was' if subject.lower() == 'i' else 'were'}"
    base = _base_from_any(verb)
    return f"{subject} {past_tense(base)}" if base else None


def _fix_third_person(m: re.Match) -> str | None:
    prev = _previous_word(m)
    if prev in AUXILIARIES:
        return None
    subject, verb = m.group(1), m.group(2)
    if subject.lower() == "it" and prev not in CLAUSE_STARTERS:
        return None
    return f"{subject} {third_person(verb)}"


PAST_PARTICIPLES = {"know": "known", "teach": "taught"}


def _fix_present_perfect(m: re.Match) -> str | None:
    if re.search(r"\b(every|each|next|will|going\s+to|usually|plan|plans)\b", m.string, re.I):
        return None  # a habit or the future, e.g. "I stay there for 2 weeks every year"
    subject, verb = m.group(1), m.group(2)
    base = _base_from_any(verb) or verb.lower()
    participle = PAST_PARTICIPLES.get(base, past_tense(base))
    have = "has" if subject.lower() in {"he", "she"} else "have"
    return f"{subject} {have} {participle}"


def _fix_ed_ing(m: re.Match) -> str:
    feelings = {
        "boring": "bored",
        "interesting": "interested",
        "exciting": "excited",
        "confusing": "confused",
        "tiring": "tired",
        "surprising": "surprised",
    }
    return f"{m.group(1)} {feelings[m.group(2).lower()]}"


def _fix_article(m: re.Match) -> str | None:
    article, word = m.group(1), m.group(2)
    lower = word.lower()
    if word.isupper() and len(word) > 1:
        return None  # acronyms like "an FBI agent" - too hard to guess
    sounds_like_vowel = lower[0] in "aeiou"
    # Words that start with a vowel letter but a consonant sound...
    if re.match(r"(uni|use|usu|uti|eu|one|once|ufo)", lower):
        sounds_like_vowel = False
    # ...and words with a silent "h".
    if re.match(r"(hour|honest|honou?r|heir)", lower):
        sounds_like_vowel = True
    wanted = "an" if sounds_like_vowel else "a"
    if article.lower() == wanted:
        return None
    return f"{wanted} {word}"


def _fix_open_close(m: re.Match) -> str:
    verb = m.group(1).lower()
    new_verb = {
        "open": "turn on",
        "opens": "turns on",
        "opened": "turned on",
        "opening": "turning on",
        "close": "turn off",
        "closes": "turns off",
        "closed": "turned off",
        "closing": "turning off",
    }[verb]
    return f"{new_verb} {m.group(2)}"


# --------------------------------------------------------------------------
# The rules (they run in this order)
# --------------------------------------------------------------------------

RULES: list[Rule] = [
    Rule(
        id="spelling",
        title="Spelling",
        pattern=r"\b" + _alternation(MISSPELLINGS) + r"\b",
        replace=_fix_spelling,
        explanation_en="This word is spelled wrong. English spelling often has silent letters, "
        "so it helps to learn the spelling of common words by heart.",
        explanation_th="คำนี้สะกดผิด ภาษาอังกฤษมีตัวอักษรที่ไม่ออกเสียงหลายคำ ควรจำการสะกดของคำที่ใช้บ่อยไว้",
    ),
    Rule(
        id="capital-i",
        title='"I" is always a capital letter',
        pattern=r"(?<![\w.])i(?=\s|['’]|$|[,!?])",
        replace="I",
        flags=0,
        explanation_en='The word "I" (me) is always written with a capital letter, '
        "even in the middle of a sentence.",
        explanation_th='คำว่า "I" (ฉัน) ต้องเขียนเป็นตัวพิมพ์ใหญ่เสมอ แม้จะอยู่กลางประโยค',
    ),
    Rule(
        id="be-agree",
        title='Say "I agree", not "I am agree"',
        pattern=r"\b(I|you|we|they|he|she|it)\s*(?:am|is|are|['’]m|['’]re|['’]s)\s+agree\b",
        replace=_fix_agree,
        explanation_en='"Agree" is a verb, not an adjective, so it does not need "am/is/are". '
        'Say "I agree" or "She agrees".',
        explanation_th='"agree" เป็นคำกริยา ไม่ใช่คำคุณศัพท์ จึงไม่ต้องใช้ am/is/are '
        'ให้พูดว่า "I agree" หรือ "She agrees"',
    ),
    Rule(
        id="there-have",
        title='Use "there is / there are" for things that exist',
        pattern=r"\b(there)\s+(have|has)\b(?!\s+(?:been|to)\b)",
        replace=_fix_there_have,
        explanation_en='In Thai, "มี" means both "have" and "there is". In English, use '
        '"there is" (one thing) or "there are" (many things) to say something exists.',
        explanation_th='ภาษาไทยใช้ "มี" ทั้งสองความหมาย แต่ภาษาอังกฤษถ้าจะบอกว่า "มีสิ่งหนึ่งอยู่" '
        'ให้ใช้ "there is" (สิ่งเดียว) หรือ "there are" (หลายสิ่ง) ไม่ใช่ "there have"',
    ),
    Rule(
        id="modal-to",
        title='No "to" after can / should / must',
        pattern=r"\b(can|could|must|should|will|would|might|may)\s+to\s+(\w+)",
        replace=r"\1 \2",
        explanation_en='After modal verbs like "can", "should" and "must", use the base verb '
        'without "to". Say "I can swim", not "I can to swim".',
        explanation_th="หลังกริยาช่วย เช่น can, should, must ให้ใช้กริยาช่องที่ 1 "
        'โดยไม่ต้องมี "to" เช่น "I can swim" ไม่ใช่ "I can to swim"',
    ),
    Rule(
        id="he-dont",
        title='Use "doesn\'t" with he / she / it',
        pattern=r"\b(" + SUBJECT_3RD + r")\s+don['’]?t\b",
        replace=r"\1 doesn't",
        explanation_en='With he, she, it (and one person or thing), use "doesn\'t". '
        'Say "She doesn\'t like it", not "She don\'t like it".',
        explanation_th='ประธานเอกพจน์บุรุษที่ 3 (he, she, it) ใช้ "doesn\'t" ไม่ใช่ "don\'t"',
    ),
    Rule(
        id="i-doesnt",
        title='Use "don\'t" with I / you / we / they',
        pattern=r"\b(I|you|we|they)\s+doesn['’]?t\b",
        replace=r"\1 don't",
        explanation_en='With I, you, we and they, use "don\'t". "Doesn\'t" is only for '
        "he, she and it.",
        explanation_th='ประธาน I, you, we, they ใช้ "don\'t" ส่วน "doesn\'t" ใช้กับ he, she, it เท่านั้น',
    ),
    Rule(
        id="very-like",
        title='Say "really like", not "very like"',
        pattern=r"\bvery\s+(like|likes|love|loves|want|wants|enjoy|enjoys)\b",
        replace=r"really \1",
        explanation_en='"Very" cannot go before a verb. Say "I really like it" or '
        '"I like it very much".',
        explanation_th='ภาษาไทยพูดว่า "ชอบมาก" แต่ในภาษาอังกฤษ "very" วางหน้ากริยาไม่ได้ '
        'ให้พูดว่า "I really like it" หรือ "I like it very much"',
    ),
    Rule(
        id="more-better",
        title='Do not use "more" with -er words',
        pattern=r"\bmore\s+(better|worse|bigger|smaller|easier|harder|happier|cheaper|faster|"
        r"slower|older|younger|longer|shorter|taller|higher|lower|nicer|hotter|colder|"
        r"busier|prettier|richer|stronger|cleaner)\b",
        replace=r"\1",
        explanation_en='Words like "better" and "easier" already mean "more". '
        'Say "better", not "more better".',
        explanation_th='คำที่ลงท้ายด้วย -er เช่น better, easier มีความหมายว่า "มากกว่า" อยู่แล้ว '
        'จึงไม่ต้องใส่ "more" ซ้ำ',
    ),
    Rule(
        id="uncountable-plural",
        title="Some nouns have no plural form",
        pattern=r"\b(" + "|".join(UNCOUNTABLE) + r")s\b",
        replace=r"\1",
        explanation_en='Words like "information", "advice" and "homework" are uncountable. '
        'They never take "-s". For one item, say "a piece of advice".',
        explanation_th="คำนามบางคำนับไม่ได้ เช่น information, advice, homework "
        'จึงไม่เติม -s ถ้าจะพูดถึงหนึ่งชิ้น ให้ใช้ "a piece of advice"',
    ),
    Rule(
        id="many-uncountable",
        title='Use "a lot of" (or "much") with uncountable nouns',
        pattern=r"\bmany\s+(" + "|".join(UNCOUNTABLE + ["money", "water", "time"]) + r")\b",
        replace=r"a lot of \1",
        explanation_en='"Many" is for things you can count (many books). For uncountable '
        'nouns, use "a lot of" or "much": "a lot of information".',
        explanation_th='"many" ใช้กับสิ่งที่นับได้ (many books) ส่วนคำนามนับไม่ได้ '
        'ให้ใช้ "a lot of" หรือ "much" เช่น "a lot of information"',
    ),
    Rule(
        id="discuss-about",
        title='Say "discuss something", not "discuss about"',
        pattern=r"\b(discuss|discussed|discussing|discusses)\s+about\b",
        replace=r"\1",
        explanation_en='"Discuss" does not need "about". Say "Let\'s discuss the plan".',
        explanation_th='"discuss" ไม่ต้องตามด้วย "about" ให้พูดว่า "discuss the plan" ได้เลย',
    ),
    Rule(
        id="go-home",
        title='Say "go home", not "go to home"',
        pattern=r"\b(go|goes|went|going|gone|come|comes|came|coming|get|got|arrive|arrived|"
        r"walk|walked|drive|drove|back)\s+to\s+home\b",
        replace=r"\1 home",
        explanation_en='"Home" works like an adverb here, so it does not need "to". '
        'Say "I go home", "She came home".',
        explanation_th='คำว่า "home" ในประโยคแบบนี้ไม่ต้องมี "to" ให้พูดว่า "go home", "come home"',
    ),
    Rule(
        id="go-shopping",
        title='Say "go shopping", not "go to shopping"',
        pattern=r"\b(go|goes|went|going)\s+to\s+(shopping|swimming|running|jogging|fishing|"
        r"camping|hiking|dancing|skiing|surfing)\b",
        replace=r"\1 \2",
        explanation_en='For activities ending in -ing, use "go + -ing" with no "to": '
        '"go shopping", "go swimming".',
        explanation_th='กิจกรรมที่ลงท้ายด้วย -ing ให้ใช้ "go + -ing" โดยไม่มี "to" '
        'เช่น "go shopping", "go swimming"',
    ),
    Rule(
        id="explain-me",
        title='Say "explain to me", not "explain me"',
        pattern=r"\b(explain|explained|explaining|explains)\s+(me|him|her|us|them)\b",
        replace=r"\1 to \2",
        explanation_en='"Explain" needs "to" before the person: "Can you explain it to me?"',
        explanation_th='"explain" ต้องมี "to" ก่อนบุคคล เช่น "Can you explain it to me?"',
    ),
    Rule(
        id="listen-to",
        title='Say "listen to music"',
        pattern=r"\b(listen|listened|listening|listens)\s+(?!to\b)(music|the|my|a|songs?|"
        r"him|her|me|them|us|radio|podcasts?)\b",
        replace=r"\1 to \2",
        explanation_en='"Listen" always needs "to" before the thing you hear: "I listen to music".',
        explanation_th='"listen" ต้องตามด้วย "to" เสมอก่อนสิ่งที่ฟัง เช่น "I listen to music"',
    ),
    Rule(
        id="married-to",
        title='Say "married to", not "married with"',
        pattern=r"\b(married)\s+with\b",
        replace=r"\1 to",
        explanation_en='In English, you are "married to" someone.',
        explanation_th='ภาษาอังกฤษใช้ "married to" (แต่งงานกับ) ไม่ใช่ "married with"',
    ),
    Rule(
        id="depend-on",
        title='Say "depend on"',
        pattern=r"\b(depend|depends|depended|depending)\s+(?:of|with|in)\b",
        replace=r"\1 on",
        explanation_en='"Depend" is always followed by "on": "It depends on the weather".',
        explanation_th='"depend" ต้องตามด้วย "on" เสมอ เช่น "It depends on the weather"',
    ),
    Rule(
        id="since-for",
        title='Use "for" with a length of time',
        pattern=r"\bsince\s+((?:\d+|a|one|two|three|four|five|six|seven|eight|nine|ten|many|"
        r"several|a\s+few)\s+(?:years?|months?|weeks?|days?|hours?|minutes?))\b",
        replace=r"for \1",
        explanation_en='Use "for" with a length of time (for 3 years) and "since" with a '
        "starting point (since 2020, since Monday).",
        explanation_th='ใช้ "for" กับระยะเวลา (for 3 years) และใช้ "since" กับจุดเริ่มต้น '
        "(since 2020, since Monday)",
    ),
    Rule(
        id="present-perfect",
        title='Use "have + past participle" for "from the past until now"',
        pattern=r"\b(I|you|we|they|he|she)\s+(live|lives|work|works|study|studies|know|knows|"
        r"stay|stays|teach|teaches)\b(?=[^.!?]*\bsince\s+\d{4}\b|[^.!?]*\b(?:for|since)\s+(?:\d+|a|one|two|three|four|"
        r"five|six|seven|eight|nine|ten|many|several|a\s+few|last)\s+(?:years?|months?|year|month)\b)",
        replace=_fix_present_perfect,
        explanation_en="When something started in the past and is still true now, use the "
        'present perfect: "I have lived here for 3 years" (and I still live here).',
        explanation_th="ถ้าเหตุการณ์เริ่มในอดีตและยังเป็นอยู่จนถึงตอนนี้ ให้ใช้ present perfect "
        '(have/has + กริยาช่องที่ 3) เช่น "I have lived here for 3 years" (ตอนนี้ก็ยังอยู่)',
    ),
    Rule(
        id="open-light",
        title='Say "turn on / turn off" for electric things',
        pattern=r"\b(open|opens|opened|opening|close|closes|closed|closing)\s+"
        r"((?:the\s+|my\s+|your\s+)?(?:lights?|TV|television|air\s+conditioner|air|fan|"
        r"computer|radio|phone))\b",
        replace=_fix_open_close,
        explanation_en='In Thai we "เปิด/ปิด" lights and TVs. In English, use "turn on" and '
        '"turn off" for things that use electricity. "Open/close" is for doors and windows.',
        explanation_th='ภาษาไทยใช้ "เปิด/ปิด" ไฟหรือทีวี แต่ภาษาอังกฤษใช้ "turn on / turn off" '
        'กับเครื่องใช้ไฟฟ้า ส่วน "open / close" ใช้กับประตู หน้าต่าง',
    ),
    Rule(
        id="want-to",
        title='Use "to" after want / need / like',
        pattern=r"\b(want|wants|wanted|need|needs|needed|like|likes|liked|love|loves|try|tries|"
        r"tried|decide|decided|hope|hopes|plan|plans|planned)\s+(?!to\b)("
        + _alternation(TO_VERBS)
        + r")\b",
        replace=r"\1 to \2",
        explanation_en='After verbs like "want", "need", "like" and "try", put "to" before the '
        'next verb: "I want to go", "She likes to cook".',
        explanation_th="หลังกริยาอย่าง want, need, like, try ถ้ามีกริยาอีกตัวตามมา "
        'ต้องใส่ "to" คั่น เช่น "I want to go", "She likes to cook"',
    ),
    Rule(
        id="the-same",
        title='Say "the same"',
        pattern=r"\b(?:same\s+same|(?<!the\s)same)\b(?=\s+(?:as|to|thing|time|day|place|"
        r"for)\b|\s*[.!?,]|\s*$)",
        replace="the same",
        explanation_en='"Same" almost always needs "the": "It\'s the same", '
        '"the same as before". ("Same same" is not used in English.)',
        explanation_th='"same" ต้องมี "the" อยู่ข้างหน้าเกือบทุกครั้ง เช่น "It\'s the same" '
        '(ภาษาอังกฤษไม่พูดว่า "same same")',
    ),
    Rule(
        id="people-is",
        title='"People" is plural',
        pattern=r"\b(people|children|police)\s+(is|was|has)\b",
        replace=lambda m: (
            f"{m.group(1)} " + {"is": "are", "was": "were", "has": "have"}[m.group(2).lower()]
        ),
        explanation_en='"People" and "children" are plural, so use "are", "were", "have".',
        explanation_th='"people" และ "children" เป็นพหูพจน์ จึงใช้ are, were, have',
    ),
    Rule(
        id="missing-be",
        title='Add "am / is / are" before adjectives',
        pattern=r"\b(I|you|we|they|he|she|it|"
        + SUBJECT_3RD
        + r")\s+((?:(?:very|so|too|really)\s+)?"
        + _alternation(ADJECTIVES)
        + r")\b",
        replace=_fix_missing_be,
        explanation_en='Thai does not need a verb before adjectives ("ฉันเหนื่อย"), but '
        'English does. Say "I am tired", "She is happy".',
        explanation_th='ภาษาไทยพูดว่า "ฉันเหนื่อย" ได้เลย แต่ภาษาอังกฤษต้องมี verb to be '
        '(am / is / are) ก่อนคำคุณศัพท์ เช่น "I am tired", "She is happy"',
    ),
    Rule(
        id="past-tense",
        title="Use the past tense for finished time",
        pattern=r"\b(I|you|we|they|and|"
        + SUBJECT_3RD
        + r")\s+("
        + _alternation(
            set(BASE_VERBS) | {third_person(v) for v in BASE_VERBS} | {"am", "is", "are"}
        )
        + r")\b",
        replace=_fix_past,
        condition=PAST_TIME_WORDS,
        explanation_en='Words like "yesterday", "last week" and "ago" show finished time, so '
        'the verb must be in the past tense: "Yesterday I went to work".',
        explanation_th="ภาษาไทยไม่เปลี่ยนรูปกริยาตามเวลา แต่ภาษาอังกฤษต้องเปลี่ยน "
        "ถ้ามีคำบอกอดีต เช่น yesterday, last week, ago ต้องใช้กริยาช่องที่ 2 "
        'เช่น "Yesterday I went to work"',
    ),
    Rule(
        id="third-person-s",
        title="Add -s to the verb after he / she / it",
        pattern=r"\b(" + SUBJECT_3RD + r")\s+(" + _alternation(BASE_VERBS) + r")\b",
        replace=_fix_third_person,
        explanation_en="In the present simple, verbs need -s (or -es) after he, she, it, or one "
        'person: "She works", "He goes", "My friend studies".',
        explanation_th="ในประโยค present simple ถ้าประธานเป็น he, she, it หรือคนเดียว "
        'ต้องเติม -s หรือ -es ที่กริยา เช่น "She works", "He goes"',
    ),
    Rule(
        id="ed-ing",
        title='"Bored" (how you feel) vs. "boring" (what something is)',
        pattern=r"\b(I\s+am|I['’]m|I\s+was|I\s+feel|I\s+felt|we\s+are|we\s+were)\s+"
        r"(boring|interesting|exciting|confusing|tiring|surprising)\b",
        replace=_fix_ed_ing,
        explanation_en='Use "-ed" for how a person feels (I am bored) and "-ing" for the thing '
        'that causes the feeling (The movie is boring). "I am boring" means other people '
        "find you boring!",
        explanation_th='ใช้ "-ed" บอกความรู้สึกของคน (I am bored = ฉันเบื่อ) และใช้ "-ing" '
        "บอกลักษณะของสิ่งนั้น (The movie is boring = หนังน่าเบื่อ) "
        '"I am boring" แปลว่า "ฉันเป็นคนน่าเบื่อ"!',
    ),
    Rule(
        id="a-an",
        title='Use "an" before a vowel sound, "a" before a consonant sound',
        pattern=r"\b(a|an|A|An)\s+([A-Za-z]+)",
        flags=0,
        replace=_fix_article,
        explanation_en='Use "an" before a vowel sound (an apple, an hour) and "a" before a '
        "consonant sound (a book, a university). It is about the sound, not the letter.",
        explanation_th='ใช้ "an" หน้าคำที่ขึ้นต้นด้วยเสียงสระ (an apple, an hour) และใช้ "a" '
        "หน้าคำที่ขึ้นต้นด้วยเสียงพยัญชนะ (a book, a university) ดูที่เสียง ไม่ใช่ตัวอักษร",
    ),
]

# Sentence-level style fixes (run last, on each sentence).
CAPITAL_TITLE = "Start a sentence with a capital letter"
CAPITAL_EN = "Every English sentence starts with a capital letter."
CAPITAL_TH = "ประโยคภาษาอังกฤษต้องขึ้นต้นด้วยตัวพิมพ์ใหญ่เสมอ"
PUNCT_TITLE = "End a sentence with punctuation"
PUNCT_EN = "End a statement with a period (.) and a question with a question mark (?)."
PUNCT_TH = "ประโยคบอกเล่าให้จบด้วยจุด (.) ส่วนประโยคคำถามให้จบด้วยเครื่องหมายคำถาม (?)"


# --------------------------------------------------------------------------
# The checker
# --------------------------------------------------------------------------


def _split_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def _apply_rule(rule: Rule, sentence: str, corrections: list[Correction]) -> str:
    if rule.condition_regex and not rule.condition_regex.search(sentence):
        return sentence

    def substitute(m: re.Match) -> str:
        old = m.group(0)
        new = rule.replace(m) if callable(rule.replace) else m.expand(rule.replace)
        if new is None or new == old:
            return old
        new = _match_case(old, new)
        corrections.append(
            Correction(rule.title, old, new, rule.explanation_en, rule.explanation_th)
        )
        return new

    return rule.regex.sub(substitute, sentence)


def _fix_style(sentence: str, corrections: list[Correction]) -> str:
    stripped = sentence.rstrip()
    first = re.search(r"[A-Za-z]", stripped)
    if first and stripped[first.start()].islower():
        i = first.start()
        word = re.match(r"\w+", stripped[i:]).group(0)
        stripped = stripped[:i] + stripped[i].upper() + stripped[i + 1 :]
        corrections.append(
            Correction(CAPITAL_TITLE, word, word[0].upper() + word[1:], CAPITAL_EN, CAPITAL_TH)
        )
    if stripped and stripped[-1] not in ".!?\"')":
        first_word = (re.match(r"\W*(\w+)", stripped) or [None, ""])[1].lower()
        mark = "?" if first_word in QUESTION_STARTERS else "."
        last_word = re.search(r"(\S+)$", stripped).group(1)
        corrections.append(Correction(PUNCT_TITLE, last_word, last_word + mark, PUNCT_EN, PUNCT_TH))
        stripped += mark
    return stripped


def check_grammar(text: str) -> GrammarResult:
    """Check ``text`` and return the corrected text with explanations."""
    text = (text or "").strip()
    corrections: list[Correction] = []
    fixed_sentences = []
    for sentence in _split_sentences(text):
        for rule in RULES:
            sentence = _apply_rule(rule, sentence, corrections)
        sentence = _fix_style(sentence, corrections)
        fixed_sentences.append(sentence)
    return GrammarResult(
        original=text, corrected=" ".join(fixed_sentences), corrections=corrections
    )
