---
name: zero-day-deck
description: "Create professional, branded slide decks for Zero-Day presentations — corporate tech style, dark theme, green/black palette. Use this skill whenever the user needs to create a PowerPoint (.pptx) presentation, pitch deck, slide deck, talk slides, or any kind of presentation for their brand. Trigger on phrases like 'criar apresentação', 'criar slides', 'montar deck', 'pitch deck', 'apresentação Zero-Day', or when the user asks to turn content into slides."
version: 1.0.0
author: Skillforge Contributors
license: MIT
---

# Zero-Day Deck

Professional presentation slide generation for the Zero-Day brand. Dark, corporate-tech aesthetic with green accent. All presentations use widescreen 16:9 format.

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
- Green (`primary`) is the accent color — use it for titles, highlights, big numbers, and decorative elements
- Text is light on dark — never dark text on dark or light text on light
- Space is generous — leave breathing room, don't cram
- Visual hierarchy: titles at 32-48pt, body at 14-18pt, footnotes at 9-12pt
- NEVER use accent lines under slide titles — it's a hallmark of AI-generated slides. Use the green accent bar on the left edge or a subtle separator
- Vary layouts across slides — don't repeat the same layout twice in a row

## Workflow

### Step 1 — Understand the content

Read the user's request carefully. What is the presentation about? How many slides make sense? What's the story arc?

Plan the slide sequence. Every good deck has:
1. **Title slide** — hook the audience
2. **Agenda** (optional, for 5+ slides) — set expectations
3. **Content slides** — the meat, using varied layouts
4. **Closing slide** — thank you + CTA

### Step 2 — Check dependencies

```bash
python3 -c "import pptx" 2>/dev/null || pip install python-pptx
```

### Step 3 — Generate the deck

Create a Python script that imports and uses `ZeroDayDeck` from the bundled `scripts/slides.py` module. Always use the absolute path to the scripts directory.

```python
import sys
sys.path.insert(0, '/home/nix/.hermes/skills/zero-day-deck/scripts')
from slides import ZeroDayDeck

deck = ZeroDayDeck('/home/nix/.hermes/skills/zero-day-deck/brand.json')

# Build slides here...
deck.title_slide("Title", subtitle="Subtitle")
deck.bullet_slide("Key Points", ["Point 1", "Point 2", "Point 3"])
deck.closing_slide()

deck.save("/path/to/output.pptx")
print("Done:", "/path/to/output.pptx")
```

### Step 4 — Verify (QA)

After generation, you MUST verify the output. This is not optional.

```bash
# Text extraction check (preferred: markitdown)
python3 -m markitdown /path/to/output.pptx 2>/dev/null || \
  python3 -c "
from pptx import Presentation
prs = Presentation('/path/to/output.pptx')
for i, slide in enumerate(prs.slides):
    print(f'--- Slide {i+1} ---')
    for shape in slide.shapes:
        # Check both text frames AND tables — tables don't have has_text_frame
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
- Brand colors are applied consistently

If LibreOffice is available, convert to images and visually inspect:
```bash
soffice --headless --convert-to pdf /path/to/output.pptx
pdftoppm -jpeg -r 150 output.pdf slide
# Inspect slide-01.jpg, slide-02.jpg, etc.
```

## Slide Type Reference

Available methods on `ZeroDayDeck`:

### `title_slide(title, subtitle=None, presenter=None, date_str=None)`
Cover slide. Dark background with green left-edge accent bar and green diagonal element in bottom-right. Title in 48pt green, subtitle in 22pt gray.

### `agenda(items)`
Table of contents as numbered cards in a grid. `items` is a list of strings. Auto-layouts in 1 or 2 columns.

### `section_divider(number, title, subtitle=None)`
Section break. Large green number (01, 02...) with section title below. Use between major sections of the talk.

### `bullet_slide(title, bullets, note=None)`
Standard content slide. Green title with subtle accent bar. Bullet list with ▸ markers. Auto-splits into two columns for 6+ items.

### `two_column(title, left_content, right_content, left_label=None, right_label=None)`
Side-by-side comparison. Each column can be a string or list of bullet items.

### `stats_slide(title, stats)`
Big number cards. `stats` is a list of dicts: `{"value": "98%", "label": "Customer satisfaction", "delta": "+12%"}`. Up to 4 per row. Delta is green for positive, red for negative.

### `code_slide(title, code, language=None, caption=None)`
Code snippet in a styled dark card. Language label in the corner. Max 30 lines displayed.

### `timeline_slide(title, events)`
Horizontal timeline. `events` is a list of dicts: `{"year": "2024", "description": "Product launch"}`. Dots and labels alternate above/below a green line.

### `table_slide(title, headers, rows, caption=None)`
Data table with green header row and alternating dark row colors. Clean, borderless style.

### `quote_slide(quote, author=None, role=None)`
Large testimonial/quote. Green quotation mark, large body text, attribution below.

### `image_text_slide(title, text_content, image_path=None, image_side="right")`
Text + image layout. If no image_path, shows a dashed placeholder. Image side can be "left" or "right".

### `closing_slide(message="Thank You", contact_info=None, cta=None)`
Final slide. Centered thank-you message in green, optional CTA and contact info. Green strip at top.

## Tips for Great Decks

- **Story first, slides second.** Understand the narrative before picking layouts.
- **One idea per slide.** Don't overload. If a slide has 10 bullets, split it into two.
- **Variety matters.** Mix bullet slides with stats, quotes, code, and two-column layouts. Never use the same layout three times in a row.
- **Numbers are powerful.** Use `stats_slide` for impact — big numbers grab attention.
- **Code slides** are perfect for Zero-Day's tech audience. Use them whenever you're discussing implementation, architecture, or technical details.
- **The closing slide** should have a call to action — a URL, email, or next step.
- **File names:** Use descriptive names like `zero-day-pitch-deck.pptx` or `security-audit-q3.pptx`. Save to the user's current directory unless they specify otherwise.

## Pitfalls

### Table overflow with many rows

`table_slide` hardcodes row height at 0.5" and the table starts at 1.5" from the top. The slide is only 7.5" tall, so more than **~10 data rows** (11 total including the header) will overflow off the bottom of the slide. The table gets rendered but content below the slide edge is invisible.

**Fix:** Keep tables to 8–10 data rows maximum. If you have more entries, group them into categories. For example, instead of 12 individual rows, collapse into 6 grouped rows each covering 2 related methods. You can add a caption like "12 métodos no total — cada um com parâmetros para personalização completa" to acknowledge the unlisted ones.

### Code indentation leak in generation scripts

When building the generation script, code strings passed to `code_slide(code=...)` via triple-quoted strings (`'''...'''`) inside indented function calls will carry the outer indentation into the slide. This makes the code look misaligned and poorly formatted in PowerPoint.

**Fix:** Always wrap code strings with `textwrap.dedent()` and `.strip()`:

```python
import textwrap

code = textwrap.dedent("""\
    def hello():
        print("no extra indentation!")
""").strip()

deck.code_slide("Title", code=code, language="python")
```

The `\` after `"""` suppresses the leading empty line. `dedent()` removes the common indentation prefix, and `.strip()` removes the trailing newline.
