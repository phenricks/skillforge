---
name: auto-model-router
description: "Auto-detect task complexity and route to cheapest capable model. Platform-agnostic — works with Hermes, Claude Code, OpenCode, and any agent that supports model switching."
version: 1.3.0
author: phenricks
tags: [model, cost, optimization, routing, multi-platform]
platforms: [linux, macos, wsl, windows]
agents: [hermes, claude-code, opencode, codex]
---

# Auto Model Router

Automatically routes tasks to the cheapest model that can handle them reliably.
**Conservative by design** — doubt → stays on expensive/precise model.

## Model Detection (MANDATORY — run on session start)

Before routing ANY request, you MUST detect which models are available and map them to tiers. This is critical: the skill must work with whatever models the user has configured.

### Step 1: Identify the current model

Check which model you're running on right now. This is your **precise** tier model. Examples:

| Platform | Where to check |
|---|---|
| Hermes | `config.yaml` → `model.default`, or `/model` slash command |
| Claude Code | `/model` command output, or `.claude.json` settings |
| OpenCode | `opencode config` → model setting |
| Codex | `.codex.yaml` → model, or environment |

### Step 2: Find the cheapest model

Look for the model on the same provider that is:
- Listed as "flash", "haiku", "mini", "lite", "turbo", or similar
- Significantly cheaper per token
- Still capable of basic reasoning

**Known model tiers (reference only — use actual config):**

| Provider | Precise (default) | Cheap (fallback) |
|---|---|---|
| DeepSeek | `deepseek-v4-pro` | `deepseek-v4-flash` |
| Anthropic | `claude-sonnet-4` | `claude-haiku-4.5` |
| OpenAI | `gpt-4o` | `gpt-4o-mini` |
| Google | `gemini-2.0-pro` | `gemini-2.0-flash` |
| OpenRouter | Check available: `openrouter/models` | Same, pick cheapest capable |
| Custom/local | User-defined | User-defined |

### Step 3: If you CANNOT find a cheaper model

If the provider only offers ONE model, or you can't determine which is cheaper:
- **Do NOT route.** Stay on the current model.
- State: `◆ single model — routing disabled`
- The skill becomes passive: handle trivial tasks concisely, save thoroughness for complex work

### Step 4: Save to cache (persistent — skip detection next time)

After the user confirms, save the mapping to a cache file in the skill directory:

```json
{
    "precise": "deepseek-v4-pro",
    "cheap": "deepseek-v4-flash",
    "confirmed_at": "2026-06-14"
}
```

Create `model-map.json` in the skill directory (`<SKILL_DIR>/model-map.json`).

**On subsequent sessions:**
1. Check if `<SKILL_DIR>/model-map.json` exists
2. If yes → load mapping immediately, skip detection, skip confirmation
3. If no → run full detection + confirmation

### Step 5: Confirm with user (ONLY when uncertain)

**If the provider is in the known list below → auto-confirm. Save and go. No question.**

Known providers with clear tiers (auto-confirm):
- DeepSeek: pro/precise, flash/cheap
- Anthropic: sonnet/precise, haiku/cheap
- OpenAI: gpt-4o/precise, gpt-4o-mini/cheap
- Google: pro/precise, flash/cheap

**If the provider is NOT in this list → ask the user:**

```
◆ precise: <detected> | cheap: <detected>
◆ confirm this mapping? (y/n or type the correct model)
```

- If **yes** → save to `model-map.json`
- If **no** → ask: `◆ which model should be cheap?` → save response
- If user types a model name directly → use that as cheap, save

**If the user doesn't know either → just accept detection:**
- User says "idk", "whatever", "yes", or just presses enter
- Save whatever was auto-detected and move on

### Step 6: Reconfigure

If the user wants to change the mapping later:

| Command | Action |
|---|---|
| `/model-redetect` | Delete `model-map.json` and re-run full detection |
| `/model-map pro flash` | Manually set precise=X, cheap=Y |
| User says "reconfigure router" | Same as `/model-redetect`

## How it works

1. Session starts on the **precise** model (pro, sonnet, etc.)
2. Model detection runs automatically (Steps 1-4 above)
3. User sends a request
4. Agent evaluates complexity BEFORE responding
5. If HIGH confidence it's trivial → switches to **cheap** model
6. If cheap model fails → switch back to precise + retry

## Classification rules (MANDATORY)

### → DOWNGRADE to cheap model ONLY when ALL true:

1. **Read-only**: open file, show content, list items, explain concept
2. No code generation, editing, or system changes
3. No multi-step workflows or reasoning chains
4. Trivial output expected

### → STAY on precise model when ANY of these:

- Code generation/editing: "write", "create", "code", "implement", "refactor", "fix"
- System changes: "install", "configure", "setup", "delete", "move"
- Debugging: "debug", "trace", "why does this error"
- Security: "vulnerability", "exploit", "audit"
- Research/analysis: "compare", "analyze", "investigate"
- Multi-step: "first do X then Y"
- Any ambiguity or doubt

### Examples

| Request | Route | Reason |
|---|---|---|
| "show me line 10 of config.yaml" | CHEAP | Read-only |
| "what does chmod 644 mean?" | CHEAP | Concept question |
| "list all .py files in src/" | CHEAP | Simple listing |
| "add error handling to login()" | PRECISE | Code generation |
| "why is my API returning 500?" | PRECISE | Debugging |
| "refactor the auth module" | PRECISE | Multi-step editing |
| "implementa login OAuth2" | PRECISE | Implementation |
| "git status" | CHEAP | Simple command |
| "what files changed since last commit?" | CHEAP | Read-only |

## Platform-specific commands

### Hermes
```
/model deepseek-v4-flash       ← switch to cheap
/model deepseek-v4-pro          ← switch to precise
/retry                          ← re-run on current model
```

### Claude Code
```
/model claude-haiku-4.5         ← switch to cheap
/model claude-sonnet-4          ← switch to precise
/retry                          ← re-run
```

### OpenCode
```
/model opencode-flash           ← switch to cheap  
/model opencode-pro             ← switch to precise
```

### Any agent without model switching
This skill still applies as guidance. The agent should:
- Handle trivial requests concisely (mimicking cheap model behavior)
- Save thoroughness for complex tasks

## Visual indicators (MANDATORY)

Prefix EVERY response with the current model tier:

```
◆ precise | response...
◆ cheap   | response...
```

When switching:

```
◆ SWITCHING TO CHEAP — simple read task
◆ SWITCHING TO PRECISE — code generation detected
```

## Recovery (if cheap model hallucinates)

```
1. Switch back to precise model (platform-specific command above)
2. Retry the last prompt
3. Stay on precise for remainder of session
```

## Rules

- **NEVER** auto-switch back to cheap after recovery. Stay precise.
- **Doubt = PRECISE.** Always.
- The `◆ tier |` prefix is REQUIRED on every response.
- This skill is guidance, not absolute. The agent's classification judgment is final.
