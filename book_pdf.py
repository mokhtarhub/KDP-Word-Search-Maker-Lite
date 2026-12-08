"""Makes the two PDFs Amazon KDP asks for: the interior and the cover.

Sizes follow the KDP paperback rules (no bleed, black & white, white paper).
Always double-check the cover size with KDP's own cover calculator before uploading.
"""
import math
from pathlib import Path

from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONT_DIR = Path(__file__).resolve().parent / "fonts"
pdfmetrics.registerFont(TTFont("Sans", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))

GRAY = Color(0.4, 0.4, 0.4)
LIGHT = Color(0.85, 0.85, 0.85)

# ----------------------------------------------------------------- KDP sizes
SPINE_PER_PAGE_WHITE = 0.002252   # inches of spine per page, B&W on white paper
BLEED = 0.125


def gutter_margin(pages):
    """KDP minimum inside margin, which grows with the page count."""
    for limit, margin in ((150, 0.375), (300, 0.5), (500, 0.625), (700, 0.75)):
        if pages <= limit:
            return margin
    return 0.875


def cover_size(trim_w, trim_h, pages):
    spine = pages * SPINE_PER_PAGE_WHITE
    return 2 * BLEED + 2 * trim_w + spine, trim_h + 2 * BLEED, spine


# ----------------------------------------------------------------- helpers
def wrap(c, text, font, size, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if c.stringWidth(test, font, size) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def centered_lines(c, lines, cx, y, font, size, leading=1.3):
    c.setFont(font, size)
    for line in lines:
        c.drawCentredString(cx, y, line)
        y -= size * leading
    return y


# ----------------------------------------------------------------- interior
def build_interior(book, puzzles, path):
    trim_w, trim_h = book.get("trim", [8.5, 11])
    per_solution_page = 4
    pages = 3 + len(puzzles) + 1 + math.ceil(len(puzzles) / per_solution_page)
    pages += pages % 2
    gutter = max(gutter_margin(pages), 0.5)
    outside, top, bottom = 0.5, 0.6, 0.7

    c = canvas.Canvas(str(path), pagesize=(trim_w * inch, trim_h * inch), initialFontName="Sans")
    c.setTitle(book["title"])
    state = {"page": 0}

    def box():
        right_page = state["page"] % 2 == 0
        left = gutter if right_page else outside
        right = outside if right_page else gutter
        return left * inch, bottom * inch, (trim_w - right) * inch, (trim_h - top) * inch

    def page_number():
        x0, y0, x1, _ = box()
        c.setFont("Sans", 10)
        c.setFillColor(GRAY)
        c.drawCentredString((x0 + x1) / 2, y0 - 0.35 * inch, str(state["page"] + 1))
        c.setFillColor(black)

    def next_page():
        c.showPage()
        state["page"] += 1

    # 1. title page
    x0, y0, x1, y1 = box()
    y = centered_lines(c, wrap(c, book["title"], "Sans-Bold", 30, x1 - x0), (x0 + x1) / 2, y1 - 2.5 * inch, "Sans-Bold", 30)
    centered_lines(c, wrap(c, book.get("subtitle", ""), "Sans", 14, x1 - x0), (x0 + x1) / 2, y - 10, "Sans", 14)
    c.setFont("Sans", 13)
    c.drawCentredString((x0 + x1) / 2, y0 + 0.5 * inch, book.get("author", ""))
    next_page()

    # 2. copyright page
    x0, y0, x1, y1 = box()
    c.setFont("Sans", 10)
    c.drawString(x0, y0 + 1.6 * inch, f"Copyright © {book.get('year', '')} {book.get('author', '')}. All rights reserved.")
    c.drawString(x0, y0 + 1.35 * inch, "No part of this book may be reproduced without written permission from the publisher.")
    next_page()

    # 3. how to play
    x0, y0, x1, y1 = box()
    c.setFont("Sans-Bold", 24)
    c.drawCentredString((x0 + x1) / 2, y1 - 0.5 * inch, "How to Play")
    rules = [
        "Find every word from the list hidden in the grid.",
        {"easy": "Words run left to right or top to bottom.",
         "medium": "Words run left to right, top to bottom, or diagonally.",
         "hard": "Words can run in any direction, including backwards."}[book.get("difficulty", "medium")],
        "Circle each word you find and cross it off the list.",
        "Solutions are at the back of the book.",
    ]
    y = y1 - 1.4 * inch
    for rule in rules:
        for line in wrap(c, "•  " + rule, "Sans", 16, x1 - x0):
            c.setFont("Sans", 16)
            c.drawString(x0, y, line)
            y -= 26
        y -= 8
    next_page()

    # 4. puzzles, one per page
    for n, p in enumerate(puzzles, 1):
        x0, y0, x1, y1 = box()
        w = x1 - x0
        c.setFont("Sans-Bold", 20)
        c.drawCentredString((x0 + x1) / 2, y1 - 0.2 * inch, f"{n}. {p.title}")
        words = p.words
        cols = 3
        rows = math.ceil(len(words) / cols)
        list_h = rows * 22 + 20
        side = min(w, (y1 - 0.5 * inch) - (y0 + list_h))
        gx, gy = x0 + (w - side) / 2, y1 - 0.5 * inch - side
        cell = side / p.size
        c.setLineWidth(1.5)
        c.rect(gx, gy, side, side)
        size = cell * 0.55
        c.setFont("Sans-Bold", size)
        for r in range(p.size):
            for col in range(p.size):
                c.drawCentredString(gx + (col + 0.5) * cell, gy + side - (r + 0.5) * cell - size * 0.35, p.grid[r][col])
        c.setFont("Sans", 13)
        for k, word in enumerate(words):
            col, row = divmod(k, rows)
            c.drawString(x0 + col * w / cols + 10, gy - 30 - row * 22, word)
        page_number()
        next_page()

    # 5. solutions
    x0, y0, x1, y1 = box()
    c.setFont("Sans-Bold", 30)
    c.drawCentredString((x0 + x1) / 2, (y0 + y1) / 2, "Solutions")
    next_page()
    for start in range(0, len(puzzles), per_solution_page):
        x0, y0, x1, y1 = box()
        cw, ch = (x1 - x0) / 2, (y1 - y0) / 2
        side = min(cw, ch) - 0.5 * inch
        for k, p in enumerate(puzzles[start:start + per_solution_page]):
            row, col = divmod(k, 2)
            gx = x0 + col * cw + (cw - side) / 2
            gy = y1 - (row + 1) * ch + (ch - side) / 2 - 6
            cell = side / p.size
            c.setStrokeColor(LIGHT)
            c.setLineWidth(cell * 0.6)
            c.setLineCap(1)
            for word, letters, r, cc, dr, dc in p.placements:
                m = len(letters) - 1
                c.line(gx + (cc + 0.5) * cell, gy + side - (r + 0.5) * cell,
                       gx + (cc + dc * m + 0.5) * cell, gy + side - (r + dr * m + 0.5) * cell)
            c.setStrokeColor(black)
            c.setLineWidth(0.8)
            c.rect(gx, gy, side, side)
            c.setFont("Sans", cell * 0.55)
            for r in range(p.size):
                for cc in range(p.size):
                    c.drawCentredString(gx + (cc + 0.5) * cell, gy + side - (r + 0.5) * cell - cell * 0.2, p.grid[r][cc])
            c.setFont("Sans-Bold", 10)
            c.drawCentredString(gx + side / 2, gy + side + 6, f"{start + k + 1}. {p.title}")
        page_number()
        next_page()

    if state["page"] % 2:
        next_page()            # blank last page so the count is even
    c.save()
    return state["page"]


# ----------------------------------------------------------------- cover
def build_cover(book, pages, path):
    trim_w, trim_h = book.get("trim", [8.5, 11])
    W, H, spine = cover_size(trim_w, trim_h, pages)
    color = HexColor(book.get("cover_color", "#2E5A88"))
    c = canvas.Canvas(str(path), pagesize=(W * inch, H * inch), initialFontName="Sans")
    c.setFillColor(color)
    c.rect(0, 0, W * inch, H * inch, stroke=0, fill=1)
    safe = 0.5 * inch

    # front
    fx0 = (BLEED + trim_w + spine) * inch + safe
    fx1 = (W - BLEED) * inch - safe
    fcx = (fx0 + fx1) / 2
    c.setFillColor(white)
    y = centered_lines(c, wrap(c, book["title"].upper(), "Sans-Bold", 44, fx1 - fx0), fcx, (H - BLEED) * inch - 1.6 * inch, "Sans-Bold", 44, 1.15)
    y = centered_lines(c, wrap(c, book.get("subtitle", ""), "Sans", 16, fx1 - fx0), fcx, y - 10, "Sans", 16)
    # a simple letter grid as decoration
    side = min(fx1 - fx0, y - 1.6 * inch - BLEED * inch) * 0.8
    gx, gy = fcx - side / 2, y - 0.4 * inch - side
    c.setFillColor(white)
    c.rect(gx, gy, side, side, stroke=0, fill=1)
    n = 10
    cell = side / n
    c.setFillColor(color)
    c.setFont("Sans-Bold", cell * 0.55)
    import random
    rng = random.Random(1)
    for r in range(n):
        for col in range(n):
            c.drawCentredString(gx + (col + 0.5) * cell, gy + side - (r + 0.5) * cell - cell * 0.2, rng.choice("ABCDEFGHIJKLMNOPRSTUW"))
    c.setFillColor(white)
    c.setFont("Sans", 16)
    c.drawCentredString(fcx, BLEED * inch + safe + 0.1 * inch, book.get("author", ""))

    # back (the bottom-right corner is left empty for the barcode)
    bx0 = BLEED * inch + safe
    bx1 = (BLEED + trim_w) * inch - safe
    y = (H - BLEED) * inch - safe - 0.3 * inch
    for para in book.get("back_text", []):
        for line in wrap(c, para, "Sans", 14, bx1 - bx0):
            c.setFont("Sans", 14)
            c.drawString(bx0, y, line)
            y -= 20
        y -= 12

    # spine text (KDP allows it only above 79 pages)
    if pages >= 80:
        c.saveState()
        c.translate((BLEED + trim_w + spine / 2) * inch, H * inch / 2)
        c.rotate(-90)
        c.setFont("Sans-Bold", min(spine * inch * 0.5, 14))
        c.drawCentredString(0, -min(spine * inch * 0.5, 14) * 0.35, f"{book['title']}  -  {book.get('author', '')}")
        c.restoreState()

    c.showPage()
    c.save()
    return W, H, spine
