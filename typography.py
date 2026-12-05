"""Pure Python stdlib analytical SDF vector editorial typeface engine.

Renders proportional neo-grotesque sans-serif and high-contrast editorial serif
letterforms using exact capsule signed-distance fields (SDF) with subpixel
anti-aliasing, elliptical bowls, quadratic Beziers, kerning pairs, and glyph
mask caching. Zero external dependencies.
"""

import math
from canvas import Canvas, clamp

# Primitive types inside each glyph definition:
#   ("L", x0, y0, x1, y1)               -> line segment
#   ("A", cx, cy, rx, ry, deg0, deg1)   -> elliptical arc sampled into smooth segments
#   ("Q", x0, y0, cx, cy, x1, y1)       -> quadratic Bezier sampled into smooth segments
#   ("D", cx, cy, rad_scale)            -> filled dot (for i, j, ., :, !, ?, *)
# Coordinates use y=0.0 baseline, y=1.0 cap-height, y=0.68 x-height, y=-0.26 descender.

GLYPHS: dict[str, tuple[float, list[tuple]]] = {
    " ": (0.30, []),
    # ---------------- UPPERCASE A-Z ----------------
    "A": (0.72, [
        ("L", 0.06, 0.00, 0.36, 1.00),
        ("L", 0.36, 1.00, 0.66, 0.00),
        ("L", 0.17, 0.33, 0.55, 0.33),
    ]),
    "B": (0.68, [
        ("L", 0.10, 0.00, 0.10, 1.00),
        ("L", 0.10, 1.00, 0.38, 1.00),
        ("L", 0.10, 0.52, 0.40, 0.52),
        ("L", 0.10, 0.00, 0.41, 0.00),
        ("A", 0.38, 0.76, 0.21, 0.24, -90, 90),
        ("A", 0.41, 0.26, 0.22, 0.26, -90, 90),
    ]),
    "C": (0.70, [
        ("A", 0.39, 0.50, 0.31, 0.51, 38, 322),
    ]),
    "D": (0.72, [
        ("L", 0.10, 0.00, 0.10, 1.00),
        ("L", 0.10, 1.00, 0.31, 1.00),
        ("L", 0.10, 0.00, 0.31, 0.00),
        ("A", 0.31, 0.50, 0.33, 0.50, -90, 90),
    ]),
    "E": (0.62, [
        ("L", 0.10, 0.00, 0.10, 1.00),
        ("L", 0.10, 1.00, 0.56, 1.00),
        ("L", 0.10, 0.52, 0.49, 0.52),
        ("L", 0.10, 0.00, 0.57, 0.00),
    ]),
    "F": (0.58, [
        ("L", 0.10, 0.00, 0.10, 1.00),
        ("L", 0.10, 1.00, 0.54, 1.00),
        ("L", 0.10, 0.52, 0.46, 0.52),
    ]),
    "G": (0.74, [
        ("A", 0.40, 0.50, 0.32, 0.51, 40, 355),
        ("L", 0.65, 0.00, 0.65, 0.46),
        ("L", 0.42, 0.46, 0.65, 0.46),
    ]),
    "H": (0.72, [
        ("L", 0.11, 0.00, 0.11, 1.00),
        ("L", 0.61, 0.00, 0.61, 1.00),
        ("L", 0.11, 0.52, 0.61, 0.52),
    ]),
    "I": (0.30, [
        ("L", 0.15, 0.00, 0.15, 1.00),
    ]),
    "J": (0.54, [
        ("L", 0.42, 1.00, 0.42, 0.26),
        ("A", 0.25, 0.26, 0.17, 0.26, 195, 360),
    ]),
    "K": (0.68, [
        ("L", 0.11, 0.00, 0.11, 1.00),
        ("L", 0.60, 1.00, 0.13, 0.45),
        ("L", 0.26, 0.60, 0.62, 0.00),
    ]),
    "L": (0.56, [
        ("L", 0.11, 1.00, 0.11, 0.00),
        ("L", 0.11, 0.00, 0.52, 0.00),
    ]),
    "M": (0.86, [
        ("L", 0.10, 0.00, 0.10, 1.00),
        ("L", 0.10, 1.00, 0.43, 0.16),
        ("L", 0.43, 0.16, 0.76, 1.00),
        ("L", 0.76, 1.00, 0.76, 0.00),
    ]),
    "N": (0.74, [
        ("L", 0.11, 0.00, 0.11, 1.00),
        ("L", 0.11, 1.00, 0.63, 0.00),
        ("L", 0.63, 0.00, 0.63, 1.00),
    ]),
    "O": (0.76, [
        ("A", 0.38, 0.50, 0.31, 0.51, 0, 360),
    ]),
    "P": (0.64, [
        ("L", 0.11, 0.00, 0.11, 1.00),
        ("L", 0.11, 1.00, 0.36, 1.00),
        ("L", 0.11, 0.48, 0.36, 0.48),
        ("A", 0.36, 0.74, 0.22, 0.26, -90, 90),
    ]),
    "Q": (0.76, [
        ("A", 0.38, 0.50, 0.31, 0.51, 0, 360),
        ("L", 0.46, 0.22, 0.70, -0.06),
    ]),
    "R": (0.68, [
        ("L", 0.11, 0.00, 0.11, 1.00),
        ("L", 0.11, 1.00, 0.37, 1.00),
        ("L", 0.11, 0.50, 0.37, 0.50),
        ("A", 0.37, 0.75, 0.22, 0.25, -90, 90),
        ("L", 0.39, 0.50, 0.61, 0.00),
    ]),
    "S": (0.64, [
        ("A", 0.33, 0.75, 0.22, 0.26, 20, 265),
        ("A", 0.32, 0.25, 0.24, 0.26, -162, 95),
    ]),
    "T": (0.64, [
        ("L", 0.05, 1.00, 0.59, 1.00),
        ("L", 0.32, 1.00, 0.32, 0.00),
    ]),
    "U": (0.72, [
        ("L", 0.11, 1.00, 0.11, 0.32),
        ("L", 0.61, 1.00, 0.61, 0.32),
        ("A", 0.36, 0.32, 0.25, 0.33, 180, 360),
    ]),
    "V": (0.68, [
        ("L", 0.06, 1.00, 0.34, 0.00),
        ("L", 0.34, 0.00, 0.62, 1.00),
    ]),
    "W": (0.94, [
        ("L", 0.06, 1.00, 0.24, 0.00),
        ("L", 0.24, 0.00, 0.47, 0.78),
        ("L", 0.47, 0.78, 0.70, 0.00),
        ("L", 0.70, 0.00, 0.88, 1.00),
    ]),
    "X": (0.66, [
        ("L", 0.08, 1.00, 0.58, 0.00),
        ("L", 0.58, 1.00, 0.08, 0.00),
    ]),
    "Y": (0.66, [
        ("L", 0.06, 1.00, 0.33, 0.48),
        ("L", 0.60, 1.00, 0.33, 0.48),
        ("L", 0.33, 0.48, 0.33, 0.00),
    ]),
    "Z": (0.64, [
        ("L", 0.08, 1.00, 0.56, 1.00),
        ("L", 0.56, 1.00, 0.08, 0.00),
        ("L", 0.08, 0.00, 0.57, 0.00),
    ]),
    # ---------------- LOWERCASE a-z ----------------
    "a": (0.56, [
        ("A", 0.28, 0.51, 0.19, 0.18, 15, 165),
        ("L", 0.47, 0.51, 0.47, 0.00),
        ("Q", 0.47, 0.37, 0.28, 0.40, 0.13, 0.28),
        ("A", 0.27, 0.18, 0.20, 0.19, 150, 355),
    ]),
    "b": (0.58, [
        ("L", 0.10, 1.02, 0.10, 0.00),
        ("A", 0.31, 0.34, 0.21, 0.35, -135, 135),
    ]),
    "c": (0.52, [
        ("A", 0.30, 0.34, 0.22, 0.35, 38, 322),
    ]),
    "d": (0.58, [
        ("L", 0.48, 1.02, 0.48, 0.00),
        ("A", 0.27, 0.34, 0.21, 0.35, 45, 315),
    ]),
    "e": (0.56, [
        ("L", 0.08, 0.36, 0.49, 0.36),
        ("A", 0.29, 0.34, 0.21, 0.35, 0, 325),
    ]),
    "f": (0.36, [
        ("L", 0.17, 0.00, 0.17, 0.84),
        ("A", 0.27, 0.84, 0.10, 0.18, 50, 180),
        ("L", 0.05, 0.66, 0.33, 0.66),
    ]),
    "g": (0.58, [
        ("A", 0.28, 0.35, 0.20, 0.34, 0, 360),
        ("L", 0.48, 0.68, 0.48, -0.06),
        ("A", 0.28, -0.06, 0.20, 0.20, 195, 360),
    ]),
    "h": (0.58, [
        ("L", 0.10, 1.02, 0.10, 0.00),
        ("A", 0.29, 0.48, 0.19, 0.21, 0, 175),
        ("L", 0.48, 0.48, 0.48, 0.00),
    ]),
    "i": (0.26, [
        ("L", 0.13, 0.00, 0.13, 0.67),
        ("D", 0.13, 0.90, 1.25),
    ]),
    "j": (0.28, [
        ("L", 0.17, 0.67, 0.17, -0.10),
        ("A", 0.07, -0.10, 0.10, 0.15, 220, 360),
        ("D", 0.17, 0.90, 1.25),
    ]),
    "k": (0.54, [
        ("L", 0.10, 1.02, 0.10, 0.00),
        ("L", 0.47, 0.67, 0.12, 0.30),
        ("L", 0.23, 0.42, 0.49, 0.00),
    ]),
    "l": (0.26, [
        ("L", 0.13, 1.02, 0.13, 0.00),
    ]),
    "m": (0.84, [
        ("L", 0.09, 0.68, 0.09, 0.00),
        ("A", 0.26, 0.50, 0.17, 0.19, 0, 175),
        ("L", 0.43, 0.50, 0.43, 0.00),
        ("A", 0.59, 0.50, 0.16, 0.19, 0, 175),
        ("L", 0.75, 0.50, 0.75, 0.00),
    ]),
    "n": (0.58, [
        ("L", 0.10, 0.68, 0.10, 0.00),
        ("A", 0.29, 0.48, 0.19, 0.21, 0, 175),
        ("L", 0.48, 0.48, 0.48, 0.00),
    ]),
    "o": (0.58, [
        ("A", 0.29, 0.34, 0.22, 0.35, 0, 360),
    ]),
    "p": (0.58, [
        ("L", 0.10, 0.68, 0.10, -0.26),
        ("A", 0.31, 0.34, 0.21, 0.35, -135, 135),
    ]),
    "q": (0.58, [
        ("L", 0.48, 0.68, 0.48, -0.26),
        ("A", 0.27, 0.34, 0.21, 0.35, 45, 315),
    ]),
    "r": (0.38, [
        ("L", 0.10, 0.68, 0.10, 0.00),
        ("A", 0.26, 0.49, 0.16, 0.20, 55, 178),
    ]),
    "s": (0.50, [
        ("A", 0.26, 0.51, 0.17, 0.18, 22, 268),
        ("A", 0.25, 0.17, 0.18, 0.18, -162, 92),
    ]),
    "t": (0.38, [
        ("L", 0.17, 0.90, 0.17, 0.13),
        ("A", 0.27, 0.13, 0.10, 0.14, 180, 290),
        ("L", 0.05, 0.66, 0.34, 0.66),
    ]),
    "u": (0.58, [
        ("L", 0.10, 0.68, 0.10, 0.21),
        ("A", 0.29, 0.21, 0.19, 0.22, 180, 355),
        ("L", 0.48, 0.68, 0.48, 0.00),
    ]),
    "v": (0.54, [
        ("L", 0.06, 0.68, 0.27, 0.00),
        ("L", 0.27, 0.00, 0.48, 0.68),
    ]),
    "w": (0.78, [
        ("L", 0.05, 0.68, 0.20, 0.00),
        ("L", 0.20, 0.00, 0.39, 0.54),
        ("L", 0.39, 0.54, 0.58, 0.00),
        ("L", 0.58, 0.00, 0.73, 0.68),
    ]),
    "x": (0.52, [
        ("L", 0.07, 0.68, 0.45, 0.00),
        ("L", 0.45, 0.68, 0.07, 0.00),
    ]),
    "y": (0.54, [
        ("L", 0.06, 0.68, 0.27, 0.03),
        ("L", 0.48, 0.68, 0.20, -0.22),
        ("Q", 0.20, -0.22, 0.14, -0.27, 0.08, -0.25),
    ]),
    "z": (0.50, [
        ("L", 0.07, 0.68, 0.43, 0.68),
        ("L", 0.43, 0.68, 0.07, 0.00),
        ("L", 0.07, 0.00, 0.44, 0.00),
    ]),
    # ---------------- DIGITS 0-9 ----------------
    "0": (0.62, [
        ("A", 0.31, 0.50, 0.23, 0.51, 0, 360),
        ("L", 0.19, 0.22, 0.43, 0.78),
    ]),
    "1": (0.54, [
        ("L", 0.31, 0.00, 0.31, 1.00),
        ("L", 0.13, 0.82, 0.31, 1.00),
        ("L", 0.14, 0.00, 0.47, 0.00),
    ]),
    "2": (0.60, [
        ("A", 0.30, 0.75, 0.22, 0.26, -35, 175),
        ("Q", 0.48, 0.60, 0.30, 0.32, 0.08, 0.00),
        ("L", 0.08, 0.00, 0.53, 0.00),
    ]),
    "3": (0.60, [
        ("A", 0.29, 0.76, 0.21, 0.25, -90, 165),
        ("A", 0.29, 0.26, 0.23, 0.27, -165, 90),
    ]),
    "4": (0.62, [
        ("L", 0.43, 0.00, 0.43, 1.00),
        ("L", 0.43, 1.00, 0.07, 0.32),
        ("L", 0.07, 0.32, 0.56, 0.32),
    ]),
    "5": (0.60, [
        ("L", 0.50, 1.00, 0.13, 1.00),
        ("L", 0.13, 1.00, 0.10, 0.55),
        ("A", 0.30, 0.31, 0.23, 0.32, -160, 128),
    ]),
    "6": (0.62, [
        ("A", 0.33, 0.52, 0.25, 0.49, 45, 225),
        ("A", 0.31, 0.30, 0.23, 0.31, 0, 360),
    ]),
    "7": (0.58, [
        ("L", 0.07, 1.00, 0.52, 1.00),
        ("L", 0.52, 1.00, 0.20, 0.00),
    ]),
    "8": (0.62, [
        ("A", 0.31, 0.77, 0.20, 0.24, 0, 360),
        ("A", 0.31, 0.27, 0.23, 0.28, 0, 360),
    ]),
    "9": (0.62, [
        ("A", 0.31, 0.70, 0.23, 0.31, 0, 360),
        ("A", 0.29, 0.48, 0.25, 0.49, -135, 45),
    ]),
    # ---------------- PUNCTUATION & SYMBOLS ----------------
    ".": (0.26, [("D", 0.13, 0.04, 1.25)]),
    ",": (0.28, [("D", 0.14, 0.05, 1.15), ("Q", 0.16, 0.04, 0.16, -0.09, 0.08, -0.17)]),
    ":": (0.28, [("D", 0.14, 0.06, 1.2), ("D", 0.14, 0.52, 1.2)]),
    ";": (0.28, [("D", 0.14, 0.52, 1.2), ("D", 0.14, 0.05, 1.15), ("Q", 0.16, 0.04, 0.16, -0.09, 0.08, -0.17)]),
    "!": (0.28, [("L", 0.14, 1.00, 0.14, 0.28), ("D", 0.14, 0.04, 1.25)]),
    "?": (0.56, [
        ("A", 0.28, 0.78, 0.19, 0.23, -55, 175),
        ("Q", 0.40, 0.59, 0.28, 0.50, 0.28, 0.30),
        ("D", 0.28, 0.04, 1.25),
    ]),
    "-": (0.38, [("L", 0.07, 0.38, 0.31, 0.38)]),
    "—": (0.76, [("L", 0.06, 0.38, 0.70, 0.38)]),
    "–": (0.54, [("L", 0.06, 0.38, 0.48, 0.38)]),
    "'": (0.24, [("L", 0.12, 1.00, 0.10, 0.74)]),
    '"': (0.40, [("L", 0.12, 1.00, 0.10, 0.74), ("L", 0.28, 1.00, 0.26, 0.74)]),
    "/": (0.44, [("L", 0.08, -0.06, 0.36, 1.04)]),
    "|": (0.30, [("L", 0.15, -0.10, 0.15, 1.06)]),
    "(": (0.34, [("A", 0.34, 0.46, 0.20, 0.62, 118, 242)]),
    ")": (0.34, [("A", 0.00, 0.46, 0.20, 0.62, -62, 62)]),
    "[": (0.34, [("L", 0.24, 1.04, 0.11, 1.04), ("L", 0.11, 1.04, 0.11, -0.10), ("L", 0.11, -0.10, 0.24, -0.10)]),
    "]": (0.34, [("L", 0.10, 1.04, 0.23, 1.04), ("L", 0.23, 1.04, 0.23, -0.10), ("L", 0.23, -0.10, 0.10, -0.10)]),
    "+": (0.60, [("L", 0.09, 0.44, 0.51, 0.44), ("L", 0.30, 0.22, 0.30, 0.66)]),
    "=": (0.60, [("L", 0.09, 0.56, 0.51, 0.56), ("L", 0.09, 0.30, 0.51, 0.30)]),
    "<": (0.58, [("L", 0.49, 0.74, 0.10, 0.44), ("L", 0.10, 0.44, 0.49, 0.14)]),
    ">": (0.58, [("L", 0.09, 0.74, 0.48, 0.44), ("L", 0.48, 0.44, 0.09, 0.14)]),
    "*": (0.34, [("D", 0.17, 0.44, 1.55)]),
    "•": (0.34, [("D", 0.17, 0.44, 1.55)]),
    "$": (0.64, [
        ("A", 0.33, 0.73, 0.20, 0.22, 22, 268),
        ("A", 0.32, 0.27, 0.22, 0.23, -162, 92),
        ("L", 0.32, -0.10, 0.32, 1.08),
    ]),
    "%": (0.80, [
        ("L", 0.16, 0.00, 0.64, 1.00),
        ("A", 0.22, 0.80, 0.13, 0.17, 0, 360),
        ("A", 0.58, 0.20, 0.13, 0.17, 0, 360),
    ]),
    "&": (0.72, [
        ("A", 0.30, 0.78, 0.15, 0.21, -25, 245),
        ("L", 0.22, 0.59, 0.62, 0.00),
        ("A", 0.30, 0.26, 0.21, 0.26, 100, 330),
        ("L", 0.45, 0.10, 0.63, 0.46),
    ]),
    "#": (0.68, [
        ("L", 0.20, 0.04, 0.30, 0.96),
        ("L", 0.42, 0.04, 0.52, 0.96),
        ("L", 0.08, 0.66, 0.62, 0.66),
        ("L", 0.06, 0.34, 0.60, 0.34),
    ]),
}

