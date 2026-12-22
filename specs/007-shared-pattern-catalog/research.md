# Research: Shared Pattern Catalog

## Upstream 5.0.2 facts

Read from `raw.githubusercontent.com/blader/humanizer/772ddef` (`SKILL.md`, 408 lines; `tests/edits.md`; `LICENSE`, MIT, Siqi Chen). 26 patterns in groups A to F. The GitHub API and git access are blocked in the build environment, so the full commit id is unknown.

- **Decision**: comparisons accept a prefix. Update during implementation: `git ls-remote` works here and gave the full id `772ddef05eaca885ea74a24eb3ff56c96a200a3b`, which is stored now.
- **Alternatives considered**: keep the old full id (wrong), leave the field empty (breaks the check script).

## Eval case format

- **Decision**: `input.yaml` keeps `text_or_file`. T2 and T3 point to `source.md`. Upstream cases put the full request with the text in `text_or_file`, so that the existing harness can still run them, and `source.md` holds the text alone for the check. `annotations.yaml` gets the new fields.
- **Rationale**: the request can contain numbers and pronouns ("in four words or fewer", "from me") that are not source content.
- **Alternatives considered**: a separate request file (changes the harness contract).

## Parsing annotations without PyYAML

- **Decision**: a strict parser for `key: scalar` and `key:` with `- item` lines. Unknown syntax is an error.
- **Alternatives considered**: JSON files (breaks the format), PyYAML (not in the standard library).

## Numbers

- **Decision**: compare sets of values. Digits with separators, decimals and percent signs, plus number words from two up. "one", ordinals and "once/twice" are ignored.
- **Rationale**: "a single day" and "one day" are the same thing. Counting "one" produces noise.
- **Consequence**: a rewrite that swaps two numbers passes. The blind read has to catch that.

## Loading the catalog

- **Decision**: relative link from each skill, resolved as the harness guide describes. Voice templates already work this way on all three harnesses.
- **Alternatives considered**: rendering the catalog into each skill (rejected in the brainstorm).

## Categories upstream dropped

- **Decision**: filler phrases, synonym cycling and false ranges stay as local `weak alone` entries because evaluation cases or judges cover them. All others map to an upstream pattern. Nothing has to be retired.
