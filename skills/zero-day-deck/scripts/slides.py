"""
Zero-Day Deck — Professional slide generation engine.
Uses python-pptx to create branded presentations.

Usage:
    from slides import ZeroDayDeck
    deck = ZeroDayDeck("brand.json")
    deck.title_slide("My Talk", "Subtitle here")
    deck.agenda(["Intro", "Problem", "Solution", "Next Steps"])
    deck.bullet_slide("Key Findings", [...])
    deck.save("output.pptx")
"""

import json
import os
import math
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE


def hex_to_rgb(hex_str: str) -> RGBColor:
    """Convert hex color like '#00FF41' or '00FF41' to RGBColor."""
    hex_str = hex_str.lstrip("#")
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))


def load_brand(brand_path="brand.json"):
    """Load brand configuration from JSON file."""
    path = Path(brand_path)
    if not path.exists():
        # Search relative to skill directory
        alt = Path(__file__).parent.parent / "brand.json"
        if alt.exists():
            path = alt
    with open(path) as f:
        return json.load(f)


class ZeroDayDeck:
    """Widescreen (16:9) presentation with Zero-Day brand styling."""

    def __init__(self, brand_path="brand.json"):
        self.brand = load_brand(brand_path)
        self.c = self.brand["colors"]   # shorthand
        self.f = self.brand["fonts"]    # shorthand
        dims = self.brand.get("slide_dimensions", {})
        w = dims.get("width_inches", 13.333)
        h = dims.get("height_inches", 7.5)
        self.prs = Presentation()
        self.prs.slide_width = Inches(w)
        self.prs.slide_height = Inches(h)
        self.SW = w   # slide width in inches
        self.SH = h   # slide height in inches
        self.slide_count = 0
        self._logo_path = self._resolve_logo()

    # ── helpers ──────────────────────────────────────────────────

    def _resolve_logo(self):
        logo = self.brand.get("logo", {})
        path = logo.get("path")
        if not path:
            return None
        p = Path(path)
        if p.exists():
            return str(p)
        alt = Path(__file__).parent.parent / path
        if alt.exists():
            return str(alt)
        return None

    def _add_logo(self, slide):
        if not self._logo_path:
            return
        logo = self.brand.get("logo", {})
        w = Inches(logo.get("width_inches", 1.2))
        pos = logo.get("position", "top-right")
        top = Inches(0.3)
        right_margin = Inches(0.5)
        if pos == "top-right":
            left = Inches(self.SW) - w - right_margin
        elif pos == "top-left":
            left = Inches(0.5)
        else:
            left = Inches(self.SW) - w - right_margin
        slide.shapes.add_picture(self._logo_path, left, top, width=w)

    def _dark_bg(self, slide):
        """Fill slide background with dark color."""
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = hex_to_rgb(self.c["background_dark"])

    def _add_title(self, slide, text, left=None, top=None, width=None, height=None, 
                   font_size=36, bold=True, color=None, alignment=PP_ALIGN.LEFT, font_name=None):
        """Add a styled title text box."""
        left = left or Inches(0.8)
        top = top or Inches(0.5)
        width = width or Inches(11.7)
        height = height or Inches(0.9)
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = color or hex_to_rgb(self.c["primary"])
        p.font.name = font_name or self.f["heading"]
        p.alignment = alignment
        return txBox

    def _add_body(self, slide, text, left=None, top=None, width=None, height=None,
                  font_size=16, color=None, bold=False, alignment=PP_ALIGN.LEFT):
        """Add body text."""
        left = left or Inches(0.8)
        top = top or Inches(1.6)
        width = width or Inches(11.7)
        height = height or Inches(5.0)
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = color or hex_to_rgb(self.c["text_primary"])
        p.font.name = self.f["body"]
        p.alignment = alignment
        return txBox

    def _add_accent_line(self, slide, left, top, width, color=None, height=Pt(3)):
        """Add a thin horizontal accent line — use sparingly."""
        color = color or hex_to_rgb(self.c["primary"])
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, left, top, width, height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        return shape

    def _bullet_list(self, slide, items, left, top, width, height, 
                     font_size=16, color=None, bullet_char="▸"):
        """Add bulleted text."""
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        color = color or hex_to_rgb(self.c["text_primary"])
        for i, item in enumerate(items):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = f"{bullet_char}  {item}"
            p.font.size = Pt(font_size)
            p.font.color.rgb = color
            p.font.name = self.f["body"]
            p.space_after = Pt(10)
        return txBox

    def _card(self, slide, left, top, width, height, 
              fill_color=None, border_color=None, corner_radius=None):
        """Add a rounded rectangle card."""
        fill_color = fill_color or hex_to_rgb(self.c["background_card"])
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(1)
        else:
            shape.line.fill.background()
        return shape

    def _page_number(self, slide):
        """Add slide number in bottom right."""
        self.slide_count += 1
        txBox = slide.shapes.add_textbox(
            Inches(self.SW - 1.0), Inches(self.SH - 0.45), Inches(0.6), Inches(0.35)
        )
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = str(self.slide_count)
        p.font.size = Pt(9)
        p.font.color.rgb = hex_to_rgb(self.c["text_muted"])
        p.font.name = self.f["body"]
        p.alignment = PP_ALIGN.RIGHT

    def _footer(self, slide):
        """Add subtle footer with brand name."""
        txBox = slide.shapes.add_textbox(
            Inches(0.8), Inches(self.SH - 0.45), Inches(4.0), Inches(0.35)
        )
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = self.brand["name"]
        p.font.size = Pt(9)
        p.font.color.rgb = hex_to_rgb(self.c["text_muted"])
        p.font.name = self.f["body"]

    # ── slide templates ──────────────────────────────────────────

    def title_slide(self, title, subtitle=None, presenter=None, date_str=None):
        """Cover slide — dark background, big title, accent elements."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # blank
        self._dark_bg(slide)

        # Decorative accent bar on the left
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(0.08), Inches(self.SH)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
        bar.line.fill.background()

        # Diagonal accent in bottom-right
        tri = slide.shapes.add_shape(
            MSO_SHAPE.RIGHT_TRIANGLE,
            Inches(self.SW - 3.5), Inches(self.SH - 3.5),
            Inches(3.5), Inches(3.5)
        )
        tri.fill.solid()
        tri.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
        tri.line.fill.background()

        # Main title
        self._add_title(
            slide, title,
            left=Inches(0.8), top=Inches(2.0), width=Inches(9.0), height=Inches(2.0),
            font_size=48, color=hex_to_rgb(self.c["primary"])
        )

        # Subtitle
        if subtitle:
            self._add_body(
                slide, subtitle,
                left=Inches(0.8), top=Inches(4.0), width=Inches(10.0), height=Inches(0.8),
                font_size=22, color=hex_to_rgb(self.c["text_secondary"])
            )

        # Presenter & date
        if presenter or date_str:
            info = []
            if presenter:
                info.append(presenter)
            if date_str:
                info.append(date_str)
            self._add_body(
                slide, "  |  ".join(info),
                left=Inches(0.8), top=Inches(5.2), width=Inches(10.0), height=Inches(0.5),
                font_size=14, color=hex_to_rgb(self.c["text_muted"])
            )

        self._add_logo(slide)

    def agenda(self, items):
        """Table of contents — numbered items in a grid."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, "Agenda", font_size=36)

        cols = 2 if len(items) > 4 else 1
        rows = math.ceil(len(items) / cols)
        card_w = Inches(5.5)
        card_h = Inches(1.2)
        start_left = Inches(0.8)
        start_top = Inches(1.6)
        gap_x = Inches(0.4)
        gap_y = Inches(0.3)

        for i, item in enumerate(items):
            col = i % cols
            row = i // cols
            left = start_left + col * (card_w + gap_x)
            top = start_top + row * (card_h + gap_y)

            self._card(slide, left, top, card_w, card_h,
                       fill_color=hex_to_rgb(self.c["background_card"]),
                       border_color=hex_to_rgb(self.c["surface"]))

            # Number
            num_box = slide.shapes.add_textbox(
                left + Inches(0.3), top + Inches(0.15), Inches(0.6), Inches(0.9)
            )
            tf = num_box.text_frame
            p = tf.paragraphs[0]
            p.text = f"{i+1:02d}"
            p.font.size = Pt(32)
            p.font.bold = True
            p.font.color.rgb = hex_to_rgb(self.c["primary"])
            p.font.name = self.f["heading"]

            # Item text
            self._add_body(
                slide, item,
                left=left + Inches(1.0), top=top + Inches(0.25),
                width=card_w - Inches(1.3), height=Inches(0.7),
                font_size=18, color=hex_to_rgb(self.c["text_primary"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def section_divider(self, number, title, subtitle=None):
        """Section divider — big number, section title."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)

        # Full-width accent strip
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(self.SH / 2 - 1.5), Inches(0.08), Inches(3.0)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
        strip.line.fill.background()

        # Big number
        self._add_body(
            slide, f"{number:02d}",
            left=Inches(0.8), top=Inches(2.0), width=Inches(2.0), height=Inches(1.5),
            font_size=72, bold=True, color=hex_to_rgb(self.c["primary"])
        )

        # Section title
        self._add_title(
            slide, title,
            left=Inches(0.8), top=Inches(3.5), width=Inches(11.0), height=Inches(1.2),
            font_size=40
        )

        if subtitle:
            self._add_body(
                slide, subtitle,
                left=Inches(0.8), top=Inches(4.7), width=Inches(11.0), height=Inches(0.6),
                font_size=16, color=hex_to_rgb(self.c["text_secondary"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def bullet_slide(self, title, bullets, note=None):
        """Content slide with title and bullet list."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)

        # Title area with accent bar
        self._add_title(slide, title, font_size=32, top=Inches(0.6))
        self._add_accent_line(
            slide, Inches(0.8), Inches(1.3), Inches(2.0), 
            color=hex_to_rgb(self.c["primary"])
        )

        # Bullets
        n = len(bullets)
        if n <= 5:
            self._bullet_list(
                slide, bullets,
                left=Inches(0.8), top=Inches(1.7),
                width=Inches(8.0), height=Inches(min(n * 0.55, 5.0)),
                font_size=18
            )
        else:
            # Two columns
            half = (n + 1) // 2
            self._bullet_list(
                slide, bullets[:half],
                left=Inches(0.8), top=Inches(1.7),
                width=Inches(5.5), height=Inches(5.0),
                font_size=16
            )
            self._bullet_list(
                slide, bullets[half:],
                left=Inches(6.8), top=Inches(1.7),
                width=Inches(5.5), height=Inches(5.0),
                font_size=16
            )

        if note:
            self._add_body(
                slide, note,
                left=Inches(0.8), top=Inches(6.6), width=Inches(11.0), height=Inches(0.5),
                font_size=12, color=hex_to_rgb(self.c["text_muted"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def two_column(self, title, left_content, right_content, left_label=None, right_label=None):
        """Two-column slide — text + text, or text + image placeholder."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=32, top=Inches(0.6))

        # Column divider
        div = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(self.SW / 2 - 0.01), Inches(1.5), Inches(0.02), Inches(5.0)
        )
        div.fill.solid()
        div.fill.fore_color.rgb = hex_to_rgb(self.c["surface"])
        div.line.fill.background()

        # Left column
        if left_label:
            self._add_body(
                slide, left_label,
                left=Inches(0.8), top=Inches(1.5), width=Inches(5.5), height=Inches(0.4),
                font_size=14, bold=True, color=hex_to_rgb(self.c["primary"])
            )
        if isinstance(left_content, list):
            self._bullet_list(
                slide, left_content,
                left=Inches(0.8), top=Inches(2.0),
                width=Inches(5.5), height=Inches(4.5),
                font_size=16
            )
        else:
            self._add_body(
                slide, left_content,
                left=Inches(0.8), top=Inches(2.0), width=Inches(5.5), height=Inches(4.5),
                font_size=16, color=hex_to_rgb(self.c["text_secondary"])
            )

        # Right column
        if right_label:
            self._add_body(
                slide, right_label,
                left=Inches(6.8), top=Inches(1.5), width=Inches(5.5), height=Inches(0.4),
                font_size=14, bold=True, color=hex_to_rgb(self.c["primary"])
            )
        if isinstance(right_content, list):
            self._bullet_list(
                slide, right_content,
                left=Inches(6.8), top=Inches(2.0),
                width=Inches(5.5), height=Inches(4.5),
                font_size=16
            )
        else:
            self._add_body(
                slide, right_content,
                left=Inches(6.8), top=Inches(2.0), width=Inches(5.5), height=Inches(4.5),
                font_size=16, color=hex_to_rgb(self.c["text_secondary"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def stats_slide(self, title, stats):
        """
        Big numbers slide.
        stats: list of dicts with 'value', 'label', optional 'delta'
        """
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=32, top=Inches(0.6))

        n = len(stats)
        cols = min(n, 4)
        rows = math.ceil(n / cols)
        card_w = Inches((11.7 - 0.3 * (cols - 1)) / cols)
        card_h = Inches(3.5)
        start_left = Inches(0.8)
        start_top = Inches(2.0) if rows == 1 else Inches(1.6)
        gap_x = Inches(0.3)
        gap_y = Inches(0.4)

        for i, stat in enumerate(stats):
            col = i % cols
            row = i // cols
            left = start_left + col * (card_w + gap_x)
            top = start_top + row * (card_h + gap_y)

            self._card(slide, left, top, card_w, card_h)

            # Big number
            self._add_body(
                slide, str(stat["value"]),
                left=left + Inches(0.3), top=top + Inches(0.4),
                width=card_w - Inches(0.6), height=Inches(1.0),
                font_size=48, bold=True, color=hex_to_rgb(self.c["primary"]),
                alignment=PP_ALIGN.CENTER
            )

            # Label
            self._add_body(
                slide, stat["label"],
                left=left + Inches(0.3), top=top + Inches(1.6),
                width=card_w - Inches(0.6), height=Inches(0.7),
                font_size=14, color=hex_to_rgb(self.c["text_secondary"]),
                alignment=PP_ALIGN.CENTER
            )

            # Delta
            if "delta" in stat:
                delta_color = hex_to_rgb(self.c["primary"]) if stat["delta"].startswith("+") else hex_to_rgb(self.c["danger"])
                self._add_body(
                    slide, stat["delta"],
                    left=left + Inches(0.3), top=top + Inches(2.4),
                    width=card_w - Inches(0.6), height=Inches(0.5),
                    font_size=18, bold=True, color=delta_color,
                    alignment=PP_ALIGN.CENTER
                )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def closing_slide(self, message="Thank You", contact_info=None, cta=None):
        """Closing / thank you slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)

        # Full-width primary accent strip at top
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0), Inches(self.SW), Inches(0.04)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
        strip.line.fill.background()

        # Message
        self._add_body(
            slide, message,
            left=Inches(0.8), top=Inches(2.2), width=Inches(11.7), height=Inches(1.5),
            font_size=52, bold=True, color=hex_to_rgb(self.c["primary"]),
            alignment=PP_ALIGN.CENTER
        )

        if cta:
            self._add_body(
                slide, cta,
                left=Inches(2.0), top=Inches(4.0), width=Inches(9.3), height=Inches(0.6),
                font_size=20, color=hex_to_rgb(self.c["text_secondary"]),
                alignment=PP_ALIGN.CENTER
            )

        if contact_info:
            self._add_body(
                slide, contact_info,
                left=Inches(2.0), top=Inches(5.5), width=Inches(9.3), height=Inches(0.8),
                font_size=14, color=hex_to_rgb(self.c["text_muted"]),
                alignment=PP_ALIGN.CENTER
            )

        self._add_logo(slide)

    def code_slide(self, title, code, language=None, caption=None):
        """Code snippet slide for tech presentations."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=28, top=Inches(0.5))

        # Code card
        code_top = Inches(1.4)
        code_height = Inches(4.8) if not caption else Inches(4.3)
        self._card(
            slide, Inches(0.8), code_top, Inches(11.7), code_height,
            fill_color=hex_to_rgb("#0A0A0A"),
            border_color=hex_to_rgb(self.c["surface"])
        )

        # Language label
        if language:
            lang_box = slide.shapes.add_textbox(
                Inches(1.0), code_top + Inches(0.1), Inches(2.0), Inches(0.3)
            )
            tf = lang_box.text_frame
            p = tf.paragraphs[0]
            p.text = language.upper()
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = hex_to_rgb(self.c["primary"])
            p.font.name = self.f["mono"]

        # Code text
        lines = code.split("\n")
        code_text = "\n".join(lines[:30])  # limit lines
        self._add_body(
            slide, code_text,
            left=Inches(1.0), top=code_top + Inches(0.45),
            width=Inches(11.3), height=code_height - Inches(0.6),
            font_size=13, color=hex_to_rgb(self.c["text_secondary"])
        )

        if caption:
            self._add_body(
                slide, caption,
                left=Inches(0.8), top=Inches(6.5), width=Inches(11.7), height=Inches(0.4),
                font_size=12, color=hex_to_rgb(self.c["text_muted"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def timeline_slide(self, title, events):
        """
        Horizontal timeline.
        events: list of dicts with 'year' or 'date' and 'description'
        """
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=32, top=Inches(0.5))

        n = len(events)
        start_x = Inches(1.2)
        end_x = Inches(12.0)
        y_center = Inches(4.0)

        # Horizontal line
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            start_x, y_center, end_x - start_x, Pt(3)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
        line.line.fill.background()

        for i, event in enumerate(events):
            x = start_x + (end_x - start_x) * i / max(n - 1, 1)

            # Dot
            dot = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                x - Inches(0.12), y_center - Inches(0.12),
                Inches(0.24), Inches(0.24)
            )
            dot.fill.solid()
            dot.fill.fore_color.rgb = hex_to_rgb(self.c["primary"])
            dot.line.fill.background()

            # Year above
            self._add_body(
                slide, event.get("year", event.get("date", "")),
                left=x - Inches(1.0), top=y_center - Inches(1.1),
                width=Inches(2.0), height=Inches(0.5),
                font_size=20, bold=True, color=hex_to_rgb(self.c["primary"]),
                alignment=PP_ALIGN.CENTER
            )

            # Description below
            desc = event.get("description", "")
            # Truncate to fit
            if len(desc) > 80:
                desc = desc[:77] + "..."
            self._add_body(
                slide, desc,
                left=x - Inches(1.4), top=y_center + Inches(0.4),
                width=Inches(2.8), height=Inches(1.0),
                font_size=13, color=hex_to_rgb(self.c["text_secondary"]),
                alignment=PP_ALIGN.CENTER
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def table_slide(self, title, headers, rows, caption=None):
        """Data table slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=28, top=Inches(0.5))

        n_rows = len(rows) + 1  # + header
        n_cols = len(headers)

        table_left = Inches(0.8)
        table_top = Inches(1.5)
        col_w = Inches(11.7 / n_cols)
        row_h = Inches(0.5)

        table_shape = slide.shapes.add_table(
            n_rows, n_cols, table_left, table_top,
            Inches(11.7), row_h * n_rows
        )
        table = table_shape.table

        # Style table
        for col_idx in range(n_cols):
            table.columns[col_idx].width = col_w

        # Header row
        for col_idx, header in enumerate(headers):
            cell = table.cell(0, col_idx)
            cell.text = header
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(14)
                p.font.bold = True
                p.font.color.rgb = hex_to_rgb(self.c["primary"])
                p.font.name = self.f["heading"]
                p.alignment = PP_ALIGN.LEFT
            cell.fill.solid()
            cell.fill.fore_color.rgb = hex_to_rgb(self.c["background_card"])

        # Data rows
        for row_idx, row_data in enumerate(rows):
            for col_idx, val in enumerate(row_data):
                cell = table.cell(row_idx + 1, col_idx)
                cell.text = str(val)
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(13)
                    p.font.color.rgb = hex_to_rgb(self.c["text_primary"])
                    p.font.name = self.f["body"]
                # Alternating row colors (must contrast with slide background #0D0D0D)
                if row_idx % 2 == 0:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = hex_to_rgb(self.c["background_card"])   # #1A1A1A
                else:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = hex_to_rgb(self.c["surface"])           # #222222

        # Remove table borders for clean look
        for row_idx in range(n_rows):
            for col_idx in range(n_cols):
                cell = table.cell(row_idx, col_idx)
                cell.margin_left = Inches(0.15)
                cell.margin_right = Inches(0.15)
                cell.margin_top = Inches(0.08)
                cell.margin_bottom = Inches(0.08)

        if caption:
            self._add_body(
                slide, caption,
                left=Inches(0.8), top=table_top + row_h * n_rows + Inches(0.2),
                width=Inches(11.7), height=Inches(0.4),
                font_size=12, color=hex_to_rgb(self.c["text_muted"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def quote_slide(self, quote, author=None, role=None):
        """Large quote/testimonial slide."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)

        # Big quotation mark
        self._add_body(
            slide, '"',
            left=Inches(2.0), top=Inches(0.5), width=Inches(1.5), height=Inches(1.5),
            font_size=96, bold=True, color=hex_to_rgb(self.c["primary"])
        )

        # Quote text
        self._add_body(
            slide, quote,
            left=Inches(2.0), top=Inches(2.2), width=Inches(9.3), height=Inches(3.0),
            font_size=28, color=hex_to_rgb(self.c["text_primary"])
        )

        # Attribution
        attribution_parts = []
        if author:
            attribution_parts.append(author)
        if role:
            attribution_parts.append(role)
        if attribution_parts:
            self._add_body(
                slide, " — ".join(attribution_parts),
                left=Inches(2.0), top=Inches(5.5), width=Inches(9.3), height=Inches(0.6),
                font_size=16, bold=(author is not None),
                color=hex_to_rgb(self.c["text_secondary"])
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    def image_text_slide(self, title, text_content, image_path=None, image_side="right"):
        """Slide with text on one side and image placeholder on the other."""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._dark_bg(slide)
        self._add_title(slide, title, font_size=28, top=Inches(0.5))

        if image_side == "right":
            text_left = Inches(0.8)
            img_left = Inches(7.0)
        else:
            text_left = Inches(7.0)
            img_left = Inches(0.8)

        # Text content
        if isinstance(text_content, list):
            self._bullet_list(
                slide, text_content,
                left=text_left, top=Inches(1.5),
                width=Inches(5.5), height=Inches(5.0),
                font_size=16
            )
        else:
            self._add_body(
                slide, text_content,
                left=text_left, top=Inches(1.5), width=Inches(5.5), height=Inches(5.0),
                font_size=16, color=hex_to_rgb(self.c["text_secondary"])
            )

        # Image or placeholder
        if image_path and os.path.exists(image_path):
            max_w = Inches(5.5)
            max_h = Inches(4.5)
            slide.shapes.add_picture(
                image_path,
                img_left + Inches(0.2), Inches(1.7),
                width=max_w, height=max_h
            )
        else:
            # Image placeholder card
            place = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                img_left + Inches(0.2), Inches(1.7),
                Inches(5.3), Inches(4.5)
            )
            place.fill.solid()
            place.fill.fore_color.rgb = hex_to_rgb(self.c["background_card"])
            place.line.color.rgb = hex_to_rgb(self.c["surface"])
            place.line.width = Pt(1)
            place.line.dash_style = 2  # dash

            # Placeholder text
            self._add_body(
                slide, "[ Image ]",
                left=img_left + Inches(0.2), top=Inches(3.2),
                width=Inches(5.3), height=Inches(1.0),
                font_size=20, color=hex_to_rgb(self.c["text_muted"]),
                alignment=PP_ALIGN.CENTER
            )

        self._add_logo(slide)
        self._footer(slide)
        self._page_number(slide)

    # ── output ───────────────────────────────────────────────────

    def save(self, path):
        """Save the presentation to disk."""
        self.prs.save(str(path))
        return path
