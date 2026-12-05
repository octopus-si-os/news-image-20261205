"""Pure Python stdlib anti-aliased RGB24 canvas and deterministic PNG encoder.

Zero external dependencies: relies exclusively on math, struct, and zlib so it
runs identically in python:3.13-slim offline containers.
"""

import math
import struct
import zlib


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def lerp_color(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp(t)
    return (
        int(c0[0] + (c1[0] - c0[0]) * t + 0.5),
        int(c0[1] + (c1[1] - c0[1]) * t + 0.5),
        int(c0[2] + (c1[2] - c0[2]) * t + 0.5),
    )


class Canvas:
    """Fast RGB24 software canvas with exact analytical anti-aliasing."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int] = (246, 242, 233)):
        self.width = width
        self.height = height
        r, g, b = bg
        row = bytes((r, g, b)) * width
        self.buf = bytearray(row * height)
        self.bboxes: list[dict] = []

    def record_box(self, kind: str, x0: float, y0: float, x1: float, y1: float, meta: str = "") -> None:
        self.bboxes.append({
            "kind": kind,
            "x0": round(x0, 2),
            "y0": round(y0, 2),
            "x1": round(x1, 2),
            "y1": round(y1, 2),
            "meta": meta,
        })

    def blend_pixel(self, x: int, y: int, color: tuple[int, int, int], alpha: float) -> None:
        if x < 0 or y < 0 or x >= self.width or y >= self.height or alpha <= 0.0:
            return
        idx = (y * self.width + x) * 3
        buf = self.buf
        if alpha >= 0.996:
            buf[idx] = color[0]
            buf[idx + 1] = color[1]
            buf[idx + 2] = color[2]
        else:
            inv = 1.0 - alpha
            buf[idx] = int(buf[idx] * inv + color[0] * alpha + 0.5)
            buf[idx + 1] = int(buf[idx + 1] * inv + color[1] * alpha + 0.5)
            buf[idx + 2] = int(buf[idx + 2] * inv + color[2] * alpha + 0.5)

    def fill_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        ix0 = max(0, int(math.floor(x0)))
        iy0 = max(0, int(math.floor(y0)))
        ix1 = min(self.width, int(math.ceil(x1)))
        iy1 = min(self.height, int(math.ceil(y1)))
        if ix0 >= ix1 or iy0 >= iy1 or alpha <= 0.0:
            return
        w = self.width
        buf = self.buf
        r, g, b = color
        if alpha >= 0.996:
            row_bytes = bytes((r, g, b)) * (ix1 - ix0)
            span = (ix1 - ix0) * 3
            for y in range(iy0, iy1):
                start = (y * w + ix0) * 3
                buf[start : start + span] = row_bytes
        else:
            inv = 1.0 - alpha
            ra = r * alpha
            ga = g * alpha
            ba = b * alpha
            for y in range(iy0, iy1):
                idx = (y * w + ix0) * 3
                for _ in range(ix0, ix1):
                    buf[idx] = int(buf[idx] * inv + ra + 0.5)
                    buf[idx + 1] = int(buf[idx + 1] * inv + ga + 0.5)
                    buf[idx + 2] = int(buf[idx + 2] * inv + ba + 0.5)
                    idx += 3

    def fill_vgradient_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        c_top: tuple[int, int, int],
        c_bot: tuple[int, int, int],
    ) -> None:
        ix0 = max(0, int(math.floor(x0)))
        iy0 = max(0, int(math.floor(y0)))
        ix1 = min(self.width, int(math.ceil(x1)))
        iy1 = min(self.height, int(math.ceil(y1)))
        if ix0 >= ix1 or iy0 >= iy1:
            return
        h = max(1.0, y1 - y0)
        w = self.width
        buf = self.buf
        n = ix1 - ix0
        span = n * 3
        for y in range(iy0, iy1):
            t = clamp((y + 0.5 - y0) / h)
            r, g, b = lerp_color(c_top, c_bot, t)
            start = (y * w + ix0) * 3
            buf[start : start + span] = bytes((r, g, b)) * n

    def _sdf_rounded_box(self, px: float, py: float, cx: float, cy: float, hx: float, hy: float, r: float) -> float:
        qx = abs(px - cx) - (hx - r)
        qy = abs(py - cy) - (hy - r)
        ox = qx if qx > 0.0 else 0.0
        oy = qy if qy > 0.0 else 0.0
        inside = qx if qx > qy else qy
        if inside > 0.0:
            inside = 0.0
        return math.hypot(ox, oy) + inside - r

    def fill_rounded_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        color: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        hx = (x1 - x0) * 0.5
        hy = (y1 - y0) * 0.5
        if hx <= 0.0 or hy <= 0.0:
            return
        r = min(radius, hx, hy)
        if r <= 0.5:
            self.fill_rect(x0, y0, x1, y1, color, alpha)
            return
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        ix0 = max(0, int(math.floor(x0 - 1)))
        iy0 = max(0, int(math.floor(y0 - 1)))
        ix1 = min(self.width, int(math.ceil(x1 + 1)))
        iy1 = min(self.height, int(math.ceil(y1 + 1)))

        # Fast path for interior rectangular bands
        inner_y0 = max(iy0, int(math.ceil(y0 + r + 1)))
        inner_y1 = min(iy1, int(math.floor(y1 - r - 1)))
        inner_x0 = max(ix0, int(math.ceil(x0 + 1)))
        inner_x1 = min(ix1, int(math.floor(x1 - 1)))
        if inner_y1 > inner_y0 and inner_x1 > inner_x0:
            self.fill_rect(inner_x0, inner_y0, inner_x1, inner_y1, color, alpha)

        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            py = y + 0.5
            in_mid_y = inner_y0 <= y < inner_y1
            for x in range(ix0, ix1):
                if in_mid_y and inner_x0 <= x < inner_x1:
                    continue
                d = self._sdf_rounded_box(x + 0.5, py, cx, cy, hx, hy, r)
                if d < 0.7:
                    cov = clamp(0.5 - d) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        if cov >= 0.996:
                            buf[idx] = cr
                            buf[idx + 1] = cg
                            buf[idx + 2] = cb
                        else:
                            inv = 1.0 - cov
                            buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                            buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                            buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def stroke_rounded_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        color: tuple[int, int, int],
        thickness: float = 1.0,
        alpha: float = 1.0,
    ) -> None:
        hx = (x1 - x0) * 0.5
        hy = (y1 - y0) * 0.5
        if hx <= 0.0 or hy <= 0.0:
            return
        r = min(radius, hx, hy)
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        half_t = thickness * 0.5
        pad = half_t + 1.5
        ix0 = max(0, int(math.floor(x0 - pad)))
        iy0 = max(0, int(math.floor(y0 - pad)))
        ix1 = min(self.width, int(math.ceil(x1 + pad)))
        iy1 = min(self.height, int(math.ceil(y1 + pad)))
        skip_x0 = int(math.ceil(x0 + pad + r))
        skip_x1 = int(math.floor(x1 - pad - r))
        skip_y0 = int(math.ceil(y0 + pad + r))
        skip_y1 = int(math.floor(y1 - pad - r))
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            py = y + 0.5
            mid_y = skip_y0 <= y < skip_y1
            for x in range(ix0, ix1):
                if mid_y and skip_x0 <= x < skip_x1:
                    continue
                d = abs(self._sdf_rounded_box(x + 0.5, py, cx, cy, hx, hy, r)) - half_t
                if d < 0.7:
                    cov = clamp(0.5 - d) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        inv = 1.0 - cov
                        buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                        buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                        buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def draw_drop_shadow(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        offset_x: float = 0.0,
        offset_y: float = 2.0,
        blur: float = 5.0,
        max_alpha: float = 0.10,
        color: tuple[int, int, int] = (20, 24, 34),
    ) -> None:
        sx0, sy0 = x0 + offset_x, y0 + offset_y
        sx1, sy1 = x1 + offset_x, y1 + offset_y
        hx = (sx1 - sx0) * 0.5
        hy = (sy1 - sy0) * 0.5
        r = min(radius, hx, hy)
        cx = (sx0 + sx1) * 0.5
        cy = (sy0 + sy1) * 0.5
        pad = blur + 1.0
        ix0 = max(0, int(math.floor(sx0 - pad)))
        iy0 = max(0, int(math.floor(sy0 - pad)))
        ix1 = min(self.width, int(math.ceil(sx1 + pad)))
        iy1 = min(self.height, int(math.ceil(sy1 + pad)))
        in_x0 = int(math.ceil(x0 + r))
        in_x1 = int(math.floor(x1 - r))
        in_y0 = int(math.ceil(y0 + r))
        in_y1 = int(math.floor(y1 - r))
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        inv_blur = 1.0 / max(1.0, blur)
        for y in range(iy0, iy1):
            py = y + 0.5
            mid_y = in_y0 <= y < in_y1
            for x in range(ix0, ix1):
                if mid_y and in_x0 <= x < in_x1:
                    continue
                d = self._sdf_rounded_box(x + 0.5, py, cx, cy, hx, hy, r)
                if d < blur:
                    t = clamp(1.0 - max(0.0, d) * inv_blur)
                    cov = (t * t) * max_alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        inv = 1.0 - cov
                        buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                        buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                        buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def draw_circle(
        self,
        cx: float,
        cy: float,
        radius: float,
        color: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        ix0 = max(0, int(math.floor(cx - radius - 1.5)))
        iy0 = max(0, int(math.floor(cy - radius - 1.5)))
        ix1 = min(self.width, int(math.ceil(cx + radius + 1.5)))
        iy1 = min(self.height, int(math.ceil(cy + radius + 1.5)))
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            dy = (y + 0.5) - cy
            dy2 = dy * dy
            for x in range(ix0, ix1):
                dx = (x + 0.5) - cx
                d = math.sqrt(dx * dx + dy2) - radius
                if d < 0.7:
                    cov = clamp(0.5 - d) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        if cov >= 0.996:
                            buf[idx] = cr
                            buf[idx + 1] = cg
                            buf[idx + 2] = cb
                        else:
                            inv = 1.0 - cov
                            buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                            buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                            buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def draw_ring(
        self,
        cx: float,
        cy: float,
        radius: float,
        thickness: float,
        color: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        half_t = thickness * 0.5
        outer = radius + half_t + 1.5
        ix0 = max(0, int(math.floor(cx - outer)))
        iy0 = max(0, int(math.floor(cy - outer)))
        ix1 = min(self.width, int(math.ceil(cx + outer)))
        iy1 = min(self.height, int(math.ceil(cy + outer)))
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            dy = (y + 0.5) - cy
            dy2 = dy * dy
            for x in range(ix0, ix1):
                dx = (x + 0.5) - cx
                d = abs(math.sqrt(dx * dx + dy2) - radius) - half_t
                if d < 0.7:
                    cov = clamp(0.5 - d) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        inv = 1.0 - cov
                        buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                        buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                        buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def draw_line_aa(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: tuple[int, int, int],
        thickness: float = 1.5,
        alpha: float = 1.0,
        clip: tuple[int, int, int, int] | None = None,
    ) -> None:
        r = thickness * 0.5
        pad = r + 1.5
        ix0 = max(0, int(math.floor(min(x0, x1) - pad)))
        iy0 = max(0, int(math.floor(min(y0, y1) - pad)))
        ix1 = min(self.width, int(math.ceil(max(x0, x1) + pad)))
        iy1 = min(self.height, int(math.ceil(max(y0, y1) + pad)))
        if clip is not None:
            ix0 = max(ix0, clip[0])
            iy0 = max(iy0, clip[1])
            ix1 = min(ix1, clip[2])
            iy1 = min(iy1, clip[3])
        if ix0 >= ix1 or iy0 >= iy1:
            return
        dx = x1 - x0
        dy = y1 - y0
        len2 = dx * dx + dy * dy
        inv_len2 = 1.0 / len2 if len2 > 1e-9 else 0.0
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            py = y + 0.5 - y0
            for x in range(ix0, ix1):
                px = x + 0.5 - x0
                if len2 > 1e-9:
                    t = (px * dx + py * dy) * inv_len2
                    if t < 0.0:
                        t = 0.0
                    elif t > 1.0:
                        t = 1.0
                    ex = px - t * dx
                    ey = py - t * dy
                    d = math.sqrt(ex * ex + ey * ey) - r
                else:
                    d = math.sqrt(px * px + py * py) - r
                if d < 0.7:
                    cov = clamp(0.5 - d) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        inv = 1.0 - cov
                        buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                        buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                        buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def draw_polyline_aa(
        self,
        pts: list[tuple[float, float]],
        color: tuple[int, int, int],
        thickness: float = 1.5,
        alpha: float = 1.0,
        closed: bool = False,
        clip: tuple[int, int, int, int] | None = None,
    ) -> None:
        if len(pts) < 2:
            return
        n = len(pts)
        # Render via unified capsule union over bbox to prevent alpha double-darkening at joints
        if alpha < 0.99:
            self._draw_polyline_union(pts, color, thickness, alpha, closed, clip)
            return
        for i in range(n - 1):
            self.draw_line_aa(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], color, thickness, 1.0, clip)
        if closed:
            self.draw_line_aa(pts[-1][0], pts[-1][1], pts[0][0], pts[0][1], color, thickness, 1.0, clip)

    def _draw_polyline_union(
        self,
        pts: list[tuple[float, float]],
        color: tuple[int, int, int],
        thickness: float,
        alpha: float,
        closed: bool,
        clip: tuple[int, int, int, int] | None,
    ) -> None:
        r = thickness * 0.5
        pad = r + 1.5
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ix0 = max(0, int(math.floor(min(xs) - pad)))
        iy0 = max(0, int(math.floor(min(ys) - pad)))
        ix1 = min(self.width, int(math.ceil(max(xs) + pad)))
        iy1 = min(self.height, int(math.ceil(max(ys) + pad)))
        if clip is not None:
            ix0 = max(ix0, clip[0])
            iy0 = max(iy0, clip[1])
            ix1 = min(ix1, clip[2])
            iy1 = min(iy1, clip[3])
        if ix0 >= ix1 or iy0 >= iy1:
            return
        segs = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            l2 = dx * dx + dy * dy
            segs.append((x0, y0, dx, dy, 1.0 / l2 if l2 > 1e-9 else 0.0, min(x0, x1) - pad, max(x0, x1) + pad, min(y0, y1) - pad, max(y0, y1) + pad))
        if closed:
            x0, y0 = pts[-1]
            x1, y1 = pts[0]
            dx, dy = x1 - x0, y1 - y0
            l2 = dx * dx + dy * dy
            segs.append((x0, y0, dx, dy, 1.0 / l2 if l2 > 1e-9 else 0.0, min(x0, x1) - pad, max(x0, x1) + pad, min(y0, y1) - pad, max(y0, y1) + pad))
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        for y in range(iy0, iy1):
            py = y + 0.5
            active = [s for s in segs if s[7] <= py <= s[8]]
            if not active:
                continue
            for x in range(ix0, ix1):
                px = x + 0.5
                min_d2 = 1e9
                for x0, y0, dx, dy, il2, sx0, sx1, _, _ in active:
                    if px < sx0 or px > sx1:
                        continue
                    rx = px - x0
                    ry = py - y0
                    t = (rx * dx + ry * dy) * il2
                    if t < 0.0:
                        t = 0.0
                    elif t > 1.0:
                        t = 1.0
                    ex = rx - t * dx
                    ey = ry - t * dy
                    d2 = ex * ex + ey * ey
                    if d2 < min_d2:
                        min_d2 = d2
                if min_d2 < (r + 0.7) * (r + 0.7):
                    cov = clamp(0.5 - (math.sqrt(min_d2) - r)) * alpha
                    if cov > 0.002:
                        idx = (y * w + x) * 3
                        inv = 1.0 - cov
                        buf[idx] = int(buf[idx] * inv + cr * cov + 0.5)
                        buf[idx + 1] = int(buf[idx + 1] * inv + cg * cov + 0.5)
                        buf[idx + 2] = int(buf[idx + 2] * inv + cb * cov + 0.5)

    def fill_polygon_aa(
        self,
        pts: list[tuple[float, float]],
        color: tuple[int, int, int],
        alpha: float = 1.0,
        clip: tuple[int, int, int, int] | None = None,
        samples: int = 4,
    ) -> None:
        if len(pts) < 3 or alpha <= 0.0:
            return
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        iy0 = max(0, int(math.floor(min(ys))))
        iy1 = min(self.height, int(math.ceil(max(ys))))
        ix0_bound = max(0, int(math.floor(min(xs))))
        ix1_bound = min(self.width, int(math.ceil(max(xs))))
        if clip is not None:
            ix0_bound = max(ix0_bound, clip[0])
            iy0 = max(iy0, clip[1])
            ix1_bound = min(ix1_bound, clip[2])
            iy1 = min(iy1, clip[3])
        if ix0_bound >= ix1_bound or iy0 >= iy1:
            return

        # Precompute edges (y_min, y_max, x_at_ymin, inv_slope)
        edges = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if abs(y1 - y0) < 1e-9:
                continue
            if y0 < y1:
                edges.append((y0, y1, x0, (x1 - x0) / (y1 - y0)))
            else:
                edges.append((y1, y0, x1, (x0 - x1) / (y0 - y1)))
        if not edges:
            return

        w = self.width
        buf = self.buf
        cr, cg, cb = color
        inv_samples = 1.0 / samples
        sub_offsets = [(s + 0.5) * inv_samples for s in range(samples)]
        row_width = ix1_bound - ix0_bound

        for y in range(iy0, iy1):
            # Accumulate coverage for each pixel in [ix0_bound, ix1_bound)
            cov_row = [0.0] * row_width
            any_hit = False
            for off in sub_offsets:
                sy = y + off
                xs_int = []
                for ey0, ey1, ex0, slope in edges:
                    if ey0 <= sy < ey1:
                        xs_int.append(ex0 + (sy - ey0) * slope)
                if len(xs_int) < 2:
                    continue
                xs_int.sort()
                any_hit = True
                for k in range(0, len(xs_int) - 1, 2):
                    xa = xs_int[k]
                    xb = xs_int[k + 1]
                    if xb <= ix0_bound or xa >= ix1_bound:
                        continue
                    xa = max(float(ix0_bound), xa)
                    xb = min(float(ix1_bound), xb)
                    px0 = int(math.floor(xa))
                    px1 = int(math.floor(xb))
                    if px0 == px1:
                        if px0 < ix1_bound:
                            cov_row[px0 - ix0_bound] += (xb - xa) * inv_samples
                    else:
                        cov_row[px0 - ix0_bound] += (px0 + 1.0 - xa) * inv_samples
                        for px in range(px0 + 1, min(px1, ix1_bound)):
                            cov_row[px - ix0_bound] += inv_samples
                        if px1 < ix1_bound:
                            cov_row[px1 - ix0_bound] += (xb - px1) * inv_samples
            if not any_hit:
                continue
            base_idx = (y * w + ix0_bound) * 3
            for i, c in enumerate(cov_row):
                if c <= 0.002:
                    continue
                a = c * alpha
                idx = base_idx + i * 3
                if a >= 0.996:
                    buf[idx] = cr
                    buf[idx + 1] = cg
                    buf[idx + 2] = cb
                else:
                    inv = 1.0 - a
                    buf[idx] = int(buf[idx] * inv + cr * a + 0.5)
                    buf[idx + 1] = int(buf[idx + 1] * inv + cg * a + 0.5)
                    buf[idx + 2] = int(buf[idx + 2] * inv + cb * a + 0.5)

    def blit_alpha_mask(
        self,
        dst_x: int,
        dst_y: int,
        mask_w: int,
        mask_h: int,
        mask: bytes,
        color: tuple[int, int, int],
        alpha: float = 1.0,
        clip: tuple[int, int, int, int] | None = None,
    ) -> None:
        if mask_w <= 0 or mask_h <= 0 or alpha <= 0.0:
            return
        cx0, cy0, cx1, cy1 = (0, 0, self.width, self.height) if clip is None else clip
        x0 = max(dst_x, cx0)
        y0 = max(dst_y, cy0)
        x1 = min(dst_x + mask_w, cx1)
        y1 = min(dst_y + mask_h, cy1)
        if x0 >= x1 or y0 >= y1:
            return
        w = self.width
        buf = self.buf
        cr, cg, cb = color
        scale = alpha / 255.0
        for y in range(y0, y1):
            my_off = (y - dst_y) * mask_w - dst_x
            row_off = y * w
            for x in range(x0, x1):
                mv = mask[my_off + x]
                if mv == 0:
                    continue
                idx = (row_off + x) * 3
                if mv == 255 and alpha >= 0.996:
                    buf[idx] = cr
                    buf[idx + 1] = cg
                    buf[idx + 2] = cb
                else:
                    a = mv * scale
                    inv = 1.0 - a
                    buf[idx] = int(buf[idx] * inv + cr * a + 0.5)
                    buf[idx + 1] = int(buf[idx + 1] * inv + cg * a + 0.5)
                    buf[idx + 2] = int(buf[idx + 2] * inv + cb * a + 0.5)

    def encode_png(self, compress_level: int = 9) -> bytes:
        """Encode RGB24 buffer into a compact, standards-compliant PNG using Paeth/Sub filtering."""
        w, h = self.width, self.height
        stride = w * 3
        buf = self.buf
        raw_rows = bytearray()
        prev_row = bytes(stride)

        for y in range(h):
            row_start = y * stride
            row = buf[row_start : row_start + stride]
            if row == prev_row:
                # Identical scanline -> Up filter produces all zeros (maximal deflate compression)
                raw_rows.append(2)
                raw_rows.extend(bytes(stride))
            else:
                # Pick lower absolute residual among Sub (1), Up (2), and Paeth (4)
                sub_arr = bytearray(stride)
                up_arr = bytearray(stride)
                paeth_arr = bytearray(stride)
                sub_score = 0
                up_score = 0
                paeth_score = 0
                for i in range(stride):
                    cur = row[i]
                    a = row[i - 3] if i >= 3 else 0
                    b = prev_row[i]
                    c = prev_row[i - 3] if i >= 3 else 0
                    ds = (cur - a) & 0xFF
                    du = (cur - b) & 0xFF
                    p = a + b - c
                    pa = p - a if p >= a else a - p
                    pb = p - b if p >= b else b - p
                    pc = p - c if p >= c else c - p
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    dp = (cur - pr) & 0xFF
                    sub_arr[i] = ds
                    up_arr[i] = du
                    paeth_arr[i] = dp
                    sub_score += ds if ds < 128 else 256 - ds
                    up_score += du if du < 128 else 256 - du
                    paeth_score += dp if dp < 128 else 256 - dp
                if paeth_score <= up_score and paeth_score <= sub_score:
                    raw_rows.append(4)
                    raw_rows.extend(paeth_arr)
                elif up_score <= sub_score:
                    raw_rows.append(2)
                    raw_rows.extend(up_arr)
                else:
                    raw_rows.append(1)
                    raw_rows.extend(sub_arr)
            prev_row = row

        compressed = zlib.compress(bytes(raw_rows), level=compress_level)

        def chunk(tag: bytes, payload: bytes) -> bytes:
            crc = zlib.crc32(tag)
            crc = zlib.crc32(payload, crc) & 0xFFFFFFFF
            return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", compressed)
            + chunk(b"IEND", b"")
        )
