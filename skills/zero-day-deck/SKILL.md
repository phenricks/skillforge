---
name: zero-day-deck
description: "Create professional, branded slide decks with dark corporate-tech aesthetic. Works with Hermes, Claude Code, OpenCode, Codex, and any agent with Python + python-pptx."
version: 1.1.0
author: phenricks
license: MIT
tags: [presentation, powerpoint, slides, deck, design]
platforms: [linux, macos, wsl, windows]
agents: [hermes, claude-code, opencode, codex]
---

# Zero-Day Deck

Professional presentation slide generation. Dark corporate-tech aesthetic with green accent. Widescreen 16:9 format.

**Before debugging broken slides, read `references/pitfalls.md`** — documents all known bugs (table color contrast, EMU overflow, code slide limits) and their fixes.

## Brand Identity

| Element | Value |
|---------|-------|
| Primary | `#00FF41` (vivid green) |
| Background | `#0D0D0D` (near-black) |
| Cards | `#1A1A1A` |
| Text | `#F0F0F0` / `#AAAAAA` / `#666666` |
| Heading font | Calibri |
| Body font | Calibri Light |
| Code font | Consolas |

Colors and fonts are stored in `brand.json`. The user may customize these — always load from that file.

**Important design rules:**
- Dark background on ALL slides — never use white backgrounds
- Green (`primary`) is the accent color — use for titles, highlights, big numbers, decorative elements
- Text is light on dark — never dark text on dark or light text on light
- Space is generous — leave breathing room
- Visual hierarchy: titles 32-48pt, body 14-18pt, footnotes 9-12pt
- **NEVER** use accent lines under slide titles — AI hallmark. Use left-edge green accent bar instead
- Vary layouts — don't repeat same layout twice in a row

## Workflow

### Step 1 — Understand the content

Read the user's request. What is the presentation about? How many slides? Story arc?

Every good deck has:
1. **Title slide** — hook the audience
2. **Agenda** (optional, 5+ slides) — set expectations
3. **Content slides** — varied layouts
4. **Closing slide** — thank you + CTA

### Step 2 — Check dependencies

```bash
python3 -c "import pptx" 2>/dev/null || pip install python-pptx
```

### Step 3 — Find the skill directory

The skill directory contains `brand.json`, `scripts/slides.py`, and other assets. How to locate it depends on your agent:

| Agent | Skill directory |
|-------|----------------|
| Hermes | `~/.hermes/skills/zero-day-deck/` |
| Claude Code | `~/.claude/skills/zero-day-deck/` |
| OpenCode | `~/.opencode/skills/zero-day-deck/` |
| Codex | `~/.codex/skills/zero-day-deck/` |
| Manual clone | `<clone-path>/skillforge/skills/zero-day-deck/` |

The agent should detect which platform it's running on and use the correct path. If uncertain, search: `find ~ -path "*/zero-day-deck/scripts/slides.py" 2>/dev/null`

### Step 4 — Generate the deck

```python
import sys
sys.path.insert(0, '<SKILL_DIR>/scripts')   # Replace with actual skill directory
from slides import ZeroDayDeck

deck = ZeroDayDeck('<SKILL_DIR>/brand.json')

# Build slides here...
deck.title_slide("Title", subtitle="Subtitle")
deck.bullet_slide("Key Points", ["Point 1", "Point 2", "Point 3"])
deck.closing_slide()

deck.save("/path/to/output.pptx")
print("Done:", "/path/to/output.pptx")
```

### Step 5 — Verify (QA, not optional)

```bash
# Text extraction check
python3 -c "
from pptx import Presentation
prs = Presentation('/path/to/output.pptx')
for i, slide in enumerate(prs.slides):
    print(f'--- Slide {i+1} ---')
    for shape in slide.shapes:
        if shape.has_text_frame:
            print(shape.text_frame.text[:300])
        if shape.has_table:
            for row in shape.table.rows:
                cells = [cell.text for cell in row.cells]
                print('  | ' + ' | '.join(cells))
"
```

Check for:
- All requested content is present
- No truncated text
- Correct slide ordering
- Brand colors applied consistently

## Slide Type Reference

Available methods on `ZeroDayDeck`:

### `title_slide(title, subtitle=None, presenter=None, date_str=None)`
Cover slide. Dark background, green left-edge accent bar, green diagonal element bottom-right. Title 48pt green, subtitle 22pt gray.

### `agenda(items)`
Numbered agenda cards in grid. Auto-layouts 1 or 2 columns.

### `section_divider(number, title, subtitle=None)`
Section break. Large green number (01, 02...) with section title below.

### `bullet_slide(title, bullets, note=None)`
Standard content. Green title. Bullets with ▸ markers. Auto-splits into 2 columns for 6+ items.

### `two_column(title, left_content, right_content, left_label=None, right_label=None)`
Side-by-side comparison. Each column: string or list of bullets.

### `stats_slide(title, stats)`
Big number cards. `stats`: list of `{"value": "98%", "label": "Customer satisfaction", "delta": "+12%"}`. Up to 4 per row.

### `code_slide(title, code, language=None, caption=None)`
Code snippet in styled dark card. Max 30 lines.

### `timeline_slide(title, events)`
Horizontal timeline. `events`: list of `{"year": "2024", "description": "Product launch"}`.

### `table_slide(title, headers, rows, caption=None)`
Data table. Green header row, alternating dark rows.

### `quote_slide(quote, author=None, role=None)`
Large testimonial. Green quotation mark, attribution below.

### `image_text_slide(title, text_content, image_path=None, image_side="right")`
Text + image layout. Dashed placeholder if no image.

### `closing_slide(message="Thank You", contact_info=None, cta=None)`
Final slide. Centered green message, optional CTA.

## Tips

- **Story first, slides second.** Understand narrative before layouts.
- **One idea per slide.** Split if 10+ bullets.
- **Variety matters.** Mix bullets, stats, quotes, code, two-column. Never same layout 3x in a row.
- **Numbers are powerful.** `stats_slide` for impact.
- **Code slides** for tech audience — implementation, architecture, technical details.
- **Closing slide** should have CTA — URL, email, next step.
- **File names:** Descriptive — `zero-day-pitch-deck.pptx`, `security-audit-q3.pptx`. Save to current directory unless specified.

## Pitfalls

### Table overflow with many rows
`table_slide` hardcodes row height at 0.5". More than ~10 data rows overflow off slide.
**Fix:** Keep tables to 8–10 rows max. Group entries into categories.

### Code indentation leak
Triple-quoted code strings inside indented functions carry outer indentation into slides.
**Fix:** Always use `textwrap.dedent()` + `.strip()`:

```python
import textwrap

code = textwrap.dedent("""\
    def hello():
        print("no extra indentation!")
""").strip()

deck.code_slide("Title", code=code, language="python")
```
