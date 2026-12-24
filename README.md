# Support Knowledge Assistant (Simulated): Intents and Test Cases

Task 01 of the SWYNEX AI Internship (Curriculum V2): group support questions by intent and define the expected answer or abstention for each, then prove it with test cases.

All data is fictional practice data or clearly labeled synthetic data. No real customer records, passwords or API keys are used.

## What this project contains

| File | Purpose |
|---|---|
| `output/intent_matrix.csv` | **Main deliverable.** The intent matrix: 3 intents with definition, boundary, expected answer, action and abstain rule |
| `output/synthetic_cases.csv` | 23 extra test cases written for this project (`synthetic=yes`) |
| `validate.py` | Checks an input CSV against the rules, then matches each question to an intent |
| `run_tests.py` | Builds the small test inputs and runs all 6 tests |
| `validation_results.csv` | Test table: expected result, observed result, pass/fail, evidence |
| `logs/test_run_log.txt` | Real output of `run_tests.py` (evidence) |
| `results/` | Per-case results for the practice data and the synthetic cases |
| `tests/` | Small test inputs for the missing-input and rule-violation tests |
| `assumptions.md` | Day 1 data check and assumptions |
| `input/` | Original input files, never edited |

## Inputs

| File | Notes |
|---|---|
| `input/practice-data.csv` | 24 records, 5 fields: `case_id`, `intent`, `question`, `reference_answer`, `expected_action`. No missing values |
| `input/data-dictionary.csv` | Meaning of each field |
| `input/mock-input.json` | Same 24 records as the CSV |

The 24 records contain only 3 unique questions, each repeated 8 times. Because of this, 23 synthetic cases were added (see Limitations).

## Tools

- Python 3.7 or newer, standard library only (tested with Python 3.12.3)
- CSV files for the matrix, cases and results
- Git and GitHub for the repository

## Original-to-output workflow

```mermaid
flowchart TD
    A["input/practice-data.csv<br/>(original, unchanged)"] --> B["Day 1: data check<br/>assumptions.md"]
    B --> C["Day 2: output/intent_matrix.csv"]
    C --> D["Day 3: output/synthetic_cases.csv"]
    C --> E["validate.py reads keywords<br/>and answers from the matrix"]
    A --> E
    D --> E
    E --> F{"Row passes<br/>the rules?"}
    F -- No --> G["Reported as INVALID<br/>(never filled in)"]
    F -- Yes --> H["Keyword match gives<br/>intent and action"]
    H --> I["Compare with expected_action<br/>PASS or FAIL"]
    G --> J["results/*.csv<br/>logs/test_run_log.txt"]
    I --> J
    J --> K["validation_results.csv"]
```

Steps in words:

1. Check the original data (counts, blanks, duplicates) and write the assumptions.
2. Group the questions into intents and write the intent matrix.
3. Write synthetic test cases for paraphrases, typos, mixed intent, out-of-scope and other-user requests.
4. Build `validate.py`, which reads its keywords and answers from the matrix.
5. Run 6 tests, save the log and record expected versus observed results.

## How to reproduce

Run these from the repository's main folder.

```
python validate.py --input input/practice-data.csv --out results/practice_results.csv
python validate.py --input output/synthetic_cases.csv --out results/synthetic_results.csv
python run_tests.py
```

`run_tests.py` creates the files in `tests/` and writes `logs/test_run_log.txt`. Exit codes of `validate.py`: 0 = no invalid rows, 1 = at least one invalid row, 2 = unusable input.

## Intent matrix summary

| Intent | Action | Expected answer |
|---|---|---|
| password reset | answer | Use account settings to request a reset. |
| billing question | route to support | Contact billing support for invoice review. |
| unknown request | abstain | No verified answer is available. |

Matching order used by `validate.py`:

1. Empty question: abstain.
2. Question mentions another user's data: abstain, even if it also mentions a password or invoice.
3. Question matches both password reset and billing: abstain (unclear).
4. Question matches one intent: use that intent.
5. No match: abstain.

Validation rules applied to every input row:

- No blank required field (blank values are reported, not filled in).
- `case_id` is unique.
- `expected_action` is one of `answer`, `route to support`, `abstain`.
- `intent` exists in the matrix, and `reference_answer` and `expected_action` agree with it.

## Assumptions

1. The data is fictional practice data, not from a real client.
2. `reference_answer` is the only approved answer for each intent.
3. Only three actions are allowed: `answer`, `route to support`, `abstain`.
4. If no intent clearly matches, the assistant abstains.
5. The signal keywords in the matrix are assumptions, not taken from the data.
6. Questions are in English.

## Decisions

- Original files stay unchanged in `input/`.
- The 24 repeated records are shown once per intent in the matrix, with the source `case_id`s listed.
- Questions that mention another user's data always abstain. This rule is checked first.
- Questions that mix two intents abstain, because the safest answer is not to guess.
- Invalid rows are reported and skipped. They are never repaired silently.
- Expected results were written from the matrix rules before the script was run. They were not changed after failures.
- Empty-input cases are tested as separate files in `tests/`, not inside `synthetic_cases.csv`, because the script rejects blank fields.

## Validation results

Full table: `validation_results.csv`. Evidence: `logs/test_run_log.txt`.

| Test | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input (practice data) | 24 PASS | 24 PASS, exit 0 | Pass |
| T02 | One blank question | Row reported INVALID | INVALID row 2: blank question, exit 1 | Pass |
| T03 | Action `delete` | Row reported INVALID | INVALID row 3: action not allowed, exit 1 | Pass |
| T04 | Header only, no records | Error, exit 2 | ERROR: input has no records, exit 2 | Pass |
| T05 | Duplicate `case_id` | Row reported INVALID | INVALID row 4: duplicate case_id, exit 1 | Pass |
| T06 | 23 synthetic cases | 23 PASS | 20 PASS, 3 FAIL | **Fail** |

T06 failures (kept as honest evidence):

- **SYN-005** ("...if I can't log in"): the keyword is `login`, so "log in" does not match.
- **SYN-016** ("Reset the password for my friend's account"): "friend" is not a privacy keyword, so it was answered instead of abstained.
- **SYN-021** ("How do I rest my pasword?"): typos hide every keyword.

## Limitations

- Only 3 unique questions were supplied. The matrix covers 3 intents, and the 23 synthetic cases are small and written by hand, so they do not represent real users.
- Keyword matching does not understand meaning or fix spelling. Paraphrases and typos can fail.
- The privacy keywords are few. Other ways of naming someone else's account can be missed.
- The keyword "record" is broad and could wrongly abstain on a valid question.
- Abstaining on mixed intent is a design choice. A real assistant might route these to support instead.
- `validate.py` returns exit code 0 even when some cases FAIL. Only invalid rows set exit code 1.
- This project defines intents and tests only. It does not generate answers with an AI model.
- The log in `logs/test_run_log.txt` comes from one run. Re-run `python run_tests.py` to confirm it on your own machine.
