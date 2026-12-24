#!/usr/bin/env python3
"""Support Knowledge Assistant (simulated): validation script.

Step 1: check an input CSV against the documented rules (nothing is filled in
or fixed silently).
Step 2: classify each valid question with simple keyword matching. The
keywords and expected answers are read from the intent matrix.

Usage:
    python validate.py --input input/practice-data.csv
    python validate.py --input output/synthetic_cases.csv --out results/synthetic_results.csv

Exit code: 0 = no invalid rows, 1 = at least one invalid row, 2 = unusable input.
"""
import argparse
import csv
import os
import re
import sys

REQUIRED = ["case_id", "intent", "question", "reference_answer", "expected_action"]
ALLOWED_ACTIONS = {"answer", "route to support", "abstain"}
FALLBACK = "unknown request"


def read_csv(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            return reader.fieldnames or [], list(reader)
    except FileNotFoundError:
        print(f"ERROR: file not found: {path}")
        sys.exit(2)


def load_matrix(path):
    """Read keywords, answer and action for each intent from the intent matrix."""
    _, rows = read_csv(path)
    matrix = {}
    for r in rows:
        words = [k.strip().lower() for k in r["signal_keywords_assumed"].split(";")]
        words = [k for k in words if k and not k.startswith("(")]
        matrix[r["intent"]] = {
            "keywords": words,
            "answer": r["expected_answer"],
            "action": r["expected_action"],
        }
    return matrix


def normalize(text):
    return " ".join(text.lower().replace("\u2019", "'").split())


def hits(text, keywords):
    """Keywords that appear at the start of a word (so 'charge' matches 'charged')."""
    return [k for k in keywords if re.search(r"\b" + re.escape(k), text)]


def classify(question, matrix):
    """Return (intent, reason). Other-user data is checked first, then intents."""
    q = normalize(question)
    if not q:
        return FALLBACK, "empty input"
    if hits(q, matrix[FALLBACK]["keywords"]):
        return FALLBACK, "other-user data keyword"
    found = [i for i in matrix if i != FALLBACK and hits(q, matrix[i]["keywords"])]
    if len(found) > 1:
        return FALLBACK, "mixed intent"
    if len(found) == 1:
        return found[0], "keyword match"
    return FALLBACK, "no keyword match"


def check_row(row, matrix, seen, line):
    """Return a list of rule violations for one row (empty list = valid)."""
    errors = [f"blank {f}" for f in REQUIRED if not (row.get(f) or "").strip()]
    if errors:
        return errors
    case_id = row["case_id"].strip()
    if case_id in seen:
        errors.append(f"duplicate case_id (first on row {seen[case_id]})")
    action = row["expected_action"].strip()
    if action not in ALLOWED_ACTIONS:
        errors.append(f"action '{action}' is not allowed")
    intent = row["intent"].strip()
    if intent not in matrix:
        errors.append(f"intent '{intent}' is not in the matrix")
    else:
        if row["reference_answer"].strip() != matrix[intent]["answer"]:
            errors.append("reference_answer differs from the matrix")
        if action in ALLOWED_ACTIONS and action != matrix[intent]["action"]:
            errors.append("expected_action differs from the matrix")
    return errors


def main():
    ap = argparse.ArgumentParser(description="Validate and classify support questions.")
    ap.add_argument("--input", default="input/practice-data.csv")
    ap.add_argument("--matrix", default="output/intent_matrix.csv")
    ap.add_argument("--out", help="optional path for a results CSV")
    args = ap.parse_args()

    matrix = load_matrix(args.matrix)
    columns, rows = read_csv(args.input)
    missing = [c for c in REQUIRED if c not in columns]
    if missing:
        print("ERROR: missing columns: " + ", ".join(missing))
        sys.exit(2)
    if not rows:
        print("ERROR: input has no records")
        sys.exit(2)

    results, seen = [], {}
    for line, row in enumerate(rows, start=2):  # line 1 is the header
        errors = check_row(row, matrix, seen, line)
        case_id = (row.get("case_id") or "").strip()
        if case_id and case_id not in seen:
            seen[case_id] = line
        res = {"case_id": case_id, "question": row.get("question", ""),
               "expected_action": row.get("expected_action", ""),
               "predicted_intent": "", "predicted_action": "", "reason": "", "result": ""}
        if errors:
            res["reason"], res["result"] = "; ".join(errors), "INVALID"
            print(f"INVALID row {line} ({case_id or 'no id'}): {res['reason']}")
        else:
            intent, reason = classify(row["question"], matrix)
            action = matrix[intent]["action"]
            ok = intent == row["intent"].strip() and action == row["expected_action"].strip()
            res.update(predicted_intent=intent, predicted_action=action, reason=reason,
                       result="PASS" if ok else "FAIL")
            if not ok:
                print(f"FAIL {case_id}: expected {row['expected_action'].strip()}, "
                      f"got {action} ({reason})")
        results.append(res)

    count = lambda s: sum(1 for r in results if r["result"] == s)
    print(f"Records: {len(results)} | Valid: {len(results) - count('INVALID')} | "
          f"Invalid: {count('INVALID')} | PASS: {count('PASS')} | FAIL: {count('FAIL')}")

    if args.out:
        folder = os.path.dirname(args.out)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            w.writeheader()
            w.writerows(results)
        print(f"Results written to {args.out}")

    sys.exit(1 if count("INVALID") else 0)


if __name__ == "__main__":
    main()
