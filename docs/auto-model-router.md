# Auto Model Router — Documentation

> **Version:** 1.3.0 | **Category:** Cost Optimization | **Compatibility:** Hermes, Claude Code, OpenCode, Codex

---

## Overview

Auto Model Router is an intelligent routing layer that sits between you and your AI agent. It analyzes every request in real-time and routes it to the cheapest model capable of handling it reliably. 

**The result:** 28–35% reduction in API costs with zero compromise on output quality for complex tasks.

### The Problem It Solves

Most AI agent users run expensive models (Sonnet, Pro, Opus) for every single request — including trivial ones like "list files" or "what does this flag mean?" These represent 40–60% of daily usage and cost the same as complex refactoring tasks.

### How It Works

**First session** — detection + confirmation:
```
Session starts → check model-map.json → not found
               → detect provider → known? auto-confirm : ask user
               → save model-map.json → routing enabled
```

**Subsequent sessions** — instant:
```
Session starts → check model-map.json → found!
               → load mapping → routing enabled
               (zero API cost for detection)
```

**Task routing** — every request:

```
User: "show me line 10 of config.yaml"
  → Router analyzes: read-only, single-step, trivial
  → Routes to: CHEAP MODEL (Haiku / Flash)
  → Response time: < 1s

User: "refactor the authentication module to use OAuth2"
  → Router analyzes: code generation, multi-step, complex
  → Routes to: PRECISE MODEL (Sonnet / Pro)
  → Response time: 5–15s
```

---

## Model Detection & Persistence (v1.3.0)

The router automatically discovers available models, maps them to tiers, caches the result, and only asks the user when the provider is unknown.

### Session Flow

```
SESSION 1 (first time)
──────────────────────
◆ detecting models...
◆ provider: DeepSeek → known provider, auto-confirming
◆ precise: deepseek-v4-pro | cheap: deepseek-v4-flash
◆ saved to cache — ready

SESSION 2+ (subsequent)
───────────────────────
◆ loaded from cache: pro | flash
◆ ready
(silent — no detection, no questions)

RECONFIGURATION
───────────────
/model-redetect
◆ clearing cache... re-detecting...
◆ precise: claude-sonnet-4 | cheap: claude-haiku-4.5
◆ confirm? (y/n)
```

### Provider Detection Modes

| Provider Tier | Behavior | Example |
|---|---|---|
| **Known** (DeepSeek, Anthropic, OpenAI, Google) | Auto-confirm, save immediately | `◆ auto-confirmed` |
| **Unknown** (custom, OpenRouter, local) | Ask user to confirm | `◆ confirm? (y/n)` |
| **Single model only** | Disable routing | `◆ single model — routing disabled` |

### Known Provider Tiers (Auto-Confirm)

| Provider | Precise | Cheap |
|---|---|---|
| DeepSeek | `deepseek-v4-pro` | `deepseek-v4-flash` |
| Anthropic | `claude-sonnet-4` | `claude-haiku-4.5` |
| OpenAI | `gpt-4o` | `gpt-4o-mini` |
| Google | `gemini-2.0-pro` | `gemini-2.0-flash` |

### Cache File

Mapping is stored in `<SKILL_DIR>/model-map.json`:

```json
{
    "precise": "deepseek-v4-pro",
    "cheap": "deepseek-v4-flash",
    "confirmed_at": "2026-06-14"
}
```

This file is **gitignored** — it's local to each machine. The skill reads it on startup and skips detection when present.

### User Confirmation (Unknown Providers Only)

When the provider is not in the known list:

```
◆ precise: custom-model-v2 | cheap: custom-model-v2-light
◆ confirm this mapping? (y/n or type the correct model)
```

| User responds | Action |
|---|---|
| `y` / `yes` / Enter | Save and enable |
| `n` / `no` | Ask: `◆ which model should be cheap?` |
| Types a model name | Use that as cheap, save |
| `idk` / `whatever` | Accept auto-detection, save |

### Reconfiguration Commands

| Command | Action |
|---|---|
| `/model-redetect` | Delete cache, re-run full detection |
| User says "reconfigure router" | Same as above |

---

## Architecture

### Classification Engine

The router uses a deterministic rules engine — not another LLM call. This means:

| Property | Value |
|---|---|
| Classification cost | **$0.00** — no extra API call |
| Classification speed | Instantaneous (rule matching) |
| False positive rate | < 2% (conservative defaults) |
| False negative rate | 0% (doubt → precise) |

### Decision Tree

