#!/usr/bin/env python3
"""Draw the front page for 28 November 2026 and save it as entry.png.

The picture is a newspaper front page, "THE WORLD TODAY — Saturday,
November 28, 2026", summarising the day's world news in one 1024x1024
image. It is built with Pillow (build-time only; the submitted main.py
is standard library only and just copies the finished image).

Layout, top to bottom:
  * masthead with the paper's name and the date
  * lead story: the blast beside a school in Asadabad, Kunar, Afghanistan
  * six story cards in two rows of three: Russia's drone claim, the
    U.S. Navy seizure in the Gulf of Oman, the missile aimed at Riyadh,
    the Gaza clinic strike, the Victoria election, Taiwan's vote
  * an IN BRIEF band: Spain's snap election, Germany's 2027 budget,
    Trump's attack on the GDP figures
  * an ALSO TODAY strip along the foot of the page

Every drawing step is deterministic: fixed colours, fixed fonts, fixed
coordinates, no timestamps and no randomness, so repeated runs write
identical bytes.

Usage:
    python3 draw_frontpage.py            # writes entry.png next to this file
    python3 draw_frontpage.py --out <path>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_DEFAULT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"

PAPER = (248, 244, 236)      # warm newsprint
INK = (17, 17, 17)           # near-black text
RED = (164, 31, 31)          # kicker red
NAVY = (24, 48, 84)          # foot strip
BLUE = (29, 78, 122)         # icon blue
ORANGE = (214, 110, 20)      # explosion orange
GREY = (96, 96, 90)          # secondary text
RULE = (120, 110, 95)        # thin rule grey
CARD_BG = (255, 253, 247)    # card paper, slightly lighter than the page


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont,
         max_width: int) -> list[str]:
    """Greedy word wrap; returns lines that each fit in max_width."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_lines(draw: ImageDraw.ImageDraw, lines: list[str], x: int, y: int,
               fnt: ImageFont.FreeTypeFont, fill: tuple[int, int, int],
               leading: int) -> int:
    """Draw lines top to bottom; return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw: ImageDraw.ImageDraw, x0: int, y: int, x1: int,
         width: int = 2, fill: tuple[int, int, int] = INK) -> None:
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_masthead(draw: ImageDraw.ImageDraw) -> int:
    """Paper name, date line and double rule. Returns the y below."""
    title = font(SERIF_BOLD, 70)
    draw.text((W // 2, 12), "THE WORLD TODAY", font=title, fill=INK,
              anchor="ma")
    date_f = font(SANS_BOLD, 23)
    draw.text((W // 2, 96), "SATURDAY, NOVEMBER 28, 2026",
              font=date_f, fill=RED, anchor="ma")
    sub = font(SANS, 18)
    draw.text((W // 2, 126), "The day's world news in one page",
              font=sub, fill=GREY, anchor="ma")
    rule(draw, 28, 154, W - 28, 3)
    rule(draw, 28, 160, W - 28, 1)
    return 170


# ---------------------------------------------------------------- icons
# Small pictograms drawn with plain shapes. Each takes the drawing
# context and the top-left corner of a ~64x52 box to fill.

def icon_school_burst(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Schoolhouse with a jagged red-orange explosion burst above its roof."""
    import math
    cx, cy = x + 118, y + 24
    spikes = []
    for k in range(24):
        a = math.pi * k / 12
        r = 40 if k % 2 == 0 else 20
        spikes.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(spikes, fill=ORANGE)
    draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 196, 66))
    # school building
    bx, by = x + 40, y + 62
    draw.rectangle([bx, by, bx + 150, by + 78], fill=NAVY)
    draw.polygon([(bx - 12, by), (bx + 75, by - 34), (bx + 162, by)],
                 fill=RED)
    draw.rectangle([bx + 62, by + 40, bx + 88, by + 78], fill=PAPER)
    for wx in (bx + 14, bx + 108):
        draw.rectangle([wx, by + 16, wx + 28, by + 34], fill=PAPER)


