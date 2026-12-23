# Feature Specification: Shared Pattern Catalog and Humanizer 3.0.0

**Feature Branch**: `007-shared-pattern-catalog`

**Created**: 2026-12-22

**Status**: Draft

**Input**: Brainstorm 08 (shared pattern catalog and humanizer 5.0.2) with the maintainer's decisions of 2026-12-22

## Background

The AI-pattern rules live in three hand-maintained copies inside cc-prose (humanizer, pre-validator, content-generator), each at a different state. The upstream humanizer they come from was rebuilt and is now at 5.0.2, with 26 patterns in six groups. The old section-by-section sync no longer works.

A blind comparison of the current humanizer against upstream 5.0.2 (five blog texts, 19 upstream cases) showed what to change. Added first person, added opinions and invented content lost. Leaving good text alone cost nothing. The stricter local rules on dashes, not-X-but-Y and hook openers won where they applied.

**Goal**: text that is pleasant to read and free of typical AI idioms. Quality comes first. Evading AI detectors is not a goal.

## Clarifications

### Session 2026-12-22

Answered by the pipeline (oversight level `never`) with the recommended option.

- Q: Does added "we" count as added first person, or only "I"? → A: Both. Singular and plural are checked separately, each against the source.
- Q: How does strength translate to severity in a check report? → A: `strong` is HIGH. `weak alone` is LOW when it stands alone in a paragraph, and MEDIUM when at least one other pattern occurs in the same paragraph. Chatbot residue, knowledge-limit disclaimers and stoplist words are CRITICAL.
- Q: What is counted for the 500-word limit of the self-audit? → A: The words of the draft, without code blocks and metadata.
- Q: Does a writing sample or voice profile that uses dashes lift the dash ban? → A: No. A sample overrides other pattern rules, but not the dash ban, the Protect section or the ban on invented content.
- Q: What happens to former categories that upstream 5.0.2 no longer has? → A: They stay as local entries (`weak alone`) where existing evaluation cases are annotated with them. That holds for filler phrases, synonym cycling and false ranges. Any other category without a home is recorded as retired with a reason.

### Maintainer decisions on the finished branch, 2026-12-22

Answered by the maintainer after the pipeline run. They win over anything in this document that says otherwise.

- Q: Not-X-but-Y: is the wider wording in the catalog right? → A: Yes, the wording stays. A sentence may stay when it corrects something that was stated, and also when it corrects what the reader is likely to assume (FR-012).
- Q: Do filler phrases, synonym cycling and false ranges stay, although upstream dropped them? → A: Yes, as local `weak alone` entries.
- Q: The pre-validator still scores a "you" and "we" balance, signposting and summaries, which the generator now avoids. Relax it? → A: Yes. It takes no points off for what the generator does on purpose (FR-019).
- Q: Does a voice named in the request come before the configured project voice? → A: Yes. The order is writing sample, named voice, configured voice, then auto-detection or the default (FR-014).
- Q: The new humanizer still cuts the "busy Monday" scene in upstream case 17, although the rule lets it stay. Is that acceptable? → A: Accepted for now. The maintainer judges it in the blind read (SC-007), so the rule and the rewrite stay as they are until then.
- Q: The style guide that the init command creates asks for "we" for collaborative exploration, but "we" needs a voice basis. Which one holds? → A: The voice basis. The line is removed from the template. Style guides that already exist are not changed (FR-014).
- Q: `auto_detect: true` let a detected voice override the configured one. Keep the option? → A: No, it is dropped. Files that still contain it keep working, and the option has no effect (FR-014).

### Maintainer decisions after the second blind read, 2026-12-23

In eight judged passages the maintainer preferred the old humanizer (2.9.0) in five of seven texts, because the new one kept stiff but correct sentences.

- Q: May the humanizer rephrase sentences that match no catalog entry? → A: Yes, in articles, posts and notes, sentence by sentence and in the wording only. No idea is added, and points, images and jokes stay (FR-015).
- Q: In a test, two statements about an existing method turned into hypotheticals. → A: Statements about things that exist stay statements of fact. The humanizer compares them at the end, and the mechanical check warns (FR-005, FR-015).
- Q: Should the voice basis rule allow more first person when the author already uses it? → A: No, it stays as it is (FR-014).
- Q: What does the next blind comparison put side by side? → A: 2.9.0 and the new rules, with two passages per text chosen by a fixed rule and the full texts in an appendix (SC-007).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Compare rewrites before and after a change (Priority: P1)