# Subtle serif slabs added on terminal endpoints when style == "serif"
SERIF_SLABS: dict[str, list[tuple[float, float, float, float]]] = {
    "A": [(0.00, 0.00, 0.16, 0.00), (0.56, 0.00, 0.72, 0.00)],
    "D": [(0.03, 1.00, 0.16, 1.00), (0.03, 0.00, 0.16, 0.00)],
    "E": [(0.03, 1.00, 0.16, 1.00), (0.03, 0.00, 0.16, 0.00)],
    "F": [(0.03, 1.00, 0.16, 1.00), (0.03, 0.00, 0.20, 0.00)],
    "H": [(0.03, 1.00, 0.19, 1.00), (0.53, 1.00, 0.69, 1.00), (0.03, 0.00, 0.19, 0.00), (0.53, 0.00, 0.69, 0.00)],
    "I": [(0.04, 1.00, 0.26, 1.00), (0.04, 0.00, 0.26, 0.00)],
    "L": [(0.03, 1.00, 0.19, 1.00), (0.03, 0.00, 0.18, 0.00)],
    "M": [(0.03, 1.00, 0.16, 1.00), (0.70, 1.00, 0.83, 1.00), (0.03, 0.00, 0.18, 0.00), (0.68, 0.00, 0.83, 0.00)],
    "N": [(0.03, 1.00, 0.16, 1.00), (0.56, 1.00, 0.70, 1.00), (0.03, 0.00, 0.19, 0.00)],
    "P": [(0.03, 1.00, 0.16, 1.00), (0.03, 0.00, 0.20, 0.00)],
    "R": [(0.03, 1.00, 0.16, 1.00), (0.03, 0.00, 0.20, 0.00), (0.54, 0.00, 0.67, 0.00)],
    "T": [(0.22, 0.00, 0.42, 0.00), (0.05, 1.00, 0.05, 0.89), (0.59, 1.00, 0.59, 0.89)],
    "U": [(0.03, 1.00, 0.19, 1.00), (0.53, 1.00, 0.69, 1.00)],
    "V": [(0.00, 1.00, 0.16, 1.00), (0.52, 1.00, 0.68, 1.00)],
    "W": [(0.00, 1.00, 0.15, 1.00), (0.79, 1.00, 0.94, 1.00)],
    "Y": [(0.00, 1.00, 0.16, 1.00), (0.50, 1.00, 0.66, 1.00), (0.23, 0.00, 0.43, 0.00)],
}

