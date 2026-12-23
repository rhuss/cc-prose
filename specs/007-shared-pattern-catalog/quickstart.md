# Quickstart: validate the feature

Run from the repository root.

1. **Tests**: `python3 -m unittest discover -s tests` and `node --test tests/opencode.test.mjs`. All pass.
2. **Baseline check**: `python3 scripts/check-rewrites.py check --run 2026-12-22-humanizer-2.9.0`. Prints a line per case. Failures are expected here, they are the reason for the change.
3. **New run**: `python3 scripts/check-rewrites.py check --run 2026-12-23-humanizer-3.0.0 --baseline 2026-12-22-humanizer-2.9.0`. Exit status 0.
4. **Leak test**: `python3 scripts/check-rewrites.py leaks`. Exit status 0 with the local folder present.
5. **One list only**: `rg -n "delve" prose/skills` finds no pattern list in the three skills.
6. **Humanizer**: ask for "Humanize this. We didn't lose the backups. We lost the keys." The answer is the same two sentences and nothing else.
7. **Sync, dry-run**: change one pattern in a scratch copy of the stored upstream file and run the update workflow with `--dry-run` against it. It names the affected slug and writes nothing.
