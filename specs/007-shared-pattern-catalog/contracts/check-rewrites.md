# Contract: scripts/check-rewrites.py

```text
python3 scripts/check-rewrites.py check --run <name> [--baseline <name>]
python3 scripts/check-rewrites.py leaks [--base <branch>]
```

## check

- Cases: directories below `eval/cases` whose `annotations.yaml` has an `origin`, plus all below `eval/local/cases` when that folder exists.
- Rewrites: `eval/runs/<name>/<case>.md`, for local cases `eval/local/runs/<name>/<case>.md`.
- Prints one line per case (`PASS`, `FAIL`, `MISSING`) with rule and detail. For local cases it prints the rule and a count, never text from the source or the rewrite.
- Without the local folder it prints one note and goes on.
- With `--baseline` it also prints the number of findings per case in both runs and marks cases that got worse.
- Exit status: 0 when all cases pass, 1 on a failed or missing case or, with `--baseline`, a case that got worse, 2 on wrong usage or an unreadable case.

Rules: `first_person_singular`, `first_person_plural`, `dashes`, `numbers_added`, `numbers_dropped`, `quotes`, as defined in FR-005. Rules named under `allow` are skipped. Code blocks, inline code and link targets are removed before the dash, number and first-person rules. Quotations are double-quoted (straight or curly) spans, and single-quoted spans of three or more words that are not apostrophes. A quotation must not cross a blank line. A quotation in the rewrite whose text does not occur in the source counts as altered.

## leaks

- Compares every run of eight consecutive normalized words (lowercase, letters and digits only) from `eval/local` with all tracked files, all staged content, and the messages and patches' added lines of commits in `<base>..HEAD` (default `main`).
- Also takes extra private sources with `--private <path>` (repeatable).
- Prints file (or commit) and line only. Exit status: 0 no match, 1 match, 2 nothing to compare.
- Text that also occurs in the public cases is not a match.