KERNING: dict[tuple[str, str], float] = {
    ("A", "V"): -0.07, ("A", "W"): -0.06, ("A", "T"): -0.07, ("A", "Y"): -0.07,
    ("F", "A"): -0.06, ("L", "T"): -0.07, ("L", "V"): -0.06, ("L", "W"): -0.05, ("L", "Y"): -0.07,
    ("P", "A"): -0.06, ("T", "A"): -0.07, ("T", "o"): -0.05, ("T", "e"): -0.05, ("T", "a"): -0.05,
    ("T", "r"): -0.05, ("T", "y"): -0.05, ("V", "A"): -0.07, ("V", "a"): -0.04, ("V", "e"): -0.04,
    ("V", "o"): -0.04, ("W", "A"): -0.06, ("W", "a"): -0.04, ("W", "e"): -0.04, ("W", "o"): -0.04,
    ("Y", "A"): -0.07, ("Y", "o"): -0.05, ("Y", "e"): -0.05, ("r", "."): -0.04, ("r", ","): -0.04,
    ("f", "o"): -0.03, ("f", "a"): -0.03, ("f", "e"): -0.03, ("1", "1"): -0.05, ("7", "."): -0.05,
}


def _compile_segments(ch: str, style: str) -> tuple[float, list[tuple], list[tuple]]:
    adv, prims = GLYPHS.get(ch, GLYPHS["?"])
    segs: list[tuple[float, float, float, float, float]] = []
    dots: list[tuple[float, float, float]] = []
    for p in prims:
        kind = p[0]
        if kind == "L":
            _, x0, y0, x1, y1 = p
            segs.append((x0, y0, x1, y1, 1.0))
        elif kind == "A":
            _, cx, cy, rx, ry, d0, d1 = p
            steps = max(10, int(abs(d1 - d0) / 16))
            rad0 = math.radians(d0)
            rad1 = math.radians(d1)
            px = cx + rx * math.cos(rad0)
            py = cy + ry * math.sin(rad0)
            for i in range(1, steps + 1):
                a = rad0 + (rad1 - rad0) * (i / steps)
                nx = cx + rx * math.cos(a)
                ny = cy + ry * math.sin(a)
                segs.append((px, py, nx, ny, 1.0))
                px, py = nx, ny
        elif kind == "Q":
            _, x0, y0, cx, cy, x1, y1 = p
            steps = 10
            px, py = x0, y0
            for i in range(1, steps + 1):
                t = i / steps
                mt = 1.0 - t
                nx = mt * mt * x0 + 2.0 * mt * t * cx + t * t * x1
                ny = mt * mt * y0 + 2.0 * mt * t * cy + t * t * y1
                segs.append((px, py, nx, ny, 1.0))
                px, py = nx, ny
        elif kind == "D":
            _, cx, cy, rmult = p
            dots.append((cx, cy, rmult))

    if style == "serif" and ch in SERIF_SLABS:
        for sx0, sy0, sx1, sy1 in SERIF_SLABS[ch]:
            segs.append((sx0, sy0, sx1, sy1, 0.62))

    return adv, segs, dots


