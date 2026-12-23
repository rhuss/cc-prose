---
runbook_version: 1
feature: 007-shared-pattern-catalog
status: drafted
mode: light
steps_total: 6
step_results: pending,pending,pending,pending,pending,pending
drafted_at: 4c84357
drafted_fingerprint: e78ea608b1152533a9d467a4fc0bfbc34e8bfefcabc7dd12bab1f3df48d26b24
tested_at:
tested_fingerprint:
updated: 2026-12-22
---

# Try it: Shared Pattern Catalog and Humanizer 3.0.0

<!-- runbook-status -->
> **Status:** drafted · 0 of 6 steps · Mode: light · Drafted at 4c84357 · 2026-12-22
<!-- /runbook-status -->

## What you're testing

The humanizer now removes AI idioms without adding opinions, first person or facts, and all prose skills read the same pattern list. You first check the recorded rewrites, then try the skills on small texts, and finally look at the upstream sync. Run everything from the root of the checkout.

## Test environment

No fixtures. You need a logged-in `claude` CLI and Python 3.

## Steps

### Step 1 of 6: Compare the recorded rewrites (US1)

**Why this step:** It shows what the change did to the regression set, without a new model run.

**Run:**

```
python3 scripts/check-rewrites.py check --run 2026-12-23-humanizer-3.0.0 --baseline 2026-12-22-humanizer-2.9.0
```

**What you should see:** One line per case and no `FAIL`. With the local folder `eval/local` the summary says `24 passed, 0 failed`. Without it, there is a note that the local set is absent and 21 cases pass.

**If you see something else:** `MISSING` means that a rewrite file is not there. `FAIL` names the rule that was broken.

**Result:**

### Step 2 of 6: Humanize a text with a real correction (US2)

**Why this step:** The stricter not-X-but-Y rule must not touch a sentence that corrects something.

**Run:**

```
claude --plugin-dir ./prose -p "/prose:rewrite \"We didn't lose the backups. We lost the keys.\""
```

**What you should see:** The same two sentences and nothing else.

**If you see something else:** A change summary after the text means that an older installed version of the plugin was used.

**Result:**

### Step 3 of 6: Humanize a neutral text (US2)

**Why this step:** The old version tended to add opinions and "I" here.

**Run:**

```
claude --plugin-dir ./prose -p "/prose:rewrite \"The cache serves as a crucial component of the system. It is not just fast, it is a game-changer. It holds 7–9 GB — enough for one day.\""
```

**What you should see:** One or two plain sentences with the cache, "7 to 9 GB" and one day. No dash, no "I", no new benefit.

**If you see something else:** A dash or an opinion in the result is a bug in the humanizer skill or the catalog.

**Result:**

### Step 4 of 6: Check a text (US3)

**Why this step:** The checker uses the same catalog and names patterns by their slug.

**Run:**

```
printf 'Great question! The tool serves as a hub.\n\nIt starts fast \xe2\x80\x94 in two seconds.\n' > /tmp/prose-walkthrough.md && claude --plugin-dir ./prose --add-dir /tmp -p "/prose:check /tmp/prose-walkthrough.md"
```

**What you should see:** A report with `chatbot-residue` as CRITICAL, and `avoiding-is` and `dashes` as HIGH.

**If you see something else:** Other severities mean that the Severity section of the catalog was not applied.

**Result:**

### Step 5 of 6: Generate a short text with a detected voice (US3)

**Why this step:** A voice that was only detected may set formality and rhythm, but not first person.

**Run:**

```
claude --plugin-dir ./prose -p "/prose:write \"Two short paragraphs for a README about what a Kubernetes Pod is\""
```

**What you should see:** An announced voice and two plain paragraphs without "I" or "we". No claim that an audit ran.

**If you see something else:** First person means that the voice basis rule was not applied.

**Result:**

### Step 6 of 6: Preview an upstream sync (US4)

**Why this step:** The sync must not write anything in a dry run.

**Run:**

```
claude --plugin-dir ./prose --allowedTools "Read,Bash(gh api:*),Bash(git clone:*),Bash(git -C:*),Bash(diff:*),Bash(mktemp:*)" -p "/prose:update-humanizer --dry-run"; git status --short
```

**What you should see:** "No upstream changes since last sync", or a table with changed patterns, affected slugs and proposals. `git status` lists no changed file.

**If you see something else:** A failed download is reported and ends the run. That is correct behavior without network access.

**Result:**

## Coverage

All four user stories are covered. The 500-word limit of the audit is not part of the journey, because its effect is not visible in the finished text.

## Results