The maintainer changes the writing rules and wants to know whether rewrites got better or worse. A fixed set of texts with known verdicts, plus a check for mechanical mistakes, answers that without installing an evaluation harness.

**Why this priority**: Every later change depends on it. The baseline has to exist before the rules change.

**Independent Test**: Run the check over a folder of rewrites made by the unchanged humanizer and get a result per case.

**Acceptance Scenarios**:

1. **Given** a rewrite that uses "I" although the source has no first person, **When** the check runs, **Then** it reports added first person for that case and the overall result is a failure.
2. **Given** a rewrite with an em dash or en dash outside a quotation, **When** the check runs, **Then** it reports the dash. A dash inside a quotation copied from the source is accepted.
3. **Given** a rewrite that changes, drops or adds a number, or alters a quotation, **When** the check runs, **Then** it names the number or quotation.
4. **Given** a rewrite identical to a clean source, **When** the check runs, **Then** it passes.
5. **Given** a checkout without the local unpublished texts, **When** the check runs, **Then** it checks the public cases, says that the local set is absent, and does not fail for that reason.

---

### User Story 2 - Humanize a text without changing what it says (Priority: P1)

A writer hands over a draft and gets it back without AI idioms. The rewrite keeps the facts, conclusions and register, and it adds no opinions, first person, benefits or examples.

**Why this priority**: This is the main outcome of the blind comparison.

**Independent Test**: Rewrite the regression set with the new humanizer and compare it with the baseline.

**Acceptance Scenarios**:

1. **Given** a neutral technical text and no voice profile, **When** it is humanized, **Then** the result has no first person and no opinion that the source lacks.
2. **Given** a message or a text of a few sentences that already reads well, **When** it is humanized, **Then** it may come back unchanged.
3. **Given** pasted text, **When** it is humanized, **Then** the answer is only the finished text. Findings and change notes appear on request.
4. **Given** "We didn't lose the backups. We lost the keys.", **When** it is humanized, **Then** it stays as it is.
5. **Given** a not-X-but-Y sentence whose negative half corrects nothing that was stated and nothing the reader is likely to assume, **When** it is humanized, **Then** it becomes a direct claim.
6. **Given** a text under 500 words and no request for an audit, **When** it is humanized, **Then** no separate audit worker is started.
7. **Given** an explicit voice profile that asks for opinions or first person, **When** a text is humanized, **Then** the profile is applied, and facts, numbers and quotations are still protected.

---

### User Story 3 - Same rules when generating, rewriting and checking (Priority: P2)

A writer generates a text, checks it and rewrites it. All three steps use the same pattern list, so the check does not complain about something the generator considers fine.

**Why this priority**: The drift between copies is the structural cause. It has less direct effect on a single text than Story 2.

**Independent Test**: Each of the three skills refers to the catalog and holds no pattern list of its own.

**Acceptance Scenarios**:

1. **Given** the installed plugin on any supported harness, **When** one of the three skills runs, **Then** it reads the one catalog shipped with the plugin.
2. **Given** the catalog file is missing, **When** a skill runs, **Then** it reports the path and asks for a reinstall. It does not continue from memory.
3. **Given** a finding in a check report, **When** the severity is assigned, **Then** it follows from the catalog entry's strength by a documented rule.
4. **Given** an automatically detected voice, **When** content is generated, **Then** the voice affects formality and rhythm only.
5. **Given** a generated text without "we", announcements or a summary, **When** it is checked and nobody asked for these, **Then** it loses no points for that and the report does not suggest adding them.
6. **Given** a project with a configured voice, **When** the request names another voice, **Then** the named voice is used.

---

### User Story 4 - Take over upstream changes as a reviewable diff (Priority: P3)

The maintainer learns that upstream released a new version. The update workflow compares it with the stored copy of the last synced version, lists changes per upstream pattern, names the affected catalog entries and proposes edits. Nothing changes without approval.

