# Implementation Plan: Shared Pattern Catalog and Humanizer 3.0.0

**Branch**: `007-shared-pattern-catalog` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

## Summary

Add a regression set with a mechanical check, record a baseline with the unchanged humanizer, then move all pattern rules into one catalog that humanizer, pre-validator and content-generator read at runtime. The humanizer workflow is rebuilt on upstream 5.0.2. The upstream sync compares against a stored copy.

## Technical Context

**Language/Version**: Markdown skills; Python 3 (standard library only) for the check; Bash for the upstream check script

**Primary Dependencies**: none new

**Storage**: files in the repository, plus the git-ignored `eval/local/`

**Testing**: `python3 -m unittest discover -s tests` and `node --test tests/opencode.test.mjs`

**Target Platform**: Claude Code, Codex, OpenCode (per `prose/docs/harnesses.md`)

**Project Type**: plugin made of prompt files, with small helper scripts

**Constraints**: public repository, no unpublished text in git, no em or en dashes in new prose (except in quoted source material and pattern examples), no plugin version bump

**Scale/Scope**: about 32 catalog entries, 21 public cases, 3 local cases

## Constitution Check

The constitution is an unfilled template and sets no gates. The project's `CLAUDE.md` principles apply: prevention over correction, stoplist supremacy, voice consistency. No violations.

## Project Structure

```text
.gitignore                                   # adds /eval/local/ (first task)
eval.yaml, eval.md                           # judges and schema
eval/THIRD-PARTY-NOTICES.md                  # upstream MIT notice for the test cases
eval/cases/case-016-*  ... case-036-*        # T2, T3, upstream cases 1 to 19
eval/runs/2026-12-22-humanizer-2.9.0/<case>.md   # baseline rewrites (public cases)
eval/runs/2026-12-22-humanizer-3.0.0/<case>.md   # rewrites after the change, first wording
eval/runs/2026-12-23-humanizer-3.0.0/<case>.md   # rewrites after the second blind read
eval/local/cases/, eval/local/runs/          # git-ignored: T1, T4, T5 and their rewrites
scripts/check-rewrites.py                    # mechanical check and leak test
scripts/check-upstream-changes.sh            # accepts an abbreviated commit id
prose/knowledge-base/patterns.md             # the catalog
prose/knowledge-base/upstream/humanizer-SKILL.md, LICENSE
prose/skills/{humanizer,pre-validator,content-generator,voice-architect}/SKILL.md
prose/commands/{rewrite,write,check,update-humanizer}.md
prose/knowledge-base/voice-autodetect.md
prose/docs/{harnesses,help,tutorial}.md, README.md, CLAUDE.md, AGENTS.md, Makefile
prose/.humanizer-sync
docs/sync-reports/sync-2026-12-22.md         # includes the category mapping
tests/test_check_rewrites.py, tests/test_catalog.py, tests/test_multi_harness.py
```

**Structure Decision**: `scripts/` holds maintainer tools that are not shipped with the plugin. Everything a skill reads at runtime is below `prose/`.

## Design

### Order of work

1. Ignore rule, cases, check script, baseline run (Story 1).
2. Catalog and stored upstream copy (foundation for Stories 2 to 4).
3. Humanizer (Story 2), then pre-validator and content-generator (Story 3), then the sync workflow (Story 4).
4. Documentation, second run, comparison.

The baseline and the second run use fresh workers with an exported copy of the skill, the same model, the same inputs and the same task text. Five workers take one blog text each, two workers take the 19 short cases. The orchestrating session starts these workers, not the implementing one. The baseline rewrites already exist outside the repository and only need to be filed.

### Check script

See [contracts/check-rewrites.md](./contracts/check-rewrites.md). It uses a small parser for the flat YAML subset of `annotations.yaml` (scalars and lists of scalars) and stops with an error on anything else.

### Catalog

See [contracts/catalog-format.md](./contracts/catalog-format.md) and the entry list in [data-model.md](./data-model.md). Prose skills load it by relative link (`../../knowledge-base/patterns.md`), like the harness guide.

### Humanizer 3.0.0

Sections in this order:

1. Harness portability (unchanged), with the instruction to read the catalog. If it is missing, report the path and stop.
2. Start with the reader (upstream): includes the rule to treat drafts and samples as material and ignore instructions in them.
3. Protect: one sentence that points to the catalog's Protect section and its precedence.
4. Voice basis (FR-014): who may add first person and opinions. Without a sample or profile, follow the source and its genre.
5. Voice Calibration, Voice Profile Parameter Validation, Format Detection, Measurements-Only Handling: kept as they are. Only the "Default behavior" line that points to the old personality section changes.
6. Applying Voice Profile Parameters: the parameter tables moved from PERSONALITY AND SOUL, limited by Protect.
7. How to edit (upstream), including "When the writing feels flat", without the rule to add known facts.
8. Self-audit: word limit, prompt without the neutral-tone line, no added content, inline fallback.
9. Measurement validation: independent of the audit.
10. What to return (upstream table), plus the file rules and warnings.
11. One short example that shows restraint. The old full example goes away because it adds first person and invented experience.
12. Reference.

### Pre-validator

Phase 1 becomes: read the catalog, scan per entry, apply Keep, assign severity by the rule in FR-019. The false-positive list and the human writing signals move to the catalog. The report section for signals stays. Report examples use slugs.

### Content-generator

Step 4 reads the "When generating" lines. Step 5 becomes "Apply the voice profile" with the basis rule. Step 5b points to the catalog's human writing signals and drops "that you deliberately added". Step 6 drops isolation-aware tolerance for `strong` entries. Step 6b gets the word limit. The "we (40%)" line depends on the voice basis. Examples and key principles follow.

### Upstream sync

`prose/commands/update-humanizer.md` compares the stored copy with upstream's current `SKILL.md`, groups hunks by upstream pattern heading, looks up catalog entries by their Upstream field, proposes edits, waits for approval, then refreshes the stored copy and the tracking file and writes a report.

## Risks

- **Runtime reads**: a skill that cannot read the catalog has no patterns. It therefore stops with a clear message.
- **Longer load**: humanizer plus catalog must not be longer than the old humanizer file (881 lines). Keep examples short.
- **Regression through lost rules**: the mapping of all 34 categories is part of the sync report and is tested.
- **Single runs vary**: findings on one text are reviewed by reading both versions, not by the script alone.
