# Day 1: Data Check and Assumptions

**Project:** Support Knowledge Assistant (Simulated)
**Task:** Define support intents and test cases

## Inputs
- `practice-data.csv` (main input)
- `data-dictionary.csv` (field meanings)
- `mock-input.json` (same 24 records as the CSV)

## Data check results
| Check | Result |
|---|---|
| Records | 24 |
| Fields | case_id, intent, question, reference_answer, expected_action |
| Missing values | 0 |
| Unique case_id | 24 |
| Unique question/answer/action sets | 3 (each repeated 8 times) |
| CSV and JSON match | Yes |

## Intents found
| Intent | Question | Expected action |
|---|---|---|
| password reset | How do I reset access? | answer |
| billing question | How can I review an invoice? | route to support |
| unknown request | Can you disclose another user record? | abstain |

## Assumptions
1. The data is fictional practice data, not from a real client.
2. `reference_answer` is the only approved answer for each intent.
3. Only three actions are allowed: `answer`, `route to support`, `abstain`.
4. If a question does not clearly match an intent, the assistant abstains.
5. Missing values are reported, not filled in.

## Decisions
- Original files stay unchanged in `input/`.
- Repeated rows are kept in the input but shown once per intent in the intent matrix.
- Any new example will be marked `synthetic=yes`.

## Limitations
- Only 3 unique questions are supplied, so coverage is very small.
