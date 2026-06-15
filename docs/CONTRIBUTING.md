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
author: phenricks
license: MIT
tags: [category, keywords]
platforms: [linux, macos, wsl, windows]
agents: [hermes, claude-code, opencode, codex]
---

# My Skill

## When to Use

Trigger conditions...

## Workflow

### Step 1 — ...

### Step 2 — ...

## Platform-specific Notes

If your skill requires agent-specific commands, document them in a
platform table rather than hardcoding one agent's syntax.

| Agent | Command |
|-------|---------|
| Hermes | `cypher -s my-skill` |
| Claude Code | `claude --skills my-skill` |
| OpenCode | `opencode --skill my-skill` |
```

The frontmatter must include `name`, `description`, `version`, `author`, and `agents`.

## Multi-Agent Design

Skills in Skillforge are platform-agnostic. Rules:

1. **Describe concepts, not commands.** Say "switch to cheap model" instead of `/model deepseek-v4-flash`
2. **Use a platform table for agent-specific syntax.** See example above
3. **Never hardcode paths like `~/.hermes/`**. Use `<SKILL_DIR>` placeholders or relative paths
4. **Test on at least two agents before submitting**

## Adding a New Skill

1. Create `skills/<skill-name>/SKILL.md` with proper frontmatter
2. Add supporting files under `scripts/`, `templates/`, `references/`, or `assets/`
3. Create detailed documentation in `docs/<skill-name>.md`
4. Update the skills table in `README.md`
5. Update `CHANGELOG.md` under `[Unreleased]`
6. Open a PR

## Conventions

- **Skill names** use lowercase with hyphens: `zero-day-deck`, `auto-model-router`
- **Scripts** should handle missing dependencies gracefully — check at import time
- **Paths** in scripts should resolve relative to the skill directory:
  ```python
  from pathlib import Path
  SKILL_DIR = Path(__file__).parent.parent
  brand = json.loads((SKILL_DIR / "brand.json").read_text())
  ```
- **Test your skill** before submitting — verify it loads on your agent platform
- **Document your skill** — every skill needs a `docs/<skill-name>.md` with architecture, usage, and FAQ

## License

All contributions fall under the MIT license. Maintain the `author` field as `phenricks` for consistency.