**Why this priority**: It pays off at the next upstream release.

**Independent Test**: Run the workflow in dry-run mode against a modified copy of the stored upstream version. It names the affected entries and writes nothing.

**Acceptance Scenarios**:

1. **Given** upstream equals the stored copy, **When** the update runs, **Then** it reports no changes.
2. **Given** upstream changed one pattern, **When** the update runs, **Then** it shows which catalog entries map to that pattern and proposes edits for approval.
3. **Given** dry-run, **When** the update runs, **Then** no file is written.

### Edge Cases

- The source contains first person only inside a quotation: first person in the rewrite outside a quotation counts as added.
- The request itself asks for something the mechanical check would flag (for example "add a specific fact"): the case lists that rule as an exception.
- The same number is written differently ("7–2" and "7 to 2", "eight" and "8"): it counts as unchanged.
- A rewrite is missing for a case: the check reports it as missing, not as passed.
- A voice profile asks for concrete detail that the source lacks: the text is simplified or the writer is asked. Nothing is invented.
- A profile asks for more confidence than the source has: the wording gets more direct, but a stated uncertainty about a fact stays.
- The text is exactly 500 words: the audit runs.
- No separate worker is available for the audit: the existing inline fallback of the harness guide applies.

## Requirements *(mandatory)*

### Functional Requirements

**Regression set**

- **FR-001**: The evaluation set MUST gain the two published blog texts (T2, T3) and the 19 upstream test cases. The existing case format stays valid. New cases may add fields for the request, origin, verdict, expected direction and exceptions. The check compares a rewrite with the source text only, never with the request. The **regression set** means these 21 public cases plus the three local ones. The 15 older cases are not part of it.
- **FR-002**: Each new case MUST record its origin, the blind verdict (current, upstream, tie, or none) and the expected direction. The nine upstream cases without a verdict MUST say so and carry upstream's own check only.
- **FR-003**: The three unpublished texts (T1, T4, T5) MUST NOT appear, whole or quoted, in any committed file, commit message, pull request text or report. They MUST live in a local folder that a committed ignore rule excludes, and the check MUST include them when the folder is present. The same holds for their rewrites. The only exception is the blind comparison (SC-007) with its key. It contains such texts and is handed over as local files outside the repository.
- **FR-004**: Files taken from upstream (test cases and the stored copy) MUST be accompanied by upstream's MIT notice.
- **FR-005**: A check MUST detect the following per rewrite. It MUST need nothing beyond a standard Python installation, and it MUST end with a failure status when a case fails or is missing.
  - Added first person, singular and plural separately, outside quotations. It fails when the source has none. When the source has some and the rewrite has more, the check reports a warning with both counts, and the comparison of two runs shows them.
  - Em or en dashes, and spaced double hyphens, outside quotations, code and link targets.
  - Added or dropped numbers: digits and number words from two up, compared by value as a set. "one", ordinals and "once/twice" are not counted, because they are ordinary words.
  - Altered quotations: the text between the quotation marks is compared, and the style of the marks is ignored. A dropped quotation of one or two words is a warning only.
  - A text that has to come back unchanged, where the case says so.
  - More "would", "could" or "might" outside quotations than in the source. This is a warning, because a hypothetical can be right.
  - Exceptions listed in the case, per rule.
- **FR-006**: The check MUST offer a leak test that compares the local unpublished texts and their rewrites, when present, with all tracked and staged files and with the commit messages of the branch. A match is a run of eight consecutive normalized words. The test reports the location and does not print the text.
- **FR-007**: Rewrites of the regression set by the unchanged humanizer and by the changed one MUST be made by fresh workers and stored for comparison. The baseline MUST be made with the skill text as it was before this change. Rewrites of unpublished texts stay in the local folder.
- **FR-008**: The evaluation description MUST drop the voice-announcement judge. The naturalness judge MUST NOT reward first person or opinions unless the case asks for them by an explicit voice or the source has them. The judge for remaining AI patterns MUST ignore text inside quotations.

**Catalog**

