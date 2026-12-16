# English Learning Program

A small Python web app (Flask) to practice English every day. It is made for
Thai speakers.

| Feature | What it does |
|---|---|
| 📚 **Daily vocabulary cards** | 5 new words every day, with the Thai meaning, an example sentence, and a 🔊 button to hear it. |
| ✅ **Daily quiz** | 5 quick questions about today's words: choose the Thai meaning, or fill in the blank. |
| ✍️ **Grammar checker** | Type a sentence. You get the corrected sentence and **why**, in English 🇬🇧 and Thai 🇹🇭. |

The grammar checker knows about 30 mistakes that Thai speakers often make, for
example:

| You write | Corrected | Why |
|---|---|---|
| I am agree. | I agree. | "agree" is a verb, no "am" |
| Yesterday I go to home. | Yesterday I went home. | past tense; "go home" has no "to" |
| She don't like it. | She doesn't like it. | he / she / it + doesn't |
| There have many people. | There are many people. | Thai "มี" → "there is / there are" |
| Please open the light. | Please turn on the light. | "turn on / off" for electric things |
| I very tired. | I am very tired. | English needs am / is / are before adjectives |
| I live here since 3 years. | I have lived here for 3 years. | present perfect + "for" with a length of time |

It works offline and is free. You can also turn on an optional
[AI grammar check](#optional-ai-grammar-check-with-claude) that can check any sentence.

---

## Run it in VS Code

### 1. Install the tools (one time only)

- [Python 3.10 or newer](https://www.python.org/downloads/)
- [VS Code](https://code.visualstudio.com/) with the **Python** extension.
  When you open the folder, VS Code suggests the recommended extensions.
  Click **Install**.

### 2. Open the project and create a virtual environment

1. In VS Code: **File → Open Folder…** and choose `english-learning-program`.
2. Open the terminal: **View → Terminal** (or press `` Ctrl+` ``).
3. Create and turn on a virtual environment, then install the packages:

   **Windows (PowerShell)**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-dev.txt
   ```

4. Press `Ctrl+Shift+P` → **Python: Select Interpreter** → choose the one in `.venv`.

### 3. Start the app

- **Easiest:** open the **Run and Debug** panel (`Ctrl+Shift+D`), choose
  **Run English app (Flask)**, and press **F5**.
- **Or in the terminal:**
  ```bash
  flask --app english_app run --debug
  ```

Then open <http://127.0.0.1:5000> in your browser. 🎉

With `--debug`, the app restarts by itself when you save a file. You can also
set breakpoints in VS Code (click left of a line number) and press **F5** to
stop the code there.

### 4. Run the tests

- In the **Testing** panel (the flask icon on the left), click ▶ **Run Tests**, or
- in the terminal: `pytest`

---

## Project structure

```
english-learning-program/
├── english_app/
│   ├── __init__.py        # Flask app and pages (routes)
│   ├── vocabulary.py      # daily words + quiz logic
│   ├── grammar.py         # rule-based grammar checker (English + Thai explanations)
│   ├── ai_checker.py      # optional AI grammar check with Claude
│   ├── data/words.json    # the word list (60 words)
│   ├── templates/         # HTML pages (Jinja)
│   └── static/            # CSS and JavaScript
├── tests/                 # pytest tests
├── .vscode/               # VS Code run, debug and test settings
├── requirements.txt       # packages the app needs
├── requirements-dev.txt   # + packages for testing
└── requirements-ai.txt    # + package for the AI checker (optional)
```

## Add your own words

Open `english_app/data/words.json` and add a new item:

```json
{"word": "patient", "pos": "adjective", "thai": "อดทน", "example": "Please be patient with me."}
```

The example sentence must contain the word itself (the quiz uses it for
"fill in the blank"). Run `pytest` to check your new words.

## Add a new grammar rule

Each rule in `english_app/grammar.py` (the `RULES` list) has a regular
expression that finds the mistake, the fix, and an explanation in English and
Thai. Copy a rule that is similar, change it, and add a test with a wrong and
a right sentence to `tests/test_grammar.py`.

---

## Optional: AI grammar check with Claude

The basic checker only knows its rules. The AI check uses
[Claude](https://www.anthropic.com/) to check **any** sentence, explain each
fix in English and Thai, and show **how a native speaker would say it**.

It uses the Claude API, which is a paid service (each check costs a small
amount).

1. Install the extra package:
   ```bash
   pip install -r requirements-ai.txt
   ```
2. Sign in to the Claude API. The easiest way is the `ant` command line tool:
   ```bash
   ant auth login
   ```
   Or create an API key in the [Claude Console](https://platform.claude.com/)
   and put `ANTHROPIC_API_KEY=...` in your `.env` file.
3. Copy `.env.example` to `.env` and set:
   ```
   ENABLE_AI_CHECKER=1
   ```
4. Restart the app. The grammar page now shows a **Use AI check** box.

If the AI check fails (for example, no internet), the app shows a message and
uses the basic checker instead.

> Never commit your `.env` file or API key to GitHub. `.env` is already in
> `.gitignore`.

## Ideas for next steps

- **Progress tracker:** save quiz scores and the words you got wrong, and
  review them again later.
- **Speaking practice:** read a sentence aloud, and check it with the
  browser's speech recognition.
- **More words:** add word sets by topic (work, travel, food...).
