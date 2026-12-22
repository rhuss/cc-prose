# Data Model

## Pattern entry

| Field | Values |
|---|---|
| slug | lowercase, digits and hyphens, unique, stable |
| title | free text |
| Group | `A` to `F` as upstream, `L` for local |
| Upstream | one or more numbers 1 to 26, or `local` |
| Strength | `strong` or `weak alone` |
| Differs from upstream | optional; required when the entry deliberately differs |
| Detect, Keep, Fix, When generating | text, all required |

### Entries

| Slug | Upstream | Strength | Former categories |
|---|---|---|---|
| not-x-but-y | 1 | strong | 9 |
| one-line-closers | 2 | strong | 31 |
| deep-sayings | 3 | strong | 27, 32 |
| staged-run-up | 4 | strong | 28 and local fillers |
| arguing-with-no-one | 5 | strong | |
| forced-triads | 6 | strong | 10 |
| repeated-openings | 7 | strong | |
| dashes | 8 | strong (differs) | 14 |
| stacked-qualifiers | 9 | weak alone | 24 |
| hyphenated-pairs | 10 | weak alone | 26 |
| passive-voice | 11 | weak alone | 13 |
| ai-vocabulary | 12 | weak alone | 7 |
| inflated-significance | 13 | strong | 1, 6, 25 |
| vague-connection | 14 | strong | |
| shallow-ing | 15 | strong | 3 |
| sales-language | 16 | strong | 4 |
| borrowed-authority | 17 | strong | 2, 5 |
| avoiding-is | 18 | strong | 8 |
| decorative-bold | 19 | strong | 15, 16 |
| decorative-headings | 20 | strong | 17, 18 |
| curly-quotes | 21 | weak alone | 19 |
| chatbot-residue | 22 | strong (CRITICAL) | 20, 22 |
| knowledge-limits | 23 | strong (CRITICAL) | 21 |
| repeated-heading | 24 | strong | 29 |
| writing-about-document | 25 | weak alone | 30 |
| re-explaining | 26 | strong | |
| generic-scene | 2, 13 | weak alone (differs) | |
| hook-openers | local | strong | 33 |
| fake-temporal-anchors | local | strong | 34 |
| filler-phrases | local | weak alone | 23 |
| synonym-cycling | local | weak alone | 11 |
| false-ranges | local | weak alone | 12 |

Entries that must carry `Differs from upstream`: `not-x-but-y`, `one-line-closers`, `staged-run-up`, `forced-triads`, `dashes`, `inflated-significance`, `vague-connection`, `borrowed-authority`, `generic-scene`.

One owner per phrase: scenes belong to `generic-scene` only and are excluded from `one-line-closers` and `inflated-significance`. "Honestly?", "Look", "Here's the thing" and one-word questions belong to `hook-openers` only and are excluded from `staged-run-up`. A passage counts once, for its best match.

`generic-scene` sits in group C. Its Upstream field lists 2 and 13 because upstream handles it inside those patterns.

## Regression case (`annotations.yaml`, new fields)

| Field | Values |
|---|---|
| origin | `blog` or `upstream-tests` |
| upstream_case | 1 to 19, only for upstream cases |
| request | the instruction without the text |
| verdict | `current`, `upstream`, `tie` or `none` |
| expected_direction | list of short sentences |
| upstream_check | upstream's own check, only for upstream cases |
| expect_unchanged | `true` when the text has to come back as it is (upstream cases 1 and 4) |
| allow | list of `first_person_singular`, `first_person_plural`, `dashes`, `numbers_added`, `numbers_dropped`, `quotes` |

Existing fields (`expected_voice`, `ai_patterns_present`, `difficulty`, `personality_level`) stay valid. New cases fill `ai_patterns_present`, `difficulty` and `personality_level` where they make sense and leave out `expected_voice` when no voice is requested.

## Rewrite run

A folder with one `<case directory name>.md` per case, containing only the finished text, plus a `run.yaml` (public run only) with humanizer version, model, date and method.

## Sync record (`prose/.humanizer-sync`)

`upstream_repo`, `last_sync_commit`, `last_sync_version` (`5.0.2`), `last_sync_date`, `upstream_file`, `snapshot_file`, `catalog_file`, `local_file`, `local_version` (`3.0.0`), `based_on` (`based on upstream 5.0.2`).
