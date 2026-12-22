# Tasks: Shared Pattern Catalog and Humanizer 3.0.0

**Input**: Design documents from `/specs/007-shared-pattern-catalog/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: included, because the spec asks for checks of the catalog structure and the check script (SC-008)

**Raw material** (git-ignored, already present): `eval/local/material/` with `in/T1.md` to `in/T5.md` (sources), `in/upstream-with-checks.json` (19 requests with upstream's checks), `up/` (upstream `SKILL.md`, `edits.md`, `LICENSE` at 772ddef), `old/` (baseline rewrites by the unchanged humanizer), `verdicts.json` (blind verdicts). T1, T4 and T5 are private.

## Phase 1: Setup

- [ ] T001 Add `/eval/local/` to `.gitignore` and verify with `git check-ignore`

## Phase 2: Foundational

- [ ] T002 Store the unmodified upstream text as `prose/knowledge-base/upstream/humanizer-SKILL.md` and its MIT notice as `prose/knowledge-base/upstream/LICENSE` (byte-identical copies from `eval/local/material/up/`)

## Phase 3: User Story 1 - Compare rewrites before and after a change (P1)

**Goal**: regression set, mechanical check, recorded baseline

**Independent Test**: the check prints one line per case for the baseline run

- [ ] T003 [US1] Write failing tests for the check in `tests/test_check_rewrites.py` per `contracts/check-rewrites.md`: every rule with a hit, an accepted look-alike and an `allow` exception; dash and number and first person inside a quotation; "7–2" against "7 to 2"; "eight" against "8"; missing rewrite; missing local folder; baseline comparison; parser errors; leak match in a tracked file, in a staged file and in a commit message (temporary git repository, invented text); output never contains private text
- [ ] T004 [US1] Implement `scripts/check-rewrites.py` with the standard library only until T003 passes
- [ ] T005 [P] [US1] Create the public cases `eval/cases/case-016-*` (T2), `case-017-*` (T3) and `case-018-*` to `case-036-*` (upstream cases 1 to 19) with `input.yaml`, `source.md`, `annotations.yaml`. Fields as defined in `data-model.md` (Regression case.origin, Regression case.verdict, Regression case.allow). Set `allow` only where the request or upstream's check calls for it, and explain each in `expected_direction`. The nine unjudged cases get `verdict: none`
- [ ] T006 [P] [US1] Create the private cases below `eval/local/cases/` in the same format for T1, T4 and T5
- [ ] T007 [P] [US1] Add `eval/THIRD-PARTY-NOTICES.md` with the source and full MIT notice of upstream's test cases
- [ ] T008 [US1] File the baseline rewrites: public ones to `eval/runs/2026-12-22-humanizer-2.9.0/<case>.md` with `run.yaml`, private ones to `eval/local/runs/2026-12-22-humanizer-2.9.0/<case>.md`. Split `old/upstream-a.md` and `old/upstream-b.md` by case heading. Copy the text exactly, also where it is wrong
- [ ] T009 [US1] Run the check on the baseline, read every finding, and fix false alarms in the script (with a test), not in the rewrites
- [ ] T010 [US1] Update `eval.yaml`: schema for the new fields, no `voice_announced` judge or threshold, `naturalness` rewritten per FR-008, `ai_patterns_removed` ignores quotations, no category count. Update `eval.md` accordingly
- [ ] T011 [US1] Run the leak test over the branch

## Phase 4: Catalog (blocks Stories 2 to 4)

- [ ] T012 [US3] Write failing tests in `tests/test_catalog.py` per `contracts/catalog-format.md`: entry syntax and field order; unique slugs; Pattern entry.Group, Pattern entry.Upstream and Pattern entry.Strength as defined in `data-model.md`; all 26 upstream numbers covered; the slug list of `data-model.md` present; `Differs from upstream` on `dashes`, `not-x-but-y` and `generic-scene`; stored upstream copy has 26 numbered patterns; sections Protect, Voice basis, Severity present
- [ ] T013 [US3] Write `prose/knowledge-base/patterns.md` with all entries of `data-model.md`, based on the stored upstream text, the former local rules in `prose/skills/humanizer/SKILL.md` and the house rules in FR-012. No invented content in the Fix examples

## Phase 5: User Story 2 - Humanize a text without changing what it says (P1)

**Goal**: humanizer 3.0.0

**Independent Test**: rewrites of the regression set pass the check

- [ ] T014 [US2] Add failing tests to `tests/test_catalog.py` for the humanizer: version 3.0.0 and "based on upstream 5.0.2" in the frontmatter, link to the catalog, no numbered pattern sections, no PERSONALITY AND SOUL, 500-word limit, no neutral-tone audit line, voice parameter tables still present
- [ ] T015 [US2] Rewrite `prose/skills/humanizer/SKILL.md` in the section order of plan.md
- [ ] T016 [P] [US2] Update `prose/commands/rewrite.md` (catalog, no personality injection, finished text only, file path edits the file)

## Phase 6: User Story 3 - Same rules when generating, rewriting and checking (P2)

**Goal**: pre-validator and content-generator use the catalog

**Independent Test**: `tests/test_catalog.py` finds no pattern list in the three skills

- [ ] T017 [US3] Add failing tests to `tests/test_catalog.py`: both skills link to the catalog, hold no word list of their own, no category count, 500-word limit and no neutral-tone line in content-generator, severity rule in pre-validator
- [ ] T018 [P] [US3] Change `prose/skills/pre-validator/SKILL.md` per plan.md and FR-019. Keep phases 2 to 7, report layout and scoring
- [ ] T019 [P] [US3] Change `prose/skills/content-generator/SKILL.md` per plan.md, FR-014, FR-018 and FR-020, including Step 3 ("we" share), Step 6 tolerance, examples and key principles
- [ ] T020 [P] [US3] Change `prose/knowledge-base/voice-autodetect.md`: a detected voice sets formality and rhythm only
- [ ] T021 [P] [US3] Update `prose/commands/write.md` and `prose/commands/check.md`

## Phase 7: User Story 4 - Take over upstream changes as a reviewable diff (P3)

**Goal**: sync against the stored copy

**Independent Test**: dry-run against a changed copy names the affected slugs

- [ ] T022 [US4] Update the tracking test in `tests/test_multi_harness.py` for the new fields of Sync record in `data-model.md` (no `local_additions`), and add tests for `scripts/check-upstream-changes.sh` with an abbreviated id (stubbed `gh`, no network)
- [ ] T023 [US4] Rewrite `prose/.humanizer-sync` per `data-model.md`
- [ ] T024 [US4] Make `scripts/check-upstream-changes.sh` accept ids of 7 to 40 characters and compare by prefix, also in the git fallback
- [ ] T025 [US4] Rewrite `prose/commands/update-humanizer.md` per FR-023, and check the maintenance section in `prose/docs/harnesses.md`
- [ ] T026 [US4] Write `docs/sync-reports/sync-2026-12-22.md` with the changes from 2.8.2 to 5.0.2, the mapping of all 34 former categories, the house rules that differ, and the abbreviated commit id as an action item

## Phase 8: Polish

- [ ] T027 [P] Replace category counts and personality claims in `README.md`, `CLAUDE.md`, `prose/docs/help.md`, `prose/docs/tutorial.md` and the frontmatter of the skills
- [ ] T028 Run all tests, `claude plugin validate ./ && claude plugin validate ./prose/`, and the leak test
- [ ] T029 (orchestrating session) Rewrite the regression set with the new humanizer in fresh workers and file the results in `eval/runs/2026-12-22-humanizer-3.0.0/` and `eval/local/runs/2026-12-22-humanizer-3.0.0/`
- [ ] T030 (orchestrating session) Run the check with `--baseline`, read both versions of every text, fix the rules where the new version is worse, and repeat only the affected cases
- [ ] T031 (orchestrating session) Prepare the blind comparison and its key outside the repository

## Dependencies

- T001, T002 first. Phase 3 before all changes to skills. Phase 4 before Phases 5 to 7. T027 after Phases 5 to 7.
- T005, T006, T007 can run in parallel. T018 to T021 can run in parallel.

## Implementation strategy

Phase 3 alone is useful: it shows where the current humanizer fails. Phases 4 and 5 bring the visible improvement. Phases 6 and 7 remove the drift. Commit after each phase.
