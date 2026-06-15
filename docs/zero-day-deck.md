# Zero-Day Deck — Documentation

> **Version:** 1.1.0 | **Category:** Content Creation | **Compatibility:** Hermes, Claude Code, OpenCode, Codex

---

## Overview

Zero-Day Deck is a presentation generation engine that produces professional, branded slide decks with a dark corporate-tech aesthetic. Designed for security researchers, engineers, and technical presenters.

Every slide follows strict brand guidelines — dark backgrounds, green accents, generous spacing, and varied layouts. The engine ships with 12 slide types and enforces design rules that prevent the "AI-generated look" (no accent lines under titles, no repeated layouts, no crammed text).

---

## Architecture

```
User request
    │
    ▼
┌─────────────────────────────────┐
│  1. Content Analysis            │
│  - Parse topic, audience, tone  │
│  - Plan slide count & sequence  │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  2. Dependency Check            │
│  - python-pptx >= 0.6.21        │
│  - Calibri fonts (system)       │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  3. Script Generation           │
│  - Build Python script using    │
│    ZeroDayDeck API              │
│  - Apply brand.json settings    │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  4. Execution                   │
│  - Run script → produce .pptx   │
│  - 16:9 widescreen format       │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  5. Verification (QA)           │
│  - Extract text from all slides │
│  - Check truncation, ordering   │
│  - Validate brand consistency   │
└─────────────────────────────────┘
```

---

## Installation

### Prerequisites

```bash
# Required (all platforms)
pip install python-pptx

# Optional: enhanced text extraction
pip install markitdown

# Optional: visual verification (Linux/macOS)
sudo apt install libreoffice poppler-utils   # Debian/Ubuntu
brew install libreoffice poppler             # macOS
```

### Hermes

```bash
hermes skills tap add https://github.com/phenricks/skillforge
hermes skills install zero-day-deck
```

### Claude Code

```bash
git clone https://github.com/phenricks/skillforge
mkdir -p ~/.claude/skills/
cp -r skillforge/skills/zero-day-deck ~/.claude/skills/
claude --skills zero-day-deck
```

### OpenCode / Codex

```bash
# Manual install
cp -r skillforge/skills/zero-day-deck ~/.opencode/skills/
# or
cp -r skillforge/skills/zero-day-deck ~/.codex/skills/
```

---

## Brand System

### Default Identity

| Element | Value | Purpose |
|---|---|---|
| Primary | `#00FF41` (green) | Titles, accents, highlights, big numbers |
| Background | `#0D0D0D` (near-black) | All slide backgrounds |
| Cards | `#1A1A1A` | Card containers, code blocks |
| Text Primary | `#F0F0F0` | Body text, labels |
| Text Secondary | `#AAAAAA` | Subtitles, footnotes |
| Text Tertiary | `#666666` | Metadata, dates |
| Heading Font | Calibri | Slide titles (32-48pt) |
| Body Font | Calibri Light | Content text (14-18pt) |
| Code Font | Consolas | Code snippets |

### Customization

Edit `brand.json` in the skill directory:

```json
{
    "primary": "#00FF41",
    "background": "#0D0D0D",
    "cards": "#1A1A1A",
    "text_primary": "#F0F0F0",
    "text_secondary": "#AAAAAA",
    "text_tertiary": "#666666",
    "heading_font": "Calibri",
    "body_font": "Calibri Light",
    "code_font": "Consolas"
}
```

---

## Slide Types

### 1. Title Slide
```
┌──────────────────────────────────────┐
│ █                                  ╱ │
│ █   TITLE (48pt, green)           ╱  │
│ █   Subtitle (22pt, gray)        ╱   │
│ █   Presenter | Date           ╱     │
│ █____________________________╱______│
```

**Use for:** Opening. First impression. Sets the tone.

### 2. Agenda
```
┌──────────────────────────────────────┐
│  AGENDA                              │
│  ┌─────────┐  ┌─────────┐          │
│  │ 01      │  │ 02      │          │
│  │ Topic A │  │ Topic B │          │
│  └─────────┘  └─────────┘          │
│  ┌─────────┐  ┌─────────┐          │
│  │ 03      │  │ 04      │          │
│  │ Topic C │  │ Topic D │          │
│  └─────────┘  └─────────┘          │
└──────────────────────────────────────┘
```

**Use for:** 5+ slides. Sets expectations.

### 3. Section Divider
```
┌──────────────────────────────────────┐
│                                      │
│         01                           │
│         Architecture                 │
│         Deep dive into the system    │
│                                      │
└──────────────────────────────────────┘
```

**Use for:** Transitions between major sections.

### 4. Bullet Slide
```
┌──────────────────────────────────────┐
│ █ TOPIC                              │
│                                      │
│  ▸ Point one with detail             │
│  ▸ Point two with explanation        │
│  ▸ Point three                       │
│  ▸ Point four                        │
│                                      │
└──────────────────────────────────────┘
```

**Use for:** Most content. Default layout. Auto-splits to 2 columns at 6+ items.

