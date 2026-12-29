# -*- coding: utf-8 -*-
"""The Medieval scenery level -> js/scenery.js (built by tools/scenery.py).

A storybook summer day in a medieval kingdom: blue hills, a wooded ridge
where castles, windmills, church towers and ruins stand (role "far");
villages of thatched cottages, timber-framed houses, a tavern, a smithy,
a chapel and an apothecary; walled towns with jettied town houses, a
guildhall, a gatehouse, a Gothic cathedral, a castle keep and the
hospice, whose flat crenellated roof takes the balloon. Oaks, torches,
wells, market stalls and market crosses on the cobbles; farms, windmills,
sheep, haystacks, wattle fences, standing stones and fingerposts along a
dirt road strung with a rope fence; carts parked; a river below a grassy
bank. The "ambulance" is a horse and covered cart with a red cross (its
two driving frames are the horse's stride, a lantern flickering; one big
wooden wheel); the "helicopter" is a hot-air balloon (its rotor frames
are the burner's flame, its tail rotor a pennant on the crown, its door
the basket's gate).

Same roles and engine names as the other levels (tools/scenery.py), its
own sizes and anchors. Every colour is from palette.MEDIEVAL; the keys are
the alpine level's (plus "x", road dirt), so the shared reactions work.
"""
import math
import re

import palette
from scenery import Sprite, heart, sparkle, cross, wrecks_of
from scenery import ramp_map, recolour, look_over, ghost, components, name_seed

PALETTE = {                           # all from palette.MEDIEVAL
    "k": "#1e1a16", "n": "#1e1a16",   # ink
    "U": "#2b4f8c", "H": "#4a7cc0", "G": "#7fb0e0", "g": "#b8d8f0",   # sky blues
    "w": "#fbf7ea", "m": "#fbf7ea", "W": "#ecdcb0",   # linen, parchment
    "c": "#c8c0a8", "C": "#a09880", "d": "#6e6658", "S": "#47423a",   # stone, light to dark
    "f": "#2e5a2a", "F": "#4a7f34", "l": "#78a848", "L": "#a8c860",   # greens
    "B": "#3e2716", "b": "#6a4424", "a": "#9a6a3a",   # wood
    "e": "#d8b45a", "E": "#a8823a",   # straw, thatch
    "r": "#b8282a", "R": "#7a1a1e",   # red
    "o": "#f08030",                   # flame
    "y": "#f0c840", "Y": "#fde890",   # gold, candle glow
    "u": "#2a4aa0",                   # heraldic blue
    "q": "#e8b890",                   # skin
    "t": "#5a8a9a",                   # slate
    "z": "#3a7ab0", "Z": "#24507a",   # river
    "p": "#6a3a8a",                   # royal purple
    "x": "#8a6a48", "X": "#47423a",   # road dirt; (shared drawings' accent)
}
palette.check(PALETTE, "medieval PALETTE", palette.MEDIEVAL)

LOOK = {
    "page": "#2b4f8c",
    "sky": ["#2b4f8c", "#4a7cc0", "#7fb0e0", "#b8d8f0", "#fbf7ea"],
    "stars": [], "star_count": 0,
    "sun": {"colours": ["#fde890", "#f0c840"], "halo": "#fbf7ea", "slices": False,
            "share": 0.05, "r": [8, 15], "x": 0.7, "top": 0.15},
    "clouds": 8,                      # one per sky sprite in order (cloud1-4, swallow), then cloud1-3 again
    "ranges": [
        # Far off, the high blue mountains of a storybook kingdom: snowfields,
        # aretes and gullies, misting into the plain.
        {"style": "massif", "rise": 48, "height": 100, "spread": 84, "snowline": 72,
         "snow": "#fbf7ea", "snow_shade": "#b8d8f0", "rock": "#7fb0e0", "rock_shade": "#4a7cc0",
         "rock_dark": "#2b4f8c", "foot": "#7fb0e0", "mist": [48, 60], "depth": 0.025, "seed": 0.3},
        # Then rolling farmland (js/scene.js fieldsShape): a patchwork of
        # pasture, hay, wheat and plough hedged about, copses, and far
        # buildings (any role "far" sprite) on knolls.
        {"style": "fields", "rise": 28, "height": 46, "stretch": 2.4, "band": 6, "copses": 0.35,
         "ground": "#78a848", "ground_shade": "#4a7f34", "tip": "#d8b45a", "tip_shade": "#a8823a",
         "snow": "#a8c860", "snow_shade": "#78a848", "rock": "#9a6a3a", "rock_shade": "#6a4424",
         "rock_dark": "#6a4424", "tree": "#2e5a2a", "tree_lit": "#4a7f34",
         "fill": "#7fb0e0", "haze": 0.4, "haze_rows": 12,
         "foot": "#4a7f34", "landmarks": {"share": 0.55}, "depth": 0.05, "lift": 0.29, "seed": 1.4},
        # Foothills: broadleaf woods between the farmland and the near ridge
        # (js/scene.js woodsShape), hazy with distance; they hide the
        # fields' feet when the balloon rises. `lift`: the share of the camera's
        # climb they drop by (default depth * 3 + 0.2); less keeps them higher.
        {"style": "woods", "rise": 8, "height": 16, "stretch": 1.6, "clearings": 0.85, "tree_rows": 5,
         "row_gap": 4.0, "crown": 4.2, "tree": "#4a7f34", "tree_lit": "#78a848", "tip": "#a8c860",
         "tip_shade": "#2e5a2a", "ground": "#78a848", "ground_shade": "#4a7f34", "fill": "#5a8a9a",
         "haze": 0, "foot": "#4a7f34", "depth": 0.1, "lift": 0.34, "seed": 6.2},
        # The near ridge: deeper green woods, far buildings on knolls.
        {"style": "woods", "rise": 6, "height": 16, "stretch": 1.2, "clearings": 0.75, "tree_rows": 4,
         "row_gap": 4.6, "crown": 5.0, "tree": "#2e5a2a", "tree_lit": "#4a7f34", "tip": "#78a848",
         "tip_shade": "#2e5a2a", "ground": "#a8c860", "ground_shade": "#78a848", "fill": "#5a8a9a",
         "haze": 0, "foot": "#78a848", "landmarks": {"share": 0.5}, "depth": 0.15, "lift": 0.46, "seed": 2.7},
    ],
    "verge": "#4a7f34", "grit": "#78a848",
    "sidewalk": "#a09880", "joint": "#6e6658", "walk_edge": "#c8c0a8",
    "curb": "#6e6658", "road": "#8a6a48", "centre": "#9a6a3a", "road_edge": "#a8823a",
    "sand": "#78a848", "flecks": ["#f0c840", "#fbf7ea", "#b8282a"], "surf": "#c8c0a8",
    "sea": ["#3a7ab0", "#24507a", "#2b4f8c"], "glints": ["#fbf7ea", "#b8d8f0", "#7fb0e0"],
    "wire": "#a8823a", "smoke": ["#c8c0a8", "#a09880"],
    "tree": "oak", "tree_share": {"town": 0.5, "city": 0.2},
    # Stands of pine and oak between the villages (js/scene.js).
    "forest": {"trees": ["pine", "pine_small", "oak_field", "pine_tall"], "step": [7, 15], "share": 0.6},
}


# ------------------------------------------------------------------ helpers
def red_cross(s, cx, cy, arm=3, bar=1, c="r"):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, c)
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, c)


def hsh(*n):
    """A fixed pseudo-random number in [0, 1) from integers."""
    v = 0x9E3779B9
    for k in n:
        v = ((v ^ (k & 0xFFFFFFFF)) * 0x85EBCA6B + 0xC2B2AE35) & 0xFFFFFFFF
        v ^= v >> 13
    return (v * 2654435761 & 0xFFFFFFFF) / 4294967296