class FontEngine:
    """Cached analytical SDF glyph rasterizer."""

    def __init__(self) -> None:
        self._geom_cache: dict[tuple[str, str], tuple[float, list, list]] = {}
        self._mask_cache: dict[tuple[str, int, int, str], tuple[int, int, int, int, float, bytes]] = {}

    def _get_geom(self, ch: str, style: str) -> tuple[float, list, list]:
        key = (ch, style)
        g = self._geom_cache.get(key)
        if g is None:
            g = _compile_segments(ch, style)
            self._geom_cache[key] = g
        return g

    def _rasterize_glyph(self, ch: str, size: float, weight: float, style: str) -> tuple[int, int, int, int, float, bytes]:
        s_key = int(round(size * 10))
        w_key = int(round(weight * 100))
        key = (ch, s_key, w_key, style)
        cached = self._mask_cache.get(key)
        if cached is not None:
            return cached

        adv, segs, dots = self._get_geom(ch, style)
        advance_px = adv * size
        if not segs and not dots:
            res = (0, 0, 0, 0, advance_px, b"")
            self._mask_cache[key] = res
            return res

        # Base stroke half-width in pixels (optically scaled for small sizes so text stays legible)
        base_r = max(0.68, size * weight * 0.5)
        is_serif = (style == "serif")

        # Transform primitives to pixel coordinates (y=0 at baseline, y negative upward!)
        px_segs = []
        min_x = 1e9
        min_y = 1e9
        max_x = -1e9
        max_y = -1e9

        for x0, y0, x1, y1, w_mult in segs:
            sx0, sy0 = x0 * size, -y0 * size
            sx1, sy1 = x1 * size, -y1 * size
            dx = sx1 - sx0
            dy = sy1 - sy0
            l2 = dx * dx + dy * dy
            if is_serif:
                # Didone contrast: vertical stems thicker, horizontal strokes crisper
                sin2 = (dy * dy / l2) if l2 > 1e-9 else 1.0
                r_seg = base_r * (0.64 + 0.62 * sin2) * w_mult
            else:
                r_seg = base_r * w_mult
            pad = r_seg + 1.2
            min_x = min(min_x, sx0 - pad, sx1 - pad)
            max_x = max(max_x, sx0 + pad, sx1 + pad)
            min_y = min(min_y, sy0 - pad, sy1 - pad)
            max_y = max(max_y, sy0 + pad, sy1 + pad)
            px_segs.append((
                sx0, sy0, dx, dy,
                1.0 / l2 if l2 > 1e-9 else 0.0,
                r_seg,
                min(sx0, sx1) - pad, max(sx0, sx1) + pad,
                min(sy0, sy1) - pad, max(sy0, sy1) + pad,
            ))

        px_dots = []
        for cx, cy, rmult in dots:
            dcx, dcy = cx * size, -cy * size
            dr = base_r * rmult
            pad = dr + 1.2
            min_x = min(min_x, dcx - pad)
            max_x = max(max_x, dcx + pad)
            min_y = min(min_y, dcy - pad)
            max_y = max(max_y, dcy + pad)
            px_dots.append((dcx, dcy, dr))

        ix0 = int(math.floor(min_x))
        iy0 = int(math.floor(min_y))
        ix1 = int(math.ceil(max_x))
        iy1 = int(math.ceil(max_y))
        mw = max(0, ix1 - ix0)
        mh = max(0, iy1 - iy0)
        mask = bytearray(mw * mh)

        for row in range(mh):
            py = iy0 + row + 0.5
            active = [s for s in px_segs if s[8] <= py <= s[9]]
            row_base = row * mw
            for col in range(mw):
                px = ix0 + col + 0.5
                min_sdf = 1e9
                for sx0, sy0, dx, dy, il2, r_seg, bx0, bx1, _, _ in active:
                    if px < bx0 or px > bx1:
                        continue
                    rx = px - sx0
                    ry = py - sy0
                    t = (rx * dx + ry * dy) * il2
                    if t < 0.0:
                        t = 0.0
                    elif t > 1.0:
                        t = 1.0
                    ex = rx - t * dx
                    ey = ry - t * dy
                    d = math.sqrt(ex * ex + ey * ey) - r_seg
                    if d < min_sdf:
                        min_sdf = d
                for dcx, dcy, dr in px_dots:
                    d = math.hypot(px - dcx, py - dcy) - dr
                    if d < min_sdf:
                        min_sdf = d
                if min_sdf < 0.75:
                    # Crisp analytical AA edge with slight sharpening for small text legibility
                    cov = clamp(0.55 - min_sdf * 1.15)
                    if cov > 0.004:
                        mask[row_base + col] = int(cov * 255.0 + 0.5)

        res = (ix0, iy0, mw, mh, advance_px, bytes(mask))
        self._mask_cache[key] = res
        return res

    def measure_text(self, text: str, size: float, tracking: float = 0.03) -> float:
        if not text:
            return 0.0
        total = 0.0
        prev = ""
        for ch in text:
            if prev:
                total += KERNING.get((prev, ch), 0.0) * size
            adv = GLYPHS.get(ch, GLYPHS["?"])[0]
            total += adv * size + tracking * size
            prev = ch
        return max(0.0, total - tracking * size)

    def wrap_text(self, text: str, size: float, max_width: float, tracking: float = 0.03) -> list[str]:
        words = text.split()
        if not words:
            return []
        lines: list[str] = []
        cur = words[0]
        for w in words[1:]:
            cand = cur + " " + w
            if self.measure_text(cand, size, tracking) <= max_width:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        return lines

    def draw_text(
        self,
        canvas: Canvas,
        x: float,
        baseline_y: float,
        text: str,
        size: float,
        color: tuple[int, int, int],
        weight: float = 0.115,
        style: str = "sans",
        tracking: float = 0.03,
        align: str = "left",
        alpha: float = 1.0,
        clip: tuple[int, int, int, int] | None = None,
        record: bool = True,
    ) -> tuple[float, float, float, float]:
        width = self.measure_text(text, size, tracking)
        if align == "center":
            start_x = x - width * 0.5
        elif align == "right":
            start_x = x - width
        else:
            start_x = x

        cur_x = start_x
        prev = ""
        for ch in text:
            if prev:
                cur_x += KERNING.get((prev, ch), 0.0) * size
            xoff, yoff, mw, mh, adv, mask = self._rasterize_glyph(ch, size, weight, style)
            if mw > 0 and mh > 0:
                canvas.blit_alpha_mask(
                    int(round(cur_x)) + xoff,
                    int(round(baseline_y)) + yoff,
                    mw,
                    mh,
                    mask,
                    color,
                    alpha=alpha,
                    clip=clip,
                )
            cur_x += adv + tracking * size
            prev = ch

        bx0 = start_x
        by0 = baseline_y - size * 1.02
        bx1 = start_x + width
        by1 = baseline_y + size * 0.24
        if record and text.strip():
            canvas.record_box("text", bx0, by0, bx1, by1, text[:60])
        return (bx0, by0, bx1, by1)

    def draw_wrapped(
        self,
        canvas: Canvas,
        x: float,
        top_y: float,
        max_width: float,
        text: str,
        size: float,
        color: tuple[int, int, int],
        weight: float = 0.115,
        style: str = "sans",
        line_height: float = 1.38,
        tracking: float = 0.03,
        max_lines: int | None = None,
        clip: tuple[int, int, int, int] | None = None,
    ) -> float:
        lines = self.wrap_text(text, size, max_width, tracking)
        if max_lines is not None and len(lines) > max_lines:
            lines = lines[:max_lines]
        y = top_y + size
        step = size * line_height
        for line in lines:
            self.draw_text(
                canvas, x, y, line, size, color,
                weight=weight, style=style, tracking=tracking, clip=clip,
            )
            y += step
        return top_y + len(lines) * step