### 5. Two Column
```
┌──────────────────────────────────────┐
│ █ COMPARISON                         │
│  ┌──────────────┐ ┌──────────────┐  │
│  │ LEFT LABEL   │ │ RIGHT LABEL  │  │
│  │              │ │              │  │
│  │ Content A    │ │ Content B    │  │
│  │ Content C    │ │ Content D    │  │
│  └──────────────┘ └──────────────┘  │
└──────────────────────────────────────┘
```

**Use for:** Comparisons, before/after, pros/cons.

### 6. Stats Slide
```
┌──────────────────────────────────────┐
│ █ KEY METRICS                        │
│                                      │
│    98%        12,400       +45%      │
│  Customer     Active       Growth    │
│  satisfaction users        QoQ       │
│                                      │
└──────────────────────────────────────┘
```

**Use for:** Impact. Big numbers grab attention. Up to 4 per row.

### 7. Code Slide
```
┌──────────────────────────────────────┐
│ █ IMPLEMENTATION          Python     │
│  ┌──────────────────────────────┐   │
│  │ def authenticate(token):     │   │
│  │     secret = os.getenv(...)  │   │
│  │     return jwt.decode(...)   │   │
│  │                              │   │
│  └──────────────────────────────┘   │
│  JWT-based authentication flow      │
└──────────────────────────────────────┘
```

**Use for:** Technical talks. Max 30 lines.

### 8. Timeline
```
┌──────────────────────────────────────┐
│ █ ROADMAP                            │
│     ●───────●───────●───────●        │
│   2023    2024    2025    2026       │
│   Alpha   Beta    Launch  Scale      │
└──────────────────────────────────────┘
```

**Use for:** Roadmaps, history, project milestones.

### 9. Table Slide
```
┌──────────────────────────────────────┐
│ █ COMPARISON TABLE                   │
│ ┌────────┬────────┬────────┬──────┐ │
│ │ HEADER │ HEADER │ HEADER │ HDR  │ │
│ ├────────┼────────┼────────┼──────┤ │
│ │ Data   │ Data   │ Data   │ Data │ │
│ │ Data   │ Data   │ Data   │ Data │ │
│ └────────┴────────┴────────┴──────┘ │
└──────────────────────────────────────┘
```

**Use for:** Structured data. Max 8-10 rows.

### 10. Quote Slide
```
┌──────────────────────────────────────┐
│                                      │
│  "                                  │
│   The best security is invisible    │
│   to the user, but visible to       │
│   the attacker.                     │
│                    "               │
│       — Dr. Maria Chen              │
│         CISO, Acme Corp             │
│                                      │
└──────────────────────────────────────┘
```

**Use for:** Testimonials, key insights, emphasis.

### 11. Image + Text
```
┌──────────────────────────────────────┐
│ █ TOPIC                              │
│  ┌─────────┐                         │
│  │         │  Text content here      │
│  │  IMAGE  │  with bullet points     │
│  │         │  and explanations       │
│  │         │                         │
│  └─────────┘                         │
└──────────────────────────────────────┘
```

**Use for:** Visual aids. Image left or right.

### 12. Closing Slide
```
┌──────────────────────────────────────┐
│ ████████████████████████████████████ │
│                                      │
│         Thank You                    │
│                                      │
│    github.com/project                │
│    team@company.com                  │
│                                      │
└──────────────────────────────────────┘
```

**Use for:** Always last. CTA required.

---

## Design Rules (Enforced)

These rules prevent the "AI-generated slide deck" look:

| Rule | Enforcement |
|---|---|
| No accent lines under titles | Engine never adds them |
| No repeated layouts consecutively | Agent instructed to vary |
| Dark backgrounds only | Engine rejects white backgrounds |
| One idea per slide | Agent instruction |
| Minimum 14pt body text | Engine floor |
| Maximum 10 table rows | Engine clips |

---

## Troubleshooting

### "python-pptx not found"

```bash
pip install python-pptx
```

### "Table rows overflow off slide"

You have more than 10 data rows. Group entries into categories or split across slides.

### "Code looks misaligned in slides"

You're passing indented triple-quoted strings. Use `textwrap.dedent()`:

```python
import textwrap

code = textwrap.dedent("""\
    def hello():
        print("clean indentation")
""").strip()
```

### "Can't find brand.json"

The agent needs to locate the skill directory. Check the table in SKILL.md for platform-specific paths.

---

## Performance

| Metric | Value |
|---|---|
| Generation time (10 slides) | 3–8 seconds |
| File size (10 slides, text-only) | ~50 KB |
| File size (10 slides, with images) | 1–5 MB |
| Max slides tested | 50 |

---

## FAQ

**Q: Can I change the green accent to my brand color?**
Yes. Edit `brand.json` in the skill directory. All slides will use your color.

**Q: Does it support images?**
Yes. `image_text_slide` accepts an image path. For other slides, use PowerPoint to add images manually after generation.

**Q: Can I export to PDF?**
Yes. Use LibreOffice: `soffice --headless --convert-to pdf output.pptx`

**Q: Does it work on Windows without WSL?**
Yes. Python and python-pptx work natively on Windows. Paths use forward slashes.

**Q: Can I add custom slide layouts?**
Yes. Extend `scripts/slides.py` with new methods following the existing pattern. Submit a PR to Skillforge if useful for others.
