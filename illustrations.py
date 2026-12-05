"""Bespoke pure-Python stdlib vector editorial illustrations and data graphics.

Every scene is drawn with anti-aliased polygons, SDF arcs, gradients, and crisp
chart annotations tailored to the verified Saturday 5 December 2026 dispatches.
"""

import math
from canvas import Canvas, lerp_color
from typography import FontEngine


def _frame_panel(
    canvas: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_col: tuple[int, int, int],
    bot_col: tuple[int, int, int],
    border_col: tuple[int, int, int] = (196, 190, 178),
) -> tuple[int, int, int, int]:
    canvas.fill_vgradient_rect(x0, y0, x1, y1, top_col, bot_col)
    canvas.stroke_rounded_rect(x0, y0, x1, y1, 3.0, border_col, thickness=1.0)
    return (x0 + 1, y0 + 1, x1 - 1, y1 - 1)


def draw_lead_scene(
    canvas: Canvas,
    font: FontEngine,
    scene: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    if scene == "hormuz":
        _draw_hormuz_scene(canvas, font, x0, y0, x1, y1)
    elif scene == "mine":
        _draw_mine_scene(canvas, font, x0, y0, x1, y1)


def _draw_hormuz_scene(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Strait of Hormuz dusk sky, radar rings, F-16 trajectory, ejection parachute, sea."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (26, 44, 68), (64, 96, 128), (150, 162, 176))

    # Distant desert coast silhouette & sea horizon
    sea_y = y0 + int(h * 0.70)
    coast = [
        (x0, sea_y), (x0 + w * 0.20, sea_y - 11), (x0 + w * 0.42, sea_y - 6),
        (x0 + w * 0.65, sea_y - 14), (x0 + w * 0.88, sea_y - 8), (x1, sea_y - 4),
        (x1, sea_y + 2), (x0, sea_y + 2),
    ]
    canvas.fill_polygon_aa(coast, (96, 86, 74), alpha=0.85, clip=clip)
    canvas.fill_vgradient_rect(x0 + 1, sea_y, x1 - 1, y1 - 1, (24, 62, 92), (16, 42, 66))

    # Subtle radar sweep rings centered bottom-right
    rcx, rcy = x1 - 14, sea_y + 16
    for rad in (26, 46, 66):
        canvas.draw_ring(rcx, rcy, rad, 0.9, (124, 210, 184), alpha=0.28)

    # Sea shimmer lines
    for i in range(4):
        wy = sea_y + 8 + i * 7
        canvas.draw_line_aa(x0 + 10 + i * 6, wy, x1 - 16 - i * 4, wy, (148, 194, 224), 1.0, alpha=0.30, clip=clip)

    # Dashed descending jet path + smoke trail
    trail_pts = [
        (x0 + w * 0.14, y0 + h * 0.22),
        (x0 + w * 0.34, y0 + h * 0.31),
        (x0 + w * 0.54, y0 + h * 0.45),
        (x0 + w * 0.72, y0 + h * 0.65),
    ]
    canvas.draw_polyline_aa(trail_pts, (238, 138, 92), thickness=1.8, alpha=0.75, clip=clip)

    # Stylized F-16 fighter jet silhouette angled downward-right
    jx, jy = x0 + w * 0.48, y0 + h * 0.41
    jet = [
        (jx + 16, jy + 9),   # nose
        (jx + 4, jy + 1),
        (jx - 3, jy - 10),   # upper wing
        (jx - 8, jy - 8),
        (jx - 5, jy + 0),
        (jx - 14, jy - 6),   # tail
        (jx - 16, jy - 1),
        (jx - 8, jy + 4),
        (jx - 11, jy + 12),  # lower wing
        (jx - 5, jy + 11),
        (jx + 2, jy + 6),
    ]
    canvas.fill_polygon_aa(jet, (230, 236, 242), alpha=0.96, clip=clip)
    # Alert beacon circle near splash zone
    canvas.draw_ring(x0 + w * 0.74, sea_y + 4, 8.0, 1.3, (232, 82, 72), alpha=0.9)
    canvas.draw_circle(x0 + w * 0.74, sea_y + 4, 3.0, (245, 168, 86), alpha=0.95)

    # Rescued pilot parachute canopy (upper left-center)
    px, py = x0 + w * 0.26, y0 + h * 0.23
    canopy = [
        (px - 12, py + 2), (px - 10, py - 6), (px - 4, py - 10),
        (px + 4, py - 10), (px + 10, py - 6), (px + 12, py + 2),
    ]
    canvas.fill_polygon_aa(canopy, (246, 242, 233), alpha=0.96, clip=clip)
    canvas.fill_polygon_aa([(px - 4, py - 10), (px + 4, py - 10), (px + 5, py + 2), (px - 5, py + 2)], (204, 54, 48), alpha=0.95, clip=clip)
    canvas.draw_line_aa(px - 9, py + 2, px, py + 15, (230, 236, 242), 0.9, alpha=0.85, clip=clip)
    canvas.draw_line_aa(px + 9, py + 2, px, py + 15, (230, 236, 242), 0.9, alpha=0.85, clip=clip)
    canvas.draw_circle(px, py + 16, 2.2, (250, 210, 96), alpha=1.0)

    # Crisp micro caption
    canvas.fill_rect(x0 + 1, y1 - 17, x1 - 1, y1 - 1, (16, 26, 38), alpha=0.82)
    font.draw_text(
        canvas, (x0 + x1) * 0.5, y1 - 5.5, "STRAIT OF HORMUZ", 7.8,
        (232, 238, 245), weight=0.13, tracking=0.05, align="center", clip=clip, record=False,
    )


def _draw_mine_scene(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Balochistan arid mountain range, Reko Diq copper-gold mine headframe, alert beacon."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (226, 198, 162), (242, 224, 198), (178, 160, 138))

    # Distant desert mountain ridges
    ridge1 = [
        (x0, y0 + h * 0.66), (x0 + w * 0.18, y0 + h * 0.40),
        (x0 + w * 0.36, y0 + h * 0.52), (x0 + w * 0.58, y0 + h * 0.30),
        (x0 + w * 0.80, y0 + h * 0.44), (x1, y0 + h * 0.36),
        (x1, y1), (x0, y1),
    ]
    canvas.fill_polygon_aa(ridge1, (168, 128, 96), alpha=0.92, clip=clip)

    ridge2 = [
        (x0, y0 + h * 0.72), (x0 + w * 0.26, y0 + h * 0.54),
        (x0 + w * 0.48, y0 + h * 0.64), (x0 + w * 0.76, y0 + h * 0.50),
        (x1, y0 + h * 0.60), (x1, y1), (x0, y1),
    ]
    canvas.fill_polygon_aa(ridge2, (128, 90, 64), alpha=0.95, clip=clip)

    # Terraced open-pit mine benches
    pit_y = y0 + h * 0.73
    canvas.fill_rect(x0 + 1, pit_y, x1 - 1, y1 - 1, (92, 64, 48))
    canvas.draw_line_aa(x0 + 8, pit_y + 5, x1 - 8, pit_y + 5, (158, 118, 86), 1.4, alpha=0.75, clip=clip)
    canvas.draw_line_aa(x0 + 14, pit_y + 11, x1 - 14, pit_y + 11, (140, 102, 74), 1.2, alpha=0.75, clip=clip)

    # Steel mine headframe / derrick tower
    tx = x0 + w * 0.52
    base_y = pit_y + 2
    top_y = y0 + h * 0.24
    steel = (32, 38, 46)
    canvas.draw_line_aa(tx - 15, base_y, tx - 4, top_y, steel, 2.2, clip=clip)
    canvas.draw_line_aa(tx + 15, base_y, tx + 4, top_y, steel, 2.2, clip=clip)
    canvas.draw_line_aa(tx - 15, base_y, tx + 11, base_y - 16, steel, 1.3, clip=clip)
    canvas.draw_line_aa(tx + 15, base_y, tx - 11, base_y - 16, steel, 1.3, clip=clip)
    canvas.draw_line_aa(tx - 11, base_y - 16, tx + 8, base_y - 32, steel, 1.2, clip=clip)
    canvas.draw_line_aa(tx + 11, base_y - 16, tx - 8, base_y - 32, steel, 1.2, clip=clip)
    canvas.draw_line_aa(tx - 6, top_y, tx + 6, top_y, steel, 2.2, clip=clip)
    # Hoist wheel
    canvas.draw_ring(tx, top_y - 6, 7.0, 2.0, steel)
    canvas.draw_line_aa(tx + 6, top_y - 4, tx + 26, base_y, steel, 1.4, clip=clip)

    # Copper-gold mineral glint + red security alert pulse
    canvas.draw_circle(x0 + w * 0.23, y0 + h * 0.22, 11.0, (192, 42, 46), alpha=0.24)
    canvas.draw_ring(x0 + w * 0.23, y0 + h * 0.22, 8.5, 1.4, (186, 36, 42), alpha=0.90)
    canvas.draw_circle(x0 + w * 0.23, y0 + h * 0.22, 3.6, (186, 36, 42), alpha=1.0)

    # Micro caption
    canvas.fill_rect(x0 + 1, y1 - 17, x1 - 1, y1 - 1, (36, 26, 22), alpha=0.84)
    font.draw_text(
        canvas, (x0 + x1) * 0.5, y1 - 5.5, "REKO DIQ MINE", 7.8,
        (246, 238, 226), weight=0.13, tracking=0.05, align="center", clip=clip, record=False,
    )


def draw_feature_scene(
    canvas: Canvas,
    font: FontEngine,
    scene: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    if scene == "ukraine":
        _draw_ukraine_scene(canvas, font, x0, y0, x1, y1)
    elif scene == "tunnel":
        _draw_tunnel_scene(canvas, font, x0, y0, x1, y1)
    elif scene == "bitcoin":
        _draw_bitcoin_chart(canvas, font, x0, y0, x1, y1)


def _draw_ukraine_scene(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Kyiv winter night skyline, Dnieper dam wall, incoming trajectories & air-defense bursts."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (16, 24, 42), (38, 52, 78), (140, 152, 170))

    # Cold winter moon glow
    canvas.draw_circle(x0 + w * 0.14, y0 + h * 0.24, 15.0, (226, 234, 246), alpha=0.10)
    canvas.draw_circle(x0 + w * 0.14, y0 + h * 0.24, 6.5, (238, 244, 252), alpha=0.82)

    # Incoming missile arcs from upper right
    arc1 = [
        (x1 - 10, y0 + 10), (x0 + w * 0.76, y0 + 22),
        (x0 + w * 0.58, y0 + 38), (x0 + w * 0.44, y0 + 58),
    ]
    arc2 = [
        (x1 - 2, y0 + 26), (x0 + w * 0.80, y0 + 39), (x0 + w * 0.66, y0 + 64),
    ]
    canvas.draw_polyline_aa(arc1, (246, 92, 74), thickness=2.4, alpha=0.96, clip=clip)
    canvas.draw_polyline_aa(arc2, (252, 138, 76), thickness=1.9, alpha=0.90, clip=clip)

    # Air defense interceptor trail from left skyline
    def_arc = [
        (x0 + w * 0.22, y0 + h * 0.74), (x0 + w * 0.34, y0 + h * 0.50), (x0 + w * 0.44, y0 + 58)
    ]
    canvas.draw_polyline_aa(def_arc, (124, 218, 255), thickness=1.8, alpha=0.92, clip=clip)

    # Intercept burst star
    bx, by = x0 + w * 0.44, y0 + 58
    canvas.draw_circle(bx, by, 16.0, (252, 186, 78), alpha=0.28)
    canvas.draw_circle(bx, by, 7.2, (255, 230, 142), alpha=0.92)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        canvas.draw_line_aa(bx, by, bx + math.cos(rad) * 13, by + math.sin(rad) * 13, (255, 244, 198), 1.3, alpha=0.95, clip=clip)

    # Subtle skyline legend tag
    font.draw_text(canvas, x0 + 30, y0 + 16.5, "KYIV & DNIEPER DAM", 7.8, (226, 234, 246), weight=0.13, tracking=0.04, clip=clip, record=False)

    # River & hydroelectric dam on right half
    water_y = y0 + int(h * 0.78)
    canvas.fill_rect(x0 + 1, water_y, x1 - 1, y1 - 1, (22, 38, 62))
    # Dam concrete structure
    dam_x0 = x0 + int(w * 0.54)
    dam_y0 = y0 + int(h * 0.56)
    canvas.fill_polygon_aa(
        [(dam_x0, water_y), (dam_x0 + 10, dam_y0), (x1 - 1, dam_y0), (x1 - 1, water_y)],
        (72, 84, 102), alpha=0.96, clip=clip,
    )
    # Dam spillways
    for s in range(5):
        sx = dam_x0 + 18 + s * 22
        if sx + 10 < x1 - 4:
            canvas.fill_rect(sx, dam_y0 + 5, sx + 10, water_y, (132, 168, 204), alpha=0.65)
            canvas.draw_line_aa(sx + 5, dam_y0 + 6, sx + 5, water_y + 3, (212, 232, 248), 1.1, alpha=0.7, clip=clip)

    # Kyiv skyline silhouette on left half (with dome + residential blocks)
    sky = (22, 28, 40)
    blocks = [
        (0.03, 0.44, 0.08), (0.11, 0.36, 0.07), (0.19, 0.48, 0.09),
        (0.29, 0.38, 0.08), (0.38, 0.50, 0.09), (0.47, 0.56, 0.07),
    ]
    for fx, fy, fw in blocks:
        rx0 = x0 + int(w * fx)
        rx1 = rx0 + int(w * fw)
        ry0 = y0 + int(h * fy)
        canvas.fill_rect(rx0, ry0, rx1, water_y, sky)
        # Warm lit windows (grid)
        for wy in range(ry0 + 5, water_y - 5, 7):
            for wx in range(rx0 + 4, rx1 - 4, 6):
                if (wx + wy) % 3 != 0:
                    canvas.fill_rect(wx, wy, wx + 2.5, wy + 3.5, (242, 202, 112), alpha=0.72)

    # Cathedral dome silhouette
    dx = x0 + w * 0.235
    dy = y0 + h * 0.48
    canvas.draw_circle(dx, dy, 8.5, (216, 178, 88), alpha=0.92)
    canvas.draw_line_aa(dx, dy - 13, dx, dy - 7, (238, 204, 118), 1.4, clip=clip)

    # Impact glow near dam crest
    canvas.draw_circle(dam_x0 + 36, dam_y0 + 3, 12.0, (226, 68, 52), alpha=0.45)
    canvas.draw_circle(dam_x0 + 36, dam_y0 + 3, 5.0, (255, 198, 96), alpha=0.92)

    # Subtle Ukrainian blue/gold corner ribbon tag
    canvas.fill_rect(x0 + 8, y0 + 8, x0 + 24, y0 + 13, (28, 102, 198))
    canvas.fill_rect(x0 + 8, y0 + 13, x0 + 24, y0 + 18, (240, 202, 44))


def _draw_tunnel_scene(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Fujian mountainous highway tunnel portal with orange fire glow and billowing smoke plume."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (220, 226, 232), (192, 198, 206), (170, 166, 158))

    # Fujian green-slate hills framing the tunnel portal
    hill_back = [
        (x0, y0 + h * 0.48), (x0 + w * 0.25, y0 + h * 0.16),
        (x0 + w * 0.55, y0 + h * 0.10), (x0 + w * 0.84, y0 + h * 0.22),
        (x1, y0 + h * 0.34), (x1, y1), (x0, y1),
    ]
    canvas.fill_polygon_aa(hill_back, (88, 106, 98), alpha=0.96, clip=clip)

    hill_front = [
        (x0, y0 + h * 0.56), (x0 + w * 0.20, y0 + h * 0.28),
        (x0 + w * 0.78, y0 + h * 0.26), (x1, y0 + h * 0.52),
        (x1, y1), (x0, y1),
    ]
    canvas.fill_polygon_aa(hill_front, (66, 84, 78), alpha=0.98, clip=clip)

    # Concrete highway tunnel portal wall
    px0 = x0 + int(w * 0.24)
    px1 = x0 + int(w * 0.76)
    py0 = y0 + int(h * 0.34)
    road_y = y0 + int(h * 0.78)
    canvas.fill_rect(px0, py0, px1, road_y, (194, 192, 186))
    canvas.stroke_rounded_rect(px0, py0, px1, road_y, 2.0, (124, 122, 118), thickness=1.2)

    # Tunnel arched bore opening
    cx = (x0 + x1) * 0.5
    arch_r = w * 0.19
    arch_cy = road_y - 4
    arch_pts = []
    for deg in range(180, -1, -10):
        rad = math.radians(deg)
        arch_pts.append((cx + math.cos(rad) * arch_r, arch_cy - math.sin(rad) * (arch_r * 0.82)))
    arch_pts.append((cx + arch_r, road_y))
    arch_pts.append((cx - arch_r, road_y))
    canvas.fill_polygon_aa(arch_pts, (28, 24, 24), alpha=1.0, clip=clip)

    # Fire glow deep inside tunnel
    canvas.draw_circle(cx, road_y - 12, 24.0, (214, 72, 24), alpha=0.65)
    canvas.draw_circle(cx, road_y - 10, 14.0, (246, 138, 34), alpha=0.88)
    canvas.draw_circle(cx, road_y - 8, 7.0, (255, 224, 118), alpha=0.95)

    # Billowing dark smoke plume escaping tunnel top and drifting right
    smoke_puffs = [
        (cx - 8, py0 + 18, 16, (56, 58, 64), 0.78),
        (cx + 6, py0 + 8, 20, (66, 68, 74), 0.76),
        (cx + 26, py0 - 2, 22, (82, 86, 92), 0.72),
        (cx + 50, py0 - 10, 24, (106, 110, 116), 0.64),
        (cx + 76, py0 - 16, 22, (132, 136, 142), 0.52),
    ]
    for sx, sy, sr, sc, sa in smoke_puffs:
        canvas.draw_circle(sx, sy, sr, sc, alpha=sa)

    # Asphalt expressway deck & perspective lane markings
    canvas.fill_rect(x0 + 1, road_y, x1 - 1, y1 - 1, (54, 58, 66))
    canvas.draw_line_aa(cx - arch_r, road_y, x0 + 12, y1 - 1, (206, 206, 200), 1.4, alpha=0.75, clip=clip)
    canvas.draw_line_aa(cx + arch_r, road_y, x1 - 12, y1 - 1, (206, 206, 200), 1.4, alpha=0.75, clip=clip)
    # Dashed yellow centerline
    canvas.draw_line_aa(cx, road_y + 3, cx, road_y + 9, (238, 198, 74), 1.8, clip=clip)
    canvas.draw_line_aa(cx, road_y + 14, cx, y1 - 3, (238, 198, 74), 2.1, clip=clip)

    # Emergency response vehicle beacons on road shoulder
    canvas.draw_circle(x0 + w * 0.22, road_y + 12, 4.5, (226, 46, 46), alpha=0.92)
    canvas.draw_circle(x0 + w * 0.25, road_y + 12, 4.5, (42, 128, 232), alpha=0.92)

    # Subtle top-left editorial scene tag
    canvas.fill_rounded_rect(x0 + 8, y0 + 7, x0 + 108, y0 + 22, 2.5, (32, 38, 44), alpha=0.78)
    font.draw_text(
        canvas, x0 + 58, y0 + 17.5, "FUJIAN TUNNEL", 7.8,
        (246, 242, 234), weight=0.135, tracking=0.04, align="center", clip=clip, record=False,
    )


def _draw_bitcoin_chart(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Economist-grade 30-day Bitcoin crash chart ($82K Nov 5 -> $40.9K Dec 5, -13.8% Sat)."""
    clip = _frame_panel(canvas, x0, y0, x1, y1, (248, 246, 241), (242, 238, 230), (192, 186, 174))

    # Plot interior area (generous margins for axis ticks & badge)
    gx0 = x0 + 36
    gy0 = y0 + 16
    gx1 = x1 - 12
    gy1 = y1 - 20
    gw = gx1 - gx0
    gh = gy1 - gy0

    # Y-axis range: $35K to $88K
    y_min, y_max = 35.0, 88.0

    def map_pt(t: float, val_k: float) -> tuple[float, float]:
        px = gx0 + t * gw
        py = gy1 - (val_k - y_min) / (y_max - y_min) * gh
        return (px, py)

    # Horizontal gridlines & labels ($80K, $60K, $40K)
    for vk, lbl in ((80.0, "$80K"), (60.0, "$60K"), (40.0, "$40K")):
        _, ly = map_pt(0.0, vk)
        canvas.draw_line_aa(gx0, ly, gx1, ly, (210, 204, 194), thickness=0.85, clip=clip)
        font.draw_text(
            canvas, gx0 - 4, ly + 3.0, lbl, 8.0, (92, 98, 108),
            weight=0.115, tracking=0.02, align="right", clip=clip, record=False,
        )

    # Highlighted $41K support breach dashed line
    _, y41 = map_pt(0.0, 41.0)
    seg_x = gx0
    while seg_x < gx1:
        canvas.draw_line_aa(seg_x, y41, min(gx1, seg_x + 5), y41, (192, 42, 46), thickness=0.95, alpha=0.65, clip=clip)
        seg_x += 9

    # Realistic 30-day downward trajectory (halved in a month, sharp Dec 5 drop of -13.8%)
    series = [
        (0.00, 82.4), (0.08, 84.1), (0.16, 79.5), (0.24, 75.8), (0.32, 77.2),
        (0.40, 71.0), (0.48, 66.4), (0.56, 68.1), (0.64, 61.5), (0.72, 57.8),
        (0.80, 53.2), (0.87, 50.4), (0.93, 47.4), (1.00, 40.9),
    ]
    pts = [map_pt(t, v) for t, v in series]

    # Soft shaded area under curve
    area_pts = list(pts) + [(gx1, gy1), (gx0, gy1)]
    canvas.fill_polygon_aa(area_pts, (186, 44, 52), alpha=0.13, clip=clip)

    # Highlight final Saturday 5 Dec drop zone
    x_prev, _ = pts[-2]
    canvas.fill_rect(x_prev, gy0, gx1, gy1, (186, 44, 52), alpha=0.10)

    # Bold data line (navy until steep final drop, crimson on final leg)
    canvas.draw_polyline_aa(pts[:-1], (26, 78, 138), thickness=2.2, alpha=1.0, clip=clip)
    canvas.draw_polyline_aa(pts[-2:], (196, 36, 44), thickness=2.6, alpha=1.0, clip=clip)

    # Start point marker & subtle weekly ticks
    sx0, sy0 = pts[0]
    canvas.draw_circle(sx0, sy0, 3.2, (26, 78, 138))
    for frac in (0.25, 0.50, 0.75):
        tx = gx0 + frac * gw
        canvas.draw_line_aa(tx, gy1 - 3, tx, gy1 + 2, (148, 144, 136), thickness=0.9, clip=clip)

    # Terminal point marker
    ex, ey = pts[-1]
    canvas.draw_circle(ex, ey, 4.8, (255, 255, 255))
    canvas.draw_circle(ex, ey, 3.3, (196, 36, 44))

    # Chart header label & bold -13.8% callout pill
    font.draw_text(
        canvas, gx0 + 2, y0 + 12.5, "BTC / USD  30-DAY SLIDE", 8.2,
        (26, 78, 138), weight=0.14, tracking=0.04, clip=clip, record=False,
    )
    badge_x1 = gx1 - 2
    badge_x0 = badge_x1 - 62
    badge_y0 = y0 + 20
    badge_y1 = badge_y0 + 20
    canvas.fill_rounded_rect(badge_x0, badge_y0, badge_x1, badge_y1, 3.5, (192, 36, 44))
    font.draw_text(
        canvas, (badge_x0 + badge_x1) * 0.5, badge_y0 + 14.2, "-13.8%", 10.6,
        (255, 255, 255), weight=0.155, tracking=0.03, align="center", clip=clip, record=False,
    )
    font.draw_text(
        canvas, badge_x1 - 1, badge_y1 + 11, "HALVED IN 30D", 7.4,
        (162, 38, 44), weight=0.135, tracking=0.03, align="right", clip=clip, record=False,
    )

    # X-axis baseline & date labels
    canvas.draw_line_aa(gx0, gy1, gx1, gy1, (148, 144, 136), thickness=1.0, clip=clip)
    font.draw_text(canvas, gx0, y1 - 5.5, "NOV 5 (~$82K)", 7.8, (92, 98, 108), weight=0.115, clip=clip, record=False)
    font.draw_text(
        canvas, gx1, y1 - 5.5, "DEC 5 ($40.9K)", 7.8, (182, 34, 42),
        weight=0.14, align="right", clip=clip, record=False,
    )


def draw_breadth_vignette(
    canvas: Canvas,
    font: FontEngine,
    icon: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    if icon == "africa":
        _draw_africa_vignette(canvas, font, x0, y0, x1, y1)
    elif icon == "americas":
        _draw_americas_vignette(canvas, font, x0, y0, x1, y1)
    elif icon == "space":
        _draw_space_vignette(canvas, font, x0, y0, x1, y1)
    elif icon == "sport":
        _draw_sport_vignette(canvas, font, x0, y0, x1, y1)


def _draw_africa_vignette(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """The Gambia's unique marble-ballot voting drum & dropping glass marble."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (234, 244, 240), (218, 235, 228), (176, 198, 190))

    # Three color-coded Gambian candidate ballot drums
    drum_cols = [(26, 118, 84), (196, 62, 54), (36, 92, 158)]
    base_y = y1 - 7
    for idx, col in enumerate(drum_cols):
        dx = x0 + 34 + idx * 32
        canvas.fill_rounded_rect(dx - 11, y0 + 22, dx + 11, base_y, 3.0, col)
        canvas.fill_rect(dx - 12, y0 + 20, dx + 12, y0 + 25, lerp_color(col, (255, 255, 255), 0.25))
        # Funnel neck on center drum
        if idx == 1:
            canvas.fill_rect(dx - 3, y0 + 14, dx + 3, y0 + 21, (64, 72, 82))
            # Glass marble dropping in
            canvas.draw_circle(dx, y0 + 8, 4.2, (242, 248, 255))
            canvas.draw_ring(dx, y0 + 8, 4.2, 1.0, (24, 112, 92))

    # Crisp label on right side of vignette
    font.draw_text(
        canvas, x0 + w * 0.56, y0 + h * 0.44, "MARBLE VOTE", 9.0,
        (24, 96, 78), weight=0.14, tracking=0.04, clip=clip, record=False,
    )
    font.draw_text(
        canvas, x0 + w * 0.56, y0 + h * 0.72, "GAMBIA POLLS", 8.2,
        (78, 92, 88), weight=0.115, tracking=0.03, clip=clip, record=False,
    )


def _draw_americas_vignette(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Neoclassical US Supreme Court pediment & fluted columns."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (236, 240, 246), (222, 228, 236), (178, 186, 198))

    cx = x0 + 54
    top_y = y0 + 8
    bot_y = y1 - 8
    stone = (46, 60, 82)
    # Triangular pediment
    canvas.fill_polygon_aa(
        [(cx - 38, top_y + 14), (cx, top_y), (cx + 38, top_y + 14)],
        stone, alpha=0.95, clip=clip,
    )
    canvas.fill_rect(cx - 36, top_y + 14, cx + 36, top_y + 18, (88, 104, 126))
    # 5 Classical columns
    for i in range(5):
        col_x = cx - 28 + i * 14
        canvas.fill_rect(col_x - 2.5, top_y + 19, col_x + 2.5, bot_y - 5, stone)
    # Steps
    canvas.fill_rect(cx - 38, bot_y - 5, cx + 38, bot_y - 2, (88, 104, 126))
    canvas.fill_rect(cx - 42, bot_y - 2, cx + 42, bot_y + 1, stone)

    font.draw_text(
        canvas, x0 + w * 0.51, y0 + h * 0.44, "SUPREME COURT", 8.8,
        (34, 48, 72), weight=0.14, tracking=0.03, clip=clip, record=False,
    )
    font.draw_text(
        canvas, x0 + w * 0.51, y0 + h * 0.72, "STAY DENIED", 8.4,
        (168, 42, 46), weight=0.135, tracking=0.03, clip=clip, record=False,
    )


def _draw_space_vignette(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Deep-space starfield, quasi-moon asteroid Kamo'oalewa & Tianwen-2 probe."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (18, 22, 44), (36, 32, 68), (118, 110, 156))

    # Deterministic stars
    stars = [(0.08, 0.22), (0.19, 0.76), (0.31, 0.18), (0.48, 0.80), (0.64, 0.20), (0.86, 0.26), (0.92, 0.72)]
    for sx, sy in stars:
        canvas.draw_circle(x0 + w * sx, y0 + h * sy, 1.1, (238, 240, 255), alpha=0.85)

    # Asteroid Kamo'oalewa (left)
    ax, ay = x0 + 36, y0 + h * 0.56
    rock = [
        (ax - 17, ay - 6), (ax - 9, ay - 15), (ax + 7, ay - 13),
        (ax + 17, ay - 3), (ax + 14, ay + 11), (ax - 3, ay + 14), (ax - 15, ay + 8),
    ]
    canvas.fill_polygon_aa(rock, (152, 144, 138), alpha=0.98, clip=clip)
    canvas.draw_circle(ax - 5, ay - 3, 3.2, (112, 106, 102), alpha=0.85)
    canvas.draw_circle(ax + 6, ay + 4, 2.5, (116, 110, 106), alpha=0.85)

    # Sampling beam / robotic touch arc
    px, py = x0 + 82, y0 + h * 0.48
    canvas.draw_line_aa(px - 10, py + 2, ax + 14, ay + 1, (248, 212, 102), 1.4, alpha=0.92, clip=clip)
    canvas.draw_circle(ax + 14, ay + 1, 3.0, (255, 228, 132), alpha=0.90)

    # Tianwen-2 spacecraft body + circular solar arrays
    canvas.fill_rounded_rect(px - 7, py - 6, px + 7, py + 6, 2.0, (226, 230, 238))
    canvas.draw_circle(px, py - 15, 7.5, (56, 116, 198), alpha=0.95)
    canvas.draw_ring(px, py - 15, 7.5, 1.0, (162, 204, 250))
    canvas.draw_circle(px, py + 15, 7.5, (56, 116, 198), alpha=0.95)
    canvas.draw_ring(px, py + 15, 7.5, 1.0, (162, 204, 250))

    font.draw_text(
        canvas, x0 + w * 0.52, y0 + h * 0.44, "TIANWEN-2", 9.2,
        (246, 242, 255), weight=0.145, tracking=0.04, clip=clip, record=False,
    )
    font.draw_text(
        canvas, x0 + w * 0.52, y0 + h * 0.72, "ASTEROID SAMPLE", 7.8,
        (206, 196, 236), weight=0.115, tracking=0.02, clip=clip, record=False,
    )


def _draw_sport_vignette(
    canvas: Canvas, font: FontEngine, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Abu Dhabi F1 checkered flag & golden WBBL championship cup."""
    w = x1 - x0
    h = y1 - y0
    clip = _frame_panel(canvas, x0, y0, x1, y1, (244, 238, 248), (232, 224, 242), (186, 174, 204))

    # Checkered F1 flag (left)
    fx0, fy0 = x0 + 16, y0 + 12
    sq = 7
    for r in range(4):
        for c in range(5):
            col = (22, 26, 34) if (r + c) % 2 == 0 else (252, 251, 248)
            canvas.fill_rect(fx0 + c * sq, fy0 + r * sq, fx0 + (c + 1) * sq, fy0 + (r + 1) * sq, col)
    canvas.stroke_rounded_rect(fx0, fy0, fx0 + 5 * sq, fy0 + 4 * sq, 1.0, (82, 86, 96), thickness=0.9)
    canvas.draw_line_aa(fx0, fy0, fx0, y1 - 8, (46, 52, 64), 2.0, clip=clip)

    # Golden trophy cup (center-left)
    tx, ty = x0 + 74, y0 + 14
    gold = (206, 152, 34)
    canvas.fill_polygon_aa(
        [(tx - 11, ty), (tx + 11, ty), (tx + 7, ty + 16), (tx - 7, ty + 16)],
        gold, alpha=1.0, clip=clip,
    )
    canvas.fill_rect(tx - 2, ty + 16, tx + 2, ty + 25, gold)
    canvas.fill_rounded_rect(tx - 9, ty + 24, tx + 9, ty + 29, 1.5, (162, 114, 22))
    canvas.draw_ring(tx - 11, ty + 7, 4.5, 1.6, gold)
    canvas.draw_ring(tx + 11, ty + 7, 4.5, 1.6, gold)

    font.draw_text(
        canvas, x0 + w * 0.48, y0 + h * 0.44, "F1 POLE & WBBL", 8.8,
        (78, 46, 126), weight=0.145, tracking=0.03, clip=clip, record=False,
    )
    font.draw_text(
        canvas, x0 + w * 0.48, y0 + h * 0.72, "ABU DHABI * SYDNEY", 7.6,
        (96, 86, 114), weight=0.115, tracking=0.02, clip=clip, record=False,
    )
