# cc-prose Plugin

Shared writing plugin for Claude Code, Codex, and OpenCode, providing proactive content generation with human voice and AI slop prevention.

## When to Use Prose Skills

Prose skills target **human-readable content meant for people to read**.
Invoke them proactively when the output is prose, don't wait for the user to ask.

**Do NOT activate prose skills for machine-targeted content:**
- Code (source files, scripts, configs)
- Structured data (JSON, YAML, TOML, CSV)
- CLI output, log messages, error strings
- Commit messages, PR descriptions, git metadata
- API docs generated from code (OpenAPI specs, JSDoc)
- Makefiles, Dockerfiles, CI pipeline definitions
- SQL, queries, migration files
- Template literals, interpolation strings
- Comments inside source code

**Do activate for human prose:**
- Blog posts, articles, essays
- Documentation written for humans (guides, tutorials, READMEs)
- Emails, announcements, social media posts
- Slide content, talk abstracts, bios
- Any free-form writing where voice and tone matter

**Before generating prose content**, strongly consider invoking the content-generator skill.
Prevention during generation beats fixing AI patterns after the fact.

**Before editing existing prose**, consider the humanizer if AI patterns are present.

**Voice mention rule:** Any explicit mention of "voice" in a writing context (e.g., "using our X voice",
"rephrase with Y voice", "write in Z voice") activates a prose skill:
- Editing/rephrasing existing text + voice → **humanizer**
- Creating new content + voice → **content-generator**
- Managing voice profiles (create, list, show) → **voice-architect**

## Project Overview

This plugin provides writing assistance focused on:
- Content generation with human voice (automatic activation)
- AI pattern prevention (one shared catalog, `prose/knowledge-base/patterns.md`)
- Voice profile management for a consistent voice
- Pre-submission validation

## Separation from Copyedit

This plugin complements cc-copyedit with clear separation:

| Plugin | Purpose | Focus |
|--------|---------|-------|
| **copyedit** | Review and fix existing content | Editing |
| **prose** | Generate new content with human voice | Creation |

The content-generator skill in this plugin supersedes copyedit's content-writer.
Copyedit should focus on its core mission: editing, not content creation.

## Directory Structure

```
cc-prose/
+-- .claude-plugin/marketplace.json    # Root marketplace pointing to ./prose
+-- prose/                             # Main plugin directory
|   +-- .claude-plugin/plugin.json     # Plugin manifest
|   +-- .claude/settings.local.json    # Permissions
|   +-- commands/                      # Thin command wrappers
|   +-- skills/                        # Detailed skill workflows
|   +-- knowledge-base/                # Pattern catalog, stored upstream copy, voice templates
|   +-- docs/                          # Documentation
+-- Makefile                           # Development automation
```

## Key Commands

| Command | Purpose |
|---------|---------|
| `/prose:write` | Generate content with style rules |
| `/prose:rewrite` | Humanize existing text |
| `/prose:voice` | Manage voice profiles |
| `/prose:check` | Pre-submission validation |

## Skill Routing

For human-readable prose, invoke skills proactively rather than waiting for explicit requests.
Each skill's SKILL.md contains full trigger conditions in its "When to Activate" section.

| User intent | Skill | Examples |
|-------------|-------|---------|
| Create new content | content-generator | "write a section", "draft a blog post" |
| Edit/rewrite existing text | humanizer | "rewrite this", "polish", "tighten" |
| Check before publishing | pre-validator | "validate", "check for AI patterns" |
| Manage voice profiles | voice-architect | "create voice", "list voices" |
| Extract voice from samples | voice-extractor | "extract voice from docs/" |

**Voice disambiguation:** When a user mentions a voice name alongside an action, route to content-generator (new content) or humanizer (editing), not voice-architect. The voice-architect is only for CRUD operations on profiles themselves.

## Configuration Integration

Shares configuration with cc-copyedit plugin (read-only):
- `~/.claude/copyedit/config/` - Global config
- `.copyedit/` - Project config

Prose-specific additions:
- `~/.claude/prose/voices/` - Global voice profiles
- `.prose/voice.yaml` - Project voice profile

## Development

```bash
make validate        # Validate plugin structure
make install         # Install plugin
make uninstall       # Remove plugin
make reinstall       # Full reinstall
make check-upstream  # Check for upstream humanizer changes
make test-multi-harness  # Run all automated tests
```

## Humanizer Source

The humanizer skill tracks the upstream [blader/humanizer](https://github.com/blader/humanizer) repository,
based on Wikipedia's "Signs of AI writing" guide. The authoritative local copy lives at `prose/skills/humanizer/SKILL.md` in a writable cc-prose checkout.

The patterns live in `prose/knowledge-base/patterns.md`, the only pattern list in the plugin. The humanizer, the content-generator and the pre-validator read it at runtime. Do not add word lists or pattern lists to the skills.

`prose/knowledge-base/upstream/` holds the unmodified upstream text of the last sync, and `prose/.humanizer-sync` records its commit and version.
House rules are marked in the catalog, by `Upstream: local` or by a "Differs from upstream" field. A sync must keep them.

To check for upstream changes:
```bash
make check-upstream
```

To take over upstream changes (compares with the stored copy, proposes edits per catalog entry, waits for approval):
```
/update-humanizer
```

## Voice Templates

Built-in templates in `prose/knowledge-base/voice-templates/`:
- `technical.yaml` - Professional, balanced (0.6 formality, 0.6 personality)
- `conversational.yaml` - Casual, engaging (0.4 formality, 0.8 personality)

## Key Principles

1. **Prevention over correction**: Generate clean content, don't fix after
2. **Catalog authority**: The pattern catalog defines all patterns, and its Protect section comes first
3. **Stoplist supremacy**: Constitutional rule, overrides everything
4. **Voice needs a basis**: First person and opinions only from an explicit profile, a writing sample, a request or the source
5. **Self-validation**: Content checked before output

<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan
at `specs/005-voice-granularity/plan.md`.
<!-- SPECKIT END -->

For harness tool mappings, native invocation, shared configuration precedence, and maintenance prerequisites, read `prose/docs/harnesses.md`.
