# Contributing to Skillforge

## Anatomy of a Skill

Every skill lives in its own directory under `skills/` and must contain:

```
skills/my-skill/
├── SKILL.md          # Required — YAML frontmatter + markdown body
├── scripts/          # Optional — Python/Node/shell scripts
├── templates/        # Optional — file templates
├── references/       # Optional — reference documents loaded on demand
└── assets/           # Optional — images, fonts, binaries
```

## SKILL.md Format

```markdown
---
name: my-skill
description: "What this skill does in one sentence."
version: 1.0.0
author: Your Name
license: MIT
---

# My Skill

## When to Use

Trigger conditions...

## Workflow

### Step 1 — ...

### Step 2 — ...

## Tips
```

The frontmatter must include `name` and `description` at minimum.

## Adding a New Skill

1. Create `skills/<skill-name>/SKILL.md`
2. Add supporting files under `scripts/`, `templates/`, `references/`, or `assets/`
3. Update the skills table in `README.md`
4. Open a PR

## Conventions

- **Skill names** use lowercase with hyphens: `zero-day-deck`, `code-review-bot`
- **Scripts** should handle missing dependencies gracefully — check at import time
- **Paths** in scripts should resolve relative to the skill directory:
  ```python
  SKILL_DIR = Path(__file__).parent.parent
  brand = json.loads((SKILL_DIR / "brand.json").read_text())
  ```
- **Test your skill** before submitting — use `hermes -s my-skill` to verify it loads

## License

All contributions fall under the project's MIT license.
