# cc-prose

Shared writing skills for **Claude Code, Codex, and OpenCode**, with voice profiles and AI-pattern prevention.

## Overview

This plugin helps you write text that is pleasant to read, free of typical AI idioms, and in line with your style rules.
It complements the [copyedit plugin](https://github.com/rhuss/cc-copyedit), sharing its configuration but with a clear separation of concerns:

- **copyedit** = Review and fix existing content (editing)
- **prose** = Generate new content with human voice (creation)

**Key features:**

- **Automatic activation**: Activates when you request content creation
- **Voice profiles**: 8 built-in templates plus custom profile creation
- **Voice extraction**: Derive voice profiles from existing writing samples
- **One pattern catalog**: Writing, rewriting and checking follow the same [list of AI patterns](prose/knowledge-base/patterns.md)
- **Proactive guidance**: Pattern prevention during writing (not just post-editing)
- **Reviewable humanizer updates**: Upstream changes are shown per pattern and applied only after approval

> **Note:** If you previously used copyedit's `content-writer` skill, this plugin's `content-generator` supersedes it.
> The copyedit plugin should focus on editing, not content creation.

## Installation

Python 3 is required for style initialization and configuration discovery. All harnesses share `.style/` project configuration and `~/.claude/style/` global configuration, even if Claude Code is not installed. Existing `.copyedit/`, `.prose/`, and legacy global paths remain fallbacks. See [harness conventions](prose/docs/harnesses.md) for exact precedence and tools.

### Codex

Use a Codex build with plugin marketplace support. Install the released package directly from GitHub:

```bash
codex plugin marketplace add rhuss/cc-prose --ref v1.2.0
codex plugin add prose@prose-plugin-development
codex plugin list
```

For source development, clone the repository and use `codex plugin marketplace add .` instead.

Restart the session and check that the prose skills are visible. The `.codex-plugin` manifest references the same `prose/skills/` used by Claude Code. To test without changing your normal Codex setup, set `CODEX_HOME` to a temporary directory for the installation commands.

### OpenCode

The repository is a native OpenCode package: no copied skills or install script. Node-compatible JavaScript support is supplied by OpenCode. Configure the package in your OpenCode configuration and restart.

For OpenCode V2 (2.0.4 or later):

```json
{"plugins": ["cc-prose@git+https://github.com/rhuss/cc-prose.git"]}
```

For OpenCode V1:

```json
{"plugin": ["cc-prose@git+https://github.com/rhuss/cc-prose.git"]}
```

For local development, replace the git package string with the absolute path to this repository directory containing `index.js`. OpenCode does not expand `~` in that field. V1 uses a config hook to discover skills; V2 registers the same SKILL.md files through its native skill transform. V1 hook behavior is covered by adapter tests; see the validation record for host versions actually exercised. Reinstall/update each harness's package after changing the sources.

### Claude Code


**Via Marketplace (recommended):**

```bash
# Add the marketplace (once)
/plugin marketplace add rhuss/cc-rhuss-marketplace

# Install the plugin
/plugin install prose@cc-rhuss-marketplace
```

**From source:**

```bash
git clone https://github.com/rhuss/cc-prose.git
cd cc-prose
make install

# Verify installation
claude plugin list
```

## Native invocation and consumer detection

The five writing skills retain their source names: content-generator, humanizer, pre-validator, voice-architect, and voice-extractor. Six thin invocation skills delegate to the existing command files so each harness can run the same command workflows.

| Workflow | Claude Code | Codex | OpenCode native skill id |
|---|---|---|---|
| Write | `/prose:write` | `$prose:write` | `write` |
| Rewrite | `/prose:rewrite` | `$prose:rewrite` | `rewrite` |
| Voice | `/prose:voice` | `$prose:voice` | `voice` |
| Check | `/prose:check` | `$prose:check` | `check` |
| Initialize | `/prose:init` | `$prose:init` | `init` |
| Update upstream | `/prose:update-humanizer` | `$prose:update-humanizer` | `update-humanizer` |

Provide the topic, file, subcommand, or flags after the invocation. In OpenCode ask the agent to load the action with its native skill tool, then execute it with your arguments (for example, load `check` and validate `docs/intro.md`). These are skill workflows, not an assumption that OpenCode defines matching slash commands. In hosts that display a different qualified Codex name, use the displayed skill name.

Consumers such as cc-guide inspect the current session's available skills: `prose:content-generator`, `prose:humanizer`, and `prose:pre-validator` on Claude/Codex, or their bare names on OpenCode. The check action delegates to pre-validator. If a required capability is absent, report it and use the consumer's documented fallback; a registry entry is not proof that a skill is available. See [the capability mapping](prose/docs/harnesses.md#consumer-detection).

## Claude Code commands

| Command | Description |
|---------|-------------|
| `/prose:write <topic>` | Generate content on a topic |
| `/prose:rewrite <file>` | Humanize existing text |
| `/prose:voice [create\|apply\|list]` | Manage voice profiles |
| `/prose:check <file>` | Pre-submission validation |
| `/prose:init [--global]` | Initialize style configuration |

## Quick Start

### Generate Content

The content-generator skill activates **automatically** when you request content creation:

```bash
# Just ask naturally - the skill activates automatically
Write a section about Kubernetes Services with human voice

# Or use the explicit command
/prose:write a section explaining how Kubernetes Services work

# Write using a specific voice
/prose:write an intro to container networking using the tutorial voice
```

The content-generator will:
1. Load your copyedit configuration
2. Apply your active voice profile
3. Generate content following all style rules
4. Validate against the pattern catalog
5. Present publication-ready text

### Humanize Existing Text

The humanizer rewrites the passages that sound like AI and leaves the rest alone. The [pattern catalog](prose/knowledge-base/patterns.md) lists what it looks for, from staged openers and forced triads to sales language and filler. Facts, numbers, quotations and conclusions stay as they are. It adds first person or opinions only when a voice profile, a writing sample, your request or the text itself gives a reason.

With a file path, the humanizer edits the file and reports briefly. For pasted text it returns only the finished text. Ask for the changes if you want to see them.

```bash
# Rewrite a file to remove AI patterns
/prose:rewrite docs/chapter03.md

# Rewrite with a specific voice applied
/prose:rewrite docs/intro.md using the conversational voice

# Or just describe what you need
Tighten up the writing in docs/overview.md, it sounds too robotic
```

The humanizer operates in two modes:

- **Reactive**: Cleans up existing AI-sounding text on demand
- **Proactive**: The content-generator follows the same catalog while it writes

### Create a Voice Profile

```bash
# Create a new voice profile interactively
/prose:voice create technical-friendly

# List available voice profiles
/prose:voice list

# Apply a voice to the current project
/prose:voice apply narrative
```

You'll be prompted for:
- Formality level (casual to formal)
- Personality level (neutral to opinionated)
- Pronoun preferences (you vs we)
- Contractions usage

### Extract a Voice from Existing Writing

The voice-extractor analyzes writing samples and derives a reusable voice profile from them:

```bash
# Extract voice from a single document
Extract a voice profile from docs/best-practices.md

# Extract from a directory of samples
Derive a voice from all the posts in content/blog/

# Create a named profile from an author's writing
Learn my voice from ~/writing-samples/ and save it as "my-style"
```

The extractor reads Markdown, AsciiDoc, and PDF files, analyzing sentence structure, vocabulary choices, formality level, and personality markers. For multi-file corpora, it performs incremental analysis and presents aggregate confidence scores before saving.

### Validate Before Submission

```bash
# Run comprehensive validation
/prose:check docs/chapter03.md
```

The pre-validator checks:
- AI pattern scan (every entry of the pattern catalog)
- Stoplist word check
- Style compliance
- Flow quality
- Consistency
- Voice consistency
- Readability metrics

### Initialize Configuration

```bash
# Set up project-level style configuration
/prose:init

# Set up global configuration (applies to all projects)
/prose:init --global
```

This creates a `.style/` directory with `config.yaml`, `styleguide.md`, `wordlist.txt`, `stoplist.txt`, and `voice.yaml`. Both cc-prose and cc-copyedit read from the same unified paths.

## Voice Profiles

Voice profiles define how your writing sounds: formality, rhythm, pronouns, and how much opinion comes through. A profile that you name in the request or configure for the project applies in full. An automatically detected voice sets formality and rhythm only.

### Built-in Templates

| Profile | Formality | Personality | Best For |
|---------|-----------|-------------|----------|
| `technical` | 0.6 (balanced) | 0.6 (engaged) | API docs, architecture guides |
| `conversational` | 0.4 (casual) | 0.8 (opinionated) | Tutorials, blog posts, READMEs |
| `analytical` | 0.7 (formal-leaning) | 0.4 (measured) | Benchmarks, research findings, performance reports |
| `narrative` | 0.4 (casual) | 0.8 (personal) | Post-mortems, case studies, conference talks |
| `pov` | 0.5 (moderate) | 0.9 (strongly opinionated) | Op-eds, ADRs, position papers |
| `reasoning` | 0.6 (balanced) | 0.7 (thoughtful) | RFCs, design proposals, comparison articles |
| `reference` | 0.8 (formal) | 0.2 (neutral) | API reference, man pages, specifications |
| `tutorial` | 0.3 (casual) | 0.7 (encouraging) | Getting started guides, how-to articles, workshops |

**Scale**: 0.0 (casual/neutral) to 1.0 (formal/opinionated)

### Profile Locations

- **Global**: `~/.claude/style/voices/` (available across all projects)
- **Project**: `.style/voice.yaml` (project-specific, overrides global)

### Profile Structure

```yaml
name: "technical-friendly"
characteristics:
  formality: 0.6
  personality: 0.7
  first_person: true
  contractions: true
sentence_patterns:
  mix_short: true
  max_consecutive_similar: 3
personality_traits:
  opinions: true
  acknowledge_complexity: true
  humor: "subtle"
```

## AI Pattern Prevention

All patterns live in one file, [`prose/knowledge-base/patterns.md`](prose/knowledge-base/patterns.md). The humanizer, the content-generator and the pre-validator read it at runtime. Each entry says what to detect, what to keep, how to fix it, and what to do when writing. A section on what to protect comes before all patterns.

### Severity

The pre-validator derives the severity from the strength of the entry:

| Severity | Patterns |
|---|---|
| CRITICAL | Chatbot residue ("I hope this helps"), remarks about training data, and every stoplist word |
| HIGH | Every other pattern marked `strong`, such as "It's not X, it's Y", dramatic one-line closers, em dashes, or sales language. One occurrence is enough |
| MEDIUM | A pattern marked `weak alone`, such as a filler phrase or a passive, next to another pattern in the same paragraph. Also three or more different AI vocabulary words in one paragraph |
| LOW | A `weak alone` pattern that is the only one in its paragraph |

### Stoplist

The stoplist is a constitutional rule: words on it never appear in output, regardless of voice. Only quotations, titles, names, code and link targets are left as they are. Stoplists cascade (global + project are combined). Edit your stoplist at `.style/stoplist.txt` or `~/.claude/style/stoplist.txt`.

## Configuration

This plugin shares configuration with the copyedit plugin:

- `~/.claude/style/` - Global settings (unified path)
- `.style/` - Project overrides (unified path)

Legacy paths (`~/.claude/copyedit/config/`, `.copyedit/`, `.prose/`) are still supported as fallbacks.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `stoplist.txt` | Forbidden words (constitutional rule) |
| `wordlist.txt` | Preferred terminology |
| `styleguide.md` | Prose style rules |
| `config.yaml` | Thresholds and settings |

## Humanizer Updates

The humanizer skill tracks the upstream [blader/humanizer](https://github.com/blader/humanizer) repository. The repository keeps an unmodified copy of the last synced version. An update compares the new version with that copy, shows the affected catalog entries, and proposes edits.

### Check for upstream changes

```bash
# See if upstream has new commits since last sync (non-destructive)
make check-upstream
```

### Take over upstream changes

```bash
# Show the changes per pattern and apply the approved ones
/update-humanizer

# Preview what would change without modifying files
/update-humanizer --dry-run
```

The update command:
1. Compares upstream with the stored copy in `prose/knowledge-base/upstream/`
2. Lists the changes per upstream pattern with the affected catalog entries, and marks deliberate house rules
3. Proposes edits and waits for approval
4. Updates the catalog, the stored copy and the tracking state in a writable cc-prose checkout
5. Writes a report to `docs/sync-reports/sync-YYYY-MM-DD.md`

### Sync history

Past sync decisions are documented in `docs/sync-reports/`. Each report records what was taken over from upstream and which house rules were kept.

## Development

```bash
# Validate plugin structure
make validate

# Full reinstall
make reinstall

# Uninstall
make uninstall

# Show available targets
make help
```

## Directory Structure

```
cc-prose/
+-- .claude-plugin/
|   +-- marketplace.json           # Root marketplace
+-- prose/                         # Plugin directory
|   +-- .humanizer-sync            # Upstream sync tracking state
|   +-- .claude-plugin/
|   |   +-- plugin.json            # Plugin manifest
|   +-- .claude/
|   |   +-- settings.local.json    # Permissions
|   +-- commands/                  # Thin command wrappers
|   |   +-- write.md
|   |   +-- rewrite.md
|   |   +-- voice.md
|   |   +-- check.md
|   |   +-- init.md
|   |   +-- update-humanizer.md    # Upstream sync
|   +-- skills/                    # Detailed workflows
|   |   +-- content-generator/
|   |   +-- humanizer/
|   |   +-- voice-architect/
|   |   +-- voice-extractor/
|   |   +-- pre-validator/
|   +-- knowledge-base/
|   |   +-- patterns.md            # Pattern catalog
|   |   +-- upstream/              # Unmodified upstream humanizer
|   |   +-- voice-autodetect.md
|   |   +-- voice-templates/
|   |       +-- analytical.yaml
|   |       +-- conversational.yaml
|   |       +-- narrative.yaml
|   |       +-- pov.yaml
|   |       +-- reasoning.yaml
|   |       +-- reference.yaml
|   |       +-- technical.yaml
|   |       +-- tutorial.yaml
|   +-- docs/
+-- scripts/
|   +-- check-upstream-changes.sh  # Non-destructive upstream check
|   +-- check-rewrites.py          # Regression check for rewrites
+-- eval/                          # Evaluation cases and runs
+-- docs/
|   +-- sync-reports/              # Sync audit trail
+-- Makefile
+-- README.md
+-- CLAUDE.md
+-- LICENSE
```

## Related Projects

- [cc-copyedit](https://github.com/rhuss/cc-copyedit) - Comprehensive copy-editing for technical documentation
- [cc-superpowers-sdd](https://github.com/rhuss/cc-superpowers-sdd) - Specification-driven development plugin

## License

MIT

## Multi-harness validation

Run `make test-multi-harness` for all automated tests: configuration, packaging, the pattern catalog, the rewrite check, and the OpenCode adapter contracts. Run `make validate` for Claude manifests. Native installation and discovery results, and the limits of those checks, are recorded in [the feature quickstart](specs/006-multi-harness-support/quickstart.md). Generated-text parity remains a manual check of shared rules and profile selection; identical prose is not expected.

Packaging references: [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins), [OpenCode V2 skills](https://opencode.ai/v2/docs/skills/), and the [superpowers native OpenCode adapter](https://github.com/obra/superpowers/blob/main/.opencode/plugins/superpowers.js).
