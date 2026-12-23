---
description: Rewrite existing text to remove AI patterns
argument-hint: "[file-path or text]"
---

# /prose:rewrite - Humanize Text

Transform AI-sounding text into natural, human-written content.

## Usage

```
/prose:rewrite <file_path>
/prose:rewrite <inline_text>
```

## Examples

```
/prose:rewrite docs/chapter03.md
/prose:rewrite "The groundbreaking solution leverages robust capabilities..."
```

## What This Command Does

This command invokes the **humanizer** skill to:

1. Find the AI writing patterns of the shared catalog (`knowledge-base/patterns.md`)
2. Rewrite the affected passages. In articles, posts and notes, also say stiff sentences the way the writer would say them
3. Keep facts, numbers, quotations, conclusions and register
4. Apply a writing sample or a voice profile if there is one. Without one, it adds no first person and no opinions

**With a file path** it edits that file and gives a short report. **With inline text** it returns only the finished text. Ask for the changes if you want to see them.

## Invoke Skill

Use the **humanizer** skill with the provided file path or text.
