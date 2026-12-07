# -*- coding: utf-8 -*-
"""Pixel-art icons and titles -> js/icons.js.

    python3 tools/icons.py            # or: make icons

Each icon is a 16x16 pixel grid drawn below (strings or small drawing
helpers), given a dark outline automatically, and set on an 18x18 beveled
tile (FAMILY). They are the dev art page's and pixel editor's buttons
(js/devart.js). The pixel titles (TITLES: the "EMTGuesser" logo) are set in
a small pixel font, gold with an ink outline and shadow. Ported from
TimelineGuesser's tools/icons.py; original art.

The output is SVG symbol markup, injected once by js/devart.js and used with
<use href="#ico-<name>">.
"""
import json
import math
import os

import palette as pal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "js", "icons.js")
N = 16
PALETTE = {                                       # all from tools/palette.py
    "k": "#1a0b2e",   # outline / black
    "g": "#ffd36e", "G": "#fff3b0", "y": "#ff9a5a",   # gold: sunset yellow to orange
    "r": "#e8417a", "R": "#a3214f",                   # red
    "w": "#ffffff", "W": "#b9aecf",                   # white / lavender
    "s": "#b8fbff", "S": "#8a7fa8",                   # steel
    "b": "#8c5a3c", "B": "#5a3a2a",                   # wood
    "n": "#2bd99f", "N": "#12866a",                   # green
    "u": "#00a8c6", "U": "#0b6e8a",                   # blue / teal
    "c": "#b9aecf", "C": "#8a7fa8",                   # stone
    "o": "#ff9a5a", "Y": "#fff3b0",                   # flame
    "f": "#ffcf9e",                                   # skin
    "p": "#ff4fd8",                                   # magenta
    "l": "#b8fbff", "L": "#6ff7ff",                   # glass
}
SHADOW = "#ff4fd8"                                    # the logo's neon drop shadow

