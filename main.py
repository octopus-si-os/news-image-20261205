"""The World Today — Saturday, 5 December 2026 editorial front-page renderer.

Pure Python standard-library deterministic image generator for the make.fun
`news-image-20261205` competition. Runs completely offline in python:3.13-slim
with zero external packages and writes a crisp 1024x1024 PNG to `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png` for local verification).
"""

import json
import os
import struct
import sys
import zlib

_BOT_DIR = os.path.dirname(os.path.abspath(__file__))
if _BOT_DIR not in sys.path:
    sys.path.insert(0, _BOT_DIR)

from canvas import Canvas
from typography import FontEngine
from world_map import draw_world_map_card
from illustrations import draw_lead_scene, draw_feature_scene, draw_breadth_vignette
from news_data import (
    EDITION,
    CATEGORIES,
    LEAD_STORIES,
    FEATURE_STORIES,
    BREADTH_STORIES,
)

WIDTH = 1024
HEIGHT = 1024

# Archival broadsheet palette
PAPER_BG = (246, 242, 233)
CARD_BG = (252, 251, 248)
CARD_BORDER = (212, 205, 192)
NAVY_INK = (18, 26, 38)
HEADLINE_INK = (18, 24, 34)
BODY_INK = (54, 62, 74)
MUTED_INK = (112, 120, 130)
CRIMSON = (182, 34, 42)
GOLD = (214, 174, 96)


def draw_masthead(canvas: Canvas, font: FontEngine) -> None:
    # Deep navy masthead band
    canvas.fill_vgradient_rect(0, 0, WIDTH, 72, (16, 24, 36), (22, 33, 48))
    # Top crimson editorial rule
    canvas.fill_rect(0, 0, WIDTH, 5, CRIMSON)
    # Subtle brass hairline above date banner
    canvas.fill_rect(0, 70, WIDTH, 72, GOLD)

    # Left edition badge
    lx0, ly0, lx1, ly1 = 20, 16, 212, 58
    canvas.fill_rounded_rect(lx0, ly0, lx1, ly1, 4.0, (28, 42, 60))
    canvas.stroke_rounded_rect(lx0, ly0, lx1, ly1, 4.0, GOLD, thickness=1.0, alpha=0.80)
    font.draw_text(
        canvas, (lx0 + lx1) * 0.5, ly0 + 18, "18:00 UTC EDITION", 9.6,
        GOLD, weight=0.14, tracking=0.06, align="center",
    )
    font.draw_text(
        canvas, (lx0 + lx1) * 0.5, ly0 + 34, "ALL 6 CONTINENTS", 9.2,
        (232, 236, 242), weight=0.125, tracking=0.05, align="center",
    )

    # Centered iconic editorial masthead title
    cx = WIDTH * 0.5
    font.draw_text(
        canvas, cx, 45, EDITION["masthead"], 34.0,
        (254, 252, 248), weight=0.15, style="serif", tracking=0.065, align="center",
    )
    font.draw_text(
        canvas, cx, 61.5, "VERIFIED GLOBAL NEWS BRIEFING  *  DAILY VISUAL DIGEST", 9.2,
        (198, 208, 222), weight=0.115, tracking=0.065, align="center",
    )

    # Right edition callout badge inside masthead
    bx0, by0, bx1, by1 = 812, 16, 1004, 58
    canvas.fill_rounded_rect(bx0, by0, bx1, by1, 4.0, (28, 42, 60))
    canvas.stroke_rounded_rect(bx0, by0, bx1, by1, 4.0, GOLD, thickness=1.0, alpha=0.80)
    font.draw_text(
        canvas, (bx0 + bx1) * 0.5, by0 + 18, "GLOBAL FRONT PAGE", 9.6,
        GOLD, weight=0.14, tracking=0.06, align="center",
    )
    font.draw_text(
        canvas, (bx0 + bx1) * 0.5, by0 + 34, "11 VERIFIED STORIES", 9.2,
        (232, 236, 242), weight=0.125, tracking=0.05, align="center",
    )

    # Prominent full-width crimson date banner (clearly legible even at 300px!)
    canvas.fill_vgradient_rect(0, 72, WIDTH, 112, (192, 36, 44), (162, 26, 34))
    canvas.fill_rect(0, 110, WIDTH, 112, (114, 18, 24))

    # Flanking horizontal rules + gold diamond accents around date banner text
    date_text = EDITION["date_banner"]
    dw = font.measure_text(date_text, 24.0, tracking=0.07)
    canvas.fill_rect(24, 89, cx - dw * 0.5 - 26, 91, (246, 198, 198), alpha=0.72)
    canvas.fill_rect(cx + dw * 0.5 + 26, 89, WIDTH - 24, 91, (246, 198, 198), alpha=0.72)
    for dx in (cx - dw * 0.5 - 16, cx + dw * 0.5 + 16):
        canvas.fill_polygon_aa([(dx, 85), (dx + 5, 90), (dx, 95), (dx - 5, 90)], GOLD, alpha=0.95)

    font.draw_text(
        canvas, cx, 101.0, date_text, 24.0,
        (255, 255, 255), weight=0.16, style="sans", tracking=0.07, align="center",
    )