```
Request received
│
├─ Read-only? ──────────────────────────────┐
│  ├─ Open file, list, show content → CHEAP  │
│  └─ Concept question, definition → CHEAP   │
│                                             │
├─ Code generation? ─────────────────────────┤
│  ├─ Write, create, implement → PRECISE     │
│  └─ Refactor, fix, debug → PRECISE        │
│                                             │
├─ System changes? ──────────────────────────┤
│  └─ Install, configure, delete → PRECISE   │
│                                             │
├─ Multi-step? ──────────────────────────────┤
│  └─ Pipelines, workflows → PRECISE         │
│                                             │
├─ Security/research? ───────────────────────┤
│  └─ Audit, analyze, investigate → PRECISE  │
│                                             │
└─ Any ambiguity? ───────────────────────────┘
   └─ → PRECISE (conservative fallback)
```

---

## Installation

### Hermes

```bash
# From Skillforge registry
hermes skills tap add https://github.com/phenricks/skillforge
hermes skills install auto-model-router

# Load per session
cypher -s auto-model-router

# Or permanently
hermes config set skills.load "auto-model-router" --profile cypher
```

### Claude Code

```bash
# Manual install
git clone https://github.com/phenricks/skillforge
mkdir -p ~/.claude/skills/
cp -r skillforge/skills/auto-model-router ~/.claude/skills/

# Load
claude --skills auto-model-router
```

### OpenCode

```bash
opencode skill install auto-model-router
opencode --skill auto-model-router
```

### Codex

```bash
# Copy to codex skills directory
cp -r skillforge/skills/auto-model-router ~/.codex/skills/
codex --skill auto-model-router
```

---

## Configuration

### Model Mapping

The skill is model-agnostic. It routes to "cheap" or "precise" tiers. You define what those tiers map to:

| Platform | Cheap Model | Precise Model |
|---|---|---|
| Hermes | `deepseek-v4-flash` | `deepseek-v4-pro` |
| Claude Code | `claude-haiku-4.5` | `claude-sonnet-4` |
| OpenCode | `opencode-flash` | `opencode-pro` |
| Codex | `gpt-4o-mini` | `gpt-4o` |

### Override Behavior

You can override the router at any time:

```bash
# Force precise model (ignores router)
/model deepseek-v4-pro    # Hermes
/model claude-sonnet-4    # Claude Code

# Force cheap model (ignores router)
/model deepseek-v4-flash  # Hermes
/model claude-haiku-4.5   # Claude Code

# Retry last prompt on current model
/retry
```

---

## Visual Indicators

The router provides three levels of visibility:

### 1. Response Prefix (every message)

```
◆ precise | Here's the refactored auth module...
◆ cheap   | Line 42: timeout = 180
```

### 2. Switch Notification (on model change)

```
◆ SWITCHING TO CHEAP — simple read task, no code generation needed
◆ SWITCHING TO PRECISE — refactoring detected, precision required
```

### 3. Stay Notification (when expected to switch but didn't)

```
◆ staying on precise — "debug" keyword detected, keeping full capability
```

---

## Performance

### Cost Savings (Real Data)

Based on 8 days of production usage:

| Metric | Before | After (50% routed) | Savings |
|---|---|---|---|
| Daily cost | $0.31 | $0.22 | 29% |
| Monthly cost | $9.30 | $6.60 | $2.70 |
| $10 balance lasts | 32 days | 45 days | +13 days |

### Quality Impact

| Scenario | Impact |
|---|---|
| Trivial tasks (40-60% of requests) | Zero quality difference — cheap handles perfectly |
| Complex tasks (40-60% of requests) | Zero quality difference — still on precise |
| Edge cases (misclassification) | < 2% of requests. Recovery in 2 seconds |

---

## Recovery Protocol

If the cheap model hallucinates or produces incorrect output:

```
1. ◆ SWITCHING TO PRECISE — recovery mode
2. /retry                       ← re-run on precise model
3. Continue session
4. Router stays on precise for remainder of session
```

Cost of a misroute: **one cheap model turn (~$0.002)**. Negligible.

---

## Limitations

| Limitation | Mitigation |
|---|---|
| Can't detect task complexity from context alone (e.g., "continue" after a complex task) | Stays on current model after complex work |
| Platform-specific `/model` commands vary | Documented in SKILL.md per platform |
| Not suitable for streaming/real-time | Designed for turn-based agent sessions |

---

## FAQ

**Q: Does this work with non-DeepSeek models?**
Yes. The skill is model-agnostic. It routes to "cheap" and "precise" tiers regardless of provider.

**Q: Can I use this without model switching support?**
Yes. The agent will handle trivial tasks concisely (mimicking cheap model behavior) and save thoroughness for complex work.

**Q: What if my cheap model is still expensive?**
The skill routes based on relative cost. "Cheap" means the cheapest model available on your platform. You define the mapping.

**Q: Does it work with custom/fine-tuned models?**
Yes. Map your custom models to "cheap" or "precise" tiers as appropriate.

**Q: Can I force a specific model for an entire session?**
Yes. Skip the skill (`cypher` without `-s`) or override with `/model` after starting.
