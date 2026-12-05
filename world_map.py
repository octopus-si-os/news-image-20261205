"""Pure Python stdlib editorial vector world map with locator pins and callouts.

Uses simplified Natural-Earth-proportioned continental and major-island polygons
projected onto an equirectangular frame with subtle lat/lon graticule, coastal
shadowing, numbered category pins, and non-overlapping pill callout labels.
"""

from canvas import Canvas
from typography import FontEngine
from news_data import CATEGORIES, MAP_PINS

# Simplified geographic outlines in (longitude, latitude) degrees
LANDMASSES: list[list[tuple[float, float]]] = [
    # North & Central America
    [
        (-166, 65), (-158, 70), (-141, 70), (-126, 70), (-110, 69), (-95, 68),
        (-82, 63), (-78, 54), (-66, 59), (-56, 52), (-60, 46), (-67, 45),
        (-70, 42), (-75, 38), (-81, 31), (-80, 25), (-82, 26), (-84, 30),
        (-90, 29), (-97, 26), (-97, 20), (-90, 21), (-87, 21), (-88, 16),
        (-83, 15), (-83, 10), (-78, 8), (-80, 7), (-85, 10), (-92, 14),
        (-105, 19), (-110, 24), (-114, 31), (-117, 32), (-122, 37), (-124, 42),
        (-124, 48), (-131, 54), (-139, 59), (-151, 60), (-162, 55), (-166, 60),
    ],
    # Greenland
    [
        (-52, 60), (-42, 60), (-34, 68), (-20, 74), (-22, 81), (-44, 82),
        (-60, 78), (-56, 70),
    ],
    # Cuba & Hispaniola (stylized visible islands)
    [(-85, 22), (-79, 23), (-74, 20), (-78, 20), (-84, 21)],
    [(-74, 19.5), (-68.5, 19), (-69, 18), (-74, 18)],
    # South America
    [
        (-78, 9), (-72, 11), (-62, 10), (-51, 2), (-44, -2), (-35, -6),
        (-38, -14), (-41, -22), (-48, -26), (-54, -34), (-62, -39), (-66, -46),
        (-68, -54), (-73, -53), (-75, -45), (-72, -35), (-71, -20), (-77, -12),
        (-81, -5), (-79, 2),
    ],
    # Great Britain & Ireland
    [(-6, 50), (-2, 50.5), (1.5, 52.5), (-1.5, 55.5), (-3, 58.5), (-6, 57), (-5, 53)],
    [(-10, 51.5), (-6, 52), (-6, 55), (-9.5, 54.5)],
    # Iceland
    [(-24, 64), (-14, 64.5), (-15, 66.5), (-23, 66)],
    # Eurasia (Europe + Middle East + Asia)
    [
        (-9, 37), (-9, 43), (-2, 43.5), (-4, 48), (2, 51), (8, 54), (10, 57),
        (6, 61), (12, 66), (20, 70), (30, 70), (42, 67), (58, 69), (74, 72),
        (100, 74), (128, 72), (156, 70), (176, 66), (168, 60), (156, 52),
        (141, 54), (136, 44), (129, 40), (129, 35), (126, 35), (125, 40),
        (120, 40), (122, 37), (120, 31), (121, 25), (115, 22), (109, 20),
        (109, 12), (105, 9), (100, 13), (103, 2), (101, 4), (98, 16),
        (92, 21), (88, 22), (80, 14), (77, 8), (73, 19), (68, 23), (62, 25),
        (56, 26), (51, 29), (48, 30), (50, 26), (59, 22), (53, 16), (44, 13),
        (39, 21), (34, 29), (35, 34), (36, 37), (27, 37), (26, 41), (22, 37),
        (19, 40), (14, 45), (18, 40), (16, 38), (12, 42), (9, 44), (3, 43),
        (-1, 38), (-6, 36),
    ],
    # Africa
    [
        (-6, 35.8), (10, 37), (15, 32), (25, 32), (32.5, 31), (35, 25),
        (43, 12), (51, 11.5), (47, 4), (40, -5), (40, -15), (35, -24),
        (28, -33), (18.5, -34.5), (15, -26), (12, -16), (12, -6), (9, 4),
        (3, 6), (-8, 5), (-16, 11), (-17.5, 15), (-16, 21), (-10, 30),
    ],
    # Madagascar
    [(49, -12), (50, -17), (47, -25), (44, -25), (44, -18), (47, -14)],
    # Sri Lanka
    [(80, 9.5), (81.8, 7.5), (80.5, 6), (79.8, 7.8)],
    # Taiwan
    [(120.2, 22), (121.8, 25), (121.4, 22.5)],
    # Japan (Honshu + Hokkaido + Kyushu)
    [(130, 31), (131, 34), (136, 34), (140, 36), (141, 41), (139, 40), (135, 35.5), (130, 33.5)],
    [(140, 42), (145, 43), (144, 45), (141, 45)],
    # Philippines
    [(120, 14), (122, 18), (126, 8), (123, 7), (121, 12)],
    # Indonesia (Sumatra, Java, Borneo, Sulawesi, New Guinea)
    [(95, 5), (99, 3), (106, -6), (104, -6), (97, 1)],
    [(106, -6.5), (114, -8), (114, -8.8), (106, -7.2)],
    [(109, 1), (118, 6), (118, -3), (111, -3)],
    [(131, -2), (141, -3), (150, -10), (147, -10), (138, -8), (132, -4)],
    # Australia & Tasmania
    [
        (114, -22), (122, -17), (130, -12), (136, -12), (142, -11), (146, -18),
        (153, -27), (150, -37), (141, -38), (135, -35), (128, -32), (115, -34),
        (113, -27),
    ],
    [(145, -41), (148, -41), (147, -43.5), (145, -43)],
    # New Zealand
    [(173, -35), (178, -38), (175, -41), (173, -39)],
    [(173, -41), (167, -46), (169, -46.5), (174, -42)],
]

