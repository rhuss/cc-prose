# Deep Review Findings

**Date:** 2026-12-22
**Branch:** 007-shared-pattern-catalog
**Rounds:** 1 fix round
**Gate Outcome:** PASS
**Invocation:** ship / review-code, `--no-external`

## Review method

Five separate read-only agents reviewed the change against spec.md: correctness, architecture and consistency, security and privacy, production readiness, and test quality. Goal alignment was skipped because there is no PR. External tools were switched off by the user's flag. The fixes were checked by the author of the fixes with the tests, the regression run and a read of the diff. No fresh agent reviewed them again.

## Summary

| Severity | Found | Fixed | Remaining |
|---|---:|---:|---:|
| Critical | 0 | 0 | 0 |
| Important | 16 | 16 | 0 |
| Minor | 23 | 19 | 4 |

One Important finding (I-9) left a Minor remainder, listed below as M-R1.

## Important findings, all fixed

| No. | Area | Finding | Fix |
|---|---|---|---|
| I-1 | check-rewrites.py | A rewrite inside a code fence, or after a fence that was never closed, passed without being checked | Fences around prose are removed before the rules run |
| I-2 | check-rewrites.py | The leak test read patches. It missed files with a NUL byte or a `-diff` attribute, passages completed over two commits, and text added in merges | It reads every added or changed file version |
| I-3 | check-rewrites.py | A committed private folder was missed for quoted paths and with `diff.noprefix` | Paths come from `git diff-tree -z` |
| I-4 | catalog, skills | Stoplist rules told the skills to change words inside quotations, against Protect | Quotations, titles, names, code and link targets are exempt |
| I-5 | catalog, generator | Nothing forbade using the content of a writing sample as fact | New rule under Protect |
| I-6 | catalog, generator | A detected voice could still set confidence, directness and specificity | The rule lists what a detected voice may change |
| I-7 | eval.yaml | The "here is" pattern matched "There is a" and "Where is the" | Pattern limited to chatbot wrappers |
| I-8 | eval.yaml | Inline answers were judged by their blockquotes only, or cut at "**Changes" | The last assistant message is judged in full |
| I-9 | eval.yaml | The judge gave unchanged and inline texts a 3 although it calls them good results | The judges evaluate the answer or the original |
| I-10 | update-humanizer, tests | A correct sync ended with failing tests and with different versions in skill and tracking file | Tests compare the files with each other, and the workflow always updates both |
| I-11 | check-upstream-changes.sh, update-humanizer | The recovery advice replaced the stored copy and hid all upstream changes | New advice, and the baseline step asks before replacing a copy |
| I-12 | tests | Private text in warnings was not tested | Test added |
| I-13 | tests | Two paths of the leak test could be removed unnoticed | Tests added |
| I-14 | tests | Limits (two-word quotations, three-word single quotes, "two", eight words) were not pinned | Tests added |
| I-15 | tests | The regression set could lose cases or flags unnoticed | Test added |
| I-16 | tests | Text assertions passed with rules removed or reversed | Assertions check whole rules |

## Minor findings

Fixed: the dash ban in the generator sounded conditional; house rules outside the entries and in `ai-vocabulary` were not marked; `hook-openers` was said to have no upstream counterpart; two severity rules for a single weak match; old audit wording in the voice-extractor; a missing case in the list of allowed notes; unreachable license check, missing headings in the diff and misplaced schema line in the sync and evaluation docs; quotations and code in the judges; "let me know" in real requests; UTF-16 and decomposed text in the leak test; error messages with private words; prose hidden in a link definition; instructions inside reviewed text; Git variables in the leak tests; untested broken local cases.

## Remaining findings

- **M-R1** (rest of I-9): if the humanizer leaves a file as it is, `ai_patterns_removed` sees only the short report and passes without looking at the text.
- **M-1**: `voice-templates/*.yaml` have signature phrases and example sentences that match catalog patterns, for example "Here's the thing". The catalog tells the skills not to use them.
- **M-2**: `check-rewrites.py` takes a wrapped line that starts with "12. " for a list marker. Joining the lines then gives a false `numbers_added`.
- **M-3**: "March 3rd" and "March 3", "two times" and "twice", "the two tools" and "both tools" count as different numbers.
- **M-4**: `&ndash;`, the `bn` scale, "WE" and the count of "we" in a comparison of two runs have no test.

## Spec evolution (resolved)

FR-012 and scenario 5 of User Story 2 kept a not-X-but-Y sentence only when it corrected a stated belief. The catalog also keeps one that corrects what the reader is likely to assume. The backups-and-keys example, which the spec requires under Keep, needed this wider reading. The maintainer confirmed the wording of the catalog, and the spec now says the same.

## Notes

The wording of the catalog and the skills changed after the 3.0.0 rewrites were filed. The changes concern samples, detected voices, the stoplist and notes for maintainers, none of which play a role in these cases. The rewrites were not made again.

## Test results

- `python3 -m unittest discover -s tests`: 109 passed. Eight of the new tests fail with the old script.
- `node --test tests/opencode.test.mjs`: 5 passed.
- `claude plugin validate` for `./` and `./prose/`: passed.
- Regression set: 24 passed, 0 failed, 0 missing, 2 warnings, none worse than the baseline.
