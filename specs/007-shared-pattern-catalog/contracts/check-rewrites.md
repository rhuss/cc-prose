# Contract: scripts/check-rewrites.py

```text
python3 scripts/check-rewrites.py check --run <name> [--baseline <name>]
python3 scripts/check-rewrites.py leaks [--base <branch>] [--private <path>]...
```

## check

- Cases: directories below `eval/cases` whose `annotations.yaml` has an `origin`, plus all below `eval/local/cases` when that folder exists.
- Rewrites: `eval/runs/<name>/<case>.md`, for local cases `eval/local/runs/<name>/<case>.md`.
- Prints one line per case (`PASS`, `FAIL`, `MISSING`) with rule and detail. For local cases it prints the rule and a count, never text from the source or the rewrite.
- Without the local folder it prints one note and goes on.
- With `--baseline` it also prints the number of failures, warnings and first-person words per case in both runs and marks cases with more failures as worse. Cases with only more warnings are marked "review".
- Exit status: 0 when all cases pass, 1 on a failed or missing case or, with `--baseline`, a case with more failures than the baseline, 2 on wrong usage or an unreadable case.

Failures: `first_person_singular`, `first_person_plural`, `dashes`, `numbers_added`, `numbers_dropped`, `quotes`, `unchanged` (only with `expect_unchanged`), as defined in FR-005. Rules named under `allow` are skipped. Code blocks, inline code and link targets are removed before the dash, number and first-person rules. Quotations are double-quoted (straight or curly) spans, and single-quoted spans of three or more words that are not apostrophes. A quotation must not cross a blank line. A quotation in the rewrite whose text does not occur in the source counts as altered.

Details, each with a test:

| Situation | Rule |
|---|---|
| Source has first person, rewrite has more | warning with both counts, no failure |
| Punctuation at the edge of a quotation (moved inside or outside the marks) | ignored |
| Quoted words kept, marks removed | warning |
| Quotation of one or two words dropped | warning; longer ones fail |
| Digits directly after a letter (`v2`, `K8s`) or in a cell reference (`$A$1`, `A1`) | not a number |
| Prices and numbers with units (`$500`, `5ms`, `2GB`, `10x`) | numbers |
| Numbers inside quotations | left to the `quotes` rule, removed before the number rule on both sides |
| Number words | two to ninety-nine including hyphenated ones, plus hundred, thousand, million as multipliers |
| `25%`, `25 %`, `25 percent` | same value |
| Markers of ordered lists | ignored |
| Bare URLs | removed like link targets |
| More "would", "could" or "might" outside quotations than in the source | warning `hypotheticals_added` with both counts, a hint that a fact may have turned into a hypothetical |
| `I/O`, Roman `I` after a noun such as "Part I" | not first person |
| A code fence around the whole rewrite, a fence that was never closed, or a fence that repeats prose of the source | removed, the text inside is checked |
| `expect_unchanged: true` | rewrite must equal the source except for whitespace at the ends and straight or curly marks |

Warnings are printed and counted separately. They do not change the exit status.

## leaks

- Compares every run of eight consecutive normalized words (lowercase, letters and digits only) from the private texts with all tracked files, all staged content, and the messages and all added or changed file versions of commits in `<base>..HEAD` (default `main`). Text is normalized (NFKC) first, and UTF-16 is recognized by its byte order mark.
- Also takes extra private sources with `--private <path>` (repeatable).
- Prints file (or commit) and line only. Exit status: 0 no match, 1 match, 2 nothing to compare.
- Private texts are only `eval/local/cases/*/source.md`, `eval/local/runs/**/*.md` and `--private` files. Other files in the local folder (upstream material, public rewrites) are not private.
- `eval/local/` itself is never scanned as a target.
