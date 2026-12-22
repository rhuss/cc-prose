# Contract: prose/knowledge-base/patterns.md

```markdown
# Pattern Catalog
(purpose, source, how to read an entry)

## Protect
## Voice basis
## Severity
## Not reliable on their own
## Human writing signals

## A. Staging instead of stating

### not-x-but-y: Not X but Y

- **Group:** A
- **Upstream:** 1
- **Strength:** strong
- **Differs from upstream:** (optional) one sentence
- **Detect:** text
- **Keep:** text
- **Fix:** text
- **When generating:** text
```

- Entry headings match `^### ([a-z0-9-]+): (.+)$`. The heading level is used for nothing else.
- Every field is one list item starting with the bold label. Continuation lines and nested examples are indented by two spaces.
- Field order is fixed. The severity rule and the two CRITICAL slugs are listed under Severity, together with the rule that a passage counts once, for its best match, and the rule for three or more AI vocabulary words.
- "Not reliable on their own" merges the lists of the old humanizer and pre-validator, without the item on em dashes, which contradicts the dash rule.
- "Voice basis" states FR-014 once. Skills link to it.
- The groups are A to F as upstream, then `## L. Local patterns`.