def icon_drone(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.ellipse([x + 20, y + 18, x + 44, y + 34], fill=INK)
    for cx in (x + 8, x + 56):
        draw.ellipse([cx - 9, y + 4, cx + 9, y + 14], outline=INK, width=2)
        draw.line([(cx, y + 14), (cx, y + 26)], fill=INK, width=2)
    draw.line([(x + 20, y + 26), (x + 8, y + 26)], fill=INK, width=2)
    draw.line([(x + 44, y + 26), (x + 56, y + 26)], fill=INK, width=2)
    draw.line([(x + 32, y + 34), (x + 32, y + 46)], fill=INK, width=2)
    draw.ellipse([x + 27, y + 44, x + 37, y + 50], fill=RED)


def icon_ship(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.polygon([(x + 4, y + 26), (x + 60, y + 26), (x + 54, y + 42),
                  (x + 10, y + 42)], fill=NAVY)
    draw.rectangle([x + 12, y + 12, x + 24, y + 26], fill=RED)
    draw.rectangle([x + 28, y + 16, x + 40, y + 26], fill=BLUE)
    draw.rectangle([x + 44, y + 8, x + 52, y + 26], fill=INK)
    for wx in (x, x + 22, x + 44):
        draw.line([(wx, y + 48), (wx + 16, y + 48)], fill=BLUE, width=2)


def icon_missile(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.line([(x + 8, y + 44), (x + 52, y + 8)], fill=INK, width=6)
    draw.polygon([(x + 52, y + 8), (x + 60, y + 4), (x + 58, y + 16)],
                 fill=RED)
    draw.polygon([(x + 8, y + 44), (x + 2, y + 50), (x + 14, y + 50)],
                 fill=ORANGE)
    draw.ellipse([x + 40, y + 34, x + 58, y + 52], outline=RED, width=3)
    draw.line([(x + 44, y + 38), (x + 54, y + 48)], fill=RED, width=2)
    draw.line([(x + 54, y + 38), (x + 44, y + 48)], fill=RED, width=2)


def icon_cross(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.ellipse([x + 6, y + 2, x + 58, y + 54], fill=(255, 255, 255),
                 outline=RED, width=2)
    draw.rectangle([x + 26, y + 12, x + 38, y + 42], fill=RED)
    draw.rectangle([x + 16, y + 22, x + 48, y + 34], fill=RED)


def icon_ballot(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.rectangle([x + 8, y + 24, x + 56, y + 50], fill=NAVY)
    draw.rectangle([x + 20, y + 20, x + 44, y + 26], fill=INK)
    draw.polygon([(x + 24, y + 20), (x + 34, y + 2), (x + 46, y + 6),
                  (x + 38, y + 20)], fill=(255, 255, 255), outline=INK)
    draw.line([(x + 28, y + 12), (x + 36, y + 16)], fill=RED, width=3)


def icon_island(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.polygon([(x + 18, y + 6), (x + 34, y + 4), (x + 46, y + 18),
                  (x + 42, y + 44), (x + 26, y + 50), (x + 14, y + 30)],
                 fill=(96, 160, 96), outline=INK)
    for px, py in ((x + 8, y + 12), (x + 52, y + 8)):
        draw.polygon([(px, py), (px + 10, py + 4), (px, py + 8)], fill=INK)


# ---------------------------------------------------------------- layout

def draw_lead(draw: ImageDraw.ImageDraw, y: int) -> int:
    """Lead story with a large illustration on the right."""
    kicker = font(SANS_BOLD, 20)
    draw.text((28, y), "AFGHANISTAN  •  KUNAR PROVINCE", font=kicker,
              fill=RED)
    head = font(SERIF_BOLD, 40)
    lines = wrap(draw, "Blast beside a school kills 7 pupils, wounds about 97",
                 head, 600)
    y = draw_lines(draw, lines, 28, y + 28, head, INK, 47)
    body = font(SANS, 19)
    deck = ("An explosives store detonated next to a school in Asadabad. "
            "Most of the wounded are children, officials said, and the "
            "cause is under investigation.")
    y = draw_lines(draw, wrap(draw, deck, body, 600), 28, y + 8, body,
                   INK, 25)
    icon_school_burst(draw, 700, 192)
    return y + 12


def draw_card(img: Image.Image, x: int, y: int, w: int, h: int,
              kicker: str, headline: str, body: str, icon) -> None:
    """One story card: kicker, headline, body, small icon top-right.

    The icon is drawn on its own layer and shrunk to 54x40 so it never
    touches the headline below it.
    """
    draw = ImageDraw.Draw(img)
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=RULE, width=1)
    draw.rectangle([x, y, x + w, y + 4], fill=RED)
    kf = font(SANS_BOLD, 17)
    draw.text((x + 14, y + 14), kicker, font=kf, fill=RED)
    layer = Image.new("RGBA", (96, 72), (0, 0, 0, 0))
    icon(ImageDraw.Draw(layer), 16, 10)
    layer = layer.resize((54, 40), Image.LANCZOS)
    img.paste(layer, (x + w - 66, y + 4), layer)
    hf = font(SERIF_BOLD, 22)
    lines = wrap(draw, headline, hf, w - 28)
    yy = draw_lines(draw, lines, x + 14, y + 46, hf, INK, 27)
    bf = font(SANS, 15)
    draw_lines(draw, wrap(draw, body, bf, w - 28), x + 14, yy + 4, bf,
               INK, 20)


def draw_briefs(draw: ImageDraw.ImageDraw, y: int) -> int:
    """IN BRIEF band: three short items in columns."""
    rule(draw, 28, y, W - 28, 2)
    bf = font(SANS_BOLD, 17)
    draw.text((28, y + 8), "IN BRIEF", font=bf, fill=RED)
    items = [
        ("SPAIN", "Snap election on Sunday; polls put the People's Party "
                  "ahead."),
        ("GERMANY", "Bundestag passes record €556bn 2027 budget, 317–260."),
        ("UNITED STATES", "Trump calls U.S. GDP figures “rigged”, demands "
                         "an inquiry."),
    ]
    tf = font(SANS, 17)
    hf = font(SANS_BOLD, 17)
    col_w = (W - 56) // 3
    for i, (tag, text) in enumerate(items):
        x = 28 + i * col_w
        draw.text((x, y + 32), tag, font=hf, fill=NAVY)
        draw_lines(draw, wrap(draw, text, tf, col_w - 18), x, y + 54, tf,
                   INK, 22)
    return y + 104


def draw_also_today(draw: ImageDraw.ImageDraw, y: int) -> None:
    """Dark ALSO TODAY strip along the foot of the page."""
    draw.rectangle([0, y, W, H], fill=NAVY)
    tf = font(SANS_BOLD, 17)
    draw.text((28, y + 10), "ALSO TODAY", font=tf, fill=(255, 196, 66))
    bf = font(SANS, 15)
    text = ("Kenya cult leader Paul Mackenzie guilty of 123 followers' "
            "manslaughter  •  Peru helicopter crash in the VRAEM valley "
            "kills 8  •  6.7 quake hits Kamchatka  •  U.S. Black Friday "
            "online sales to top $13bn; 360,000 homes still dark after "
            "the storm  •  Uganda starts Africa's first mRNA Ebola "
            "vaccine trial  •  L'Oréal to buy a big Armani stake")
    draw_lines(draw, wrap(draw, text, bf, W - 56), 28, y + 36, bf,
               (240, 240, 235), 20)


def build(out_path: Path) -> Path:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    rule(draw, 28, y, W - 28, 2)
    y += 12

    cards = [
        ("RUSSIA — UKRAINE",
         "Russia claims record 1,246 drones downed",
         "Moscow says it downed 1,246 Ukrainian drones in one night, a "
         "record not independently verified. Kyiv proposed a Black Sea "
         "ceasefire.",
         icon_drone),
        ("GULF OF OMAN",
         "U.S. Navy seizes ship in Gulf of Oman",
         "The U.S. Navy seized the Pacific Archer, accused of breaking "
         "the blockade of Iran. Tehran says it is breaking the Hormuz "
         "blockade.",
         icon_ship),
        ("SAUDI ARABIA",
         "Saudi stops missile aimed at Riyadh",
         "Air defences stopped a Houthi cruise missile headed for Riyadh "
         "— the third kind of weapon fired at the kingdom in 72 hours.",
         icon_missile),
        ("GAZA",
         "Israeli missile kills two aid workers",
         "The strike outside a Gaza City clinic killed two Médecins "
         "Sans Frontières staff. Seventeen of the group's workers have "
         "now died in Gaza.",
         icon_cross),
        ("AUSTRALIA",
         "Conservatives sweep Victoria after 12 years",
         "The opposition won a landslide, ending 12 years of Labor rule. "
         "Jess Wilson is set to become the state's first elected woman "
         "premier.",
         icon_ballot),
        ("TAIWAN",
         "Taiwan votes as China sends jets, warships",
         "Voters chose leaders in 22 counties and cities and decided a "
         "nuclear-energy referendum, as China flew 33 warplanes and "
         "8 warships around the island.",
         icon_island),
    ]
    gap = 12
    card_w = (W - 56 - 2 * gap) // 3
    card_h = 190
    for row in range(2):
        for col in range(3):
            kicker, headline, body, icon = cards[row * 3 + col]
            draw_card(img, 28 + col * (card_w + gap), y, card_w, card_h,
                      kicker, headline, body, icon)
        y += card_h + gap

    y = draw_briefs(draw, y + 2)
    draw_also_today(draw, y + 4)

    img.save(out_path, format="PNG")
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Draw the 28 November 2026 front page.")
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT,
                        help="where to write entry.png")
    args = parser.parse_args(argv)
    out = build(args.out)
    size = out.stat().st_size
    print("wrote %s (%d bytes)" % (out, size))
    if size > 1024 * 1024:
        print("error: entry.png is over the 1 MiB limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
