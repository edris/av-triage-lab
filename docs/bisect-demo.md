# Finding a regression with git bisect

## Setup
`ttc.py` computes time to collision (distance / closing speed), with 2 pytest tests.
After a known-good baseline commit, I made 20 small commits. In Change 13 I planted
a bug that swaps `/` for `*`, so `ttc(20, 10)` returns 200 instead of 2.

## First run: wrong answer
    git bisect start
    git bisect bad HEAD
    git bisect good HEAD~20
    git bisect run pytest -q

Bisect blamed Change 15, which only touched notes.txt. Change 14 already had the bug
but passed. Python reused stale bytecode from `__pycache__`: the `/` to `*` edit keeps
the file the same size, and bisect checked out commits within the same second, so
Python treated the cached copy of `ttc.py` as current.

## Fix
Cleared the cache and stopped Python from writing a new one:

    find . -name __pycache__ -exec rm -rf {} +
    git bisect run env PYTHONDONTWRITEBYTECODE=1 pytest -q

## Result
Bisect named Change 13 after 5 test runs across 20 commits.

## Lesson
Bisect is only as reliable as each test run. Leftover state from an earlier run, here
cached bytecode, can make a bad commit look good. In triage, clean the environment
between runs and confirm the blamed commit actually touches the failing code.