# Tile background by family: (fill, light bevel, dark bevel).
FAMILY = {
    "ui": ("#4b2a7b", "#b24bd6", "#1a0b2e"),
}
pal.check(PALETTE, "icons PALETTE")
pal.check(FAMILY, "icons FAMILY")
pal.check([SHADOW], "icons SHADOW")
class Grid:
    def __init__(self, rows=None):
        self.g = [["."] * N for _ in range(N)]
        if rows:
            assert len(rows) <= N, len(rows)
            for y, row in enumerate(rows):
                assert len(row) == N, (y, row, len(row))
                for x, ch in enumerate(row):
                    self.g[y][x] = ch

    def px(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.g[y][x] = c

    def line(self, x0, y0, x1, y1, c):
        steps = max(abs(x1 - x0), abs(y1 - y0)) or 1
        for i in range(steps + 1):
            self.px(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def outlined(self):
        """A dark edge round every coloured pixel (8 neighbours), AoE-chunky."""
        out = [row[:] for row in self.g]
        for y in range(N):
            for x in range(N):
                if self.g[y][x] != ".":
                    continue
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < N and 0 <= yy < N and self.g[yy][xx] not in ".k":
                            out[y][x] = "k"
        return out


def magnifier(sign):
    """A lens in a gold rim on a wooden handle, with + or - (or nothing) on the glass."""
    def make():
        g = Grid()
        cx = cy = 6.0
        for y in range(N):
            for x in range(N):
                d = math.hypot(x - cx, y - cy)
                if d <= 5.6:
                    g.px(x, y, "y" if d > 4.5 else ("g" if d > 3.9 else ("l" if x + y < 11 else "L")))
        for i in range(4):
            g.px(10 + i, 11 + i, "b"); g.px(11 + i, 10 + i, "b"); g.px(11 + i, 11 + i, "B")
        if sign:
            g.rect(4, 6, 8, 6, "k")
        if sign == "+":
            g.rect(6, 4, 6, 8, "k")
        return g
    return make



def hammer_sickle():
    """The dev art page's button: tools of work - a hammer crossed with a
    sickle, gold. The blade is a crescent (one disc less another, offset up
    and left), broad on its back and tapering to the tip at the upper left."""
    g = Grid()
    for y in range(N):
        for x in range(N):
            px, py = x + 0.5, y + 0.5
            outer = math.hypot(px - 8.2, py - 7.2) <= 6.1
            inner = math.hypot(px - 6.6, py - 6.0) <= 5.0
            ang = math.degrees(math.atan2(-(py - 7.2), px - 8.2)) % 360
            if outer and not inner and not 150 < ang < 245:
                g.px(x, y, "G" if math.hypot(px - 8.2, py - 7.2) > 5.3 else "g")
    # The sickle's handle, from the heel of the blade down to the lower left.
    for i in range(4):
        g.px(5 - i, 11 + i, "y"); g.px(6 - i, 11 + i, "y")
    # The hammer: a handle from the lower right up to the middle, crossing
    # the blade, and a head across its top end.
    for i in range(7):
        g.px(13 - i, 13 - i, "y"); g.px(12 - i, 13 - i, "y")
    for i in range(5):
        g.px(1 + i, 7 - i, "g"); g.px(2 + i, 7 - i, "G"); g.px(2 + i, 8 - i, "g")
    return g


# ---------------------------------------------------- pixel-editor controls
def _band(test, colour):
    """A grid with `colour` wherever test(x, y) holds."""
    g = Grid()
    for y in range(N):
        for x in range(N):
            c = test(x, y)
            if c:
                g.px(x, y, colour if c is True else c)
    return g


def pencil():
    """A yellow pencil, point down-left: graphite, bare wood, painted body, ferrule, eraser."""
    def at(x, y):
        off, u = x + y - 15, x - y                  # across and along the pencil
        if not -9 <= u <= 9:
            return None
        width = 1 if u < -7 else 2 if u < -5 else 3
        if off not in {1: (0,), 2: (0, 1), 3: (-1, 0, 1)}[width]:
            return None
        if u < -7:
            return "S"
        if u < -5:
            return "f"
        if u < 5:
            return "G" if off < 0 else "g" if off == 0 else "y"
        if u < 7:
            return "s"
        return "r"
    return _band(at, None)


def line_tool():
    return _band(lambda x, y: 0 <= x + y - 15 <= 1 and -9 <= x - y <= 9 and 2 <= x <= 13, "w")


def rect_tool(filled):
    def make():
        def at(x, y):
            if not (3 <= x <= 12 and 3 <= y <= 12):
                return None
            if filled:
                return "W" if x == 12 or y == 12 else "w"
            return "w" if x in (3, 4, 11, 12) or y in (3, 4, 11, 12) else None
        return _band(at, None)
    return make


def circle_tool(filled):
    def make():
        def at(x, y):
            d = math.hypot(x - 7.5, y - 7.5)
            if d > 5.8:
                return None
            if filled:
                return "W" if x + y > 18 and d > 3.5 else "w"
            return "w" if d > 3.8 else None
        return _band(at, None)
    return make


def bucket():
    """A tipped pail of paint pouring a blue drop."""
    g = Grid()
    for y in range(5, 14):                          # the pail, a little narrower at the foot
        inset = (y - 5) // 4
        g.rect(2 + inset, y, 9 - inset, y, "s")
        g.px(9 - inset, y, "S")
    g.rect(1, 5, 10, 5, "c")                        # rim
    for x, y in ((3, 4), (4, 3), (5, 2), (6, 2), (7, 3), (8, 4)):
        g.px(x, y, "C")                             # handle
    for x, y in ((10, 6), (11, 6), (11, 7), (12, 8), (12, 9), (13, 10), (12, 11), (13, 11), (12, 12), (13, 12)):
        g.px(x, y, "u")                             # paint pouring over the lip
    g.px(12, 10, "l")
    return g


def grid_icon():
    lines = (2, 6, 10, 14)
    return _band(lambda x, y: 2 <= x <= 14 and 2 <= y <= 14 and (x in lines or y in lines), "w")


def arrow_turn(flip):
    """A curved arrow over the top, head at the left end (undo) or the right (redo)."""
    def make():
        g = Grid()
        cx, cy = 8.0, 9.0
        for y in range(N):
            for x in range(N):
                d = math.hypot(x - cx, y - cy)
                if 3.4 <= d <= 5.4 and y <= cy:
                    g.px(15 - x if flip else x, y, "w")
        for y, (x0, x1) in ((9, (1, 6)), (10, (2, 5)), (11, (3, 4))):
            for x in range(x0, x1 + 1):
                g.px(15 - x if flip else x, y, "w")
        return g
    return make


def ring_arrow(colour, flip=False):
    """Round and back to the start: a ring arrow (mirrored when flip)."""
    def make():
        g = Grid()
        def px(x, y):
            g.px(15 - x if flip else x, y, colour)
        for y in range(N):
            for x in range(N):
                d = math.hypot(x - 7.5, y - 8)
                ang = math.degrees(math.atan2(-(y - 8), x - 7.5)) % 360
                if 3.4 <= d <= 5.4 and not 95 <= ang <= 165:
                    px(x, y)
        for x, (y0, y1) in ((4, (4, 4)), (5, (3, 5)), (6, (2, 6))):
            for y in range(y0, y1 + 1):
                px(x, y)
        return g
    return make


revert = ring_arrow("r")                 # pixel editor: back to the original, red
reset_icon = ring_arrow("w", flip=True)  # header: start over, white


def back():
    g = Grid()
    g.rect(5, 7, 13, 8, "w")
    for i, x in enumerate(range(1, 6)):
        g.rect(x, 7 - i, x, 8 + i, "w")
    return g


def download():
    g = Grid()
    g.rect(7, 1, 8, 7, "w")
    for i, y in enumerate(range(6, 10)):
        g.rect(4 + i, y, 11 - i, y, "w")
    g.rect(2, 12, 13, 13, "G")
    g.rect(2, 10, 3, 11, "G"); g.rect(12, 10, 13, 11, "G")
    return g


def eye():
    """See it in the game: an eye."""
    g = Grid()
    for x in range(1, 15):
        h = round(3.6 * math.sin(math.pi * (x - 0.5) / 14))
        g.rect(x, 8 - h, x, 7 + h, "w")
    for y in range(N):
        for x in range(N):
            if math.hypot(x - 7.5, y - 7.5) <= 2.6:
                g.px(x, y, "u")
    g.rect(7, 7, 8, 8, "k")
    g.px(6, 6, "l")
    return g


def check():
    """Use it in the game: a green tick."""
    g = Grid()
    for a, b in (((2, 8), (6, 12)), ((6, 12), (13, 4))):
        g.line(a[0], a[1], b[0], b[1], "n")
        g.line(a[0], a[1] - 1, b[0], b[1] - 1, "n")
        g.line(a[0], a[1] + 1, b[0], b[1] + 1, "N")
    return g


ICONS = {
    "devart": (hammer_sickle, "ui"),         # header: the dev art page
    # The pixel editor (dev art page).
    "pencil": (pencil, "ui"),
    "line": (line_tool, "ui"),
    "rect": (rect_tool(False), "ui"),
    "rectfill": (rect_tool(True), "ui"),
    "circle": (circle_tool(False), "ui"),
    "circlefill": (circle_tool(True), "ui"),
    "bucket": (bucket, "ui"),
    "grid": (grid_icon, "ui"),
    "undo": (arrow_turn(False), "ui"),
    "redo": (arrow_turn(True), "ui"),
    "zoomin": (magnifier("+"), "ui"),
    "zoomout": (magnifier("-"), "ui"),
    "back": (back, "ui"),
    "download": (download, "ui"),
    "look": (eye, "ui"),
    "use": (check, "ui"),
    "revert": (revert, "ui"),
}

def symbol(kind, grid, family):
    fill, light, dark = FAMILY[family]
    parts = [
        '<rect width="18" height="18" fill="%s"/>' % dark,
        '<rect width="17" height="17" fill="%s"/>' % light,
        '<rect x="1" y="1" width="16" height="16" fill="%s"/>' % fill,
    ]
    cells = grid.outlined()
    by_colour = {}
    for y in range(N):
        x = 0
        while x < N:
            c = cells[y][x]
            if c == ".":
                x += 1
                continue
            start = x
            while x < N and cells[y][x] == c:
                x += 1
            by_colour.setdefault(c, []).append("M%d %dh%dv1h-%dz" % (start + 1, y + 1, x - start, x - start))
    for c, d in by_colour.items():
        parts.append('<path fill="%s" d="%s"/>' % (PALETTE[c], "".join(d)))
    return ('<symbol id="ico-%s" viewBox="0 0 18 18" shape-rendering="crispEdges">%s</symbol>'
            % (kind, "".join(parts)))


# ------------------------------------------------------------------- the logo
# "TimelineGuesser" in a small pixel font: gold letters, dark ink outline and
# a drop shadow, like a strategy game's title.
GLYPHS = {
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#"],
    "m": ["....", "....", "####.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###"],
    "n": ["....", "....", "###.", "#..#", "#..#", "#..#", "#..#"],
    "u": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###"],
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###."],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#..."],
    # For the results banner, "Actual order".
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "c": ["...", "...", ".##", "#..", "#..", "#..", ".##"],
    "t": [".#.", ".#.", "###", ".#.", ".#.", ".#.", "..#"],
    "a": ["....", "....", ".##.", "...#", ".###", "#..#", ".###"],
    "o": ["....", "....", ".##.", "#..#", "#..#", "#..#", ".##."],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    " ": ["..", "..", "..", "..", "..", "..", ".."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
}

# Pixel titles: symbol id -> text. "logo" is the notecards' header title.
TITLES = {"logo": "EMTGuesser"}


def logo(text="EMTGuesser", sym="logo"):
    rows = 7
    # Lay the letters out, one blank column between them.
    cols = []
    for ch in text:
        g = GLYPHS[ch]
        w = max(len(r) for r in g)
        for x in range(w):
            cols.append([(g[y][x] if x < len(g[y]) else ".") for y in range(rows)])
        cols.append(["."] * rows)
    cols.pop()
    # Each font pixel is 2x2 art pixels, so the 1px ink outline stays thin
    # and the gap between letters stays open.
    Z = 2
    W, H = len(cols) * Z + 3, rows * Z + 3          # room for outline and shadow
    grid = [["."] * W for _ in range(H)]
    for x, col in enumerate(cols):
        for y, c in enumerate(col):
            if c != "#":
                continue
            for yy in range(Z):
                for xx in range(Z):
                    ay = y * Z + yy
                    grid[ay + 1][x * Z + xx + 1] = "G" if ay < 4 else ("g" if ay < 10 else "y")
    out = [r[:] for r in grid]
    for y in range(H):                              # ink outline (8 neighbours)
        for x in range(W):
            if grid[y][x] != ".":
                continue
            if any(0 <= y + dy < H and 0 <= x + dx < W and grid[y + dy][x + dx] != "."
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out[y][x] = "k"
    shadow = [["."] * W for _ in range(H)]
    for y in range(H - 1):                          # shadow: the inked shape, down-right
        for x in range(W - 1):
            if out[y][x] != ".":
                shadow[y + 1][x + 1] = "S"
    flat = "".join(pal.code(PALETTE[out[y][x]] if out[y][x] != "." else SHADOW if shadow[y][x] != "." else None)
                   for y in range(H) for x in range(W))
    parts = []
    for layer, colours in ((shadow, {"S": SHADOW}), (out, PALETTE)):
        by = {}
        for y in range(H):
            x = 0
            while x < W:
                c = layer[y][x]
                if c == ".":
                    x += 1
                    continue
                start = x
                while x < W and layer[y][x] == c:
                    x += 1
                by.setdefault(c, []).append("M%d %dh%dv1h-%dz" % (start, y, x - start, x - start))
        for c, d in by.items():
            parts.append('<path fill="%s" d="%s"/>' % (colours[c], "".join(d)))
    return W, H, flat, ('<symbol id="ico-%s" viewBox="0 0 %d %d" shape-rendering="crispEdges">%s</symbol>'
                  % (sym, W, H, "".join(parts)))


def main():
    symbols = [symbol(k, make(), fam) for k, (make, fam) in ICONS.items()]
    titles = {}
    for sym, text in TITLES.items():
        w, h, px, mark = logo(text, sym)
        symbols.append(mark)
        titles[sym] = {"w": w, "h": h, "px": px}
        print("%s: %d x %d art pixels" % (sym, w, h))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("/* Generated by tools/icons.py - do not edit by hand. Pixel-art icons and\n"
                " * titles, as SVG symbols (#ico-<name>), injected by js/devart.js. */\n")
        f.write("window.ICONS = %s;\n" % json.dumps("".join(symbols)))
        # For the dev-art page: each icon's family and the logo's size in art px.
        f.write("window.ICON_INFO = %s;\n" % json.dumps({
            "family": {k: fam for k, (make, fam) in ICONS.items()},
            "logo": titles["logo"],
            "titles": list(TITLES),
            # For the pixel editor: each icon's outlined 16x16 art as palette
            # codes (tools/palette.py), and the family tiles.
            "px": {k: "".join(pal.code(PALETTE[c]) if c != "." else "." for row in make().outlined() for c in row)
                   for k, (make, fam) in ICONS.items()},
            "tiles": FAMILY,
            "colours": pal.PALETTE}))
    print("%d icons -> %s" % (len(symbols), os.path.relpath(OUT, ROOT)))


if __name__ == "__main__":
    main()