def thatch(s, x0, x1, top, base):
    """A steep thatched roof: straw combed down in strokes, a thick rounded
    eave lip, a darker sedge ridge with a pegged pattern."""
    s.gable(x0, x1, top, base, "e", "E")
    cx = (x0 + x1) / 2
    for y in range(top + 1, base + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < s.w and s.g[y][x] in "eE":
                lit = s.g[y][x] == "e"
                if hsh(x, y // 3) < 0.22:                      # combed strokes, running down the slope
                    s.px(x, y, "E" if lit else "b")
                elif lit and hsh(x, y, 7) < 0.06:
                    s.px(x, y, "W")                            # a bright straw end
    for x in range(x0, x1 + 1):                                # the eave: a thick lip, its underside dark
        if 0 <= x < s.w and s.g[base][x] in "eEbW":
            s.px(x, base - 1, "E" if x > cx else "e")
            s.px(x, base, "E" if x % 2 else "b")
    for y in range(top, min(base, top + 3)):                   # the ridge cap
        for x in range(x0, x1 + 1):
            if 0 <= x < s.w and s.g[y][x] in "eEbW":
                s.px(x, y, "b" if (x + y) % 3 else "B")


def tiles(s, x0, x1, top, base, c="r", shade="R"):
    """A steep tiled roof: courses of staggered tiles, darker on the shaded
    slope, a ridge, the odd tile out of tone, a dark eave."""
    deep = {"R": "B", "d": "S", "U": "k", "E": "b"}.get(shade, shade)
    s.gable(x0, x1, top, base, c, shade)
    cx = (x0 + x1) / 2
    for y in range(top + 1, base + 1):
        course = (y - top) // 2
        for x in range(x0, x1 + 1):
            if not (0 <= x < s.w) or s.g[y][x] not in (c, shade):
                continue
            lit = x <= cx
            if (y - top) % 2 == 0:                             # the course line
                s.px(x, y, shade if lit else deep)
            elif (x + course * 2) % 4 == 0:                    # joints between tiles
                s.px(x, y, shade if lit else deep)
            elif hsh(x // 4, course) < 0.08:                   # a weathered tile
                s.px(x, y, shade if lit else c)
    s.rect(int(cx) - 1, top, int(cx) + 1, top, deep)           # the ridge
    for x in range(x0, x1 + 1):
        if 0 <= x < s.w and s.g[base][x] in (c, shade):
            s.px(x, base, deep)


def stone(s, x0, y0, x1, y1, c="c", mortar="C", shade=None):
    """Coursed stone: staggered blocks with a light top edge, the odd one
    darker or worn, a plinth and moss at the foot."""
    s.rect(x0, y0, x1, y1, c)
    for y in range(y0, y1 + 1):
        row = (y - y0) // 4
        off = 0 if row % 2 else 3
        if (y - y0) % 4 == 3:
            s.rect(x0, y, x1, y, mortar)
            continue
        for x in range(x0, x1 + 1):
            if (x - x0 - off) % 6 == 0:
                s.px(x, y, mortar)
            else:
                blk = hsh((x - x0 - off) // 6, row, x0)
                if blk < 0.08 and (y - y0) % 4 == 2:
                    s.px(x, y, mortar)                         # a darker block's lower half
                elif blk > 0.94 and (y - y0) % 4 == 0:
                    s.px(x, y, "W" if c == "c" else c)         # a lighter block catching the sun
    if y1 - y0 > 10:                                           # the plinth and a little moss
        s.rect(x0, y1 - 1, x1, y1 - 1, mortar)
        for x in range(x0, x1 + 1):
            if hsh(x, y1) < 0.18:
                s.px(x, y1 - (2 if hsh(x, 3) < 0.3 else 1), "F")
    if shade:
        s.rect(x1 - 1, y0, x1, y1, shade)


def timber(s, x0, y0, x1, y1, fill="w", beam="B"):
    """Timber framing over plaster: a sill beam and a plate, posts with
    curved braces, a middle rail, St Andrew's crosses under the windows,
    a shadow under the top plate and pegs at the joints."""
    shadow = {"w": "W", "W": "e", "e": "E"}.get(fill, fill)
    s.rect(x0, y0, x1, y1, fill)
    s.rect(x0, y0 + 1, x1, y0 + 1, shadow)                     # shadow under the plate
    s.rect(x0, y0, x1, y0, beam); s.rect(x0, y1, x1, y1, beam)
    s.rect(x0, y0, x0, y1, beam); s.rect(x1, y0, x1, y1, beam)
    mid = (y0 + y1) // 2
    posts = list(range(x0 + 6, x1, 6))
    for x in posts:
        s.rect(x, y0, x, y1, beam)
    s.rect(x0, mid, x1, mid, beam)
    for i, x in enumerate([x0] + posts):                       # under the rail: crosses and braces
        right = min(x + 6, x1)
        if right - x < 4:
            continue
        hgt = y1 - mid - 1
        for j in range(1, hgt):
            t = j / hgt
            if i % 2 == 0:                                     # a St Andrew's cross
                s.px(int(round(x + 1 + t * (right - x - 2))), mid + j, beam)
                s.px(int(round(right - 1 - t * (right - x - 2))), mid + j, beam)
            elif j <= 2:                                       # curved braces into the rail
                s.px(x + j, mid + j - 0, beam if j == 1 else shadow)
    for x in [x0] + posts + [x1]:                              # pegs
        s.px(x, mid, "b"); s.px(x, y0, "b")
    s.rect(x0, y1, x1, y1, "b"); s.rect(x0, y1 - 1, x1, y1 - 1, beam)


def crenels(s, x0, x1, y, c="c", mortar="C"):
    for x in range(x0, x1 + 1):
        if (x - x0) % 4 < 2:
            s.rect(x, y, x, y + 1, c)
            if (x - x0) % 4 == 1:
                s.px(x, y + 1, mortar)                         # each merlon shaded on its right
    s.rect(x0, y + 2, x1, y + 2, mortar)
    for x in range(x0 + 1, x1, 4):                             # machicolation corbels under the walk
        s.px(x, y + 3, mortar)


def mwin(s, x, y, w=3, h=4, glow=False, box=False):
    """A deep window, round-headed: leaded glass (a mullion and transom
    when there's room, a glint of sky), a frame in the wall's material, a
    sill; `box` adds a flower box. Now and then lit (candlelight)."""
    c = "Y" if glow else "S"
    if not hasattr(s, "wins"):
        s.wins = []
    s.wins.append((x, y, w, h))                                # lit at night (lights())
    wall = s.g[min(s.h - 1, y + h // 2)][max(0, x - 1)]
    stony = wall in "cCd"
    frame = "C" if stony else "B"
    # The surround: jambs, the arch, the sill.
    for yy in range(y + 1, y + h):
        s.px(x - 1, yy, frame); s.px(x + w, yy, frame)
    s.rect(x, y - 1, x + w - 1, y - 1, frame)
    s.px(x - 1, y, frame); s.px(x + w, y, frame)
    s.rect(x - 1, y + h, x + w, y + h, "W" if stony else "a")  # the sill
    s.rect(x, y + 1, x + w - 1, y + h - 1, c)
    s.rect(x + 1 if w > 2 else x, y, x + w - 2 if w > 2 else x + w - 1, y, c)
    if w >= 4:                                                 # leading: a mullion, a transom
        s.rect(x + w // 2 - (1 if w % 2 == 0 else 0), y + 1, x + w // 2 - (1 if w % 2 == 0 else 0), y + h - 1, "d" if not glow else "E")
    if h >= 6:
        s.rect(x, y + h // 2, x + w - 1, y + h // 2, "d" if not glow else "E")
    if not glow:
        s.px(x, y + 1, "t")                                    # a glint of sky in the glass
    if box:
        s.rect(x - 1, y + h + 1, x + w, y + h + 2, "b")
        for xx in range(x - 1, x + w + 1):
            s.px(xx, y + h, "r" if hsh(xx, y) < 0.35 else "y" if hsh(xx, y, 1) < 0.3 else "F")
            s.px(xx, y + h + 1, "F" if xx % 2 else "l")


def door(s, x, y, w, h, c="b"):
    """A planked door, round-headed, in a dark frame: iron straps, a ring."""
    s.rect(x, y + 1, x + w - 1, y + h - 1, c)
    s.rect(x + 1, y, x + w - 2, y, c)
    for xx in range(x + 1, x + w - 1, 2):                      # planks
        s.rect(xx, y + 2, xx, y + h - 1, "a" if c == "b" else "b")
    for yy in (y + 3, y + h - 3):                              # iron straps
        if y < yy < y + h - 1:
            s.rect(x, yy, x + w - 2, yy, "S")
    s.px(x + w - 2, y + h // 2, "y")
    s.rect(x - 1, y + 1, x - 1, y + h - 1, "B"); s.rect(x + w, y + 1, x + w, y + h - 1, "B")
    s.rect(x, y - 1, x + w - 1, y - 1, "B")
    s.px(x, y, "B"); s.px(x + w - 1, y, "B")
    s.rect(x - 1, y + h - 1, x + w, y + h - 1, "d")            # the step


def arch(s, x0, x1, top, spring, bottom, c, pointed=True):
    """An arched shape x0..x1 wide: full width from `spring` down to
    `bottom`, closing to a point (or a round head) at `top`."""
    cx, half = (x0 + x1 + 1) / 2, (x1 - x0 + 1) / 2
    for y in range(top, bottom + 1):
        if y >= spring:
            hw = half
        else:
            t = (spring - y) / (spring - top + 1)
            hw = half * ((1 - t) ** 0.6 if pointed else math.sqrt(max(0, 1 - t * t)))
        a, b = int(math.floor(cx - hw + 0.5)), int(math.floor(cx + hw + 0.5)) - 1
        if b >= a:
            s.rect(a, y, b, y, c)


def buttress(s, x, y0, y1, c="c", shade="C"):
    """A stepped buttress against the wall, three px wide: set-offs
    weathered back at a third and two thirds, a plinth."""
    s.rect(x, y0, x + 2, y1, c)
    s.rect(x + 2, y0, x + 2, y1, shade)
    for y in (y0 + (y1 - y0) // 3, y0 + 2 * (y1 - y0) // 3):
        s.rect(x, y, x + 2, y, "W"); s.rect(x, y + 1, x + 2, y + 1, shade)
    s.px(x, y0, shade)
    s.rect(x - 1, y1 - 2, x + 3, y1, c); s.rect(x + 3, y1 - 2, x + 3, y1, shade)


def loop(s, cx, y, c="S"):
    """A cross-shaped arrow loop, 3 wide and 7 tall."""
    s.rect(cx, y, cx, y + 6, c); s.rect(cx - 1, y + 2, cx + 1, y + 2, c)
    s.px(cx, y + 7, "C")


def ivy(s, x0, x1, y0, y1, seed=0):
    """Ivy climbing a wall, thinning towards the top."""
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)                     # 0 at the top, 1 at the foot
        for x in range(x0, x1 + 1):
            if s.g[y][x] != "." and hsh(x, y, seed) < 0.15 + 0.6 * t:
                s.px(x, y, "F" if hsh(x, y, seed + 1) < 0.6 else "f" if hsh(x, y, seed + 2) < 0.5 else "l")


def bargeboard(s, x0, x1, top, base, c="W"):
    """A carved bargeboard along both slopes of a gable, a finial at the apex."""
    cx = (x0 + x1) / 2
    rows = base - top + 1
    for i, y in enumerate(range(top, base + 1)):
        half = (x1 - x0) / 2 * (i + 1) / rows
        a, b = int(round(cx - half)), int(round(cx + half))
        s.px(a, y, c); s.px(b, y, c)
        if i % 3 == 2:
            s.px(a + 1, y, "B"); s.px(b - 1, y, "B")
    s.rect(int(cx), top - 2, int(cx) + (1 if (x1 - x0) % 2 else 0), top - 1, "B")


def shutters(s, x, y, w, h, c="u"):
    """A pair of shutters open beside a window (its surround at x-1, x+w)."""
    for xx in (x - 3, x + w + 1):
        s.rect(xx, y + 1, xx + 1, y + h - 1, c)
        s.rect(xx, y + 1 + (h - 1) // 2, xx + 1, y + 1 + (h - 1) // 2, "B")


def village_far():
    """A far village: roofs red and thatched round a church spire, a
    windmill, trees between."""
    s = Sprite(64, 30)
    houses = ((0, 20, 10, "e"), (9, 18, 12, "r"), (20, 21, 9, "e"), (44, 19, 11, "r"), (54, 21, 10, "e"))
    for x0, top, w, roof in houses:
        s.rect(x0 + 1, top + 4, x0 + w - 2, 29, "w"); s.rect(x0 + w - 3, top + 4, x0 + w - 2, 29, "W")
        s.gable(x0, x0 + w - 1, top, top + 4, roof, "E" if roof == "e" else "R")
        s.px(x0 + w // 2, top + 7, "S")
    s.rect(30, 12, 41, 29, "c"); s.rect(39, 12, 41, 29, "C")    # the church
    s.gable(29, 42, 7, 12, "t", "d")
    s.rect(31, 6, 35, 29, "c"); s.rect(35, 6, 35, 29, "C")
    for y in range(0, 6):
        half = (y + 1) / 6 * 2.5
        s.rect(int(33 - half), y, int(33 + half), y, "d")
    s.rect(32, 9, 33, 11, "S"); s.rect(37, 17, 38, 21, "S")
    for cx, cy in ((26, 24), (43, 25), (61, 22)):              # trees
        s.disc(cx, cy, 2.6, "F"); s.px(cx + 1, cy - 1, "l")
    return s


def sconce(s, x, y):
    """A torch in an iron bracket on a wall, its flame at (x, y)-(x+2, y+3)."""
    s.px(x + 1, y, "y"); s.rect(x, y + 1, x + 2, y + 2, "o"); s.px(x + 1, y + 2, "Y")
    s.rect(x + 1, y + 3, x + 1, y + 5, "B"); s.rect(x, y + 4, x + 2, y + 4, "S")


def banner(s, x, y, field="r", charge="y", h=9):
    """A hanging banner on a pole with a swallowtail."""
    s.rect(x, y, x + 5, y + h - 2, field)
    s.px(x, y + h - 1, field); s.px(x + 5, y + h - 1, field)
    s.rect(x + 2, y + 2, x + 3, y + 4, charge)
    s.rect(x - 1, y - 1, x + 6, y - 1, "B")


# --------------------------------------------------------------- the wheel
def wheel(turn):
    """A wooden cart wheel, 15x15: an iron-shod rim, spokes, a hub."""
    s = Sprite(15, 15)
    for y in range(15):
        for x in range(15):
            d = math.hypot(x + 0.5 - 7.5, y + 0.5 - 7.5)
            if 6 < d <= 7.5:
                s.px(x, y, "S" if d > 7 else "b")
    a0 = 0 if turn == 0 else math.pi / 6
    for k in range(6):
        a = a0 + k * math.pi / 3
        for r in range(2, 7):
            s.px(int(round(7 + math.cos(a) * r)), int(round(7 + math.sin(a) * r)), "a")
    s.rect(6, 6, 8, 8, "B"); s.px(7, 7, "S")
    return s


# --------------------------------------------- the "ambulance": horse and cart
# A covered cart with a red cross on its canvas, a monk at the reins, a
# bay horse in a red harness. One big wheel; the horse's legs stride in
# the two driving frames (and stand in the parked one); a lantern on the
# cart's front flickers.
AMB_W, AMB_H = 70, 30
WHEELS = [[16, 22]]


def ambulance(frame):
    s = Sprite(AMB_W, AMB_H)
    # The canvas hood on its hoops, the red cross.
    for y in range(2, 14):
        for x in range(2, 31):
            if ((x + 0.5 - 16.5) / 15) ** 2 + ((y + 0.5 - 15) / 13) ** 2 <= 1:
                s.px(x, y, "w" if x < 24 else "W")
    for x in (6, 12, 19, 26):
        for y in range(2, 14):
            if s.g[y][x] in "wW":
                s.px(x, y, "W" if s.g[y][x] == "w" else "c")
    red_cross(s, 15, 8, 3, 1)
    # The bed: planks, side boards, the shafts to the horse.
    s.rect(1, 14, 32, 18, "a"); s.rect(1, 18, 32, 18, "b"); s.rect(1, 14, 32, 14, "b")
    for x in range(4, 32, 5):
        s.rect(x, 15, x, 17, "b")
    s.rect(30, 12, 34, 13, "b")                                # the driver's bench
    for i in range(17):                                        # the shafts
        s.px(33 + i, 16 + i // 9, "B")
    # The monk at the reins: brown habit, hood up.
    s.rect(30, 5, 33, 11, "b"); s.rect(30, 3, 32, 5, "b"); s.rect(32, 4, 33, 5, "q")
    s.rect(33, 8, 36, 8, "q")                                  # hands
    for i in range(16):                                        # the reins
        s.px(36 + i, 8 + i // 5, "B")
    # A torch held up in the other hand (after dark it lights the road
    # round the cart: the `torch` anchor, js/scene.js beamArt); the flame
    # flickers in the driving frames.
    s.rect(35, 4, 35, 9, "B"); s.px(35, 3, "b")
    s.rect(34, 1, 36, 2, "o"); s.px(35, 2, "Y")
    s.px({1: 34, 2: 36}.get(frame, 35), 0, "y"); s.px(35, 1, "y")
    # The horse: a bay with a dark mane and tail, facing right.
    for y in range(9, 22):
        for x in range(42, 66):
            if ((x + 0.5 - 53.5) / 10.5) ** 2 + ((y + 0.5 - 15) / 5.6) ** 2 <= 1:
                s.px(x, y, "b" if y < 18 else "B")
    for y in range(11, 20):                                    # the chest
        s.rect(62, y, 64 - abs(y - 15) // 3, y, "b")
    for y in range(3, 14):                                     # the neck, arched up and forward
        x0 = int(round(59 + (13 - y) * 0.4)); x1 = int(round(64 + (13 - y) * 0.2))
        s.rect(x0, y, x1, y, "b")
        s.rect(x0 - 1, y, x0, y, "B")                          # the mane along its crest
    rows = {1: (63, 66), 2: (63, 67), 3: (63, 68), 4: (64, 69), 5: (65, 69), 6: (66, 69), 7: (66, 69), 8: (67, 69)}
    for y, (x0, x1) in rows.items():                           # the head, long, nose down
        s.rect(x0, y, x1, y, "b")
    s.rect(68, 6, 69, 8, "B"); s.px(69, 7, "k")                # muzzle, nostril
    s.px(63, 0, "B"); s.px(64, 0, "b")                         # ears
    s.px(65, 2, "k")                                           # eye
    s.rect(66, 1, 66, 6, "r"); s.rect(66, 6, 69, 6, "r")       # bridle
    for i, y in enumerate(range(11, 24)):                      # the tail, falling
        s.rect(42 - i // 4, y, 43 - i // 5, y, "B")
    s.rect(60, 10, 61, 18, "r"); s.rect(45, 11, 59, 11, "r")   # collar and harness
    s.rect(48, 10, 55, 14, "w"); red_cross(s, 51, 12, 1, 0)    # a saddle cloth with a cross
    # Legs, two px thick: standing, or mid-stride (the frames swap pairs).
    legs = {None: ((45, 0), (49, 0), (58, 0), (62, 0)),
            1: ((44, -2), (50, 2), (57, 2), (63, -2)),
            2: ((46, 2), (48, -2), (59, -2), (61, 2))}[frame]
    for k, (x, lean) in enumerate(legs):
        far = k in (1, 3)
        for i, y in enumerate(range(19, 29)):
            dx = (lean * i) // 9
            s.rect(x + dx, y, x + dx + 1, y, "B" if far else "b")
        s.rect(x + lean, 29, x + lean + 1, 29, "S")
    # Detail: the canvas sagging between its hoops, rope ties, the rear
    # opening drawn shut; iron on the bed; a bucket slung under it; the
    # horse's coat lit along its back, a blanket fringe, a dark mane.
    for x in range(3, 31):
        if s.g[13][x] in "wWc":
            s.px(x, 13, "W" if s.g[13][x] == "w" else "c")
        if s.g[3][x] in "wW" and x not in (6, 12, 19, 26):
            s.px(x, 3, "w" if x < 24 else "W")
    for x in (6, 12, 19, 26):
        s.px(x, 14, "e")
    for y in range(6, 13):
        s.px(3 if y % 2 else 4, y, "c")                        # the drawstring
    s.rect(1, 14, 2, 18, "S"); s.rect(31, 14, 32, 18, "S")     # iron corners
    s.rect(25, 19, 27, 21, "C"); s.rect(25, 19, 27, 19, "S")   # a bucket
    for x in range(44, 61):
        if s.g[9][x] == "b" or s.g[10][x] == "b":
            s.px(x, 10 if s.g[9][x] != "b" else 9, "a")
    for x in range(48, 56):
        s.px(x, 15, "r" if x % 2 else "y")                     # the cloth's fringe
    return s


def rear_door():
    """The cart's tailboard, let down."""
    s = Sprite(6, 8)
    s.rect(2, 0, 4, 7, "a"); s.rect(2, 3, 4, 3, "b"); s.rect(1, 0, 1, 1, "S")
    return s


# ------------------------------------------ the "helicopter": a hot-air balloon
# Red and gold gores, a blue band, a canvas skirt, ropes to a wicker
# basket. The burner's flame (rotor1-3: a pilot light, then a small and a
# full burn, rising from the burner into the dark mouth) is drawn at the
# mast; a pennant (tail_rotor1/2) trails from a staff on the crown; the
# basket's gate opens (heli_door). Both play at HELI_FPS, not a rotor's
# blur.
HELI_W, HELI_H = 44, 68
HELI_MAST = [22, 49]       # the flame sprite's centre: its foot on the burner (row 51)
HELI_TAIL = [18, -4]       # the pennant sprite's centre: its staff on the crown
HELI_FPS = 6
HELI_SKID = 22
HELI_DOOR = 22
HELI_DOOR_AT = [9, 57]


def helicopter(frame):
    s = Sprite(HELI_W, HELI_H)
    cx, cy, rx, ry = 22, 21, 20.5, 21
    for y in range(0, 47):
        if y <= 38:
            half = rx * math.sqrt(max(0, 1 - ((y + 0.5 - cy) / ry) ** 2))
        else:                                                  # the neck narrowing to the mouth
            half = max(6, rx * math.sqrt(max(0, 1 - ((38.5 - cy) / ry) ** 2)) - (y - 38) * 0.9)
        for x in range(int(round(cx - half)), int(round(cx + half))):
            lon = math.asin(max(-1, min(1, (x + 0.5 - cx) / max(1, half))))
            gore = int((lon / math.pi + 0.5) * 8)
            c = ("r" if gore % 2 else "y") if y < 41 else "e"
            if x > cx + half * 0.45:                          # the shaded side
                c = {"r": "R", "y": "E", "e": "E"}[c]
            s.px(x, y, c)
    for x in range(2, 43):                                     # the blue band, gold studs
        if s.g[28][x] != ".":
            s.rect(x, 27, x, 29, "u")
            if x % 4 == 0:
                s.px(x, 28, "y")
    s.rect(18, 0, 26, 1, "y")                                  # the crown
    # The mouth: dark inside, lit by the burner while flying.
    s.rect(19, 45, 25, 46, {1: "o", 2: "y"}.get(frame, "B"))
    # Ropes, the burner frame, the basket.
    for i in range(9):
        s.px(16 + i // 6, 47 + i, "B"); s.px(28 - i // 6, 47 + i, "B")
        s.px(20, 47 + i, "B"); s.px(24, 47 + i, "B")
    s.rect(19, 52, 25, 52, "S")
    s.rect(15, 56, 29, 67, "a"); s.rect(15, 56, 29, 56, "B")
    for y in range(57, 68):
        for x in range(15, 30):
            if (x + y * 2) % 4 == 0:
                s.px(x, y, "b")
    s.rect(14, 56, 14, 57, "B"); s.rect(30, 56, 30, 57, "B")
    s.rect(16, 54, 17, 55, "u"); s.rect(26, 54, 27, 55, "q")   # two heads over the rim
    s.px(16, 53, "B"); s.px(27, 53, "B")
    return s


def heli_door():
    """The basket's gate swung open beside it."""
    s = Sprite(7, 10)
    s.rect(0, 0, 5, 9, "a"); s.rect(0, 0, 5, 0, "B")
    for y in range(1, 10):
        for x in range(6):
            if (x + y * 2) % 4 == 0:
                s.px(x, y, "b")
    return s


def flame(size):
    """The burner's flame, 3x8 with its foot on the bottom row: a pilot
    light, a small burn, or a full one licking up into the mouth."""
    s = Sprite(3, 8)
    s.px(1, 7, "u")                                            # the blue root at the nozzle
    if size == 0:
        s.px(1, 6, "y")
        return s
    h = 4 if size == 1 else 7                                  # rows above the root
    for i in range(h):
        y = 6 - i
        tip = i >= h - 2
        if tip:
            s.px(1, y, "y" if i == h - 1 else "o")
        else:
            s.px(0, y, "o"); s.px(1, y, "Y"); s.px(2, y, "o")
    return s


def pennant(wave):
    """A red pennant trailing left from a staff (right column), tapering
    to a point; the two frames ripple it in opposite phase."""
    s = Sprite(10, 8)
    s.rect(9, 0, 9, 7, "B")
    s.px(9, 0, "y")                                            # a gilt finial
    for d in range(1, 10):                                     # columns out from the staff
        x = 9 - d
        rows = 3 if d <= 3 else 2 if d <= 6 else 1
        off = (0, 0, 1, 1, 1, 0, 0, 0, 1)[d - 1] if wave == 0 else (0, 0, 0, 0, 1, 1, 1, 1, 0)[d - 1]
        for k in range(rows):
            s.px(x, 1 + off + k, "R" if k == rows - 1 and rows > 1 else "r")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A brother of the hospital: brown habit, hood back, a red cross."""
    s = Sprite(9, 14)
    s.rect(3, 1, 5, 1, "B")
    s.rect(3, 2, 5, 4, "q"); s.px(5, 3, "n")
    s.rect(2, 5, 6, 12, "b"); s.rect(2, 5, 2, 7, "B")
    s.px(4, 6, "r"); s.rect(3, 7, 5, 7, "r"); s.px(4, 8, "r")
    s.rect(2, 9, 6, 9, "e")                                    # rope belt
    s.rect(6, 6, 7, 7, "q")
    if step == 0:
        s.px(2, 13, "B"); s.px(6, 13, "B")
    else:
        s.rect(3, 13, 5, 13, "B")
    return s


def stretcher(loaded):
    """A litter: two poles and a canvas sling."""
    s = Sprite(20, 10)
    if loaded:
        s.rect(3, 3, 14, 5, "p"); s.rect(3, 5, 14, 5, "R")     # a blanket
        s.rect(15, 3, 17, 5, "q"); s.px(16, 3, "n")
    s.rect(0, 6, 19, 6, "b"); s.rect(2, 7, 17, 7, "W")
    s.px(0, 7, "B"); s.px(19, 7, "B")
    return s


# ---------------------------------------------------------------- villages
def cottage(wall="w", door_c="b"):
    """A thatched cottage: whitewashed wattle and daub between corner posts,
    flower boxes, a rose round the door, a bench, a water butt."""
    def draw():
        s = Sprite(40, 34)
        s.rect(4, 16, 35, 33, wall); s.rect(34, 16, 35, 33, "W")
        s.rect(4, 18, 35, 18, "W")                             # the shade under the eave
        s.rect(4, 16, 4, 33, "B"); s.rect(35, 16, 35, 33, "B")
        for x in range(5, 34):                                 # a tarred plinth
            s.px(x, 32, "C"); s.px(x, 33, "d")
        thatch(s, 0, 39, 1, 18)
        s.rect(29, 2, 31, 8, "C"); s.rect(28, 2, 32, 2, "d"); s.px(30, 3, "d")   # chimney and its pot
        door(s, 15, 23, 6, 10, door_c)
        mwin(s, 8, 22, 4, 4, True, box=True); mwin(s, 26, 22, 4, 4, box=True)
        for y in range(19, 32):                                # a rose climbing by the door
            for x in (13, 14, 22, 23):
                if hsh(x, y) < 0.45 and s.g[y][x] in "wWC":
                    s.px(x, y, "r" if hsh(x, y, 1) < 0.3 else "F")
        s.rect(7, 30, 12, 30, "a"); s.px(7, 31, "b"); s.px(12, 31, "b")   # a bench
        s.rect(36, 27, 39, 33, "a"); s.rect(36, 28, 39, 28, "B"); s.rect(36, 32, 39, 32, "B")   # the water butt
        s.rect(37, 26, 38, 26, "z")
        return s
    return draw


def timber_house(fill="w", roof="r"):
    """A two-storey house: timber upper floor over stone, shuttered windows,
    a flower box, a carved bargeboard, a chimney."""
    def draw():
        s = Sprite(36, 46)
        stone(s, 3, 30, 32, 45, "c", "C")
        timber(s, 1, 14, 34, 29, fill, "B")
        s.rect(0, 29, 35, 29, "B")
        for x in range(1, 35, 6):
            s.px(x, 30, "B")                                   # jetty brackets
        if roof == "r":
            tiles(s, 0, 35, 0, 14)
        else:
            thatch(s, 0, 35, 0, 14)
        bargeboard(s, 0, 35, 1, 14, "W" if roof == "r" else "B")
        s.rect(26, 2, 28, 7, "C"); s.rect(25, 1, 29, 1, "d")
        mwin(s, 4, 18, 4, 5, True); mwin(s, 26, 18, 4, 5, box=True); mwin(s, 15, 17, 4, 5)
        door(s, 14, 35, 7, 11)
        mwin(s, 6, 35, 3, 4); mwin(s, 26, 35, 3, 4, True)
        s.rect(23, 42, 25, 44, "a"); s.rect(23, 40, 25, 41, "F"); s.px(24, 39, "r")   # a potted shrub
        return s
    return draw


def stone_house():
    """A stone cottage with a slate roof, a lean-to woodshed stacked with
    logs, a flower box, a smoking chimney pot."""
    s = Sprite(40, 32)
    stone(s, 3, 12, 30, 31, "c", "C", "C")
    tiles(s, 0, 33, 0, 12, "t", "d")
    s.rect(31, 20, 39, 31, "S"); s.rect(31, 18, 39, 19, "b")  # the woodshed
    s.rect(31, 18, 39, 18, "B")
    for x in (31, 39):
        s.rect(x, 20, x, 31, "b")
    for y in range(22, 31, 3):                                # stacked logs, ends out
        for x in range(32, 39, 2):
            s.px(x, y, "a"); s.px(x + 1, y, "e"); s.px(x, y + 1, "b"); s.px(x + 1, y + 1, "a")
    door(s, 15, 22, 6, 10)
    mwin(s, 7, 18, 4, 4, box=True); mwin(s, 24, 18, 4, 4, True)
    s.rect(5, 3, 7, 8, "C"); s.rect(4, 2, 8, 2, "d")
    return s


def apothecary():
    """The apothecary: a timber shop under tiles, a bow of glass with jars
    and herbs, a striped awning, a hanging sign of a green cross."""
    s = Sprite(56, 42)
    stone(s, 2, 26, 53, 41, "c", "C")
    timber(s, 2, 10, 53, 25, "W", "B")
    tiles(s, 0, 55, 0, 10)
    s.rect(4, 29, 30, 38, "S"); s.rect(3, 28, 31, 28, "B"); s.rect(3, 39, 31, 39, "a")   # the shop window
    for x in range(10, 30, 7):
        s.rect(x, 29, x, 38, "B")
    for x in range(5, 30, 3):                                  # jars on two shelves, herbs hung above
        s.rect(x, 33, x + 1, 35, ("l", "z", "e", "r", "p")[x % 5]); s.px(x, 32, "c")
        s.rect(x, 36, x + 1, 36, "a")
        s.px(x + 1, 29, "F"); s.px(x + 1, 30, "l" if x % 2 else "F")
    s.rect(4, 37, 29, 37, "C")
    for x in range(3, 32):                                     # the awning
        s.px(x, 26, "F" if (x // 3) % 2 else "w"); s.px(x, 27, "F" if (x // 3) % 2 else "w")
    door(s, 36, 29, 8, 12)
    s.rect(47, 14, 55, 14, "B"); s.rect(49, 15, 49, 16, "B"); s.rect(53, 15, 53, 16, "B")
    s.rect(47, 17, 55, 24, "W"); s.rect(47, 17, 55, 17, "y")   # the sign: a green cross
    red_cross(s, 51, 21, 2, 1, "F")
    mwin(s, 8, 14, 4, 5, True); mwin(s, 24, 14, 4, 5, box=True); mwin(s, 40, 14, 4, 5)
    s.rect(46, 37, 49, 41, "a"); s.rect(46, 34, 49, 36, "F"); s.px(47, 33, "L")   # a tub of herbs
    return s


def tavern():
    """A tavern: thatch, a timber front, a gilt tankard sign on a bracket,
    lit windows with boxes, a bench and barrels, a lantern by the door."""
    s = Sprite(56, 44)
    timber(s, 2, 16, 53, 43, "W", "B")
    thatch(s, 0, 55, 0, 17)
    s.rect(44, 3, 47, 10, "C"); s.rect(43, 2, 48, 2, "d")
    door(s, 22, 32, 9, 11)
    sconce(s, 33, 31)
    mwin(s, 6, 22, 5, 5, True, box=True); mwin(s, 40, 22, 5, 5, True, box=True)
    mwin(s, 8, 34, 5, 5, True); mwin(s, 40, 34, 5, 5)
    s.rect(0, 19, 6, 19, "B"); s.rect(1, 20, 1, 21, "B"); s.rect(5, 20, 5, 21, "B")
    s.rect(0, 22, 4, 28, "y"); s.rect(1, 23, 3, 27, "W"); s.rect(4, 24, 5, 26, "y")   # the tankard
    s.rect(1, 22, 3, 22, "w"); s.px(0, 21, "w")                # its froth
    s.rect(14, 40, 20, 40, "a"); s.px(14, 41, "b"); s.px(20, 41, "b")   # a bench
    for x in (35, 45):
        s.rect(x, 37, x + 5, 43, "a"); s.rect(x, 39, x + 5, 39, "B"); s.rect(x, 42, x + 5, 42, "B")
        s.rect(x + 1, 37, x + 1, 43, "e")
    return s


def smithy():
    """A smithy: an open forge glowing under a lean-to with sparks, an
    anvil, tongs and hammers on the wall, a horseshoe sign, a trough."""
    s = Sprite(46, 34)
    stone(s, 2, 12, 26, 33, "c", "C")
    tiles(s, 0, 28, 0, 12, "t", "d")
    s.rect(22, 0, 26, 9, "d"); s.rect(21, 0, 27, 0, "S")       # the forge chimney
    s.rect(27, 14, 45, 15, "b"); s.rect(27, 14, 45, 14, "B")   # lean-to roof
    s.rect(27, 16, 45, 33, "S")
    s.rect(43, 16, 44, 33, "b")
    s.rect(28, 24, 34, 33, "d"); s.rect(28, 24, 34, 24, "C")   # the forge, glowing
    s.rect(29, 25, 33, 27, "o"); s.rect(30, 25, 32, 26, "Y")
    s.px(30, 22, "y"); s.px(32, 20, "o"); s.px(29, 19, "y")    # sparks
    s.rect(37, 28, 42, 29, "C"); s.rect(38, 30, 40, 33, "C"); s.rect(36, 28, 37, 28, "C")   # anvil
    s.rect(37, 28, 42, 28, "c")
    for x in (36, 38, 40):                                     # tools on the wall
        s.rect(x, 18, x, 23, "a"); s.px(x, 18, "C"); s.px(x + 1, 18, "C")
    door(s, 9, 22, 7, 11)
    mwin(s, 19, 19, 3, 4, True)
    s.rect(3, 16, 7, 16, "B"); s.rect(4, 17, 4, 17, "B")       # a horseshoe sign
    for x, y in ((3, 18), (3, 19), (4, 20), (5, 20), (6, 20), (7, 19), (7, 18)):
        s.px(x, y, "C")
    s.rect(18, 29, 25, 33, "b"); s.rect(19, 29, 24, 29, "z")   # the trough
    return s


def chapel():
    """A village chapel: stone between buttresses, a bellcote with its
    bell, lancets of coloured glass, a gilded cross, a churchyard stone."""
    s = Sprite(40, 52)
    stone(s, 3, 22, 36, 51, "c", "C", "C")
    tiles(s, 1, 38, 10, 22, "t", "d")
    s.rect(17, 0, 22, 12, "c"); s.rect(17, 0, 22, 1, "C"); s.rect(22, 0, 22, 12, "C")   # bellcote
    arch(s, 18, 21, 3, 5, 9, "S", pointed=False)
    s.rect(19, 6, 20, 8, "y"); s.px(19, 9, "E")
    buttress(s, 3, 26, 51); buttress(s, 34, 26, 51)
    door(s, 16, 41, 8, 11)
    arch(s, 15, 24, 37, 40, 41, "C", pointed=True)
    door(s, 16, 41, 8, 11)
    for x in (9, 28):                                          # lancets of coloured glass
        arch(s, x, x + 2, 27, 29, 37, "u")
        s.px(x + 1, 30, "r"); s.px(x + 1, 33, "y"); s.px(x, 35, "r"); s.px(x + 2, 35, "r")
        s.rect(x - 1, 38, x + 3, 38, "W")
    s.px(20, 31, "y"); s.rect(19, 32, 21, 32, "y"); s.rect(20, 33, 20, 35, "y")   # a gilded cross
    return s


# ----------------------------------------------------------------- the town
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """The hospice: a great stone hall between stepped buttresses, lancet
    windows in pairs over string courses, a flat battlemented roof where
    the balloon comes down, a stair turret flying the red cross, and the
    gate for the sick: a pointed arch of dressed voussoirs over studded
    doors, the portcullis drawn up, a red-cross shield and torches."""
    s = Sprite(90, 72)
    stone(s, 0, 16, 89, 71, "c", "C", "C")
    s.rect(0, 14, 89, 15, "d")
    for x in range(1, 89, 3):                                  # a corbel table under the parapet
        s.px(x, 16, "d"); s.px(x + 1, 17, "C")
    for x in range(34, 87, 4):                                 # battlements, clear of the landing
        if not 36 <= x <= 84:
            s.rect(x, 12, x + 1, 13, "c")
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "C")            # the roof walk
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "d")
    for x in range(lo, hi + 1, 6):
        s.px(x, HOSPITAL_PAD, "e")
    stone(s, 3, 0, 29, 13, "c", "C", "C")                       # the stair turret
    crenels(s, 3, 29, 0)
    door(s, 21, 5, 6, 9)
    loop(s, 8, 4)
    s.rect(10, 0, 10, 3, "B")
    banner(s, 11, 1, "w", "r", 8)
    # String courses: sill courses under each floor of windows.
    for y in (31, 47):
        s.rect(0, y, 89, y, "W"); s.rect(0, y + 1, 89, y + 1, "C")
    # Buttresses between the bays (the one over the gate stands on a corbel).
    for b in (0, 18, 36, 54):
        buttress(s, b, 18, 71)
    buttress(s, 72, 18, 46)
    s.rect(72, 47, 74, 48, "d")
    s.rect(87, 18, 89, 71, "C")
    for b in (0, 18, 36, 54, 72):                              # paired lancets in every bay
        for dx in (5, 11):
            x = b + dx
            if x > 85:
                continue
            mwin(s, x, 20, 3, 9, hsh(x, 20) < 0.3)
            if b >= 54 and dx == 11 and b == 54 or (b == 72 and dx == 5):
                continue                                       # the shield's place over the gate
            mwin(s, x, 35, 3, 10, hsh(x, 35) < 0.45)
    for b in (0, 18, 36):                                      # the ward on the ground floor
        for dx in (5, 11):
            mwin(s, b + dx, 54, 3, 8, hsh(b, dx) < 0.5)
    # The gate: dressed voussoirs, the portcullis drawn up, studded doors.
    arch(s, 60, 80, 50, 58, 71, "W")
    for y in range(50, 72):
        for x in range(60, 81):
            if s.g[y][x] == "W" and (x + y) % 3 == 0:
                s.px(x, y, "C")
    arch(s, 62, 78, 52, 59, 71, "S")
    for x in range(63, 78, 3):                                 # portcullis teeth showing
        s.rect(x, 53, x, 57, "d"); s.px(x, 58, "d")
    s.rect(62, 55, 78, 55, "d")
    s.rect(62, 59, 78, 71, "b")
    for x in range(63, 78, 2):
        s.rect(x, 60, x, 71, "a")
    s.rect(70, 59, 70, 71, "B")
    for y in (62, 68):
        s.rect(62, y, 78, y, "S")
        for x in range(63, 78, 3):
            s.px(x, y - 1, "d")
    s.px(68, 65, "y"); s.px(72, 65, "y")
    s.rect(60, 71, 80, 71, "d")
    s.rect(66, 38, 74, 46, "w"); s.rect(67, 47, 73, 47, "w"); s.rect(69, 48, 71, 48, "w")   # the shield
    s.rect(66, 38, 74, 38, "y")
    red_cross(s, 70, 43, 3, 1)
    sconce(s, 57, 58); sconce(s, 81, 58)                       # torches either side of the gate
    ivy(s, 0, 9, 50, 70, 3)
    for x in (51, 84):                                         # pots of herbs by the walls
        s.rect(x, 69, x + 3, 71, "a"); s.rect(x, 69, x + 3, 69, "b")
        s.rect(x, 66, x + 3, 68, "F"); s.px(x + 1, 66, "l"); s.px(x + 2, 65, "L")
    return s


def townhouse(fill, roof="r", storeys=3):
    """A tall town house: a stone ground floor with a shop, timber storeys
    with shuttered windows and flower boxes, a steep gable to the street
    with a carved bargeboard and a hoist beam over the loft door."""
    def draw():
        h = 18 + storeys * 14 + 14
        s = Sprite(32, h)
        tiles(s, 2, 29, 2, 17, roof, "R" if roof == "r" else "d")
        bargeboard(s, 2, 29, 2, 17)
        s.rect(21, 5, 23, 10, "C"); s.rect(21, 4, 23, 4, "d")    # a chimney
        door(s, 13, 9, 5, 8, "b")                                # the loft door, the hoist beam
        s.rect(15, 6, 21, 6, "B"); s.rect(21, 7, 21, 10, "e"); s.rect(20, 11, 22, 12, "a")
        shade = {"w": "u", "e": "F", "W": "r"}.get(fill, "u")
        y = 18
        for k in range(storeys):
            inset = storeys - 1 - k
            timber(s, 1 + inset // 2, y, 30 - inset // 2, y + 13, fill, "B")
            for wx in (6, 22):
                lit = hsh(k, wx, h) < 0.4
                mwin(s, wx, y + 4, 4, 6, lit, box=(k + wx // 6) % 2 == 0)
                if not lit and inset == 0:
                    shutters(s, wx, y + 4, 4, 6, shade)
            for px_ in range(2 + inset // 2, 30 - inset // 2, 6):   # jetty brackets
                s.px(px_, y + 14, "B")
            y += 14
        stone(s, 3, y, 28, h - 1, "c", "C")
        door(s, 13, y + 3, 6, h - y - 3)
        if fill == "w":                                        # a draper: an awning, a stall board
            s.rect(3, y + 2, 11, y + 3, "r")
            for x in range(3, 12, 2):
                s.px(x, y + 2, "w"); s.px(x, y + 4, "r")
            s.rect(4, y + 5, 10, y + 9, "S")
            s.rect(4, y + 6, 10, y + 7, "u"); s.rect(5, y + 8, 9, y + 8, "p")
            s.rect(3, y + 10, 11, y + 10, "a")
            mwin(s, 23, y + 4, 3, 5, True)
        elif fill == "e":                                      # a baker: a sign of a pretzel
            s.rect(2, y + 1, 9, y + 1, "B"); s.px(3, y + 2, "B"); s.px(8, y + 2, "B")
            s.rect(2, y + 3, 9, y + 8, "W"); s.rect(2, y + 3, 9, y + 3, "b")
            for x, yy in ((4, 5), (5, 4), (6, 5), (7, 4), (8, 5), (5, 6), (7, 6), (6, 7), (4, 6), (8, 6)):
                s.px(x, y + yy, "E")
            mwin(s, 23, y + 4, 3, 5, True)
        else:
            mwin(s, 6, y + 4, 4, 5, hsh(h, 2) < 0.5, box=True)
            mwin(s, 23, y + 4, 3, 5, True)
        return s
    return draw


def guildhall():
    """A guildhall: an open arcade of round arches on columns (crates and
    a lantern in its shade), a timbered great hall with boxed windows and
    guild banners, a clock tower through the roof under a blue spire with
    a gilt weathervane, the guild's arms over the middle arch."""
    O = 8
    s = Sprite(64, 74 + O)
    tiles(s, 0, 63, O, 22 + O)
    s.rect(28, 4 + O, 35, 22 + O, "c"); s.rect(35, 4 + O, 35, 22 + O, "C")   # the clock tower
    s.rect(27, 4 + O, 36, 4 + O, "W"); s.rect(27, 5 + O, 36, 5 + O, "C")
    s.gable(27, 36, 1, 3 + O, "u", "U")
    for y in range(3, 3 + O, 3):
        s.rect(27, y, 36, y, ".") if False else None
        for x in range(27, 37):
            if s.g[y][x] in "uU":
                s.px(x, y, "U" if s.g[y][x] == "u" else "k")
    s.px(31, 0, "y"); s.px(32, 0, "y")
    s.disc(32, 13.5 + O, 3.6, "y"); s.disc(32, 13.5 + O, 2.9, "w")   # the clock face
    for x, y in ((31, 10), (32, 10), (34, 13), (34, 14), (31, 16), (32, 16), (29, 13), (29, 14)):
        s.px(x, y + O, "C")                                    # hour marks
    s.rect(31, 11 + O, 31, 13 + O, "k"); s.rect(32, 13 + O, 33, 13 + O, "k")   # hands
    timber(s, 1, 23 + O, 62, 50 + O, "W", "B")
    for x in range(6, 60, 10):
        mwin(s, x, 29 + O, 4, 9, hsh(x, 3) < 0.35, box=True)
    for x in (2, 52):
        banner(s, x + 3, 25 + O, "u", "y", 10)
    s.rect(0, 51 + O, 63, 51 + O, "W"); s.rect(0, 52 + O, 63, 52 + O, "c")   # the cornice, dentils
    for x in range(0, 64, 2):
        s.px(x, 53 + O, "C")
    stone(s, 1, 54 + O, 62, 73 + O, "c", "C")
    for i, x in enumerate(range(4, 60, 12)):                   # the arcade
        arch(s, x, x + 8, 57 + O, 61 + O, 73 + O, "S", pointed=False)
        s.px(x + 4, 56 + O, "W"); s.px(x + 4, 55 + O, "W")     # keystone
        s.rect(x + 4, 58 + O, x + 4, 59 + O, "B"); s.px(x + 4, 60 + O, "Y")   # a lantern hung inside
        s.rect(x + 1, 61 + O, x + 7, 73 + O, "S")
        if i % 2 == 0:                                         # crates and sacks in the shade
            s.rect(x + 1, 69 + O, x + 4, 73 + O, "a"); s.rect(x + 1, 71 + O, x + 4, 71 + O, "b")
            s.rect(x + 5, 70 + O, x + 7, 73 + O, "W"); s.px(x + 6, 69 + O, "W")
    for x in range(2, 64, 12):                                 # column capitals and bases
        s.rect(x, 60 + O, x + 2, 60 + O, "W"); s.rect(x, 72 + O, x + 2, 73 + O, "C")
    s.rect(28, 44 + O, 35, 49 + O, "r"); s.rect(29, 50 + O, 34, 50 + O, "r")   # the guild's arms
    s.rect(30, 45 + O, 33, 48 + O, "y"); s.rect(27, 43 + O, 36, 43 + O, "y")
    return s


def gatehouse():
    """A town gatehouse: twin round towers under slate cones with
    pennants, arrow loops, a crenellated wall walk with machicolations,
    a pointed gate with the portcullis half down, the town's arms."""
    O = 8
    s = Sprite(60, 82 + O)
    stone(s, 0, 36 + O, 59, 81 + O, "c", "C")
    crenels(s, 0, 59, 33 + O)
    for x0 in (2, 40):                                         # the towers
        stone(s, x0, 10 + O, x0 + 17, 81 + O, "c", "C", "C")
        s.rect(x0, 10 + O, x0 + 1, 81 + O, "W")               # their round sides catching the light
        s.rect(x0 + 15, 10 + O, x0 + 17, 81 + O, "C"); s.rect(x0 + 17, 10 + O, x0 + 17, 81 + O, "d")
        s.rect(x0 - 1, 10 + O, x0 + 18, 11 + O, "C")
        tiles(s, x0 - 1, x0 + 18, O, 10 + O, "t", "d")
        s.rect(x0 + 8, 1, x0 + 8, O, "B")
        for i in range(6):
            s.rect(x0 + 9 + i, 1 + (i % 3 == 1), x0 + 9 + i, 2 + (i < 3), "u")
        for y in (18, 34, 52):
            loop(s, x0 + 8, y + O)
    # The gate: dressed voussoirs, the portcullis half down.
    arch(s, 20, 39, 46 + O, 56 + O, 81 + O, "W")
    for y in range(46 + O, 82 + O):
        for x in range(20, 40):
            if s.g[y][x] == "W" and (x + y) % 3 == 0:
                s.px(x, y, "C")
    arch(s, 22, 37, 48 + O, 57 + O, 81 + O, "S")
    for y in range(66 + O, 82 + O):                            # the road through, lit beyond
        s.rect(24, y, 35, y, "k" if y < 72 + O else "d")
    s.rect(24, 76 + O, 35, 81 + O, "x")
    for x in range(23, 37, 3):                                 # the portcullis
        s.rect(x, 50 + O, x, 68 + O, "d"); s.px(x, 69 + O, "d"); s.px(x, 70 + O, "S")
    for y in range(52 + O, 69 + O, 4):
        s.rect(22, y, 37, y, "d")
    s.rect(26, 38 + O, 33, 44 + O, "r"); s.rect(27, 45 + O, 32, 45 + O, "r"); s.rect(28, 46 + O, 31, 46 + O, "r")   # the arms
    s.rect(28, 39 + O, 31, 43 + O, "y"); s.px(29, 38 + O, "y"); s.px(30, 44 + O, "y")
    s.rect(25, 37 + O, 34, 37 + O, "y")
    sconce(s, 17, 58 + O); sconce(s, 40, 58 + O)
    ivy(s, 0, 6, 60 + O, 80 + O, 9)
    return s


def cathedral():
    """A Gothic cathedral: twin towers under crocketed spires with gilt
    crosses, louvred belfries, saints in niches; a gabled front with a
    blind arcade, a great rose window of stained glass, tall lancets and
    a deep portal of receding pointed arches over a carved tympanum."""
    O = 8
    s = Sprite(74, 128 + O)
    for x0 in (2, 54):                                         # the towers and spires
        stone(s, x0, 40 + O, x0 + 17, 127 + O, "c", "C", "C")
        for y in range(0, 40):
            half = (y + 1) / 40 * 9
            a, b = int(x0 + 8.5 - half), int(x0 + 8.5 + half)
            s.rect(a, y + O, b, y + O, "d" if (y // 3) % 2 else "C")
            s.rect(max(a, x0 + 9), y + O, b, y + O, "S" if (y // 3) % 2 else "d")
            if y % 5 == 3 and y > 5:                           # crockets
                s.px(a - 1, y + O, "C"); s.px(b + 1, y + O, "d")
        s.rect(x0 + 7, 24 + O, x0 + 10, 27 + O, "C"); s.rect(x0 + 8, 25 + O, x0 + 9, 27 + O, "S")   # a lucarne
        cx = x0 + 8                                            # the gilt cross
        s.rect(cx, 0, cx, O - 1, "y"); s.rect(cx - 1, 2, cx + 1, 2, "y")
        for y in (46, 66, 86):                                 # string courses
            s.rect(x0, y + O, x0 + 17, y + O, "W"); s.rect(x0, y + O + 1, x0 + 17, y + O + 1, "C")
        for dx in (4, 10):                                     # the belfry: paired louvred lancets
            arch(s, x0 + dx, x0 + dx + 3, 50 + O, 53 + O, 62 + O, "S")
            for y in range(54 + O, 62 + O, 2):
                s.rect(x0 + dx, y, x0 + dx + 3, y, "d")
        mwin(s, x0 + 7, 72 + O, 4, 10)
        mwin(s, x0 + 8, 90 + O, 2, 6)
        arch(s, x0 + 6, x0 + 11, 100 + O, 103 + O, 114 + O, "S")   # a saint in a niche
        s.rect(x0 + 6, 114 + O, x0 + 11, 115 + O, "W")
        s.rect(x0 + 8, 104 + O, x0 + 9, 105 + O, "q")
        s.rect(x0 + 7, 106 + O, x0 + 10, 113 + O, "u" if x0 < 30 else "r")
        s.rect(x0 + 8, 103 + O, x0 + 9, 103 + O, "y")       # a halo
    stone(s, 20, 54 + O, 53, 127 + O, "c", "C")
    s.gable(19, 54, 36 + O, 54 + O, "c", "C")
    for y in range(36 + O, 55 + O, 3):                         # crockets up the gable
        for x in range(19, 55):
            if s.g[y][x] in "cC" and (x == 0 or s.g[y][x - 1] == "."):
                s.px(x - 1, y, "C")
                break
    s.rect(36, 28 + O, 37, 35 + O, "C"); s.rect(35, 30 + O, 38, 31 + O, "C")   # a stone cross on the gable
    for x in range(22, 52, 4):                                 # a blind arcade under the gable
        arch(s, x, x + 2, 56 + O, 57 + O, 59 + O, "C", pointed=False)
    s.rect(20, 60 + O, 53, 60 + O, "W"); s.rect(20, 61 + O, 53, 61 + O, "C")
    # The rose window: stained glass in eight lights round a gold boss.
    rx, ry = 36.5, 72 + O
    for y in range(s.h):
        for x in range(20, 54):
            d = math.hypot(x + 0.5 - rx, y + 0.5 - ry)
            if d > 9.5:
                continue
            ang = (math.atan2(y + 0.5 - ry, x + 0.5 - rx) + math.pi) / (math.pi / 4)
            if d > 8:
                s.px(x, y, "C" if (x + y) % 2 else "W")
            elif d < 2:
                s.px(x, y, "y")
            elif abs(ang - round(ang)) < 0.12 * 8 / d or 4.3 < d < 5.0:
                s.px(x, y, "d")                                # tracery
            else:
                s.px(x, y, ("u", "r", "u", "p")[int(ang) % 4] if d > 5 else ("r" if int(ang) % 2 else "u"))
    for x in (22, 49):                                         # tall lancets, stained
        arch(s, x, x + 2, 84 + O, 86 + O, 99 + O, "u")
        for y in range(86 + O, 100 + O, 3):
            s.px(x + 1, y, "r"); s.px(x + (y // 3) % 3, y + 1, "y")
        s.rect(x - 1, 100 + O, x + 3, 100 + O, "W")
    # The portal: receding orders of pointed arches, a carved tympanum.
    for i, c in enumerate(("C", "W", "C", "d")):
        arch(s, 26 + i * 2, 47 - i * 2, 92 + O + i * 2, 104 + O + i, 127 + O, c)
    arch(s, 33, 40, 100 + O, 107 + O, 127 + O, "E")
    s.disc(36.5, 106 + O, 2.6, "y"); s.rect(36, 104 + O, 36, 108 + O, "W")   # a figure in a mandorla
    s.rect(33, 110 + O, 40, 110 + O, "C")
    s.rect(33, 111 + O, 40, 127 + O, "B")
    s.rect(36, 111 + O, 37, 127 + O, "C")                      # the trumeau
    for y in (115 + O, 122 + O):
        s.rect(33, y, 40, y, "S")
    s.px(35, 118 + O, "y"); s.px(38, 118 + O, "y")
    s.rect(24, 126 + O, 49, 127 + O, "d")                      # steps
    s.rect(26, 125 + O, 47, 125 + O, "C")
    return s


def keep():
    """A castle keep: a square stone tower with machicolated battlements,
    corner turrets under blue cones flying pennants, arrow loops, string
    courses, banners, an iron-bound door with its drawbridge chains."""
    O = 8
    s = Sprite(70, 112 + O)
    stone(s, 6, 22 + O, 63, 111 + O, "c", "C", "C")
    crenels(s, 6, 63, 19 + O)
    for y in (50, 72):
        s.rect(6, y + O, 63, y + O, "W"); s.rect(6, y + O + 1, 63, y + O + 1, "C")
    for x0 in (0, 56):                                         # corner turrets
        stone(s, x0, 14 + O, x0 + 13, 70 + O, "c", "C", "C")
        s.rect(x0, 70 + O, x0 + 13, 71 + O, "C")
        for x in range(x0 + 1, x0 + 13, 3):                    # corbels under the turret
            s.px(x, 72 + O, "C")
        tiles(s, x0 - 1, x0 + 14, O, 14 + O, "u", "U")
        s.rect(x0 + 6, 1, x0 + 6, O, "B")                     # a pennant on the cone
        for i in range(6):
            s.rect(x0 + 7 + i, 1 + (i % 3 == 1), x0 + 7 + i, 2 + (i < 3), "r")
        loop(s, x0 + 6, 28 + O); loop(s, x0 + 6, 50 + O)
    for y in (34, 56, 78):
        for x in (22, 34, 46):
            mwin(s, x, y + O, 3, 7, hsh(x, y) < 0.3)
    loop(s, 28, 86 + O); loop(s, 41, 86 + O)
    # The door: a round arch of voussoirs, iron-bound, the chains above.
    arch(s, 26, 43, 88 + O, 95 + O, 111 + O, "W", pointed=False)
    for y in range(88 + O, 112 + O):
        for x in range(26, 44):
            if s.g[y][x] == "W" and (x + y) % 3 == 0:
                s.px(x, y, "C")
    door(s, 29, 92 + O, 12, 20, "B")
    for i in range(7):
        s.px(27 + i // 2, 84 + O + i, "S"); s.px(42 - i // 2, 84 + O + i, "S")
    sconce(s, 22, 96 + O); sconce(s, 45, 96 + O)
    banner(s, 24, 24 + O, "r", "y", 14); banner(s, 40, 24 + O, "u", "y", 14)
    ivy(s, 50, 63, 88 + O, 110 + O, 5)
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A torch in an iron cage atop a carved wooden post, a crossbar."""
    s = Sprite(10, 36)
    s.rect(2, 8, 3, 35, "b"); s.rect(3, 8, 3, 35, "B")
    s.rect(1, 33, 4, 35, "B"); s.rect(0, 35, 5, 35, "d")
    for y in (14, 24):
        s.rect(1, y, 4, y, "B")                                # carved rings
    s.rect(3, 8, 6, 8, "S"); s.rect(6, 7, 6, 10, "S")
    s.rect(4, 2, 8, 2, "S"); s.rect(4, 2, 4, 6, "S"); s.rect(8, 2, 8, 6, "S"); s.rect(4, 6, 8, 6, "S")   # the cage
    s.rect(5, 3, 7, 5, "o"); s.px(6, 1, "y"); s.px(6, 4, "Y"); s.px(5, 0, "o"); s.px(6, 3, "y")
    return s


def oak():
    """A broad oak: a gnarled trunk with bark and roots, a wide crown of
    leaf clumps lit from the upper left, shade beneath."""
    s = Sprite(32, 44)
    s.rect(14, 24, 18, 43, "b"); s.rect(17, 24, 18, 43, "B")
    for y in range(26, 42, 3):                                 # bark
        s.px(15 + y % 2, y, "B"); s.px(14, y + 1, "a")
    s.rect(12, 41, 20, 43, "b"); s.px(11, 43, "b"); s.px(21, 43, "B")   # roots
    s.px(12, 27, "b"); s.px(13, 26, "b"); s.px(19, 26, "b"); s.px(20, 27, "b")
    clumps = ((16, 14, 11), (7, 19, 7), (25, 18, 7.5), (16, 6, 7), (9, 10, 6), (23, 10, 6))
    for cx, cy, r in clumps:
        s.disc(cx, cy, r, "F")
    for cx, cy, r in clumps:                                   # each clump: shade low right, light high left
        for y in range(44):
            for x in range(32):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if d <= r and s.g[y][x] in "Ffl":
                    side = (x - cx) + (y - cy)
                    if side > r * 0.7 and d > r * 0.5:
                        s.px(x, y, "f")
                    elif side < -r * 0.5 and d > r * 0.35:
                        s.px(x, y, "l")
    for y in range(44):                                        # leaf texture
        for x in range(32):
            if s.g[y][x] in "Ffl" and hsh(x, y) < 0.12:
                s.px(x, y, {"F": "f", "l": "L", "f": "F"}[s.g[y][x]])
    for cx, cy, r in ((6, 23, 3), (26, 23, 3), (16, 25, 3)):
        s.disc(cx, cy, r, "f")
    return s


def well():
    """A village well: a stone ring, a little tiled roof on posts, a
    windlass with its crank, a bucket on a rope, a trough of water."""
    s = Sprite(22, 28)
    tiles(s, 0, 21, 0, 6, "r", "R")
    s.rect(3, 7, 3, 18, "b"); s.rect(18, 7, 18, 18, "b")
    s.rect(4, 7, 4, 18, "B"); s.rect(17, 7, 17, 18, "a")
    s.rect(3, 9, 18, 10, "a"); s.rect(3, 10, 18, 10, "b")      # the windlass
    for x in range(6, 16, 2):
        s.px(x, 9, "e")                                        # rope wound on it
    s.rect(19, 9, 20, 9, "S"); s.rect(20, 10, 20, 12, "S")     # the crank
    s.rect(10, 11, 10, 13, "e"); s.rect(9, 14, 11, 16, "a"); s.rect(9, 14, 11, 14, "S")
    stone(s, 1, 18, 20, 27, "c", "C", "C")
    s.rect(1, 18, 20, 18, "W")
    s.rect(2, 19, 19, 19, "Z")                                 # water glinting at the rim
    return s


def market_stall():
    """A market stall: a scalloped striped awning on poles, crates of
    fruit and greens, a hanging string of onions, scales, the stallholder."""
    s = Sprite(30, 28)
    for x in range(0, 30):
        s.rect(x, 0, x, 5, "r" if (x // 3) % 2 else "w")
        s.px(x, 0, "R" if (x // 3) % 2 else "W")
    for x in range(0, 30, 3):                                  # the scallops
        s.rect(x, 6, x + 1, 6, "r" if (x // 3) % 2 else "w")
        s.px(x + 1, 7, "R" if (x // 3) % 2 else "W")
    s.rect(1, 6, 1, 27, "b"); s.rect(28, 6, 28, 27, "b")
    s.rect(1, 19, 28, 27, "a"); s.rect(1, 19, 28, 19, "b"); s.rect(1, 23, 28, 23, "b")
    for x in range(4, 27, 6):
        s.rect(x, 20, x, 27, "b")
    for i, x in enumerate(range(3, 27, 4)):                    # crates of produce
        c, c2 = (("r", "R"), ("l", "F"), ("y", "e"), ("o", "E"), ("p", "u"), ("l", "L"))[i % 6]
        s.rect(x, 16, x + 3, 18, "b")
        for xx in range(x, x + 4):
            s.px(xx, 15, c); s.px(xx, 16, c2 if xx % 2 else c)
    for y in range(8, 13):                                     # onions on a string
        s.px(4, y, "e"); s.px(3 + y % 2, y + 1, "E")
    s.rect(22, 13, 26, 13, "C"); s.px(24, 11, "C"); s.px(24, 12, "C"); s.px(22, 14, "y"); s.px(26, 14, "y")   # scales
    s.rect(10, 9, 15, 15, "b"); s.rect(11, 7, 14, 9, "q"); s.rect(11, 6, 14, 6, "e")   # the stallholder, a straw hat
    s.rect(10, 6, 15, 6, "e"); s.px(13, 8, "k")
    s.rect(10, 11, 15, 12, "w")                                # her apron
    return s


def barrels():
    s = Sprite(20, 14)
    for x0, y0 in ((0, 4), (10, 4), (5, -5)):
        s.rect(x0, y0 + 5, x0 + 8, y0 + 9 + (0 if y0 < 0 else 0), "a")
        s.rect(x0 + 1, y0 + 4, x0 + 7, y0 + 4, "a")
        s.rect(x0, y0 + 6, x0 + 8, y0 + 6, "S"); s.rect(x0, y0 + 9, x0 + 8, y0 + 9, "S")
    return s


def market_cross():
    """A stone market cross on steps."""
    s = Sprite(16, 44)
    s.rect(0, 40, 15, 43, "c"); s.rect(2, 37, 13, 39, "c"); s.rect(4, 34, 11, 36, "C")
    s.rect(7, 4, 8, 33, "c"); s.rect(8, 4, 8, 33, "C")
    s.rect(4, 7, 11, 8, "c"); s.rect(6, 0, 9, 3, "c")
    return s


def heraldic_banner():
    """A tall banner pole with a royal standard."""
    s = Sprite(14, 50)
    s.rect(1, 2, 1, 49, "b"); s.px(1, 0, "y"); s.px(1, 1, "y")
    s.rect(2, 3, 12, 20, "p")
    for x in range(2, 13):
        if x % 3 == 0:
            s.px(x, 21, "p")
    s.rect(5, 7, 9, 11, "y"); s.rect(6, 12, 8, 15, "y"); s.px(5, 6, "y"); s.px(7, 6, "y"); s.px(9, 6, "y")
    return s


# --------------------------------------------------------------- the country
def pine(w, h):
    def draw():
        s = Sprite(w, h)
        cx = (w - 1) / 2
        trunk = max(3, h // 8)
        s.rect(int(cx), h - trunk, int(cx) + 1, h - 1, "b")
        tiers = max(3, h // 8)
        body = h - trunk
        for y in range(body):
            t = y / body
            tier = (y * tiers / body) % 1
            half = (0.12 + 0.88 * t) * (w / 2) * (0.5 + 0.5 * tier)
            for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
                s.px(x, y, "F" if x <= cx else "f")
        return s
    return draw


def haystack():
    """A haystack: combed straw in tiers, a thatched cap, a pole, shade."""
    s = Sprite(20, 18)
    for y in range(18):
        half = min(9, 2 + y * 0.6)
        for x in range(int(10 - half), int(9 + half) + 1):
            c = "e" if x < 12 else "E"
            if hsh(x, y // 2) < 0.2:
                c = "E" if c == "e" else "b"
            elif y % 5 == 4:
                c = "E"
            s.px(x, y, c)
    for x in range(0, 20):                                     # the cap and loose straw at the foot
        if s.g[17][x] != ".":
            s.px(x, 17, "E" if x % 2 else "b")
    s.rect(9, 0, 10, 2, "b"); s.px(9, 0, "B")
    s.rect(6, 4, 13, 4, "b")                                   # a binding rope
    return s


def farmhouse():
    """A farmstead: a long thatched house and byre under one roof, a hay
    loft, a cart wheel against the wall, a dovecote hole, chickens."""
    s = Sprite(64, 36)
    s.rect(3, 18, 60, 35, "w"); s.rect(3, 18, 60, 18, "B")
    timber(s, 3, 18, 34, 35, "w", "B")
    s.rect(35, 18, 60, 35, "a")
    for x in range(36, 60, 3):
        s.rect(x, 18, x, 35, "b")
    thatch(s, 0, 63, 2, 20)
    s.rect(42, 24, 52, 35, "B")                                # the byre door, half open, hay inside
    s.rect(42, 24, 46, 35, "S"); s.rect(43, 30, 46, 35, "e"); s.px(44, 29, "e")
    for i in range(10):
        s.px(47 + i // 2, 25 + i, "b")
    s.rect(54, 21, 57, 23, "S"); s.rect(54, 21, 57, 21, "e")   # the loft hatch
    door(s, 15, 25, 6, 10)
    mwin(s, 7, 23, 4, 4, True, box=True); mwin(s, 26, 23, 4, 4)
    s.disc(31.5, 31.5, 3.6, "b"); s.disc(31.5, 31.5, 1.2, "B")   # a cart wheel leaning
    for k in range(4):
        a = k * math.pi / 4
        s.px(int(round(31 + math.cos(a) * 2.5)), int(round(31 + math.sin(a) * 2.5)), "a")
    for x in (55, 58, 61):
        s.rect(x, 33, x + 1, 34, "w" if x != 58 else "a"); s.px(x + 1, 32, "r")   # chickens
        s.px(x + 2, 33, "y")
    return s


MILL_FRAMES = 8                  # windmill frames over a quarter turn (js/scene.js put: `frames`)
MILL_FRAME_MS = 180              # a quarter turn in 1.44 s: about ten turns a minute


def windmill(frame=0):
    """A post mill: a wooden body on a trestle, four sails turning
    (`frame` of MILL_FRAMES, on by part of a quarter turn)."""
    s = Sprite(44, 60)
    s.rect(14, 18, 29, 44, "a"); s.rect(27, 18, 29, 44, "b")
    for y in range(19, 45, 3):                                 # weatherboards
        s.rect(14, y, 26, y, "b"); s.rect(27, y, 29, y, "B")
    s.gable(13, 30, 12, 18, "b", "B")
    s.rect(13, 18, 30, 18, "B")
    s.rect(20, 45, 23, 59, "B"); s.rect(21, 45, 21, 59, "b")  # the post
    s.rect(14, 52, 29, 53, "B"); s.rect(12, 58, 31, 59, "B")
    for i in range(8):
        s.px(20 - i, 52 + i, "B"); s.px(23 + i, 52 + i, "B")
    s.rect(9, 56, 34, 59, "c"); s.rect(9, 56, 34, 56, "W"); s.rect(9, 59, 34, 59, "C")   # brick piers
    s.rect(12, 58, 31, 58, "B")
    for i in range(14):                                        # the ladder down the back, the tail pole
        s.px(30 + i // 2, 44 + i, "b"); s.px(33 + i // 2, 44 + i, "b")
        if i % 3 == 0:
            s.rect(30 + i // 2, 44 + i, 33 + i // 2, 44 + i, "a")
    door(s, 19, 36, 5, 9)
    mwin(s, 16, 26, 2, 3); mwin(s, 25, 26, 2, 3, True)
    for x in range(14, 30, 2):
        s.px(x, 44, "B")                                       # a sack hoist beam's shadow
    cx, cy = 21.5, 22
    # The sails, canvas on a lattice, on two stocks; each pixel is tested
    # in the sail's own frame (along the stock, out from it), so every
    # angle of the turn rasterises cleanly.
    turn = frame * (math.pi / 2) / MILL_FRAMES
    for y in range(s.h):
        for x in range(s.w):
            dx, dy = x - cx, y - cy
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2 + turn
                along = dx * math.cos(a) + dy * math.sin(a)
                out = -dx * math.sin(a) + dy * math.cos(a)
                if 1.5 < along < 20.5 and abs(out) < 0.55:
                    s.px(x, y, "B")
                elif 6.5 < along < 20.5 and 0.55 <= out < 4.5:
                    s.px(x, y, "W" if int(along) % 3 == 0 or out >= 3.6 else "w")
    s.disc(cx, cy, 1.6, "S")
    return s


def sheep(flip=False):
    def draw():
        s = Sprite(16, 12)
        for cx, cy, r in ((6, 5, 4), (10, 5, 4), (8, 4, 4)):
            s.disc(cx, cy, r, "w")
        for y in range(12):                                    # curly fleece, shaded below
            for x in range(16):
                if s.g[y][x] == "w":
                    if y >= 7 or (x + y * 2) % 5 == 0:
                        s.px(x, y, "W")
                    if y >= 8 and (x + y) % 2:
                        s.px(x, y, "c")
        s.rect(12, 3, 15, 6, "S"); s.px(14, 4, "w"); s.px(15, 6, "d")   # face, eye, muzzle
        s.px(12, 2, "S"); s.px(11, 3, "d")                     # an ear
        for x in (5, 7, 10, 12):
            s.rect(x, 9, x, 11, "S")
        return s
    return draw


def wattle():
    """A woven wattle fence."""
    s = Sprite(32, 10)
    for x in range(0, 32, 5):
        s.rect(x, 0, x, 9, "b")
    for y in range(2, 9, 2):
        for x in range(32):
            s.px(x, y + ((x // 5 + y // 2) % 2), "a")
    return s


def standing_stone():
    """A standing stone, weathered and lichened, in long grass."""
    s = Sprite(14, 26)
    for y in range(26):
        half = 4 + math.sin(y / 26 * math.pi) * 2 - (3 if y < 3 else 0)
        s.rect(int(7 - half), y, int(6 + half), y, "C")
        s.rect(8, y, int(6 + half), y, "d")
        s.px(int(7 - half), y, "c")
    for y in range(2, 24):
        for x in range(14):
            if s.g[y][x] in "Cd" and hsh(x, y) < 0.08:
                s.px(x, y, "S")                                # pits
            elif s.g[y][x] == "C" and hsh(x, y, 4) < 0.07:
                s.px(x, y, "L")                                # lichen
    for y in range(14, 26, 2):
        s.px(3 + y % 3, y, "l")
    s.rect(0, 24, 13, 25, "F")
    for x in range(0, 14, 2):
        s.px(x, 23, "l" if x % 4 else "F")
    return s


def fingerpost():
    """A wooden fingerpost: two pointing arms with carved letters, a cap."""
    s = Sprite(26, 30)
    s.rect(12, 2, 13, 29, "b"); s.rect(13, 2, 13, 29, "B")
    s.rect(10, 27, 15, 29, "c"); s.rect(10, 29, 15, 29, "C")   # a stone at its foot
    s.rect(1, 4, 23, 8, "a"); s.px(24, 6, "a"); s.rect(1, 4, 23, 4, "e")
    s.rect(1, 8, 23, 8, "b")
    for x in range(3, 22, 3):                                  # carved letters
        s.rect(x, 6, x + 1, 6, "B"); s.px(x, 5 + x % 2, "B")
    s.rect(2, 11, 24, 15, "a"); s.px(1, 13, "a"); s.rect(2, 11, 24, 11, "e"); s.rect(2, 15, 24, 15, "b")
    for x in range(4, 23, 3):
        s.rect(x, 13, x + 1, 13, "B"); s.px(x + 1, 12 + x % 2, "B")
    s.rect(11, 0, 14, 1, "b"); s.rect(11, 0, 14, 0, "B")
    return s


def wayside_cross():
    s = Sprite(14, 30)
    s.rect(6, 4, 7, 27, "b"); s.rect(2, 9, 11, 10, "b")
    s.rect(4, 0, 9, 3, "B"); s.rect(3, 3, 10, 3, "B")
    s.rect(2, 26, 11, 29, "c")
    s.px(3, 25, "r"); s.px(10, 25, "y")
    return s


def power_pole():
    """A post of the rope fence along the road (the rope is the `wires`)."""
    s = Sprite(7, 16)
    s.rect(2, 1, 4, 15, "b"); s.rect(4, 1, 4, 15, "B"); s.rect(2, 0, 4, 0, "a")
    return s


# ----------------------------------------------------------------- parked carts
def handcart():
    s = Sprite(26, 14)
    s.rect(2, 3, 19, 8, "a"); s.rect(2, 8, 19, 8, "b"); s.rect(2, 3, 19, 3, "b")
    for x in range(5, 19, 4):
        s.rect(x, 4, x, 7, "b")
    for i in range(7):
        s.px(19 + i, 6 - i // 3, "B")
    s.disc(10.5, 10.5, 3.4, "b"); s.disc(10.5, 10.5, 1.2, "B")
    s.rect(4, 0, 14, 2, "o")                                   # a load of pumpkins
    return s


def barrel_cart():
    """A brewer's dray: a flat bed stacked with barrels, shafts down."""
    s = Sprite(34, 16)
    s.rect(1, 8, 27, 10, "a"); s.rect(1, 10, 27, 10, "b")
    for x, y in ((3, 2), (10, 2), (17, 2), (7, 0)):            # barrels standing on the bed
        if (x, y) == (7, 0):
            continue
        s.rect(x, y, x + 5, y + 5, "b"); s.rect(x + 1, y, x + 1, y + 5, "a")
        s.rect(x, y + 1, x + 5, y + 1, "S"); s.rect(x, y + 4, x + 5, y + 4, "S")
    s.rect(7, 0, 12, 1, "b"); s.rect(7, 0, 12, 0, "a")         # one lying across the top
    for i in range(7):
        s.px(27 + i, 9 + i // 3, "B")
    for cx in (7, 21):
        s.disc(cx + 0.5, 12.5, 3.4, "b"); s.disc(cx + 0.5, 12.5, 1.2, "B")
    return s


def coach():
    """A noble's coach: a gilded, curtained cab on a long perch, big wheels
    behind, a coachman's box in front (the horses are out)."""
    s = Sprite(40, 22)
    s.rect(9, 2, 26, 13, "p"); s.rect(10, 1, 25, 1, "p")       # the cab
    s.rect(9, 2, 26, 2, "y"); s.rect(9, 13, 26, 13, "y")       # gilding
    s.rect(9, 2, 9, 13, "y"); s.rect(26, 2, 26, 13, "y")
    s.rect(12, 4, 16, 8, "g"); s.rect(19, 4, 23, 8, "g")       # windows, curtains
    s.rect(12, 4, 12, 8, "r"); s.rect(23, 4, 23, 8, "r")
    s.rect(17, 3, 18, 12, "y"); s.disc(17.5, 10.5, 1.2, "y")   # the door, a crest
    s.rect(15, 0, 20, 0, "y")                                  # a crown on the roof
    s.rect(27, 8, 33, 9, "B"); s.rect(31, 6, 34, 7, "p")       # the coachman's box
    s.rect(2, 14, 36, 14, "B")                                 # the perch
    s.disc(7.5, 16.5, 4.6, "b"); s.disc(7.5, 16.5, 1.4, "y")   # big back wheels
    s.disc(30.5, 17.5, 3.6, "b"); s.disc(30.5, 17.5, 1.2, "y")
    for i in range(5):
        s.px(35 + i, 15 + i // 2, "B")                         # the pole, down
    return s


def hay_wagon():
    s = Sprite(36, 18)
    for y in range(0, 10):
        s.rect(2 + abs(4 - y) // 2, y, 31 - abs(4 - y) // 2, y, "e" if (y + 1) % 3 else "E")
    s.rect(1, 10, 33, 12, "a"); s.rect(1, 12, 33, 12, "b")
    for cx in (7, 27):
        s.disc(cx + 0.5, 14.5, 3.4, "b"); s.disc(cx + 0.5, 14.5, 1.2, "B")
    s.rect(33, 11, 35, 11, "B")
    return s


def merchant_wagon(canvas="W", side="r"):
    def draw():
        s = Sprite(34, 20)
        for y in range(0, 10):
            for x in range(3, 30):
                if ((x + 0.5 - 16.5) / 14) ** 2 + ((y + 0.5 - 10) / 10) ** 2 <= 1:
                    s.px(x, y, canvas if x < 24 else "c" if canvas == "w" else "W")
        for x in range(3, 30, 6):
            s.rect(x, 2, x, 9, side)
        for x in range(3, 30):
            if s.g[9][x] != ".":
                s.px(x, 9, "c")
        s.rect(1, 10, 32, 14, "a"); s.rect(1, 14, 32, 14, "b"); s.rect(1, 10, 32, 10, "b")
        for x in range(5, 32, 5):
            s.rect(x, 11, x, 13, "b")
        s.rect(26, 11, 29, 13, "e"); s.px(27, 11, "E")         # a sack
        for cx in (7, 26):
            s.disc(cx + 0.5, 16, 3.6, "b"); s.disc(cx + 0.5, 16, 1.2, "B")
            for k in range(4):
                a = k * math.pi / 4
                s.px(int(round(cx + math.cos(a) * 2.4)), int(round(15.5 + math.sin(a) * 2.4)), "a")
        s.rect(32, 13, 33, 13, "B")
        return s
    return draw


# ------------------------------------------- far off, on the wooded ridge
def castle_far():
    """A castle on its hill: a curtain wall with a gate, round towers under
    blue cones, a tall keep flying a banner, roofs of the hall within."""
    s = Sprite(60, 44)
    s.rect(4, 26, 55, 43, "c"); s.rect(40, 26, 55, 43, "C")    # the curtain wall
    for x in range(4, 56, 3):
        s.px(x, 25, "c" if x < 40 else "C")
    s.rect(4, 42, 55, 43, "C")
    s.gable(26, 40, 17, 25, "r", "R")                           # the great hall's roof behind the wall
    s.rect(20, 6, 31, 43, "c"); s.rect(29, 6, 31, 43, "C")     # the keep
    for x in range(20, 32, 3):
        s.px(x, 5, "c")
    s.rect(25, 0, 25, 5, "B"); s.rect(26, 0, 29, 2, "r"); s.px(28, 3, "r")
    for x, y in ((23, 11), (27, 11), (25, 19), (23, 27)):
        s.rect(x, y, x, y + 1, "S")
    for x0, top in ((0, 18), (50, 18), (36, 22)):              # round towers with cones
        s.rect(x0, top, x0 + 8, 43, "c"); s.rect(x0 + 6, top, x0 + 8, 43, "C")
        s.gable(x0 - 1, x0 + 9, top - 8, top - 1, "u", "U")
        s.px(x0 + 4, top - 9, "y")
        s.rect(x0 + 4, top + 5, x0 + 4, top + 6, "S")
    s.rect(14, 34, 18, 43, "S"); s.rect(15, 33, 17, 33, "S")   # the gate
    for x in range(14, 19, 2):
        s.rect(x, 35, x, 38, "d")
    return s


def windmill_far(frame=0):
    """A far windmill, its sails turning like the near one's (`frame` of
    MILL_FRAMES; js/scene.js draws a far sprite with frames live, over the
    range's tile)."""
    s = Sprite(20, 24)
    s.rect(7, 9, 13, 23, "a"); s.rect(12, 9, 13, 23, "b"); s.gable(6, 14, 6, 9, "b", "B")
    cx, cy, turn = 10, 10, frame * (math.pi / 2) / MILL_FRAMES
    for y in range(s.h):
        for x in range(s.w):
            dx, dy = x - cx, y - cy
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2 + turn
                along = dx * math.cos(a) + dy * math.sin(a)
                out = -dx * math.sin(a) + dy * math.cos(a)
                if 0.5 < along < 9 and abs(out) < 0.5:
                    s.px(x, y, "B" if along < 3.5 else "w")
                elif 3.5 < along < 9 and 0.5 <= out < 1.8:
                    s.px(x, y, "w")
    s.px(cx, cy, "B")
    return s


def church_far():
    """A far church: a nave, a tower with a spire, a churchyard wall."""
    s = Sprite(28, 36)
    s.rect(1, 22, 25, 35, "c"); s.rect(21, 22, 25, 35, "C"); s.gable(0, 26, 16, 22, "R", "B")
    s.rect(3, 9, 10, 35, "c"); s.rect(9, 9, 10, 35, "C")
    for y in range(0, 9):
        half = (y + 1) / 9 * 4.5
        s.rect(int(6.5 - half), y, int(6.5 + half), y, "d" if y % 2 else "C")
    s.rect(5, 12, 7, 15, "S"); s.rect(5, 12, 7, 12, "C")
    for x in (14, 18):
        s.rect(x, 26, x + 1, 30, "S")
    s.rect(0, 34, 27, 35, "d"); s.px(26, 32, "C"); s.px(24, 33, "C")
    return s


def ruin_far():
    """A ruined tower, broken off, ivy on it, a fallen stretch of wall."""
    s = Sprite(26, 30)
    s.rect(2, 0, 13, 29, "c")
    for x, top in zip(range(2, 14), (6, 4, 4, 2, 0, 0, 3, 5, 9, 11, 8, 10)):
        for y in range(top):
            s.px(x, y, ".")
    s.rect(11, 0, 13, 29, "C")
    for x in range(14, 25):                                    # the broken wall
        for y in range(20 + abs(x - 19) // 2, 30):
            s.px(x, y, "c" if x < 22 else "C")
    for x in range(2, 25):
        for y in range(8, 30):
            if s.g[y][x] != "." and (x * 5 + y * 3) % 7 < 2:
                s.px(x, y, "F")
    s.rect(6, 14, 7, 17, "S"); s.rect(6, 22, 7, 25, "S")
    return s


def cloud(w, h, blobs):
    """A storybook cumulus: round heads lit from the upper right, shade on
    their lower left, a flat grey-blue base."""
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                best = None
                for cx, cy, rx, ry in blobs:
                    nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                    if nx * nx + ny * ny <= 1:
                        light = 0.55 * nx - 0.8 * ny
                        best = light if best is None else max(best, light)
                if best is None:
                    continue
                c = "w" if best > -0.15 else "W" if best > -0.55 else "g"
                if y >= h - 2:
                    c = "G" if y == h - 1 else "g"
                s.px(x, y, c)
        for y in range(h - 1):                                 # a bright rim on the sunlit heads
            for x in range(w - 1, -1, -1):
                if s.g[y][x] != ".":
                    if s.g[y][x] == "w" and y < h - 4:
                        s.px(x, y, "m")
                    break
        return s
    return make


def swallow(pose):
    """A swallow: gliding (pose 0), wings up (1) or down (2); a forked tail."""
    s = Sprite(11, 6)
    s.rect(4, 3, 7, 3, "U"); s.px(8, 3, "U"); s.px(9, 2, "U"); s.px(8, 2, "r")   # body, head, red throat
    s.px(3, 3, "U"); s.px(2, 4, "U"); s.px(1, 5, "U"); s.px(2, 2, "U")         # the fork
    if pose == 1:
        for i in range(4):
            s.px(6 - i, 2 - i // 2, "U")
    elif pose == 2:
        for i in range(4):
            s.px(6 - i, 4 + i // 2, "U")
    else:
        for i in range(5):
            s.px(6 - i, 3 - (1 if i in (1, 2) else 0) + (1 if i == 4 else 0), "U")
    s.px(5, 4, "w")
    return s


SKY = {
    "cloud1": cloud(40, 18, [(9, 12, 8, 5), (17, 8, 8, 7), (26, 6, 8, 6), (33, 11, 6, 5), (20, 13, 12, 4)]),
    "cloud2": cloud(26, 12, [(7, 8, 6, 4), (13, 5, 7, 5), (20, 7, 5, 4), (13, 9, 10, 3)]),
    "cloud3": cloud(62, 22, [(9, 16, 8, 5), (18, 11, 9, 8), (29, 7, 10, 7), (40, 10, 9, 7),
                             (51, 15, 8, 5), (30, 17, 22, 4)]),
    "cloud4": cloud(50, 18, [(8, 13, 7, 5), (17, 8, 9, 7), (29, 9, 9, 7), (40, 12, 8, 5), (25, 14, 18, 4)]),
    "swallow": lambda: swallow(0),
    "swallow_f1": lambda: swallow(1),
    "swallow_f2": lambda: swallow(2),
}

AMB = {"wheels": WHEELS, "gait": True,
       "torch": [35, 1]}          # after dark a pool of torchlight on the road (js/scene.js beamArt)
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT,
        "rotor_fps": HELI_FPS}
ROPE = {"wires": [[0, 3]]}

SPRITES = {
    # The walled town: the hospice, town houses, guildhall, gatehouse,
    # cathedral and keep.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "townhouse_white": (townhouse("w", "r", 3), 3, "city"),
    "townhouse_ochre": (townhouse("e", "r", 4), 3, "city"),
    "townhouse_rose": (townhouse("W", "t", 3), 2, "city"),
    "guildhall": (guildhall, 2, "city", {"grand": True}),
    "gatehouse": (gatehouse, 1, "city", {"grand": True, "once": True}),
    "cathedral": (cathedral, 1, "city", {"grand": True, "once": True}),
    "keep": (keep, 1, "city", {"grand": True, "once": True}),
    # Villages.
    "clinic": (apothecary, 0, "town", {"door": 40}),
    "house_cottage": (cottage("w"), 4, "town", {"door": 18}),
    "house_cottage_ochre": (cottage("W"), 2, "town", {"door": 18}),
    "house_timber": (timber_house("w", "r"), 3, "town", {"door": 17}),
    "house_timber_thatch": (timber_house("W", "e"), 2, "town", {"door": 17}),
    "house_stone": (stone_house, 2, "town", {"door": 18}),
    "tavern": (tavern, 2, "town"),
    "smithy": (smithy, 1, "town"),
    "chapel": (chapel, 1, "town"),
    # Open country.
    "oak_field": (oak, 3, "country"),
    "pine": (pine(18, 42), 3, "country"),
    "pine_small": (pine(12, 28), 2, "country"),
    "pine_tall": (pine(22, 58), 2, "country"),
    "haystack": (haystack, 3, "country"),
    "farmhouse": (farmhouse, 2, "country"),
    # The sails turn: windmill_f1.. are its other frames (js/scene.js put).
    "windmill": (windmill, 1, "country", {"frames": MILL_FRAMES, "frame_ms": MILL_FRAME_MS}),
    "sheep": (sheep(), 3, "country"),
    "wattle": (wattle, 2, "country"),
    "standing_stone": (standing_stone, 1, "country"),
    "wayside_cross": (wayside_cross, 1, "country"),
    "road_sign": (fingerpost, 1, "country"),
    "power_pole": (power_pole, 0, "country", ROPE),
    # Street things.
    "oak": (oak, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "well": (well, 1, "street"),
    "market_stall": (market_stall, 2, "street"),
    "barrels": (barrels, 2, "street"),
    "market_cross": (market_cross, 1, "street"),
    "standard": (heraldic_banner, 1, "street"),
    # Far off, on the wooded ridge (no outline: they are distant).
    "castle_far": (castle_far, 2, "far", {"outline": False}),
    "windmill_far": (windmill_far, 3, "far", {"outline": False, "frames": MILL_FRAMES, "frame_ms": MILL_FRAME_MS}),
    "church_far": (church_far, 2, "far", {"outline": False}),
    "ruin_far": (ruin_far, 1, "far", {"outline": False}),
    "village_far": (village_far, 3, "far", {"outline": False}),
    # Parked.
    "cart_hand": (handcart, 2, "parked"),
    "cart_hay": (hay_wagon, 2, "parked"),
    "wagon": (merchant_wagon("W", "r"), 2, "parked"),
    "wagon_blue": (merchant_wagon("w", "u"), 1, "parked"),
    "cart_barrels": (barrel_cart, 2, "parked"),
    "coach": (coach, 1, "parked"),
    # Vehicles.
    "ambulance": (lambda: ambulance(None), 0, "vehicle", dict(AMB, frame="parked")),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", dict(AMB, frame="flash")),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", dict(AMB, frame="flash")),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", dict(HELI, frame="heli_parked")),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: flame(0), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: flame(1), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: flame(2), 0, "rotor", {"outline": False}),
    "tail_rotor1": (lambda: pennant(0), 0, "rotor", {"outline": False}),
    "tail_rotor2": (lambda: pennant(1), 0, "rotor", {"outline": False}),
    "wheel1": (lambda: wheel(0), 0, "wheel"),
    "wheel2": (lambda: wheel(1), 0, "wheel"),
    # Rescues.
    "medic1": (lambda: medic(0), 0, "rescue"),
    "medic2": (lambda: medic(1), 0, "rescue"),
    "stretcher": (lambda: stretcher(False), 0, "rescue"),
    "stretcher_patient": (lambda: stretcher(True), 0, "rescue"),
    "rear_door": (rear_door, 0, "rescue"),
    "fx_heart": (lambda: heart("full"), 0, "fx"),
    "fx_heart_half": (lambda: heart("half"), 0, "fx"),
    "fx_heart_broken": (lambda: heart("broken"), 0, "fx"),
    "fx_sparkle": (lambda: sparkle(True), 0, "fx"),
    "fx_sparkle_small": (lambda: sparkle(False), 0, "fx"),
    "fx_cross": (cross, 0, "fx"),
}

SPRITES.update({"windmill_f%d" % f: ((lambda f=f: windmill(f)), 0, "country") for f in range(1, MILL_FRAMES)})
SPRITES.update({"windmill_far_f%d" % f: ((lambda f=f: windmill_far(f)), 0, "far", {"outline": False}) for f in range(1, MILL_FRAMES)})

# Wrecks: the level's carts and coach overturned (tools/scenery.py crashed()).
SPRITES.update(wrecks_of({"handcart": handcart, "hay": hay_wagon, "wagon": merchant_wagon("w", "u"),
                          "barrels": barrel_cart, "coach": coach},
                         flips=("handcart", "hay", "wagon", "barrels", "coach"), front=False))


# ------------------------------------------------------------ day and night
# As in tools/seattle.py, tools/alpine.py and tools/soviet.py: the light
# follows the player's clock (js/scene.js clockPhase). Day is LOOK; late
# afternoon, sunset, dusk and night recolour the whole scene through a
# palette map and have their own look; `lights` phases keep each sprite's
# lit pixels (`lights()` below): candlelit windows, torches on posts and
# by the gates, the forge, the cathedral's glass, the balloon's burner and
# the driver's torch, which lights the road round the cart.
INK = "#1e1a16"
SKY_D, BLUE, SKY_L, HAZE = "#2b4f8c", "#4a7cc0", "#7fb0e0", "#b8d8f0"
LINEN, PARCH = "#fbf7ea", "#ecdcb0"
STONE_L, STONE, STONE_D, STONE_DD = "#c8c0a8", "#a09880", "#6e6658", "#47423a"
PINE, FIR, GRASS, DRY = "#2e5a2a", "#4a7f34", "#78a848", "#a8c860"
DWOOD, WOOD, LWOOD = "#3e2716", "#6a4424", "#9a6a3a"
STRAW, THATCH = "#d8b45a", "#a8823a"
RED, REDD, FLAME, GOLD, GLOW = "#b8282a", "#7a1a1e", "#f08030", "#f0c840", "#fde890"
HBLUE, SKIN, SLATE, RIVER, RIVERD, PURPLE, DIRT = "#2a4aa0", "#e8b890", "#5a8a9a", "#3a7ab0", "#24507a", "#6a3a8a", "#8a6a48"

GOLDEN_MAP = ramp_map([                  # low sun: whitewash, stone and haze warm to parchment and straw
    (LINEN, PARCH), (PARCH, STRAW), (HAZE, PARCH), (STONE_L, PARCH), (DRY, STRAW),
])
DUSK_MAP = ramp_map([                    # the blue hour: all a step darker
    (LINEN, STONE_L), (PARCH, STONE), (STONE_L, STONE), (STONE, STONE_D), (STONE_D, STONE_DD), (STONE_DD, INK),
    (HAZE, SKY_L), (SKY_L, BLUE), (BLUE, SKY_D), (SKY_D, RIVERD),
    (DRY, GRASS), (GRASS, FIR), (FIR, PINE),
    (STRAW, THATCH), (THATCH, LWOOD), (LWOOD, WOOD), (WOOD, DWOOD), (DWOOD, INK), (DIRT, WOOD),
    (RED, REDD), (REDD, DWOOD), (FLAME, THATCH), (GOLD, THATCH), (GLOW, STRAW),
    (HBLUE, SKY_D), (SKIN, LWOOD), (SLATE, RIVERD), (RIVER, RIVERD), (PURPLE, SKY_D),
])
NIGHT_MAP = ramp_map([                   # moonlight: whitewash a pale grey, the rest near black
    (LINEN, STONE), (PARCH, STONE_D), (STONE_L, STONE_D), (STONE, STONE_DD), (STONE_D, STONE_DD), (STONE_DD, INK),
    (HAZE, SLATE), (SKY_L, SKY_D), (BLUE, SKY_D), (SKY_D, RIVERD), (RIVERD, INK),
    (DRY, FIR), (GRASS, PINE), (FIR, PINE), (PINE, INK),
    (STRAW, WOOD), (THATCH, DWOOD), (LWOOD, WOOD), (WOOD, DWOOD), (DWOOD, INK), (DIRT, DWOOD),
    (RED, REDD), (REDD, DWOOD), (FLAME, REDD), (GOLD, THATCH), (GLOW, STRAW),
    (HBLUE, RIVERD), (SKIN, WOOD), (SLATE, RIVERD), (RIVER, RIVERD), (PURPLE, STONE_DD),
])
# Torchlight (js/scene.js beamArt): each colour a step brighter and warmer;
# the torch's pool lifts the road up to two steps.
LIGHT_MAP = ramp_map([
    (INK, DWOOD), (DWOOD, WOOD), (WOOD, LWOOD), (LWOOD, THATCH), (THATCH, STRAW), (STRAW, GLOW),
    (DIRT, LWOOD), (STONE_DD, STONE_D), (STONE_D, STONE), (STONE, STONE_L), (STONE_L, PARCH), (PARCH, LINEN),
    (PINE, FIR), (FIR, GRASS), (GRASS, DRY), (DRY, STRAW),
    (RIVERD, RIVER), (SKY_D, BLUE), (BLUE, SKY_L), (SKY_L, HAZE), (HAZE, LINEN), (SLATE, SKY_L),
    (REDD, RED), (RED, FLAME), (FLAME, GOLD), (GOLD, GLOW), (SKIN, PARCH), (PURPLE, RED), (HBLUE, BLUE),
])
DUSK_CLOUDS = ramp_map([(LINEN, STONE), (PARCH, STONE_D), (HAZE, PURPLE), (SKY_L, SKY_D)])         # the afterglow under them
MOON_CLOUDS = ramp_map([(LINEN, STONE_D), (PARCH, STONE_DD), (HAZE, STONE_DD), (SKY_L, STONE_DD)])   # clouds by moonlight


def rock(lit, shade, dark, foot, snow=None, snow_shade=None):
    """The far mountains recoloured (lit face, shade, fissures, mist, snow)."""
    return {"snow": snow or lit, "snow_shade": snow_shade or shade, "rock": lit, "rock_shade": shade,
            "rock_dark": dark, "foot": foot}


def _fog(lit, shade, foot):
    """The distant wooded hills recoloured: trees and ground in two tones, `foot` mist."""
    return {"tree": shade, "tree_lit": lit, "snow": lit, "snow_shade": shade, "ground": lit,
            "ground_shade": shade, "tip": lit, "tip_shade": shade, "foot": foot}


def _fields(pasture, pasture_sh, wheat, wheat_sh, hay, hay_sh, plough, plough_sh, hedge, hedge_lit, foot, fill=None):
    """The farmland recoloured: each crop lit and shaded, hedges, the
    colour below its base, the haze."""
    return {"ground": pasture, "ground_shade": pasture_sh, "tip": wheat, "tip_shade": wheat_sh, "snow": hay,
            "snow_shade": hay_sh, "rock": plough, "rock_shade": plough_sh, "rock_dark": plough_sh,
            "tree": hedge, "tree_lit": hedge_lit, "foot": foot, "fill": fill or foot}


def _dim(a, b, foot):
    """The farmland faded into the dark: fields one tone, hedges another."""
    return _fields(a, a, a, a, a, a, a, a, b, a, foot, a)


_NIGHT_FOREST = {"tree": INK, "tree_lit": PINE, "snow": PINE, "snow_shade": INK, "ground": PINE,
                 "ground_shade": INK, "tip": PINE, "tip_shade": INK, "foot": RIVERD, "fill": RIVERD}
PHASES = {   # `up`: the phase holds while the sun has at most this many hours left up (< 0: down)
    "late": {"up": 2.0, "map": {}, "lights": False, "look": recolour(LOOK, {}, {
        "sky": [SKY_D, BLUE, SKY_L, PARCH, STRAW],
        "sun": {"colours": [GLOW, GOLD], "halo": PARCH, "slices": False, "share": 0.055, "r": [8, 15]},
        "ranges": [{"snow": PARCH, "snow_shade": HAZE, "foot": PARCH}, {}, {}, {}],
        "glints": [PARCH, GOLD, HAZE],
    })},
    "golden": {"up": 0.9, "map": GOLDEN_MAP, "lights": False, "look": recolour(LOOK, GOLDEN_MAP, {
        "sky": [SKY_D, PURPLE, RED, FLAME, GOLD],             # a storybook sunset
        "sun": {"colours": [GLOW, FLAME], "halo": GOLD, "slices": False, "share": 0.065, "r": [9, 17]},
        "ranges": [rock(PURPLE, SKY_D, RIVERD, STRAW, GLOW, FLAME), _fields(GRASS, FIR, GOLD, THATCH, STRAW, GRASS, LWOOD, WOOD, PINE, FIR, FIR, STRAW), {}, {}],
        "smoke": [PARCH, STRAW],
        "glints": [GOLD, FLAME, GLOW],
    })},
    "dusk": {"up": -0.1, "map": DUSK_MAP, "sky_map": DUSK_CLOUDS, "lights": True, "look": recolour(LOOK, DUSK_MAP, {
        "sky": [INK, RIVERD, SKY_D, PURPLE, REDD],
        "sun": {"hidden": True, "colours": [FLAME, FLAME], "share": 0.05, "r": [8, 14]},
        "stars": [HAZE], "star_count": 10, "sky_hide": ["swallow"],
        "light": LIGHT_MAP,
        "ranges": [rock(BLUE, SKY_D, RIVERD, PURPLE, STONE_L, SKY_L), {"foot": PINE}, {}, {}],
        "glints": [PURPLE, GOLD, SKY_L],
    })},
    "night": {"up": -0.75, "map": NIGHT_MAP, "sky_map": MOON_CLOUDS, "lights": True, "look": recolour(LOOK, NIGHT_MAP, {
        "sky": [INK, INK, RIVERD, SKY_D], "sky_hide": ["swallow"],
        "sun": {"moon": True, "colours": [LINEN, PARCH], "slices": False, "share": 0.03, "r": [5, 9]},
        "stars": [HAZE, LINEN, GLOW], "star_count": 80,        # no smoke but the chimneys': a sky full
        "meteor": [LINEN, HAZE, SKY_L],                        # a shooting star: head, trail, tail
        "light": LIGHT_MAP,
        "ranges": [rock(SKY_D, RIVERD, INK, RIVERD, SLATE, SKY_D), _fields(PINE, PINE, DWOOD, DWOOD, PINE, PINE, DWOOD, DWOOD, INK, PINE, INK, RIVERD), _NIGHT_FOREST,
                   dict(_NIGHT_FOREST, snow=FIR, snow_shade=PINE, foot=PINE)],
        "glints": [SLATE, GOLD, SKY_L],                        # torches in the river
    })},
}


# ------------------------------------------------------------------ weather
# As in tools/seattle.py (js/scene.js weatherAt): every WEATHER_MIN minutes
# the weather may step along clear, cloudy, rainy, stormy by day and at
# night; late afternoon, sunset and dusk stay clear. Rain falls on the
# rain canvas; it muddies the road and lights the driver's torch; a storm
# brings the dark down by day and lights the windows.
WEATHER_MIN = 5
WEATHER_ODDS = [["clear", 0.42], ["cloudy", 0.26], ["rainy", 0.2], ["stormy", 0.12]]

GREY_DAY = ramp_map([(DRY, GRASS), (HAZE, SKY_L)])                     # flat light
WET_MAP = ramp_map([(LINEN, PARCH), (HAZE, SKY_L), (DRY, GRASS), (GRASS, FIR), (STRAW, THATCH),
                    (DIRT, WOOD), (STONE_L, STONE)])                    # wet thatch, stone and mud
GREY_CLOUDS = ramp_map([(LINEN, STONE_L), (PARCH, STONE), (HAZE, STONE), (SKY_L, STONE_D)])
RAIN_CLOUDS = ramp_map([(LINEN, STONE), (PARCH, STONE_D), (HAZE, STONE_D), (SKY_L, STONE_DD)])
STORM_CLOUDS = ramp_map([(LINEN, STONE_D), (PARCH, STONE_DD), (HAZE, STONE_DD), (SKY_L, INK)])
NIGHT_CLOUDS = ramp_map([(LINEN, STONE_DD), (PARCH, STONE_DD), (HAZE, STONE_DD), (SKY_L, INK)])

_DAY, _NIGHT = LOOK, PHASES["night"]["look"]
_NO_SUN = {"hidden": True, "colours": [LINEN, LINEN], "share": 0.04, "r": [7, 13]}
RAIN = {"drops": 170, "colours": [STONE_L, HAZE], "len": 4, "speed": 310, "slant": 0.35, "splashes": 30}
NIGHT_RAIN = dict(RAIN, colours=[STONE_D, STONE])
STORM = {"drops": 300, "colours": [STONE, STONE_L], "len": 5, "speed": 380, "slant": 0.45, "splashes": 70}
NIGHT_STORM = dict(STORM, colours=[STONE_DD, STONE_D])
WEATHER = {
    "cloudy": {
        "day": {"map": GREY_DAY, "sky_map": GREY_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, GREY_DAY, {}), {
            "sky": [STONE_D, STONE, STONE_L, PARCH], "sun": _NO_SUN, "overcast": 12,
            "ranges": [ghost(STONE_L, STONE), {"fill": STONE_L}, {"fill": STONE_L, "haze": 0.25, "haze_rows": 16}, {"fill": STONE_L, "haze": 0.15, "haze_rows": 16}],
            "glints": [STONE_L, STONE, HAZE]})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, STONE_DD], "sun": _NO_SUN, "star_count": 0, "overcast": 12,
            "ranges": [ghost(STONE_DD, STONE_DD), _dim(STONE_DD, INK, INK), {}, {}]})},
    },
    "rainy": {
        "day": {"map": WET_MAP, "sky_map": RAIN_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, WET_MAP, {}), {
            "sky": [STONE_DD, STONE_D, STONE, STONE_L], "sun": _NO_SUN, "overcast": 16, "light": LIGHT_MAP, "sky_hide": ["swallow"],
            "ranges": [ghost(STONE, STONE_D), {"fill": STONE}, {"fill": STONE, "haze": 0.3, "haze_rows": 16}, {"fill": STONE, "haze": 0.2, "haze_rows": 16}],
            "verge": PINE, "sea": [RIVERD, SKY_D, INK], "glints": [STONE, STONE_L, HAZE], "rain": RAIN})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, STONE_DD], "sun": _NO_SUN, "star_count": 0, "overcast": 16,
            "ranges": [ghost(STONE_DD, STONE_DD), _dim(STONE_DD, INK, INK), {}, {}], "rain": NIGHT_RAIN})},
    },
    "stormy": {
        "day": {"map": DUSK_MAP, "sky_map": STORM_CLOUDS, "lights": True, "look": look_over(PHASES["dusk"]["look"], {
            "sky": [INK, STONE_DD, STONE_D, STONE], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "ranges": [ghost(STONE_D, STONE_D),
                       _fields(FIR, PINE, THATCH, WOOD, FIR, PINE, WOOD, DWOOD, PINE, FIR, PINE, STONE_D),
                       {"fill": STONE_D, "haze": 0.3, "haze_rows": 16}, {"fill": STONE_D, "haze": 0.2, "haze_rows": 16}],
            "sea": [RIVERD, INK, INK], "glints": [STONE_D, STONE, STONE_L], "rain": STORM})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, INK, STONE_DD], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "ranges": [ghost(INK, INK), _dim(INK, INK, INK), {}, {}], "rain": NIGHT_STORM})},
    },
}


def lights(name, s, role):
    """A sprite's lit pixels at dusk and night: {index: palette key}."""
    g, W, H = s.g, s.w, s.h
    out = {}

    def keep(x, y, k=None):
        if 0 <= x < W and 0 <= y < H and g[y][x] != ".":
            out[y * W + x] = k or g[y][x]

    def where(test, k=None):
        for y in range(H):
            for x in range(W):
                if g[y][x] != "." and test(x, y, g[y][x]):
                    keep(x, y, k)

    def chance(i, share):
        return ((name_seed(re.sub(r"_f\d+$", "", name)) + i * 17) * 2654435761 + 12345) % 4294967296 / 4294967296 < share

    def wins(share):
        """The small deep windows (recorded by mwin()): those lit by day
        always, the rest by chance, in candlelight."""
        for i, (x0, y0, w, h) in enumerate(getattr(s, "wins", [])):
            on = g[y0 + 1][x0] == "Y" or chance(i, share)
            if on:
                for y in range(y0, y0 + h):
                    for x in range(x0, x0 + w):
                        if 0 <= y < H and 0 <= x < W and g[y][x] in "SYt":
                            keep(x, y, "y" if y == y0 + 1 and w > 3 else "Y")

    def flames():                          # torches, sconces, forges: every flame pixel
        where(lambda x, y, k: k in "oyY" and any(
            0 <= x + dx < W and 0 <= y + dy < H and g[y + dy][x + dx] == "o"
            for dx in (-1, 0, 1) for dy in (-1, 0, 1)))

    if role == "fx":
        where(lambda x, y, k: True)
    elif name.startswith("ambulance"):     # the driver's torch, his face and hands in its light
        where(lambda x, y, k: (33 <= x <= 37 and y <= 2 and k in "oyY") or (30 <= x <= 37 and 3 <= y <= 9 and k == "q"))
    elif name.startswith("helicopter"):    # the burner's glow in the mouth
        where(lambda x, y, k: 44 <= y <= 46 and k in "oy")
    elif name.startswith("rotor"):         # the burner's flame
        where(lambda x, y, k: k != "u")
    elif name == "lamp":
        where(lambda x, y, k: k in "oyY")
    elif name == "wayside_cross":          # a votive candle
        keep(10, 25)
    elif role == "far":                    # candles in far windows
        windows = [c for c in components(g, set("S")) if len(c) <= 6]
        for i, comp in enumerate(windows):
            if chance(i, 0.7):
                for x, y in comp:
                    keep(x, y, "y")
    elif role in ("city", "town", "country"):
        wins({"city": 0.45, "town": 0.55}.get(role, 0.6))
        flames()
        if name == "cathedral":            # the rose window and lancets glowing
            where(lambda x, y, k: (math.hypot(x + 0.5 - 36.5, y + 0.5 - 80) <= 8 and k in "urpy")
                  or (92 <= y <= 107 and k in "ury" and (x <= 26 or x >= 47)))
        elif name == "hospital":           # the shield over the gate, lit by the torches
            where(lambda x, y, k: 66 <= x <= 74 and 38 <= y <= 48 and k in "wry")
        elif name == "guildhall":          # the clock face and its gilt ring (guildhall()'s disc)
            where(lambda x, y, k: math.hypot(x + 0.5 - 32, y + 0.5 - 21.5) <= 3.6 and k in "ywkC")
            where(lambda x, y, k: y >= 66 and k == "Y")         # lanterns in the arcade
        elif name == "clinic":             # the apothecary's window, candlelit behind the jars
            where(lambda x, y, k: 4 <= x <= 30 and 29 <= y <= 38 and k == "S", "Y")
        elif name == "chapel":             # a lamp in the bellcote
            where(lambda x, y, k: 18 <= x <= 21 and 4 <= y <= 8 and k == "y")
    return out