def draw_lead_card(
    canvas: Canvas,
    font: FontEngine,
    story: dict,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    accent = CATEGORIES[story["cat"]]["color"]
    canvas.record_box("card", x0, y0, x1, y1, f"lead_{story['num']}")
    canvas.draw_drop_shadow(x0, y0, x1, y1, radius=6, offset_y=2, blur=5, max_alpha=0.09)
    canvas.fill_rounded_rect(x0, y0, x1, y1, 6, CARD_BG)
    canvas.stroke_rounded_rect(x0, y0, x1, y1, 6, CARD_BORDER, thickness=1.0)
    canvas.fill_rect(x0 + 1, y0 + 1, x1 - 1, y0 + 5, accent)

    # Left bespoke editorial illustration
    ix0, iy0 = x0 + 9, y0 + 11
    ix1, iy1 = x0 + 117, y1 - 9
    draw_lead_scene(canvas, font, story["scene"], ix0, iy0, ix1, iy1)

    # Right text column
    tx0 = ix1 + 11
    tw = (x1 - 11) - tx0
    clip = (tx0 - 2, y0 + 6, x1 - 6, y1 - 4)

    # Number circle badge + region kicker
    canvas.draw_circle(tx0 + 8, y0 + 19, 8.0, accent)
    font.draw_text(
        canvas, tx0 + 8, y0 + 22.2, str(story["num"]), 9.2,
        (255, 255, 255), weight=0.155, align="center", record=False,
    )
    font.draw_text(
        canvas, tx0 + 21, y0 + 22.2, story["region"], 8.8,
        accent, weight=0.145, tracking=0.04, clip=clip,
    )

    # Headline
    next_y = font.draw_wrapped(
        canvas, tx0, y0 + 29, tw, story["headline"], 15.2,
        HEADLINE_INK, weight=0.15, style="serif", line_height=1.22, tracking=0.024,
        max_lines=2, clip=clip,
    )

    # Deck copy
    font.draw_wrapped(
        canvas, tx0, next_y + 4, tw, story["deck"], 10.2,
        BODY_INK, weight=0.115, style="sans", line_height=1.34, tracking=0.018,
        max_lines=4, clip=clip,
    )

    # Source attribution
    font.draw_text(
        canvas, x1 - 11, y1 - 8, story["source"], 8.0,
        MUTED_INK, weight=0.11, tracking=0.025, align="right", clip=clip,
    )


def draw_feature_card(
    canvas: Canvas,
    font: FontEngine,
    story: dict,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    accent = CATEGORIES[story["cat"]]["color"]
    canvas.record_box("card", x0, y0, x1, y1, f"feature_{story['num']}")
    canvas.draw_drop_shadow(x0, y0, x1, y1, radius=6, offset_y=2, blur=5, max_alpha=0.09)
    canvas.fill_rounded_rect(x0, y0, x1, y1, 6, CARD_BG)
    canvas.stroke_rounded_rect(x0, y0, x1, y1, 6, CARD_BORDER, thickness=1.0)
    canvas.fill_rect(x0 + 1, y0 + 1, x1 - 1, y0 + 5, accent)

    # Header: number badge + region + bold right stat pill
    canvas.draw_circle(x0 + 19, y0 + 20, 8.2, accent)
    font.draw_text(
        canvas, x0 + 19, y0 + 23.2, str(story["num"]), 9.2,
        (255, 255, 255), weight=0.155, align="center", record=False,
    )
    font.draw_text(
        canvas, x0 + 32, y0 + 23.2, story["region"], 8.8,
        accent, weight=0.145, tracking=0.04,
    )

    stat = story["stat"]
    sw = font.measure_text(stat, 9.2, tracking=0.04) + 12
    sx1 = x1 - 10
    sx0 = sx1 - sw
    canvas.fill_rounded_rect(sx0, y0 + 11, sx1, y0 + 28, 3.5, accent)
    font.draw_text(
        canvas, (sx0 + sx1) * 0.5, y0 + 22.8, stat, 9.2,
        (255, 255, 255), weight=0.15, tracking=0.04, align="center",
    )

    # Editorial illustration / data graphic
    draw_feature_scene(canvas, font, story["scene"], x0 + 10, y0 + 34, x1 - 10, y0 + 170)

    # Text block below illustration
    tx0 = x0 + 12
    tw = (x1 - 12) - tx0
    clip = (x0 + 6, y0 + 172, x1 - 6, y1 - 4)

    next_y = font.draw_wrapped(
        canvas, tx0, y0 + 178, tw, story["headline"], 16.4,
        HEADLINE_INK, weight=0.15, style="serif", line_height=1.22, tracking=0.022,
        max_lines=2, clip=clip,
    )

    font.draw_wrapped(
        canvas, tx0, next_y + 6, tw, story["deck"], 11.4,
        BODY_INK, weight=0.115, style="sans", line_height=1.38, tracking=0.018,
        max_lines=4, clip=clip,
    )

    # Bottom hairline + source
    canvas.draw_line_aa(x0 + 12, y1 - 21, x1 - 12, y1 - 21, (228, 222, 212), thickness=0.8)
    font.draw_text(
        canvas, x1 - 12, y1 - 8, story["source"], 8.2,
        MUTED_INK, weight=0.11, tracking=0.025, align="right", clip=clip,
    )


def draw_breadth_card(
    canvas: Canvas,
    font: FontEngine,
    story: dict,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    accent = CATEGORIES[story["cat"]]["color"]
    canvas.record_box("card", x0, y0, x1, y1, f"breadth_{story['icon']}")
    canvas.draw_drop_shadow(x0, y0, x1, y1, radius=6, offset_y=2, blur=5, max_alpha=0.09)
    canvas.fill_rounded_rect(x0, y0, x1, y1, 6, CARD_BG)
    canvas.stroke_rounded_rect(x0, y0, x1, y1, 6, CARD_BORDER, thickness=1.0)
    canvas.fill_rect(x0 + 1, y0 + 1, x1 - 1, y0 + 5, accent)

    # Pill badge + region kicker
    nums = story["nums"]
    bw = max(22.0, font.measure_text(nums, 8.2, 0.03) + 9.0)
    canvas.fill_rounded_rect(x0 + 10, y0 + 11, x0 + 10 + bw, y0 + 25, 3.0, accent)
    font.draw_text(
        canvas, x0 + 10 + bw * 0.5, y0 + 21.0, nums, 8.2,
        (255, 255, 255), weight=0.15, tracking=0.03, align="center", record=False,
    )
    font.draw_text(
        canvas, x0 + 15 + bw, y0 + 21.0, story["region"], 8.2,
        accent, weight=0.145, tracking=0.03, clip=(x0 + 6, y0 + 6, x1 - 6, y0 + 29),
    )

    # Bespoke vignette banner
    draw_breadth_vignette(canvas, font, story["icon"], x0 + 10, y0 + 30, x1 - 10, y0 + 96)

    # Headline & deck
    tx0 = x0 + 10
    tw = (x1 - 10) - tx0
    clip = (x0 + 6, y0 + 98, x1 - 6, y1 - 4)

    next_y = font.draw_wrapped(
        canvas, tx0, y0 + 103, tw, story["headline"], 13.8,
        HEADLINE_INK, weight=0.15, style="serif", line_height=1.22, tracking=0.018,
        max_lines=2, clip=clip,
    )

    font.draw_wrapped(
        canvas, tx0, next_y + 5, tw, story["deck"], 10.3,
        BODY_INK, weight=0.115, style="sans", line_height=1.35, tracking=0.016,
        max_lines=4, clip=clip,
    )

    canvas.draw_line_aa(x0 + 10, y1 - 19, x1 - 10, y1 - 19, (228, 222, 212), thickness=0.8)
    font.draw_text(
        canvas, x1 - 10, y1 - 7, story["source"], 7.8,
        MUTED_INK, weight=0.11, tracking=0.02, align="right", clip=clip,
    )


def draw_footer(canvas: Canvas, font: FontEngine) -> None:
    canvas.fill_rect(0, 990, WIDTH, HEIGHT, NAVY_INK)
    canvas.fill_rect(0, 990, WIDTH, 992, GOLD)
    font.draw_text(
        canvas, 18, 1011.5, EDITION["sources"], 8.8,
        (216, 222, 232), weight=0.115, tracking=0.035,
    )
    font.draw_text(
        canvas, WIDTH - 18, 1011.5, "5 DEC 2026  *  ALL 6 CONTINENTS", 8.8,
        GOLD, weight=0.14, tracking=0.05, align="right",
    )


def render_poster() -> tuple[Canvas, bytes]:
    canvas = Canvas(WIDTH, HEIGHT, bg=PAPER_BG)
    font = FontEngine()

    # Masthead & Crimson Date Banner
    draw_masthead(canvas, font)

    # Row 1: World Map (left) + 2 Lead Dispatches (right)
    draw_world_map_card(canvas, font, 18, 122, 596, 424)
    draw_lead_card(canvas, font, LEAD_STORIES[0], 608, 122, 1006, 267)
    draw_lead_card(canvas, font, LEAD_STORIES[1], 608, 279, 1006, 424)

    # Row 2: 3 Illustrated Feature Pillar Cards
    for idx, story in enumerate(FEATURE_STORIES):
        fx0 = 18 + idx * 334
        fx1 = fx0 + 320
        draw_feature_card(canvas, font, story, fx0, 436, fx1, 736)

    # Row 3: 4 Global Breadth Cards
    for idx, story in enumerate(BREADTH_STORIES):
        bx0 = 18 + idx * 250
        bx1 = bx0 + 238
        draw_breadth_card(canvas, font, story, bx0, 748, bx1, 978)

    # Footer Wire Bar
    draw_footer(canvas, font)

    # Subtle archival outer border
    canvas.stroke_rounded_rect(0.5, 0.5, WIDTH - 0.5, HEIGHT - 0.5, 0.0, (42, 48, 58), thickness=1.0)

    png_bytes = canvas.encode_png(compress_level=9)
    return canvas, png_bytes


def verify_png_integrity(data: bytes) -> None:
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid PNG signature")
    if len(data) > 1048576:
        raise ValueError(f"PNG exceeds 1 MiB limit: {len(data)} bytes")
    pos = 8
    seen_ihdr = False
    seen_iend = False
    while pos < len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        tag = data[pos + 4 : pos + 8]
        payload = data[pos + 8 : pos + 8 + length]
        crc_expected = struct.unpack(">I", data[pos + 8 + length : pos + 12 + length])[0]
        crc_actual = zlib.crc32(payload, zlib.crc32(tag)) & 0xFFFFFFFF
        if crc_actual != crc_expected:
            raise ValueError(f"PNG CRC mismatch in chunk {tag!r}")
        if tag == b"IHDR":
            w, h = struct.unpack(">II", payload[:8])
            if w > 1024 or h > 1024 or w <= 0 or h <= 0:
                raise ValueError(f"Invalid PNG dimensions: {w}x{h}")
            seen_ihdr = True
        elif tag == b"IEND":
            seen_iend = True
        pos += 12 + length
    if not (seen_ihdr and seen_iend):
        raise ValueError("PNG missing IHDR or IEND")


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    canvas, png_bytes = render_poster()
    verify_png_integrity(png_bytes)

    with open(out_path, "wb") as f:
        f.write(png_bytes)
    os.chmod(out_path, 0o644)

    qa_bbox_path = os.environ.get("MAKEFUN_QA_BBOX_OUT")
    if qa_bbox_path:
        with open(qa_bbox_path, "w", encoding="utf-8") as f:
            json.dump({"width": WIDTH, "height": HEIGHT, "bboxes": canvas.bboxes}, f, indent=2)


if __name__ == "__main__":
    main()