- **FR-009**: There MUST be exactly one pattern catalog in the plugin (`prose/knowledge-base/patterns.md`), holding for each pattern: a stable slug, group, upstream number(s) or `local`, strength (`strong` or `weak alone`), what to detect, what to keep, how to fix, and what to do when generating. Labels MUST be consistent enough for a script to read them.
- **FR-010**: Every one of upstream's 26 patterns MUST map to at least one entry. Every one of the 34 former categories MUST map to an entry or be recorded as retired with a reason.
- **FR-011**: The catalog MUST hold a Protect section that takes precedence over every pattern and voice parameter: quotations copied exactly; names, numbers, dates, counts, rankings and attributions kept; uncertainty and the writer's conclusions kept; requests and deadlines kept.
- **FR-012**: The catalog MUST contain these house rules:
  - em and en dashes are banned in output, including ranges and scores, except inside quotations and in code, commands, paths and link targets. A writing sample or voice profile does not lift the ban. The entry is `strong`, unlike upstream;
  - not-X-but-Y is rewritten unless it corrects something that was stated or that the reader is likely to assume, and the upstream backups-and-keys example is listed under Keep;
  - conversational hook openers and fake temporal anchors are local patterns;
  - triads are also counted across the whole text;
  - the "here's the twist/kicker" fillers belong to the staged run-up;
  - generic scenes after a number are `weak alone`, and a scene that shows what the number means may stay;
  - no invented content: a fact is added only when the user asks for one;
  - no personality injection (FR-014).
- **FR-013**: Where the catalog deliberately differs from upstream, the entry MUST say so, so that the next sync does not undo it.

**Skills**

- **FR-014**: First person and opinions MUST be added only on the basis of an explicit voice profile, a writing sample, a user request, or a source that already has them. A profile is explicit when the user names it in the request or it is configured for the project with a concrete voice. A writing sample comes first, then a voice named in the request, then the configured project voice. A voice chosen by auto-detection is not explicit: it MUST set formality and rhythm only, and its first-person, opinion, humor and emotion settings are ignored. General generator rules (such as a target share of "we") MUST NOT introduce first person without one of these bases, and the style guide created by the init command MUST NOT ask for it. A detected voice MUST NOT replace a configured one. An `auto_detect` setting in an existing voice file is ignored, and the rest of the file applies.
- **FR-015**: The humanizer MUST follow the upstream 5.0.2 workflow (start with the reader, how to edit, what to return), read its patterns from the catalog, and in articles, posts and notes also rephrase stiff sentences that match no entry, in the wording only. Statements about things that exist or happened MUST stay statements of fact. It MUST keep the harness portability note, the voice calibration, the profile validation, format detection and measurement sections. Measurement validation runs whenever a profile has measurements, whether or not the audit runs.
- **FR-016**: The humanizer's personality section MUST go away. The voice-profile parameter rules it holds MUST move to the voice-profile part and stay in force, subject to the Protect section: no confidence setting removes or adds uncertainty about facts or conclusions, and no specificity setting invents detail. Examples and leftover instructions in all skills, including the voice-architect, MUST match the new rules.
- **FR-017**: By default the humanizer MUST return only the finished text. Findings and change notes are given on request. Warnings about an unusable sample or profile, and the note that an audit ran without a separate worker, may appear outside the finished text. The rewrite command with a file path, or a request that consists of nothing but a file path, edits that file and gives a short report.
- **FR-018**: In humanizer and content-generator, the separate self-audit worker MUST run only when the draft has 500 words or more (code blocks and metadata not counted), or on request. The audit criterion that flags an evenly neutral tone MUST be removed. An audit finding MUST NOT be fixed by adding content the source lacks.
- **FR-019**: The pre-validator MUST take its pattern list and its false-positive guidance from the catalog and derive severity from strength: `strong` is HIGH; `weak alone` is LOW when alone in a paragraph and MEDIUM next to another pattern, or when three or more different words of the AI vocabulary entry meet in one paragraph. This rule replaces the former isolation and cluster rules, so scores of single strong findings go down compared with before. Chatbot residue, knowledge-limit disclaimers and stoplist words stay CRITICAL. The report of human writing signals, the other phases and the point values stay unchanged, with two exceptions. For an auto-detected voice, the voice phase checks formality and rhythm only. No category takes points off for what the generator avoids on purpose, and the report does not suggest adding it, unless it was asked for: missing "we" or an uneven balance of "you" and "we", missing signposts, previews or announcements, and a missing summary. Missing first person counts only when an explicit profile has `first_person: true`, the balance only when that profile also sets a ratio, both under Voice. First person that an explicit profile forbids still counts. Signposts and summaries count under Flow Quality, and only when the user or the project's style rules ask for them. One check replaces the three old ones there: the order guides the reader, and longer texts have headings.
- **FR-020**: The content-generator MUST take its prevention rules from the catalog, apply only the voice profile instead of injecting personality, and align its rule on preserving human signals with the catalog's Keep notes.
- **FR-021**: The humanizer MUST carry version 3.0.0 and the statement "based on upstream 5.0.2" in its metadata, and the sync tracking file MUST state the same. The plugin version MUST stay unchanged.

