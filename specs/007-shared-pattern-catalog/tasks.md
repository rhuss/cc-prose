# Tasks: Shared Pattern Catalog and Humanizer 3.0.0

**Input**: Design documents from `/specs/007-shared-pattern-catalog/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: included, because the spec asks for checks of the catalog structure and the check script (SC-008)

**Raw material** (git-ignored, already present): `eval/local/material/` with `in/T1.md` to `in/T5.md` (sources), `in/upstream-with-checks.json` (19 requests with upstream's checks), `up/` (upstream `SKILL.md`, `edits.md`, `LICENSE` at 772ddef), `old/` (baseline rewrites by the unchanged humanizer), `verdicts.json` (blind verdicts). T1, T4 and T5 are private.

## Phase 1: Setup

- [X] T001 Add `/eval/local/` to `.gitignore` and verify with `git check-ignore` (use `git check-ignore -v`; the matching source has to be `.gitignore`, because `.git/info/exclude` already covers the folder on this machine)

## Phase 2: Foundational

- [X] T002 Store the unmodified upstream text as `prose/knowledge-base/upstream/humanizer-SKILL.md` and its MIT notice as `prose/knowledge-base/upstream/LICENSE` (byte-identical copies from `eval/local/material/up/`)

## Phase 3: User Story 1 - Compare rewrites before and after a change (P1)

**Goal**: regression set, mechanical check, recorded baseline

**Independent Test**: the check prints one line per case for the baseline run

- [X] T003 [US1] Write failing tests for the check in `tests/test_check_rewrites.py` per `contracts/check-rewrites.md`: every rule with a hit, an accepted look-alike and an `allow` exception; dash and number and first person inside a quotation; "7–2" against "7 to 2"; "eight" against "8"; missing rewrite; missing local folder; baseline comparison; parser errors; leak match in a tracked file, in a staged file and in a commit message (temporary git repository, invented text); output never contains private text
- [X] T004 [US1] Implement `scripts/check-rewrites.py` with the standard library only until T003 passes
- [X] T005 [P] [US1] Create the public cases `eval/cases/case-016-*` (T2), `case-017-*` (T3) and `case-018-*` to `case-036-*` (upstream cases 1 to 19) with `input.yaml`, `source.md`, `annotations.yaml`. Fields as defined in `data-model.md` (Regression case.origin, Regression case.verdict, Regression case.allow). Set `allow` only where the request or upstream's check calls for it, and explain each in `expected_direction`. The nine unjudged cases get `verdict: none`. Verdicts for the upstream cases, decoded from the blind comparison: upstream 8, 11, 12, 14, 16, 19; current 2, 10, 17; tie 13; none 1, 3, 4, 5, 6, 7, 9, 15, 18. The maintainer's reasons are in `eval/local/material/upstream-cases-judged.md` (public upstream texts, may be paraphrased). Case 16 allows `numbers_added`; cases 1 and 4 have `expect_unchanged: true`
- [X] T006 [P] [US1] Create the private cases below `eval/local/cases/` in the same format for T1, T4 and T5. Directory names are neutral (`case-t1`, `case-t4`, `case-t5`), because the check prints them. Give an `allow` entry with a reason where a number word is only a loose summary
- [X] T007 [P] [US1] Add `eval/THIRD-PARTY-NOTICES.md` with the source and full MIT notice of upstream's test cases
- [X] T008 [US1] File the baseline rewrites: public ones to `eval/runs/2026-12-22-humanizer-2.9.0/<case>.md` with `run.yaml`, private ones to `eval/local/runs/2026-12-22-humanizer-2.9.0/<case>.md`. Split `old/upstream-a.md` and `old/upstream-b.md` by case heading. Copy the text exactly, also where it is wrong. State in `run.yaml` and `eval.md` that the verdicts refer to the comparison of 2026-12-20 and not to the filed rewrites
- [X] T009 [US1] Run the check on the baseline, read every finding, and fix false alarms in the script (with a test), not in the rewrites
- [X] T010 [US1] Update `eval.yaml`: schema for the new fields, no `voice_announced` judge or threshold, `naturalness` rewritten per FR-008, `ai_patterns_removed` ignores quotations, no category count. Update `eval.md` accordingly
- [X] T011 [US1] Run the leak test over the branch

## Phase 4: Catalog (blocks Stories 2 to 4)

- [X] T012 [US3] Write failing tests in `tests/test_catalog.py` per `contracts/catalog-format.md`: entry syntax and field order; unique slugs; Pattern entry.Group, Pattern entry.Upstream and Pattern entry.Strength as defined in `data-model.md`; all 26 upstream numbers covered; the slug list of `data-model.md` present; `Differs from upstream` on every entry that `data-model.md` lists for it; stored upstream copy has 26 numbered patterns; sections Protect, Voice basis, Severity present. Also test the sections "Not reliable on their own" and "Human writing signals", no em-dash item in the former, and one owner per phrase as listed in `data-model.md`
- [X] T013 [US3] Write `prose/knowledge-base/patterns.md` with all entries of `data-model.md`, based on the stored upstream text, the former local rules in `prose/skills/humanizer/SKILL.md` and the house rules in FR-012. No invented content in the Fix examples. Upstream's Fix examples for patterns 6, 12 and 24 add facts, and 14 and 17 say to add a fact "if you know it": change them so that nothing is added. Merge the false-positive lists per the contract

## Phase 5: User Story 2 - Humanize a text without changing what it says (P1)

**Goal**: humanizer 3.0.0

**Independent Test**: rewrites of the regression set pass the check

- [X] T014 [US2] Add failing tests to `tests/test_catalog.py` for the humanizer: version 3.0.0 and "based on upstream 5.0.2" in the frontmatter, link to the catalog, no numbered pattern sections, no PERSONALITY AND SOUL, 500-word limit, no neutral-tone audit line, voice parameter tables still present. Also: the lines that turn "X might cause Y" into "X causes Y" and invent "503 errors for 12 minutes" are gone; humanizer plus catalog have at most 881 lines
- [X] T015 [US2] Rewrite `prose/skills/humanizer/SKILL.md` in the section order of plan.md. A request that is only a file path means editing that file. The note about an inline audit goes outside the finished text
- [X] T016 [P] [US2] Update `prose/commands/rewrite.md` (catalog, no personality injection, finished text only, file path edits the file)

## Phase 6: User Story 3 - Same rules when generating, rewriting and checking (P2)

**Goal**: pre-validator and content-generator use the catalog

**Independent Test**: `tests/test_catalog.py` finds no pattern list in the three skills

- [X] T017 [US3] Add failing tests to `tests/test_catalog.py`: both skills link to the catalog, hold no word list of their own, no category count, 500-word limit and no neutral-tone line in content-generator, severity rule in pre-validator. Also: the voice exception for detected voices, the rule for three AI vocabulary words, measurement validation without an audit, audit results only when an audit ran, the removed voice-architect lines
- [X] T018 [P] [US3] Change `prose/skills/pre-validator/SKILL.md` per plan.md and FR-019. Keep phases 2 to 7, report layout and scoring. In the voice phase, an auto-detected voice is checked for formality and rhythm only
- [X] T019 [P] [US3] Change `prose/skills/content-generator/SKILL.md` per plan.md, FR-014, FR-018 and FR-020, including Step 3 ("we" share), Step 6 tolerance, examples and key principles. Also: Step 2 ("Inject personality", its own parameter tables, "Demand specific examples, real names, actual numbers") obeys Protect; measurement validation runs without the audit; Step 7 reports audit results only when an audit ran
- [X] T020 [P] [US3] Change `prose/knowledge-base/voice-autodetect.md`: a detected voice sets formality and rhythm only. Signature phrases of a template never override the catalog and are ignored for a detected voice. Change `prose/skills/voice-architect/SKILL.md` in the same way ("Injecting personality", "Personality Injection", its auto-detection section, "Clean writing without personality reads like AI")
- [X] T021 [P] [US3] Update `prose/commands/write.md` and `prose/commands/check.md`

## Phase 7: User Story 4 - Take over upstream changes as a reviewable diff (P3)

**Goal**: sync against the stored copy

**Independent Test**: dry-run against a changed copy names the affected slugs

- [ ] T022 [US4] Update the tracking test in `tests/test_multi_harness.py` for the new fields of Sync record in `data-model.md` (no `local_additions`), and add tests for `scripts/check-upstream-changes.sh` with an abbreviated id (stubbed `gh`, no network). The script finds its tracking file relative to itself, so the tests build a temporary repository layout
- [ ] T023 [US4] Rewrite `prose/.humanizer-sync` per `data-model.md`
- [ ] T024 [US4] Make `scripts/check-upstream-changes.sh` accept ids of 7 to 40 characters and compare by prefix, also in the git fallback
- [ ] T025 [US4] Rewrite `prose/commands/update-humanizer.md` per FR-023, and check the maintenance section in `prose/docs/harnesses.md`. The guide's rule to disclose an inline audit stays valid
- [ ] T026 [US4] Write `docs/sync-reports/sync-2026-12-22.md` with the changes from 2.8.2 to 5.0.2, the mapping of all 34 former categories, the house rules that differ, and the abbreviated commit id as an action item

## Phase 8: Polish

- [ ] T027 [P] Replace category counts and personality claims in `README.md`, `CLAUDE.md`, `prose/docs/help.md`, `prose/docs/tutorial.md` and the frontmatter of the skills. Correct the severity tables in `README.md` and `prose/docs/help.md`, and the sync description in `CLAUDE.md`. Make the documented test command cover all test files (`Makefile` target `test-multi-harness` and `AGENTS.md`)
- [ ] T028 Run all tests, `claude plugin validate ./ && claude plugin validate ./prose/`, and the leak test
- [ ] T029 (orchestrating session) Rewrite the regression set with the new humanizer in fresh workers and file the results in `eval/runs/2026-12-22-humanizer-3.0.0/` and `eval/local/runs/2026-12-22-humanizer-3.0.0/`
- [ ] T030 (orchestrating session) Run the check with `--baseline`, read both versions of every text, fix the rules where the new version is worse, and repeat only the affected cases. Compare first-person counts and look for invented content in every text. Afterwards run all tests and the leak test again, and validate the plugin again
- [ ] T031 (orchestrating session) Prepare the blind comparison and its key outside the repository

## Dependencies

- T001, T002 first. Phase 3 before all changes to skills. Phase 4 before Phases 5 to 7. T027 after Phases 5 to 7.
- T005, T006, T007 can run in parallel. T018 to T021 can run in parallel.

## Implementation strategy

Phase 3 alone is useful: it shows where the current humanizer fails. Phases 4 and 5 bring the visible improvement. Phases 6 and 7 remove the drift. Run the leak test before each commit, commit after each phase.
