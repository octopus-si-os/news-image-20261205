"""The World Today — Saturday, 5 December 2026 editorial front-page renderer.

Pure Python standard-library deterministic image generator for the make.fun
`news-image-20261205` competition. Runs completely offline in python:3.13-slim
with zero external packages and writes a crisp 1024x1024 PNG to `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png` for local verification).
"""

import json
import os
import struct
import zlib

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

    # Masthead title (left)
    font.draw_text(
        canvas, 22, 46, EDITION["masthead"], 31.0,
        (252, 250, 246), weight=0.145, style="serif", tracking=0.055,
    )
    font.draw_text(
        canvas, 24, 62, EDITION["subline"], 9.5,
        (194, 204, 218), weight=0.115, tracking=0.06,
    )

    # Right edition callout badge inside masthead
    bx0, by0, bx1, by1 = 790, 17, 1002, 57
    canvas.fill_rounded_rect(bx0, by0, bx1, by1, 4.0, (28, 42, 60))
    canvas.stroke_rounded_rect(bx0, by0, bx1, by1, 4.0, GOLD, thickness=1.0, alpha=0.85)
    font.draw_text(
        canvas, (bx0 + bx1) * 0.5, by0 + 18, "GLOBAL FRONT PAGE", 10.0,
        GOLD, weight=0.14, tracking=0.07, align="center",
    )
    font.draw_text(
        canvas, (bx0 + bx1) * 0.5, by0 + 33, EDITION["footer_right"], 9.2,
        (232, 236, 242), weight=0.12, tracking=0.04, align="center",
    )

    # Prominent full-width crimson date banner (clearly legible even at 300px!)
    canvas.fill_vgradient_rect(0, 72, WIDTH, 110, (190, 36, 44), (164, 28, 36))
    canvas.fill_rect(0, 109, WIDTH, 111, (118, 20, 26))

    # Flanking horizontal rules around date banner text
    date_text = EDITION["date_banner"]
    dw = font.measure_text(date_text, 22.0, tracking=0.07)
    cx = WIDTH * 0.5
    canvas.fill_rect(24, 90, cx - dw * 0.5 - 20, 92, (242, 186, 188), alpha=0.65)
    canvas.fill_rect(cx + dw * 0.5 + 20, 90, WIDTH - 24, 92, (242, 186, 188), alpha=0.65)

    font.draw_text(
        canvas, cx, 99.5, date_text, 22.0,
        (255, 255, 255), weight=0.155, style="sans", tracking=0.07, align="center",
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
        canvas, tx0, y0 + 30, tw, story["headline"], 14.6,
        HEADLINE_INK, weight=0.145, style="serif", line_height=1.24, tracking=0.025,
        max_lines=2, clip=clip,
    )

    # Deck copy
    font.draw_wrapped(
        canvas, tx0, next_y + 4, tw, story["deck"], 10.0,
        BODY_INK, weight=0.11, style="sans", line_height=1.34, tracking=0.02,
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
    draw_feature_scene(canvas, font, story["scene"], x0 + 10, y0 + 34, x1 - 10, y0 + 150)

    # Text block below illustration
    tx0 = x0 + 12
    tw = (x1 - 12) - tx0
    clip = (x0 + 6, y0 + 152, x1 - 6, y1 - 4)

    next_y = font.draw_wrapped(
        canvas, tx0, y0 + 158, tw, story["headline"], 15.2,
        HEADLINE_INK, weight=0.145, style="serif", line_height=1.24, tracking=0.025,
        max_lines=2, clip=clip,
    )

    font.draw_wrapped(
        canvas, tx0, next_y + 5, tw, story["deck"], 10.4,
        BODY_INK, weight=0.11, style="sans", line_height=1.36, tracking=0.02,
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
    draw_breadth_vignette(canvas, font, story["icon"], x0 + 10, y0 + 30, x1 - 10, y0 + 88)

    # Headline & deck
    tx0 = x0 + 10
    tw = (x1 - 10) - tx0
    clip = (x0 + 6, y0 + 90, x1 - 6, y1 - 4)

    next_y = font.draw_wrapped(
        canvas, tx0, y0 + 95, tw, story["headline"], 13.0,
        HEADLINE_INK, weight=0.145, style="serif", line_height=1.24, tracking=0.02,
        max_lines=2, clip=clip,
    )

    font.draw_wrapped(
        canvas, tx0, next_y + 4, tw, story["deck"], 9.6,
        BODY_INK, weight=0.11, style="sans", line_height=1.34, tracking=0.018,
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
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    canvas, png_bytes = render_poster()
    verify_png_integrity(png_bytes)

    with open(out_path, "wb") as f:
        f.write(png_bytes)

    qa_bbox_path = os.environ.get("MAKEFUN_QA_BBOX_OUT")
    if qa_bbox_path:
        with open(qa_bbox_path, "w", encoding="utf-8") as f:
            json.dump({"width": WIDTH, "height": HEIGHT, "bboxes": canvas.bboxes}, f, indent=2)


if __name__ == "__main__":
    main()