**Upstream sync**

- **FR-022**: The plugin repository MUST store an unmodified copy of the upstream 5.0.2 skill text (`prose/knowledge-base/upstream/humanizer-SKILL.md`) as the reference for the next comparison.
- **FR-023**: The update workflow MUST compare new upstream text with the stored copy, report changes per upstream pattern with the affected catalog entries, propose edits for approval, and refresh the stored copy and tracking file only afterwards. Added, removed or renumbered upstream patterns are reported as unmapped. On a failed fetch, or when the tracking file exists but the stored copy is missing, it stops without writing. A missing tracking file still leads to the first-time baseline, which now stores the copy as well. Dry-run writes nothing. The existing upstream check script MUST work with the new tracking file.
- **FR-024**: The tracking file MUST record the synced upstream commit and version. The list of local additions is replaced by the catalog's local entries and house rules.

**Documentation**

- **FR-025**: Category counts ("24", "33", "34") in user documentation, commands, skills, the evaluation description and the project instructions MUST be replaced by references to the catalog, and descriptions of personality injection and change summaries MUST match the new behavior. Historical reports, old specs and old evaluation runs stay as they are.

### Key Entities

- **Pattern entry**: one kind of AI idiom, with slug, group, upstream mapping, strength, and rules for detecting, keeping, fixing and preventing it.
- **Regression case**: a source text with the request, origin, verdict, expected direction and allowed exceptions.
- **Rewrite run**: the outputs of one humanizer version over the regression set.
- **Stored upstream copy**: the upstream text at the last sync.
- **Sync record**: upstream commit, upstream version, local version and date.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: One place defines the patterns. None of the three skills holds a pattern list of its own.
- **SC-002**: All 26 upstream patterns and all 34 former categories are accounted for.
- **SC-003**: Over the regression set, rewrites by the new humanizer have no added first person, no em or en dashes outside quotations, and no changed numbers or quotations, apart from the exceptions listed in the cases. Where the source already has first person, a higher count is a warning that is reviewed by reading.
- **SC-004**: The new humanizer has no more failures in the mechanical check than the baseline on any single case.
- **SC-005**: The upstream backups-and-keys case comes back unchanged.
- **SC-006**: The leak test finds no unpublished text in the committed files and the commit messages of the branch.
- **SC-007**: The maintainer receives a blind old-against-new comparison with a separate key and can judge it without any further preparation. This is also the check for invented content, which no script can find reliably.
- **SC-008**: All existing automated tests that still describe intended behavior pass, and checks for the catalog structure are part of them.

## Out of Scope

- cc-copyedit and cc-blog (phase 2), including the generator for copyedit's pattern file.
- Changes to the voice calibration, profile validation, format detection and measurement rules, beyond the references that must change.
- New harness support, an evaluation harness or MLflow installation.
- Plugin release and version bump.

## Assumptions

- Rewrites are not deterministic. One run per version is enough for the comparison, because the maintainer's blind read is the final judge.
- The maintainer's upstream preferences from the blind comparison are recorded as directions, not as exact expected outputs.
- Former categories that upstream dropped are kept only where an existing evaluation case covers them (filler phrases, synonym cycling and false ranges).
- The tracking file holds the full upstream commit id. Comparisons also accept an abbreviated one as a prefix.