LON_MIN, LON_MAX = -168.0, 178.0
LAT_MIN, LAT_MAX = -56.0, 76.0


def project(lon: float, lat: float, x0: float, y0: float, w: float, h: float) -> tuple[float, float]:
    px = x0 + (lon - LON_MIN) / (LON_MAX - LON_MIN) * w
    py = y0 + (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * h
    return (px, py)


def draw_world_map_card(
    canvas: Canvas,
    font: FontEngine,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    # Card base & soft drop shadow
    canvas.draw_drop_shadow(x0, y0, x1, y1, radius=6, offset_y=2, blur=5, max_alpha=0.09)
    canvas.fill_rounded_rect(x0, y0, x1, y1, 6, (252, 251, 248))
    canvas.stroke_rounded_rect(x0, y0, x1, y1, 6, (212, 205, 192), thickness=1.0)
    canvas.fill_rect(x0 + 1, y0 + 1, x1 - 1, y0 + 5, (18, 26, 38))

    # Card header bar
    font.draw_text(
        canvas, x0 + 12, y0 + 21, "GLOBAL DISPATCH MAP", 11.5,
        (18, 26, 38), weight=0.145, tracking=0.06,
    )
    font.draw_text(
        canvas, x1 - 12, y0 + 21, "11 VERIFIED DATELINES * 5 DEC 2026", 9.0,
        (110, 118, 128), weight=0.115, tracking=0.04, align="right",
    )

    # Map viewport
    mx0, my0 = x0 + 8, y0 + 28
    mx1, my1 = x1 - 8, y1 - 28
    mw = mx1 - mx0
    mh = my1 - my0
    clip = (mx0, my0, mx1, my1)

    canvas.fill_vgradient_rect(mx0, my0, mx1, my1, (217, 230, 240), (200, 217, 230))

    # Lat/lon graticule
    grid_color = (182, 202, 216)
    eq_color = (162, 185, 202)
    for lat, ltag in ((60, "60N"), (30, "30N"), (0, "EQ"), (-30, "30S")):
        _, gy = project(0, lat, mx0, my0, mw, mh)
        c = eq_color if lat == 0 else grid_color
        canvas.draw_line_aa(mx0, gy, mx1, gy, c, thickness=0.9 if lat == 0 else 0.65, alpha=0.85, clip=clip)
        font.draw_text(
            canvas, mx0 + 4, gy - 2.5, ltag, 7.0, (112, 136, 156),
            weight=0.11, tracking=0.04, clip=clip, record=False,
        )
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = project(lon, 0, mx0, my0, mw, mh)
        canvas.draw_line_aa(gx, my0, gx, my1, grid_color, thickness=0.65, alpha=0.75, clip=clip)

    # Landmass shadow + warm archival land fill + crisp coastline
    land_shadow = (176, 195, 208)
    land_fill = (240, 234, 221)
    coast_color = (132, 144, 154)
    for poly in LANDMASSES:
        pts_shadow = [
            (px + 1.2, py + 1.4)
            for lon, lat in poly
            for px, py in [project(lon, lat, mx0, my0, mw, mh)]
        ]
        canvas.fill_polygon_aa(pts_shadow, land_shadow, alpha=0.55, clip=clip, samples=3)
    for poly in LANDMASSES:
        pts = [project(lon, lat, mx0, my0, mw, mh) for lon, lat in poly]
        canvas.fill_polygon_aa(pts, land_fill, alpha=1.0, clip=clip, samples=4)
        canvas.draw_polyline_aa(pts, coast_color, thickness=0.85, alpha=0.85, closed=True, clip=clip)

    # Compute pin coordinates and smart label boxes
    pin_coords: list[tuple[dict, float, float]] = []
    for pin in MAP_PINS:
        px, py = project(pin["lon"], pin["lat"], mx0, my0, mw, mh)
        pin_coords.append((pin, px, py))

    # Draw subtle leader lines and pill callout labels first (behind pins so pins stay crisp)
    label_font_size = 8.4
    pill_h = 14.0
    placed_pills: list[tuple[dict, float, float, float, float, float, float, str]] = []
    for pin, px, py in pin_coords:
        label = pin["label"]
        tw = font.measure_text(label, label_font_size, tracking=0.025)
        pw = tw + 8.0
        lx0 = px + pin["dx"]
        ly0 = py + pin["dy"] - pill_h * 0.5
        # Clamp strictly inside map viewport with 4px breathing margin
        lx0 = max(mx0 + 4.0, min(mx1 - 4.0 - pw, lx0))
        ly0 = max(my0 + 4.0, min(my1 - 4.0 - pill_h, ly0))
        lx1 = lx0 + pw
        ly1 = ly0 + pill_h
        placed_pills.append((pin, px, py, lx0, ly0, lx1, ly1, label))

    # Draw leader lines
    for pin, px, py, lx0, ly0, lx1, ly1, _ in placed_pills:
        cx = max(lx0, min(lx1, px))
        cy = max(ly0, min(ly1, py))
        accent = CATEGORIES[pin["cat"]]["color"]
        canvas.draw_line_aa(px, py, cx, cy, accent, thickness=1.1, alpha=0.85, clip=clip)

    # Draw callout pills & text
    for pin, px, py, lx0, ly0, lx1, ly1, label in placed_pills:
        accent = CATEGORIES[pin["cat"]]["color"]
        canvas.record_box("map_pill", lx0, ly0, lx1, ly1, f"#{pin['num']} {label}")
        canvas.fill_rounded_rect(lx0, ly0, lx1, ly1, 3.0, (253, 251, 247), alpha=0.94)
        canvas.stroke_rounded_rect(lx0, ly0, lx1, ly1, 3.0, accent, thickness=0.95, alpha=0.85)
        font.draw_text(
            canvas, lx0 + 4.0, ly0 + 10.2, label, label_font_size,
            (22, 28, 38), weight=0.125, tracking=0.025, clip=clip,
        )

    # Draw pins on top
    pin_halo_r = 7.6
    pin_core_r = 6.2
    for pin, px, py in pin_coords:
        accent = CATEGORIES[pin["cat"]]["color"]
        canvas.record_box("map_pin", px - pin_halo_r, py - pin_halo_r, px + pin_halo_r, py + pin_halo_r, f"#{pin['num']} {pin['label']}")
        canvas.draw_circle(px, py, pin_halo_r, (255, 255, 255), alpha=0.96)
        canvas.draw_circle(px, py, pin_core_r, accent, alpha=1.0)
        num_str = str(pin["num"])
        nsize = 7.2 if len(num_str) == 2 else 8.0
        font.draw_text(
            canvas, px, py + nsize * 0.36, num_str, nsize,
            (255, 255, 255), weight=0.15, tracking=0.0, align="center", clip=clip, record=False,
        )

    # Crisp frame around map viewport
    canvas.stroke_rounded_rect(mx0, my0, mx1, my1, 2.0, (172, 188, 200), thickness=1.0)

    # Category legend strip along bottom of map card
    legend_items = [
        ("security", "CONFLICT"),
        ("disaster", "DISASTER"),
        ("economy", "MARKETS"),
        ("politics", "LAW & VOTE"),
        ("science", "SPACE & SPORT"),
    ]
    ly = y1 - 14.0
    lx = x0 + 12.0
    for cat_key, short_lbl in legend_items:
        col = CATEGORIES[cat_key]["color"]
        canvas.draw_circle(lx + 4.0, ly, 4.0, col)
        font.draw_text(
            canvas, lx + 11.0, ly + 3.2, short_lbl, 8.3,
            (48, 56, 68), weight=0.13, tracking=0.035,
        )
        lx += font.measure_text(short_lbl, 8.3, 0.035) + 23.0
    font.draw_text(
        canvas, x1 - 12.0, ly + 3.2, "PINS 1-11 = CARDS", 8.0,
        (114, 122, 132), weight=0.12, tracking=0.03, align="right",
    )
