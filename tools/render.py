#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page (1024x1024 PNG).

Drawn entirely with PIL primitives and DejaVu fonts. Reproducible:
same input, same bytes (no timestamps, no randomness).
"""
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent  # repository root

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (185, 28, 28)
BLUE = (30, 64, 110)
GREY = (90, 86, 78)
CARD = (255, 253, 247)
RULE = (200, 192, 175)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, leading=None):
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 34  # side margin

    # ---- Masthead: black bar, title + date -------------------------------
    d.rectangle([0, 0, W, 120], fill=(15, 15, 15))
    d.text((W // 2, 14), "THE WORLD IN ONE PICTURE",
           font=font(SERIF_B, 46), fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, 70), "THURSDAY, 3 DECEMBER 2026",
           font=font(SANS_B, 30), fill=(235, 90, 70), anchor="ma")
    d.rectangle([0, 120, W, 126], fill=RED)

    # ---- Lead story -------------------------------------------------------
    ly, lh = 138, 200
    d.rectangle([mx, ly, W - mx, ly + lh], fill=CARD, outline=RULE, width=2)
    d.rectangle([mx, ly, mx + 8, ly + lh], fill=RED)
    tx = mx + 24
    d.text((tx, ly + 12), "STRAIT OF HORMUZ  ·  LEAD STORY",
           font=font(SANS_B, 17), fill=RED)
    d.text((W - mx - 14, ly + 12), "REUTERS",
           font=font(SANS_B, 14), fill=GREY, anchor="ra")
    y = draw_wrapped(d, tx, ly + 38,
                     "Tanker explodes after hitting\nsea mine leaving the Strait",
                     font(SERIF_B, 33), 620, INK, leading=40)
    draw_wrapped(d, tx, y + 6,
                 "The tanker caught fire after striking a mine as it left "
                 "the Strait. Iran's Revolutionary Guard navy said it "
                 "took an unauthorised southern route under US military "
                 "aircraft protection.",
                 font(SERIF, 17), 620, (50, 50, 50), leading=23)

    # Geometric illustration: globe over waves, right of lead text
    cx, cy, r = 872, ly + 86, 62
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE,
              outline=(15, 15, 15), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=2)
    d.arc([cx - r, cy - r, cx + r, cy + r], 250, 290, fill=(255, 255, 255), width=3)
    d.line([cx - 18, cy - r + 8, cx - 18, cy + r - 8], fill=(255, 255, 255), width=2)
    d.line([cx + 18, cy - r + 8, cx + 18, cy + r - 8], fill=(255, 255, 255), width=2)
    d.ellipse([cx - 46, cy - 10, cx + 46, cy + 10], outline=(255, 255, 255), width=2)
    for yy in (cy + r + 16, cy + r + 28):
        d.arc([cx - 58, yy - 10, cx + 58, yy + 10], 200, 340,
              fill=BLUE, width=4)

    # ---- Story grid: 2 columns x 3 rows ----------------------------------
    stories = [
        ("KYIV", "Russian strike kills 4 at Kyiv shopping centre",
         "A strike hit the Oasis centre in Kyiv's Obolon district; "
         "25 were killed across Ukraine. Germany summoned Russia's "
         "ambassador after its Kyiv embassy was damaged.",
         "AP / REUTERS"),
        ("NEPAL", "Nearly 4,000 flood missing declared dead",
         "People missing since August's floods were declared legally "
         "dead, taking the flood death toll to 5,366.",
         "AP"),
        ("ISRAEL", "PM-elect Eisenkot back on track to challenge Netanyahu",
         "Gadi Eisenkot is back on track in his bid to unseat Benjamin "
         "Netanyahu after allied lawmakers broke with their leader over "
         "a coalition depending on Arab parties.",
         ""),
        ("UNITED STATES", "Huang to testify; Senate passes Epstein files bill",
         "Nvidia chief Jensen Huang is due to testify before the Senate "
         "Banking Committee on China. The Senate passed a bill to release "
         "the remaining Epstein files.",
         ""),
        ("RIYADH", "Missile debris hits Riyadh office tower",
         "Debris from an intercepted Houthi missile hit an office tower "
         "in Riyadh, injuring 4 people.",
         "AL JAZEERA"),
        ("EUROPE", "Denmark and France sign nuclear-deterrence pact",
         "Denmark's PM Mette Frederiksen meets France's Emmanuel Macron "
         "to sign a declaration on nuclear-deterrence cooperation.",
         ""),
    ]
    gx, gy = mx, 350
    cw = (W - 2 * mx - 16) // 2
    ch, gap = 158, 12
    for i, (kicker, head, body, src) in enumerate(stories):
        x = gx + (i % 2) * (cw + gap)
        y0 = gy + (i // 2) * (ch + gap)
        d.rectangle([x, y0, x + cw, y0 + ch], fill=CARD, outline=RULE, width=2)
        d.rectangle([x, y0, x + cw, y0 + 5], fill=RED)
        d.text((x + 14, y0 + 12), kicker, font=font(SANS_B, 15), fill=RED)
        if src:
            d.text((x + cw - 14, y0 + 13), src, font=font(SANS_B, 12),
                   fill=GREY, anchor="ra")
        y = draw_wrapped(d, x + 14, y0 + 34, head, font(SERIF_B, 21),
                         cw - 28, INK, leading=25)
        draw_wrapped(d, x + 14, y + 4, body, font(SERIF, 14),
                     cw - 28, (50, 50, 50), leading=18)

    # ---- Bottom strip: ALSO TODAY -----------------------------------------
    by = gy + 3 * ch + 2 * gap + 14  # 886
    d.text((mx, by), "ALSO TODAY", font=font(SANS_B, 17), fill=RED)
    d.line([mx + 130, by + 10, W - mx, by + 10], fill=RULE, width=2)
    items = [
        ("NOBEL PRIZE", "Peace Prize committee head Jørgen Watne Frydnes "
         "removed by Norway's governing Labour Party."),
        ("GAZA", "Winter storms flood Gaza shelters; more than 20,000 "
         "tents damaged or flooded."),
        ("MUSIC", "Spotify Wrapped names Bad Bunny most-streamed artist "
         "for a record fifth time."),
    ]
    colw = (W - 2 * mx - 2 * 20) // 3
    for i, (kick, txt) in enumerate(items):
        x = mx + i * (colw + 20)
        y = by + 30
        d.text((x, y), kick, font=font(SANS_B, 14), fill=RED)
        draw_wrapped(d, x, y + 22, txt, font(SERIF, 14), colw,
                     (50, 50, 50), leading=18)

    # ---- Footer ------------------------------------------------------------
    fy = H - 34
    d.line([mx, fy - 10, W - mx, fy - 10], fill=RULE, width=2)
    d.text((W // 2, fy), "Sources: Reuters, AP, CNBC, Al Jazeera  ·  "
           "All events reported on Thursday 3 December 2026",
           font=font(SANS, 15), fill=GREY, anchor="ma")

    img.save(ROOT / "entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
