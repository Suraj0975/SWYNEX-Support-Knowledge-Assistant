#!/usr/bin/env python3
"""Run the validation tests for the support knowledge assistant (simulated).

It creates the small test input files in tests/ from input/practice-data.csv,
runs validate.py on each one, and saves everything it sees in
logs/test_run_log.txt. Nothing is marked as passed here: read the log and
compare it with the expected results in validation_results.csv.

Usage (from the repo's main folder):
    python run_tests.py
"""
import csv
import os
import subprocess
import sys

PRACTICE = "input/practice-data.csv"
SYNTHETIC = "output/synthetic_cases.csv"
LOG = "logs/test_run_log.txt"


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def write_rows(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def make_test_inputs():
    """Build the test inputs. Each one changes only what the test needs."""
    os.makedirs("tests", exist_ok=True)
    fields, rows = read_rows(PRACTICE)
    first_five = [dict(r) for r in rows[:5]]

    t02 = [dict(r) for r in first_five]
    t02[0]["question"] = ""                      # blank question
    write_rows("tests/t02_blank_question.csv", fields, t02)

    t03 = [dict(r) for r in first_five]
    t03[1]["expected_action"] = "delete"         # action not allowed
    write_rows("tests/t03_invalid_action.csv", fields, t03)

    write_rows("tests/t04_empty_input.csv", fields, [])  # header only

    t05 = [dict(r) for r in first_five]
    t05[2]["case_id"] = t05[0]["case_id"]        # duplicate case_id
    write_rows("tests/t05_duplicate_id.csv", fields, t05)


TESTS = [
    ("T01", "Normal input: practice data", PRACTICE, "results/practice_results.csv"),
    ("T02", "Missing input: one blank question", "tests/t02_blank_question.csv", None),
    ("T03", "Constraint violation: action 'delete'", "tests/t03_invalid_action.csv", None),
    ("T04", "Empty input: header only, no records", "tests/t04_empty_input.csv", None),
    ("T05", "Constraint violation: duplicate case_id", "tests/t05_duplicate_id.csv", None),
    ("T06", "Synthetic cases: 23 test cases", SYNTHETIC, "results/synthetic_results.csv"),
]


def main():
    for needed in (PRACTICE, SYNTHETIC, "output/intent_matrix.csv", "validate.py"):
        if not os.path.exists(needed):
            print(f"ERROR: {needed} not found. Run this from the repo's main folder.")
            sys.exit(2)

    make_test_inputs()
    os.makedirs("logs", exist_ok=True)

    lines = []
    for test_id, name, path, out in TESTS:
        command = ["validate.py", "--input", path]
        if out:
            command += ["--out", out]
        done = subprocess.run([sys.executable] + command, capture_output=True, text=True)
        lines.append(f"=== {test_id}: {name} ===")
        lines.append("Command: python " + " ".join(command))
        lines.append(done.stdout.strip() or "(no output)")
        if done.stderr.strip():
            lines.append(done.stderr.strip())
        lines.append(f"Exit code: {done.returncode}")
        lines.append("")

    text = "\n".join(lines)
    with open(LOG, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print(f"Log saved to {LOG}")


if __name__ == "__main__":
    main()
