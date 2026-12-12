# -*- coding: utf-8 -*-
"""The Murica scenery level -> js/scenery.js (built by tools/scenery.py).

A satirical, star-spangled United States, turned up to eleven: a big blue
sky where a flag blimp and a bald eagle drift among the clouds; far off,
pale red-rock mesas and buttes, then nearer, redder ones, the fruited
plain's amber waves of grain (silos, water towers, barns, windpumps on
it) and a wooded ridge with a drive-in and a giant flag (role "far").
Small towns of ranch houses, colonials and a trailer (flags on
everything), a diner, a burger joint with a giant burger on the roof, a
gas station, a white church and an urgent care that wants your card
first; cities of glass towers hung with giant flags, a bank, a domed
capitol, a mega mall, a stadium, a giant eagle and a giant soda, and a
medical center whose sign is simply "$$$". Cobra-head streetlights,
flagpoles, mailboxes, inflatable tube men and shopping carts; billboards
for FREEDOM and BURGERS, nodding pump jacks, windpumps, longhorns,
saguaros and an interstate shield out on the open road, cottonwoods and
ponderosas between the towns; lifted pickups, muscle cars, SUVs and an
RV parked; a beach and the ocean. The "ambulance" is a tank (a red cross
on its turret, a flag on its whip, a siren, headlamps; its road wheels
turn), the helicopter an olive-drab military one with the flag on its
tail. Day and night follow the clock and the weather changes, as in
tools/seattle.py.

Same roles and engine names as the other levels (tools/scenery.py), its
own sizes and anchors. Every colour is from palette.MURICA.
"""
import math
import re

import palette
from scenery import Sprite, heart, sparkle, cross, stretcher, rotor, tail_rotor, wreck, wrecks_of
from scenery import ramp_map, recolour, look_over, components, name_seed

PALETTE = {                           # all from palette.MURICA
    "k": "#1b1b22", "n": "#1b1b22",   # ink, tyres
    "U": "#22224a", "H": "#3c3b6e",   # navy, flag blue
    "G": "#4a8ad8", "i": "#7ab4ec", "g": "#b8dcf8",   # sky, glass
    "w": "#ffffff", "m": "#ffffff", "W": "#e8e6e0",   # white
    "c": "#c8c8c8", "C": "#9a9a9a", "d": "#6a6a6a", "S": "#3e3e3e",   # concrete to asphalt
    "f": "#2e7a3a", "F": "#4cae4c", "l": "#8ac85a",   # greens, money
    "L": "#e8c890",                   # sand, wheat
    "B": "#4a2c18", "b": "#7a4a2a",   # browns, patty
    "a": "#d86a3a", "x": "#a04a2a",   # red rock, brick
    "e": "#f2c230", "y": "#f2c230", "E": "#c08a20", "Y": "#c08a20",   # gold: buns, fries, the yellow line
    "r": "#b22234", "R": "#7a1420",   # flag red
    "o": "#f08a2a",                   # orange
    "t": "#5a6a32", "X": "#3c4622",   # olive drab
    "q": "#f0b890",                   # skin
    "p": "#ff5aa0", "j": "#3ad0e0",   # neon
    "u": "#4a8ad8",                   # beacon blue
    "z": "#2a6ab0", "Z": "#1a3a70",   # ocean
}
palette.check(PALETTE, "murica PALETTE", palette.MURICA)

LOOK = {
    "page": "#22224a",
    "sky": ["#3c3b6e", "#4a8ad8", "#7ab4ec", "#b8dcf8", "#ffffff"],
    "stars": [], "star_count": 0,
    "sun": {"colours": ["#ffffff", "#f2c230"], "halo": "#ffffff", "slices": False,
            "share": 0.06, "r": [9, 17], "x": 0.8, "top": 0.12},
    "clouds": 8,                      # one per sky sprite in order (cloud1-4, blimp, eagle), then again
    "ranges": [
        # Far off, more of the red-rock country, pale and blue with distance
        # (js/scene.js mesaShape): bigger mesas and buttes, hazy at their feet.
        {"style": "mesa", "rise": 46, "height": 66, "spread": 96, "strata": 4.2, "scale": 1.3,
         "snow": "#e8c890", "snow_shade": "#f08a2a", "rock": "#f08a2a", "rock_shade": "#d86a3a",
         "rock_dark": "#d86a3a", "tip": "#e8c890", "tip_shade": "#f08a2a",
         "ground": "#e8c890", "ground_shade": "#f08a2a", "tree": "#8ac85a", "tree_lit": "#e8c890",
         "foot": "#e8c890", "mist": [46, 51], "depth": 0.025, "seed": 7.7},
        # Red-rock country (js/scene.js mesaShape): mesas, buttes and spires,
        # a pale caprock, banded walls streaked with desert varnish, talus.
        {"style": "mesa", "rise": 30, "height": 56, "spread": 74, "strata": 3.4,
         "snow": "#e8c890", "snow_shade": "#d86a3a", "rock": "#d86a3a", "rock_shade": "#a04a2a",
         "rock_dark": "#7a4a2a", "tip": "#f08a2a", "tip_shade": "#d86a3a",
         "ground": "#f08a2a", "ground_shade": "#a04a2a", "tree": "#5a6a32", "tree_lit": "#8ac85a",
         "foot": "#e8c890", "depth": 0.04, "lift": 0.27, "seed": 3.1},
        # The fruited plain (js/scene.js fieldsShape): amber waves of grain,
        # pasture, hay and plough, shelterbelts, silos and water towers.
        {"style": "fields", "rise": 14, "height": 32, "stretch": 2.6, "band": 6, "copses": 0.25,
         "ground": "#8ac85a", "ground_shade": "#4cae4c", "tip": "#f2c230", "tip_shade": "#c08a20",
         "snow": "#e8c890", "snow_shade": "#c08a20", "rock": "#7a4a2a", "rock_shade": "#4a2c18",
         "rock_dark": "#4a2c18", "tree": "#2e7a3a", "tree_lit": "#4cae4c",
         "fill": "#b8dcf8", "haze": 0.35, "haze_rows": 12,
         "foot": "#4cae4c", "landmarks": {"share": 0.55, "names": ["far_silos", "far_water_tower", "far_barn", "far_windpump"]}, "depth": 0.07, "lift": 0.34, "seed": 5.3},
        # The near ridge: broadleaf woods (js/scene.js woodsShape), a
        # drive-in, rigs and a giant flag on knolls.
        {"style": "woods", "rise": 6, "height": 15, "stretch": 1.3, "clearings": 0.75, "tree_rows": 4,
         "row_gap": 4.4, "crown": 4.6, "tree": "#2e7a3a", "tree_lit": "#4cae4c", "tip": "#8ac85a",
         "tip_shade": "#3c4622", "ground": "#8ac85a", "ground_shade": "#4cae4c", "fill": "#7ab4ec",
         "haze": 0, "foot": "#4cae4c", "landmarks": {"share": 0.5, "names": ["drive_in", "far_rig", "far_giant_flag"]}, "depth": 0.14, "lift": 0.46, "seed": 2.2},
    ],
    "verge": "#4cae4c", "grit": "#2e7a3a",
    "sidewalk": "#c8c8c8", "joint": "#9a9a9a", "walk_edge": "#e8e6e0",
    "curb": "#9a9a9a", "road": "#3e3e3e", "centre": "#f2c230", "road_edge": "#ffffff",
    "sand": "#e8c890", "flecks": ["#b22234", "#ffffff", "#3c3b6e"], "surf": "#ffffff",
    "sea": ["#4a8ad8", "#2a6ab0", "#1a3a70"], "glints": ["#ffffff", "#b8dcf8", "#7ab4ec"],
    "wire": "#1b1b22", "smoke": ["#9a9a9a", "#6a6a6a"],
    "tree": "maple", "tree_share": {"town": 0.4, "city": 0.2},
    # Stands of cottonwood and ponderosa between the towns (js/scene.js).
    "forest": {"trees": ["cottonwood", "ponderosa", "ponderosa_small", "cottonwood_small"], "step": [8, 16], "share": 0.45},
}


# ------------------------------------------------------------------ helpers
FONT = {                              # a 3x5 pixel font for the signs
    "A": ["###", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": ["###", "#..", "#..", "#..", "###"], "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"], "F": ["###", "#..", "##.", "#..", "#.."],
    "G": ["###", "#..", "#.#", "#.#", "###"], "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"], "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"], "M": ["#.#", "###", "###", "#.#", "#.#"],
    "N": ["##.", "#.#", "#.#", "#.#", "#.#"], "O": ["###", "#.#", "#.#", "#.#", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": ["###", "#..", "###", "..#", "###"], "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"], "W": ["#.#", "#.#", "###", "###", "#.#"],
    "Y": ["#.#", "#.#", "###", ".#.", ".#."], "Z": ["###", "..#", ".#.", "#..", "###"], "$": [".#.", "###", "##.", ".##", "###"],
    "!": [".#.", ".#.", ".#.", "...", ".#."], "1": [".#.", "##.", ".#.", ".#.", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."], "6": ["###", "#..", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"], "0": ["###", "#.#", "#.#", "#.#", "###"],
    "2": ["###", "..#", "###", "#..", "###"], "4": ["#.#", "#.#", "###", "..#", "..#"],
    ".": ["...", "...", "...", "...", ".#."], " ": ["..", "..", "..", "..", ".."],
}


def text(s, x, y, words, c="w"):
    """Words in the 3x5 font, one px between letters; returns the width."""
    x0 = x
    for ch in words:
        g = FONT[ch]
        for yy, row in enumerate(g):
            for xx, v in enumerate(row):
                if v == "#":
                    s.px(x + xx, y + yy, c)
        x += len(g[0]) + 1
    return x - x0 - 1


def text_w(words):
    return sum(len(FONT[ch][0]) + 1 for ch in words) - 1


def flag(s, x, y, w=13, h=7, wave=0):
    """The flag: seven stripes (as many as fit), a blue canton with white
    dots for stars; `wave` shifts columns down to make it ripple."""
    for xx in range(w):
        dy = int(round(math.sin((xx + wave * 3) / 2.2) * 0.7)) if wave is not None else 0
        for yy in range(h):
            c = "r" if (yy * 7 // h) % 2 == 0 else "w"
            s.px(x + xx, y + yy + dy, c)
        cw, ch = max(3, w * 2 // 5), max(2, h * 4 // 7)
        if xx < cw:
            for yy in range(ch):
                s.px(x + xx, y + yy + dy, "w" if (xx + yy) % 2 == 0 and 0 < xx < cw - 1 and 0 < yy < ch - 1 else "H")




def hsh(*n):
    """A fixed pseudo-random number in [0, 1) from integers."""
    v = 0x9E3779B9
    for k in n:
        v = ((v ^ (k & 0xFFFFFFFF)) * 0x85EBCA6B + 0xC2B2AE35) & 0xFFFFFFFF
        v ^= v >> 13
    return (v * 2654435761 & 0xFFFFFFFF) / 4294967296


def flagpole(s, x, y_top, y_bot, fw=11, fh=6, wave=0):
    s.rect(x, y_top, x, y_bot, "c")
    s.px(x, y_top - 1, "e")
    flag(s, x + 1, y_top, fw, fh, wave)


def red_cross(s, cx, cy, arm=2, bar=1):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, "r")
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, "r")


def pane(s, x, y, w, h):
    """Glass catching the sky: pale at the top, deeper below, a diagonal
    glint; recorded on the sprite (`s.wins`) for lights()."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            t = (yy - y) / max(1, h - 1)
            c = "g" if t < 0.34 else "i" if t < 0.7 else "G"
            if (xx - x) + (yy - y) in (w - 1, w) and h > 2:
                c = "g" if c != "g" else "w"
            s.px(xx, yy, c)
    if not hasattr(s, "wins"):
        s.wins = []
    s.wins.append((x, y, w, h))


def win(s, x, y, w=4, h=5, frame="w", sill="C", mull=True, shutters=None):
    """A sash window: trim round it, the glass, a muntin cross, a sill
    with its shadow, shutters either side."""
    s.rect(x - 1, y - 1, x + w, y + h, frame)
    pane(s, x, y, w, h)
    if not hasattr(s, "bars"):
        s.bars = set()
    if mull and w >= 4:
        s.rect(x + w // 2, y, x + w // 2, y + h - 1, frame)
        s.bars.update((x + w // 2, yy) for yy in range(y, y + h))
    if mull and h >= 5:
        s.rect(x, y + h // 2, x + w - 1, y + h // 2, frame)
        s.bars.update((xx, y + h // 2) for xx in range(x, x + w))
    s.rect(x - 2, y + h, x + w + 1, y + h, frame)
    if sill:
        s.rect(x - 1, y + h + 1, x + w, y + h + 1, sill)
    if shutters:
        s.rect(x - 3, y - 1, x - 2, y + h - 1, shutters); s.rect(x + w + 1, y - 1, x + w + 2, y + h - 1, shutters)
        for yy in range(y, y + h, 2):
            s.px(x - 3, yy, "U" if shutters == "H" else "B"); s.px(x + w + 2, yy, "U" if shutters == "H" else "B")


def window(s, x, y, w=4, h=4):
    pane(s, x, y, w, h)


def siding(s, x0, y0, x1, y1, c, line):
    """Clapboard: courses two rows tall, each with a shadow line under its lap."""
    s.rect(x0, y0, x1, y1, c)
    for y in range(y0 + 1, y1 + 1, 2):
        s.rect(x0, y, x1, y, line)


def brick(s, x0, y0, x1, y1, c="x", mortar="a", dark="R"):
    """Brick courses, staggered joints, a few dark bricks."""
    s.rect(x0, y0, x1, y1, c)
    for y in range(y0, y1 + 1):
        if (y - y0) % 2 == 1:
            s.rect(x0, y, x1, y, mortar)
        else:
            off = 0 if (y - y0) % 4 == 0 else 2
            for x in range(x0 + off, x1 + 1, 4):
                s.px(x, y, mortar)
            for x in range(x0, x1 + 1):
                if hsh(x // 4, y, 7) < 0.08 and s.g[y][x] == c:
                    s.px(x, y, dark)


def hip_roof(s, x0, x1, top, base, c="S", course="d", shade=None, pitch=2, fascia="w"):
    """A low hipped roof of asphalt shingle: courses every other row with
    staggered tabs, the hip end on the right in shade, a fascia board."""
    shade = shade or ("k" if c == "S" else "B" if c in "bx" else "S")
    for i, y in enumerate(range(top, base + 1)):
        inset = (base - y) * pitch
        a, b = x0 + inset, x1 - inset
        for x in range(a, b + 1):
            k = c
            if (y - top) % 2 == 1 and (x + (y // 2) * 3) % 5 == 0:
                k = course
            elif (y - top) % 2 == 0 and (x + y) % 9 == 0:
                k = course
            if x > b - (base - y + 1) * pitch // 2 - 1 and x > (x0 + x1) // 2:
                k = shade
            s.px(x, y, k)
    s.rect(x0, base + 1, x1, base + 1, fascia)


def gable_roof(s, x0, x1, top, base, c="S", course="d", shade="k"):
    """A pitched roof of shingle courses, its right slope in shade."""
    cx = (x0 + x1) / 2
    rows = base - top + 1
    for i, y in enumerate(range(top, base + 1)):
        half = (x1 - x0) / 2 * (i + 1) / rows
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            k = shade if x > cx else c
            if (y - top) % 2 == 1 and (x + (y // 2) * 2) % 4 == 0:
                k = course if x <= cx else c
            s.px(x, y, k)


def bushes(s, x0, x1, y, h=3, seed=0):
    """Foundation shrubs along a wall: round, lit on top."""
    x = x0
    while x <= x1:
        r = 1.6 + hsh(x, seed) * 1.2
        for yy in range(int(y - h), y + 1):
            for xx in range(int(x - r), int(x + r) + 1):
                if x0 <= xx <= x1 and math.hypot(xx + 0.5 - x, (yy + 0.5 - (y - h / 2 + 0.5)) * 1.3) <= r:
                    s.px(xx, yy, "F" if yy < y - h / 2 + 0.5 and xx >= x - 0.5 else "f")
        x += int(r * 2)


def curtain(s, x0, y0, x1, y1, glass="G", mull="H", cell=4, sheen=True):
    """A curtain wall: spandrels and mullions on a cell grid, each pane
    with the sky's sheen running down the facade in broad stripes."""
    s.rect(x0, y0, x1, y1, mull)
    lo, hi = {"F": ("W", "l"), "i": ("g", "w")}.get(glass, ("g", "i"))
    if not hasattr(s, "wins"):
        s.wins = []
    for y in range(y0 + 1, y1, cell):
        for x in range(x0 + 1, x1, cell):
            w, h = min(cell - 1, x1 - x), min(cell - 1, y1 - y)
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    band = ((xx - x0) * 2 + (y1 - yy)) % 23 if sheen else 99
                    c = glass
                    if band < 4:
                        c = lo
                    elif band < 7:
                        c = hi
                    s.px(xx, yy, c)
            s.wins.append((x, y, w, h))


def door(s, x, y, w, h, c="r", glass=True, knob="e"):
    """A panel door in a trim frame, a fanlight or glass, a knob, a step."""
    s.rect(x - 1, y - 1, x + w, y + h - 1, "w")
    s.rect(x, y, x + w - 1, y + h - 1, c)
    dark = {"r": "R", "H": "U", "w": "W", "b": "B", "W": "c"}.get(c, "S")
    s.rect(x + w - 1, y, x + w - 1, y + h - 1, dark)
    if glass and h > 7:
        s.rect(x + 1, y + 1, x + w - 2, y + 2, "g")
    for yy in (y + 4, y + h - 4):
        if yy < y + h - 1:
            s.rect(x + 1, yy, x + w - 2, yy, dark)
    s.px(x + w - 2, y + h // 2 + 1, knob)
    s.rect(x - 1, y + h, x + w, y + h, "c")


def lawn_flag(s, x, base, h=10, fw=7, fh=4, wave=0):
    s.rect(x, base - h, x, base, "c"); s.px(x, base - h - 1, "e")
    flag(s, x + 1, base - h, fw, fh, wave)


# ------------------------------------------------- the "ambulance": a tank
# An olive-drab tank on tracks, camouflaged: a red cross on the turret, a
# siren, a big flag on a whip aerial, a long gun, headlamps on the glacis.
# Its road wheels turn (WHEELS); the flag ripples and the siren flashes in
# the two driving frames.
AMB_W, AMB_H = 74, 27
WHEELS = [[11, 23], [20, 23], [29, 23], [38, 23], [47, 23], [56, 23]]
HEADLAMP = [63, 15]


def camo(s, x0, y0, x1, y1, seed=1):
    """Blotches of dark olive and brown over the drab."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if s.g[y][x] != "t":
                continue
            n = math.sin(x / 3.1 + seed) + math.sin(y / 1.7 + x / 5.3 + seed * 2) + math.sin((x + y) / 4.2)
            if n > 1.25:
                s.px(x, y, "X")
            elif n < -1.6:
                s.px(x, y, "b")


def ambulance(frame):
    s = Sprite(AMB_W, AMB_H)
    # The tracks: a long rounded belt, its links, the drive sprocket and idler.
    for y in range(17, 27):
        inset = {17: 3, 18: 1, 25: 1, 26: 3}.get(y, 0)
        s.rect(4 + inset, y, 64 - inset, y, "S")
    for x in range(5, 64, 2):
        s.px(x, 17, "d"); s.px(x + 1, 26, "d")
    s.rect(5, 19, 6, 24, "d"); s.rect(62, 19, 63, 24, "d")
    # The hull, its glacis sloping to the front.
    s.rect(2, 12, 60, 17, "t")
    for i, y in enumerate(range(12, 18)):
        s.rect(61, y, 61 + i, y, "t")
    s.rect(4, 10, 56, 11, "t")
    camo(s, 2, 10, 67, 17, 1)
    for y in (16, 17):                                         # the skirt's shadow
        s.rect(2, y, 61 + y - 12, y, "X")
    s.rect(2, 14, 60, 14, "X"); s.rect(2, 13, 60, 13, "c")     # the fender line, a lit lip
    for x in range(6, 60, 6):
        s.px(x, 15, "d")                                       # rivets
    s.rect(4, 10, 56, 10, "c")                                 # the deck's lit edge
    for x in (8, 48):                                          # stowage boxes, a jerry can
        s.rect(x, 8, x + 7, 11, "X"); s.rect(x, 8, x + 7, 8, "t"); s.px(x + 3, 9, "S")
    s.rect(57, 7, 60, 11, "X"); s.rect(58, 8, 59, 8, "t")
    s.rect(2, 11, 3, 12, "d"); s.rect(0, 12, 2, 12, "S")       # the exhaust
    s.rect(HEADLAMP[0] - 1, HEADLAMP[1] - 1, HEADLAMP[0], HEADLAMP[1], "e")   # headlamps
    s.px(HEADLAMP[0] - 2, HEADLAMP[1] - 1, "S"); s.px(HEADLAMP[0] + 1, HEADLAMP[1], "W")
    # The turret, its red cross, the gun.
    for y in range(3, 11):
        inset = {3: 3, 4: 1}.get(y, 0)
        s.rect(20 + inset, y, 46 - (2 if y < 6 else 0), y, "t")
    camo(s, 20, 3, 46, 10, 4)
    s.rect(23, 3, 43, 3, "c")                                  # the turret's lit roof edge
    s.rect(20, 9, 46, 10, "X")
    s.rect(27, 4, 35, 9, "w"); s.rect(35, 4, 35, 9, "W"); red_cross(s, 31, 6, 2, 1)
    s.rect(45, 5, 72, 6, "t"); s.rect(45, 6, 72, 6, "X"); s.rect(50, 5, 72, 5, "c")   # the gun
    s.rect(58, 4, 61, 7, "X")                                  # fume extractor
    s.rect(70, 4, 73, 7, "X"); s.px(73, 5, "S")                # muzzle brake
    s.rect(44, 4, 46, 8, "X")                                  # mantlet
    # The commander: sunglasses, a flag bandana, an open hatch.
    s.rect(36, 3, 42, 3, "X")
    s.rect(37, 0, 41, 1, "r"); s.px(38, 0, "w"); s.px(40, 0, "w"); s.px(37, 1, "H"); s.px(38, 1, "H")
    s.rect(37, 2, 41, 3, "q"); s.rect(38, 2, 41, 2, "k"); s.px(41, 3, "x")
    # A siren and the flag on a whip aerial.
    lit = {1: ("r", "U"), 2: ("R", "u")}.get(frame, ("R", "U"))
    s.rect(23, 1, 24, 2, lit[0]); s.rect(25, 1, 26, 2, lit[1])
    s.rect(18, 0, 18, 9, "S")
    flag(s, 4, 0, 14, 7, {1: 0, 2: 1}.get(frame))
    return s


def tank_wheel(turn):
    """A road wheel, 7x7, turning: rim, rubber, hub bolts."""
    s = Sprite(7, 7)
    s.disc(3.5, 3.5, 3.5, "S"); s.disc(3.5, 3.5, 2.6, "C"); s.disc(3.5, 3.5, 1.2, "d"); s.px(3, 3, "S")
    for dx, dy in (((0, -2), (0, 2)) if turn == 0 else ((-2, 0), (2, 0))):
        s.px(3 + dx, 3 + dy, "W")
    s.px(2, 1, "c")
    return s


def rear_door():
    """The rear hatch, swung open."""
    s = Sprite(5, 12)
    s.rect(1, 0, 3, 10, "t"); s.rect(1, 0, 3, 0, "X"); s.rect(2, 4, 2, 6, "w"); s.rect(3, 1, 3, 10, "X")
    return s


# ------------------------------------------------------------- the helicopter
HELI_W, HELI_H = 62, 24
HELI_MAST = [36, 0]
HELI_TAIL = [4, 6]
HELI_SKID = 38
HELI_DOOR = 30
HELI_DOOR_AT = [22, 8]


def helicopter(lights):
    """A military utility helicopter in olive drab, the flag on its tail."""
    s = Sprite(HELI_W, HELI_H)
    for x in range(4, 24):                                     # tail boom
        t = (x - 4) / 19
        s.rect(x, int(round(7 + t)), x, int(round(9 + t * 3)), "t")
        s.px(x, int(round(9 + t * 3)), "X")
    s.rect(2, 1, 7, 9, "t"); s.rect(3, 0, 6, 0, "t"); s.rect(2, 1, 2, 9, "X")   # fin
    flag(s, 9, 6, 9, 4, None)
    for y in range(s.h):                                       # the cabin
        for x in range(s.w):
            if ((x + 0.5 - 40) / 20) ** 2 + ((y + 0.5 - 12.5) / 7.5) ** 2 <= 1:
                s.px(x, y, "t" if y < 15 else "X")
    for x in range(26, 58):                                    # a lit line along the top
        for y in range(s.h):
            if s.g[y][x] == "t":
                s.px(x, y, "c" if 30 < x < 54 else "t")
                break
    for y in range(6, 12):                                     # the nose glazing
        for x in range(52, 62):
            if s.g[y][x] in "tXc":
                s.px(x, y, "g" if y < 8 else "i" if y < 10 else "G")
    s.rect(28, 3, 50, 5, "t"); s.rect(30, 2, 46, 2, "X"); s.rect(35, 0, 37, 1, "S")
    s.rect(30, 3, 48, 3, "c")
    for x in (32, 38, 44):
        s.rect(x, 4, x + 2, 4, "S")                            # engine intakes
    s.rect(23, 8, 33, 18, "w"); s.rect(33, 8, 33, 18, "W"); red_cross(s, 28, 13, 3, 1)   # the door, a red cross
    pane(s, 40, 8, 5, 4); pane(s, 46, 8, 4, 4)
    for x in range(36, 52, 4):
        s.px(x, 16, "X")
    s.rect(26, 20, 26, 21, "S"); s.rect(50, 20, 50, 21, "S")   # skids
    s.rect(22, 22, 54, 22, "S"); s.px(55, 21, "S")
    top, belly = ("r", "U") if lights == 1 else ("R", "u") if lights == 2 else ("R", "U")
    s.rect(3, 0, 4, 0, top); s.rect(38, 20, 40, 20, belly)
    s.px(60, 12, "e")                                          # a landing light
    return s


def heli_door():
    s = Sprite(22, 11)
    s.rect(0, 0, 10, 10, "t"); pane(s, 1, 2, 9, 3); s.rect(10, 0, 10, 10, "X")
    s.rect(12, 0, 21, 10, "S"); s.rect(14, 4, 16, 9, "d")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A combat medic: camo, a red-cross armband, aviators."""
    s = Sprite(9, 14)
    s.rect(3, 0, 5, 1, "t"); s.px(2, 1, "t"); s.px(6, 1, "X")   # helmet
    s.rect(3, 2, 5, 4, "q"); s.rect(3, 2, 5, 2, "k")
    s.rect(2, 5, 6, 9, "t"); s.px(3, 6, "X"); s.px(5, 8, "X"); s.px(2, 8, "b"); s.px(4, 9, "b")
    s.rect(2, 6, 2, 7, "w"); s.px(2, 6, "r")                   # armband
    s.rect(6, 6, 7, 7, "q")
    s.rect(2, 9, 6, 9, "B")                                    # the belt
    if step == 0:
        s.rect(2, 10, 3, 12, "X"); s.rect(5, 10, 6, 12, "X")
    else:
        s.rect(3, 10, 5, 12, "X")
    s.px(2, 13, "n"); s.px(6, 13, "n")
    return s


# --------------------------------------------------------------- small towns
def ranch_house(wall, line, roof, course):
    """A ranch house: low and wide under a hipped shingle roof, a brick
    wainscot, a two-car garage, shutters, shrubs, a porch flag, a picket fence."""
    def draw():
        s = Sprite(58, 30)
        hip_roof(s, 0, 57, 4, 12, roof, course, pitch=2)
        s.rect(1, 13, 56, 13, "S")                             # the eaves' shadow
        siding(s, 2, 14, 55, 29, wall, line)
        brick(s, 2, 25, 34, 29)
        s.rect(2, 24, 34, 24, "c")                             # the wainscot's cap
        s.rect(36, 16, 54, 29, "c"); s.rect(37, 17, 53, 29, "W")   # the garage door, panelled
        for y in range(19, 29, 3):
            s.rect(37, y, 53, y, "c")
        for x in range(41, 53, 4):
            s.rect(x, 17, x, 29, "c")
        s.rect(37, 17, 53, 17, "C")
        s.rect(43, 15, 46, 15, "e")                            # the garage light
        door(s, 16, 18, 6, 11, "r")
        s.px(23, 17, "e")                                      # the porch light
        win(s, 6, 17, 6, 5, "w", shutters="H"); win(s, 27, 17, 6, 5, "w", shutters="H")
        bushes(s, 3, 14, 29, 3, 1); bushes(s, 24, 34, 29, 3, 2)
        s.rect(30, 1, 33, 6, "x"); s.rect(30, 1, 33, 1, "R")   # the chimney
        lawn_flag(s, 24, 22, 8, 7, 4, None)
        for x in range(0, 15, 3):                              # the picket fence
            s.rect(x, 26, x, 29, "w"); s.px(x, 25, "w")
        s.rect(0, 27, 14, 27, "w")
        return s
    return draw


def colonial():
    """A white two-storey colonial: a shingle roof with dormers, a brick
    chimney, navy shutters, a columned portico hung with bunting."""
    s = Sprite(52, 44)
    gable_roof(s, 0, 51, 0, 10, "S", "d", "k")
    s.rect(4, 0, 9, 8, "x")
    brick(s, 4, 0, 8, 8); s.rect(3, 0, 9, 0, "R")             # the chimney
    for x in (16, 32):                                         # dormers
        s.gable(x - 1, x + 6, 2, 5, "w", "W"); s.rect(x, 5, x + 5, 9, "w")
        pane(s, x + 1, 6, 4, 3)
    s.rect(0, 10, 51, 10, "w"); s.rect(1, 11, 50, 11, "C")
    siding(s, 2, 12, 49, 43, "w", "W")
    for x in (8, 18, 34, 44):
        win(s, x - 2, 15, 5, 6, "w", shutters="H")
    for x in (8, 44):
        win(s, x - 2, 30, 5, 7, "w", shutters="H")
    # The portico: pediment, entablature, four columns, bunting.
    s.gable(13, 38, 18, 23, "w", "W"); s.rect(17, 21, 34, 22, "W")
    s.rect(13, 24, 38, 25, "w"); s.rect(13, 26, 38, 26, "C")
    for x in (15, 21, 30, 36):
        s.rect(x, 27, x + 1, 42, "w"); s.px(x + 1, 27, "W"); s.rect(x + 1, 28, x + 1, 42, "W")
        s.rect(x - 1, 27, x + 2, 27, "w"); s.rect(x - 1, 42, x + 2, 42, "c")
    for i, c in enumerate(("H", "w", "r")):                    # the bunting, a fan in three bands
        for x in range(17, 35):
            dy = int(round(math.sqrt(max(0, 1 - ((x - 25.5) / 9) ** 2)) * (4 - i)))
            s.px(x, 27 + dy, c)
            if i == 0 and (x - 17) % 4 == 0:
                s.px(x, 27, "w")
    door(s, 23, 32, 6, 11, "H")
    s.disc(26, 31.5, 3, "w"); s.rect(24, 30, 28, 31, "g")      # the fanlight
    bushes(s, 2, 12, 43, 3, 3); bushes(s, 39, 49, 43, 3, 4)
    s.rect(14, 43, 37, 43, "c")
    return s


def trailer():
    """A mobile home: corrugated siding, an awning, a satellite dish, a
    flag, a plastic flamingo and a grill."""
    s = Sprite(52, 26)
    s.rect(1, 6, 50, 22, "W")
    for x in range(1, 51, 2):
        s.rect(x, 8, x, 22, "c")                               # corrugations
    s.rect(1, 5, 50, 6, "c"); s.rect(1, 5, 50, 5, "w")
    s.rect(1, 14, 50, 15, "i"); s.rect(1, 15, 50, 15, "G")     # the stripe
    win(s, 6, 9, 6, 4, "w", None, False); win(s, 36, 9, 8, 4, "w", None, False)
    for x in range(16, 30):                                    # the awning, striped
        s.rect(x, 6, x, 8, "r" if (x // 2) % 2 else "w")
    s.rect(15, 9, 30, 9, "R")
    door(s, 20, 10, 6, 12, "w", knob="d")
    s.rect(18, 22, 27, 22, "d"); s.rect(19, 21, 26, 21, "C")   # the steps
    s.rect(2, 23, 49, 25, "S")                                 # the skirting, lattice
    for x in range(2, 50, 3):
        s.px(x, 24, "d")
    s.disc(46, 3, 3, "c"); s.rect(45, 0, 47, 0, "c"); s.px(44, 3, "d"); s.rect(46, 5, 46, 6, "d")   # the dish
    flag(s, 31, 0, 13, 6, 0)
    s.rect(31, 0, 31, 13, "c")
    s.rect(0, 19, 1, 25, "p"); s.rect(0, 17, 2, 18, "p"); s.px(3, 18, "k")   # a flamingo
    s.rect(46, 18, 51, 21, "S"); s.rect(46, 18, 51, 18, "d"); s.rect(47, 22, 47, 25, "S"); s.rect(50, 22, 50, 25, "S")   # the grill
    return s


def diner():
    """A chrome diner: fluted stainless sides, a band of windows with the
    booths behind, a red stripe, a neon sign on legs, EAT over the door."""
    s = Sprite(66, 34)
    for y in range(11, 34):                                    # a barrel roof, then the fluted body
        inset = {11: 3, 12: 1}.get(y, 0)
        s.rect(2 + inset, y, 63 - inset, y, "c")
    s.rect(4, 11, 61, 11, "w"); s.rect(2, 13, 63, 13, "W")
    s.rect(2, 14, 63, 14, "C")
    for x in range(2, 64, 2):
        s.rect(x, 26, x, 33, "W"); s.rect(x + 1, 26, x + 1, 33, "C")
    s.rect(2, 25, 63, 25, "r"); s.rect(2, 24, 63, 24, "R")
    s.rect(4, 16, 61, 23, "W")
    for x in range(4, 60, 8):                                  # windows, booths and diners behind
        pane(s, x + 1, 16, 7, 7)
        s.rect(x + 1, 21, x + 7, 22, "r"); s.px(x + 3, 19, "q"); s.px(x + 3, 20, "H" if x % 16 else "r")
        s.rect(x, 16, x, 23, "c")
    s.rect(60, 16, 61, 23, "c")                                # the last mullion, to the wall's end
    s.rect(4, 23, 61, 23, "c")
    s.rect(14, 0, 51, 10, "U"); s.rect(15, 1, 50, 9, "H")      # the neon sign
    s.rect(15, 1, 50, 1, "j"); s.rect(15, 9, 50, 9, "j"); s.rect(15, 1, 15, 9, "j"); s.rect(50, 1, 50, 9, "j")
    text(s, 16 + (34 - text_w("DINER")) // 2, 3, "DINER", "p")
    s.rect(20, 10, 20, 10, "S"); s.rect(45, 10, 45, 10, "S")
    s.rect(27, 26, 36, 33, "c"); s.rect(28, 27, 35, 33, "S"); pane(s, 29, 28, 6, 4); s.rect(31, 28, 32, 33, "c")
    s.rect(54, 27, 60, 31, "R"); s.rect(55, 28, 59, 30, "p")   # an OPEN sign
    return s


def burger_joint():
    """A burger joint: a drive-thru box with a giant burger on the roof."""
    s = Sprite(56, 46)
    layers = [("e", 0, 7), ("F", 7, 8), ("b", 8, 11), ("o", 11, 12), ("r", 12, 13), ("e", 13, 17)]
    for c, y0, y1 in layers:                                   # the giant burger, layer by layer
        for y in range(y0, y1):
            half = 6 + y * 2.6 if y < 6 else 21 if y < 13 else 20 - (y - 13)
            s.rect(int(28 - half), y, int(27 + half), y, c)
            if c == "e":                                       # the bun's shading
                s.rect(int(28 + half * 0.45), y, int(27 + half), y, "E")
            if c == "b":
                s.rect(int(28 + half * 0.6), y, int(27 + half), y, "B")
    s.rect(18, 1, 26, 1, "w"); s.rect(14, 2, 20, 2, "w")      # the bun's shine
    for x in range(12, 44, 4):                                 # drips of cheese, a ruffle of lettuce
        s.px(x, 12, "o"); s.px(x + 1, 13, "o"); s.px(x + 2, 8, "F"); s.px(x, 7, "l")
    for x in (22, 28, 34, 40):
        s.px(x, 3, "W"); s.px(x - 4, 5, "W")                   # sesame
    s.rect(24, 17, 25, 23, "S"); s.rect(31, 17, 32, 23, "S")
    s.rect(2, 24, 53, 45, "r"); s.rect(2, 24, 53, 30, "e"); s.rect(2, 30, 53, 30, "E")
    s.rect(2, 31, 53, 31, "w")
    text(s, 2 + (52 - text_w("BURGERS")) // 2, 25, "BURGERS", "r")
    s.rect(4, 33, 31, 42, "w"); pane(s, 5, 34, 26, 8)
    for x in range(11, 31, 7):
        s.rect(x, 34, x, 41, "w")
    s.rect(36, 33, 43, 45, "w"); s.rect(37, 34, 42, 45, "S"); pane(s, 38, 35, 4, 6)
    s.rect(45, 33, 53, 39, "w"); text(s, 46, 34, "24", "r")
    s.rect(2, 43, 53, 45, "R")
    for x in range(4, 30, 4):
        s.rect(x, 43, x + 1, 43, "w")
    return s


def gas_station():
    """A gas station: a lit canopy, two pumps, a mart, a tall price sign."""
    s = Sprite(70, 44)
    s.rect(52, 4, 53, 43, "C"); s.rect(53, 4, 53, 43, "d")     # the price sign
    s.rect(42, 0, 65, 18, "w"); s.rect(42, 0, 65, 4, "r"); s.rect(42, 18, 65, 18, "c")
    text(s, 44, 6, "$9.99", "k"); text(s, 54 - text_w("GAS") // 2, 12, "GAS", "H")
    s.rect(0, 14, 40, 18, "w"); s.rect(0, 17, 40, 18, "r"); s.rect(0, 14, 40, 14, "H")
    s.rect(1, 19, 39, 19, "e")                                 # the canopy's lights
    s.rect(4, 20, 5, 43, "c"); s.rect(5, 20, 5, 43, "C"); s.rect(35, 20, 36, 43, "c"); s.rect(36, 20, 36, 43, "C")
    for x in (11, 24):                                         # pumps
        s.rect(x, 30, x + 5, 43, "r"); s.rect(x + 5, 30, x + 5, 43, "R"); s.rect(x, 29, x + 5, 29, "w")
        s.rect(x + 1, 32, x + 4, 34, "S"); s.rect(x + 1, 32, x + 3, 32, "j")
        s.rect(x + 1, 37, x + 2, 39, "S"); s.px(x - 1, 36, "S"); s.px(x - 1, 37, "S")
        s.rect(x - 1, 42, x + 6, 43, "c")
    s.rect(54, 24, 69, 43, "W"); s.rect(54, 22, 69, 23, "r"); s.rect(54, 24, 69, 24, "C")
    pane(s, 56, 27, 5, 9); pane(s, 63, 27, 5, 9); s.rect(61, 27, 62, 43, "c")
    s.rect(56, 37, 67, 37, "c"); s.rect(62, 37, 62, 43, "S")
    return s


def church():
    """A white clapboard church: a tall spire over a louvred belfry, lancet
    windows, red doors, a sign out front."""
    s = Sprite(40, 76)
    for y in range(0, 22):                                     # the spire
        half = y * 0.25
        s.rect(int(20 - half), y, int(20 + half), y, "w")
        s.rect(21, y, int(20 + half), y, "W")
    s.px(20, 0, "e"); s.rect(19, 1, 21, 1, "e")                 # the finial
    s.rect(15, 22, 25, 44, "w"); s.rect(22, 22, 25, 44, "W")   # the belfry
    s.rect(14, 22, 26, 23, "c")
    s.rect(17, 26, 23, 33, "S")
    for y in range(27, 33, 2):
        s.rect(17, y, 23, y, "d")                              # louvres
    s.disc(20, 38.5, 2.6, "w"); s.disc(20, 38.5, 1.8, "S"); s.px(20, 38, "w")   # the clock
    s.gable(14, 26, 18, 22, "S")
    s.gable(2, 37, 38, 50, "S", "k")
    s.rect(2, 50, 37, 50, "w")
    siding(s, 4, 51, 35, 75, "w", "W")
    for x in (7, 28):                                          # lancets
        s.rect(x - 1, 54, x + 5, 65, "w")
        pane(s, x, 55, 4, 10)
        s.px(x, 55, "w"); s.px(x + 3, 55, "w"); s.rect(x + 1, 55, x + 2, 64, "i"); s.rect(x, 60, x + 3, 60, "w")
    s.gable(15, 24, 54, 58, "w", "W")
    door(s, 17, 62, 6, 13, "r", glass=False)
    s.rect(19, 62, 20, 74, "R")
    s.rect(14, 75, 25, 75, "c")
    return s


def urgent_care():
    """Urgent care in a strip mall: the sign asks for your card first."""
    s = Sprite(64, 34)
    s.rect(0, 10, 63, 33, "W"); s.rect(0, 10, 63, 11, "c")
    for y in range(13, 33, 3):
        s.rect(0, y, 63, y, "c")                               # stucco courses
    s.rect(0, 0, 63, 9, "w"); s.rect(0, 9, 63, 9, "C"); s.rect(1, 1, 12, 8, "r")
    red_cross(s, 6, 4, 2, 1)
    s.rect(6, 7, 6, 8, "r")
    text(s, 15, 2, "CARE $$$", "r")
    s.rect(0, 12, 42, 13, "H")                                 # the awning
    s.rect(2, 15, 40, 27, "c"); pane(s, 3, 16, 37, 11)
    for x in range(12, 41, 9):
        s.rect(x, 16, x, 26, "c")
    s.rect(3, 22, 39, 22, "c")
    text(s, 6, 17, "OPEN", "r")
    s.rect(44, 14, 55, 33, "S"); pane(s, 45, 15, 4, 18); pane(s, 50, 15, 4, 18); s.rect(49, 15, 49, 33, "c")
    s.rect(1, 28, 40, 32, "c"); s.rect(1, 28, 40, 28, "w")
    s.rect(57, 26, 62, 33, "H"); s.rect(58, 27, 61, 30, "w"); s.rect(59, 28, 60, 29, "H")   # a parking sign
    return s


# ----------------------------------------------------------------- big cities
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """The medical center: glass and white, EMERGENCY over the bay, and on
    the roof, in red, $$$."""
    s = Sprite(90, 72)
    s.rect(0, 16, 89, 71, "w"); s.rect(86, 16, 89, 71, "W")
    s.rect(0, 14, 89, 15, "c"); s.rect(0, 14, 89, 14, "w")
    curtain(s, 3, 18, 86, 51, "G", "H", 4)
    for x in range(3, 87, 12):
        s.rect(x, 18, x, 51, "w")                              # white fins
    s.rect(0, 52, 89, 52, "c")
    s.rect(0, 53, 89, 58, "r"); s.rect(0, 58, 89, 58, "R")
    text(s, 45 - text_w("EMERGENCY") // 2, 54, "EMERGENCY", "w")
    s.rect(3, 0, 29, 13, "w"); s.rect(26, 0, 29, 13, "W")      # the sign on the stair hut
    text(s, 4, 2, "$$$", "r"); text(s, 4, 7, "$$$", "r")
    s.rect(20, 5, 28, 13, "W"); s.rect(21, 6, 27, 13, "S"); s.px(26, 10, "e")
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "C")
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "S")
    for x in range(lo, hi + 1, 5):
        s.px(x, HOSPITAL_PAD, "e" if (x - lo) % 10 == 0 else "w")
    for x in range(4, 46, 8):
        s.rect(x, 60, x + 5, 67, "C"); pane(s, x + 1, 61, 4, 6)
    s.rect(52, 59, 89, 60, "w"); s.rect(52, 61, 89, 61, "C")   # the bay's canopy
    s.rect(54, 62, 54, 71, "c"); s.rect(87, 62, 87, 71, "c")
    s.rect(62, 63, 77, 71, "S"); pane(s, 63, 64, 6, 7); pane(s, 71, 64, 6, 7); s.rect(69, 63, 70, 71, "c")
    s.rect(56, 64, 59, 67, "w"); red_cross(s, 57, 65, 1, 0); s.px(58, 65, "r")
    return s


def skyscraper(w, h, glass, mull, flag_at=None, crown="spire"):
    """A glass tower with setbacks and a crown; some wear a giant flag."""
    def draw():
        s = Sprite(w, h)
        top = 14
        if crown == "spire":
            s.rect(w // 2, 0, w // 2, 9, "C"); s.px(w // 2, 0, "r"); s.rect(w // 2 - 1, 6, w // 2 + 1, 9, "c")
            s.rect(4, 10, w - 5, 13, "c"); s.rect(4, 13, w - 5, 13, "C")
        else:                                                  # a stepped art-deco crown
            for i, y in enumerate(range(0, 14, 3)):
                s.rect(w // 2 - 2 - i * 3, y, w // 2 + 1 + i * 3, y + 2, "c")
                s.rect(w // 2 + 1 + i * 3, y, w // 2 + 1 + i * 3, y + 2, "C")
            s.px(w // 2, 0, "r")
        curtain(s, 1, top, w - 2, h - 9, glass, mull, 4)
        s.rect(w - 2, top, w - 2, h - 9, "U")                  # its shaded corner
        s.rect(0, h - 8, w - 1, h - 1, "c"); s.rect(0, h - 8, w - 1, h - 8, "w")
        for x in range(2, w - 2, 4):
            s.rect(x, h - 7, x, h - 1, "C")
        s.rect(w // 2 - 4, h - 6, w // 2 + 3, h - 1, "S"); pane(s, w // 2 - 3, h - 5, 6, 5)
        if flag_at is not None:
            flag(s, 3, flag_at, w - 6, int((w - 6) * 0.55), None)
        return s
    return draw


def bank():
    """A bank tower crowned with a gold $."""
    s = Sprite(44, 118)
    s.rect(14, 0, 29, 18, "e"); s.rect(15, 1, 28, 17, "E")
    for y, row in enumerate(FONT["$"]):                        # the $, three times the size
        for x, v in enumerate(row):
            if v == "#":
                s.rect(16 + x * 4, 2 + y * 3, 19 + x * 4, 4 + y * 3, "e")
    s.rect(4, 19, 39, 22, "c"); s.rect(4, 19, 39, 19, "w")
    curtain(s, 3, 23, 40, 103, "F", "f", 4)
    s.rect(39, 23, 40, 103, "f")
    s.rect(0, 104, 43, 117, "c"); s.rect(0, 104, 43, 104, "w")
    for x in range(4, 42, 6):                                  # columns
        s.rect(x, 110, x + 2, 117, "w"); s.rect(x + 2, 110, x + 2, 117, "W")
    s.rect(2, 108, 41, 109, "w")
    text(s, 22 - text_w("BANK") // 2, 105, "BANK", "E")
    s.rect(17, 111, 26, 117, "S"); pane(s, 18, 112, 8, 5)
    return s


def capitol():
    """A domed capitol: a lantern and statue over a ribbed dome on a
    colonnaded drum, wings of columns, a pediment, steps, flags."""
    s = Sprite(86, 84)
    s.rect(42, 1, 43, 3, "W"); s.px(42, 0, "w")                # the statue
    s.rect(40, 4, 45, 11, "w"); s.rect(44, 4, 45, 11, "W")     # the lantern
    for x in (41, 43):
        s.rect(x, 6, x, 9, "c")
    s.rect(39, 12, 46, 13, "W")
    for y in range(14, 38):                                    # the dome, ribbed, shaded on the right
        half = math.sqrt(max(0, 1 - ((y - 38) / 24) ** 2)) * 19
        for x in range(int(43 - half), int(42 + half) + 1):
            k = "w" if x < 43 + half * 0.35 else "W"
            if (x - 43) % 5 == 0 and y > 16:
                k = "c"
            s.px(x, y, k)
    for x in range(26, 61, 6):
        pane(s, x, 31, 2, 4)                                   # the dome's lower windows
    s.rect(22, 37, 63, 39, "w"); s.rect(22, 39, 63, 39, "c")
    s.rect(24, 40, 61, 52, "w")                                # the drum's colonnade
    for x in range(25, 61, 4):
        s.rect(x, 42, x + 1, 52, "W"); s.rect(x + 2, 43, x + 2, 51, "c")
    s.rect(24, 40, 61, 41, "W")
    s.rect(2, 53, 83, 56, "w"); s.rect(2, 56, 83, 56, "c")
    s.rect(4, 57, 81, 79, "w")
    for x in range(6, 81, 5):                                  # the wings' columns, windows between
        s.rect(x, 60, x + 1, 78, "W"); s.px(x, 60, "w")
    for x in range(8, 80, 5):
        pane(s, x, 63, 2, 4); pane(s, x, 71, 2, 4)
    s.gable(28, 57, 47, 56, "w", "W"); s.rect(28, 56, 57, 56, "c")   # the pediment
    s.rect(38, 51, 47, 53, "c")
    s.rect(0, 80, 85, 83, "c")
    for i, y in enumerate(range(79, 84)):                      # the steps
        s.rect(30 - i * 2, y, 55 + i * 2, y, "W" if i % 2 else "w")
    lawn_flag(s, 3, 79, 20, 9, 5, 0)
    flag(s, 74, 59, 9, 5, None); s.rect(73, 58, 73, 79, "c")
    return s


def mega_mall():
    """A mega mall: a sign of stars, a glazed atrium, SALE! everywhere."""
    s = Sprite(92, 50)
    s.rect(0, 14, 91, 49, "W"); s.rect(0, 12, 91, 13, "r"); s.rect(0, 14, 91, 14, "c")
    for y in range(17, 49, 4):
        s.rect(0, y, 91, y, "c")
    s.rect(20, 0, 71, 11, "H"); s.rect(20, 0, 71, 0, "w"); s.rect(20, 11, 71, 11, "U")
    text(s, 46 - text_w("MEGA MALL") // 2, 3, "MEGA MALL", "w")
    for x in range(22, 70, 8):
        s.px(x, 1, "w"); s.px(x + 4, 9, "w")
    for y in range(16, 36):                                    # the atrium, an arched glazed hall
        half = 26 if y > 20 else 26 - (20 - y) * 3
        s.rect(46 - half, y, 45 + half, y, "c")
    for y in range(18, 35, 4):
        for x in range(21, 71, 4):
            if s.g[y][x] == "c":
                pane(s, x, y, 3, 3)
    s.rect(4, 22, 17, 34, "c"); pane(s, 5, 23, 12, 11); s.rect(74, 22, 87, 34, "c"); pane(s, 75, 23, 12, 11)
    s.rect(36, 36, 55, 49, "S"); pane(s, 37, 37, 8, 12); pane(s, 46, 37, 8, 12); s.rect(45, 37, 45, 49, "c")
    for x in (6, 70):
        s.rect(x - 1, 39, x + 19, 45, "e"); text(s, x, 40, "SALE!", "r")
    return s


def stadium():
    """A stadium: light towers, a bowl of striped stands, a scoreboard."""
    s = Sprite(110, 52)
    for x in (4, 104):                                         # light towers
        s.rect(x, 4, x + 1, 30, "C"); s.rect(x + 1, 4, x + 1, 30, "d")
        s.rect(x - 3, 0, x + 4, 4, "S")
        for lx in range(x - 2, x + 4, 2):
            s.px(lx, 1, "w"); s.px(lx, 3, "w")
    for y in range(14, 52):                                    # the bowl
        inset = max(0, 14 - (y - 14)) // 2
        s.rect(inset, y, 109 - inset, y, "c")
        s.rect(109 - inset - 6, y, 109 - inset, y, "C")
    for y in range(18, 40, 4):
        s.rect(8, y, 101, y, "r" if (y // 4) % 2 else "H")
        for x in range(9, 101, 3):
            if hsh(x, y) < 0.5:
                s.px(x, y + 1, "q" if hsh(x, y, 2) < 0.6 else "e")   # the crowd
    for x in range(10, 100, 14):
        s.rect(x, 40, x + 1, 51, "C")                          # the piers
    s.rect(40, 6, 69, 15, "U"); s.rect(41, 7, 68, 14, "S")      # the scoreboard
    text(s, 43, 8, "USA 1776", "e")
    s.rect(46, 40, 63, 51, "S"); s.rect(46, 40, 63, 40, "d")
    flag(s, 12, 42, 20, 8, None); flag(s, 78, 42, 20, 8, None)
    return s


def eagle_statue():
    """A giant bald eagle on a plinth, wings spread."""
    s = Sprite(56, 76)
    s.rect(16, 56, 39, 75, "c"); s.rect(36, 56, 39, 75, "C"); s.rect(12, 72, 43, 75, "W"); s.rect(12, 72, 43, 72, "w")
    s.rect(16, 56, 39, 57, "w")
    text(s, 28 - text_w("FREEDOM") // 2, 62, "FREEDOM", "E")
    for x in range(0, 56):                                     # the wings, feathered
        dy = int(abs(x - 27.5) * 0.45)
        top = 20 - dy
        far = abs(x - 27.5) > 20
        s.rect(x, top, x, top + 9 - far * 3, "b")
        s.px(x, top, "x" if x < 28 else "b")
        for yy in range(top + 2, top + 9 - far * 3):
            if (x + yy) % 4 == 0:
                s.px(x, yy, "B")
        if abs(x - 27.5) > 10:
            for k in range(0, 3):
                s.px(x, top + 9 + k - far * 3, "B" if (x + k) % 3 else ".")
    s.rect(22, 18, 33, 44, "b"); s.rect(29, 18, 33, 44, "B")   # body
    for y in range(20, 42, 3):
        s.rect(23, y, 28, y, "x")
    s.rect(22, 38, 33, 46, "w"); s.rect(29, 38, 33, 46, "W")   # tail
    s.disc(28, 12, 6, "w"); s.rect(24, 16, 31, 20, "w"); s.rect(30, 8, 33, 18, "W")   # the white head
    s.rect(32, 11, 36, 13, "e"); s.px(36, 14, "E"); s.rect(32, 13, 35, 13, "E")   # beak
    s.px(29, 10, "k"); s.rect(28, 9, 30, 9, "W")               # a stern brow
    s.rect(24, 47, 26, 55, "e"); s.rect(29, 47, 31, 55, "e"); s.px(26, 55, "E"); s.px(31, 55, "E")   # talons
    return s


def soda():
    """A giant soda cup monument (64 oz, with a straw)."""
    s = Sprite(30, 78)
    s.rect(18, 0, 19, 14, "r"); s.rect(14, 0, 19, 1, "r"); s.rect(19, 2, 19, 14, "R")   # the straw
    s.rect(2, 12, 27, 15, "w"); s.rect(2, 15, 27, 15, "c"); s.rect(22, 12, 27, 14, "W")   # lid
    for y in range(16, 66):
        inset = (y - 16) // 10
        s.rect(3 + inset, y, 26 - inset, y, "r" if (y // 6) % 2 else "w")
        s.rect(22 - inset, y, 26 - inset, y, "R" if (y // 6) % 2 else "W")
        s.px(6 + inset, y, "w" if (y // 6) % 2 else "w")      # the highlight
    s.rect(8, 30, 21, 44, "w"); text(s, 9, 32, "64", "r"); text(s, 11, 38, "OZ", "r")
    for y in range(17, 30, 4):
        s.px(10 + y % 7, y, "g")                               # condensation
    s.rect(4, 66, 25, 77, "c"); s.rect(2, 74, 27, 77, "W"); s.rect(22, 66, 25, 73, "C")
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A cobra-head streetlight."""
    s = Sprite(16, 40)
    s.rect(2, 4, 3, 39, "C"); s.rect(3, 4, 3, 39, "d"); s.rect(1, 36, 4, 39, "d"); s.rect(1, 36, 4, 36, "C")
    s.rect(3, 3, 10, 4, "C"); s.rect(3, 4, 10, 4, "d")
    s.rect(9, 2, 15, 4, "d"); s.rect(10, 2, 14, 2, "C"); s.rect(10, 5, 14, 5, "e"); s.rect(11, 5, 13, 5, "w")
    return s


def tree_crown(s, blobs, dark="f", mid="F", lit="l", seed=0):
    """A leafy crown from overlapping blobs: shade at the lower left, light
    on the upper right, ragged leafy edges."""
    for y in range(s.h):
        for x in range(s.w):
            best = None
            for cx, cy, r in blobs:
                dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
                d = dx * dx + dy * dy
                edge = 1 + (hsh(x, y, seed) - 0.5) * 0.35
                if d <= edge:
                    light = 0.6 * dx - 0.8 * dy
                    best = light if best is None else max(best, light)
            if best is None:
                continue
            k = lit if best > 0.45 else mid if best > -0.25 else dark
            if hsh(x, y, seed + 5) < 0.1:
                k = dark if k != dark else mid
            s.px(x, y, k)


def maple():
    """A big leafy street tree."""
    s = Sprite(30, 44)
    s.rect(13, 22, 16, 43, "b"); s.rect(15, 22, 16, 43, "B"); s.rect(12, 42, 17, 43, "b")
    s.px(12, 26, "b"); s.px(11, 25, "b"); s.px(17, 24, "b"); s.px(18, 23, "b")
    tree_crown(s, [(15, 13, 11), (7, 18, 7), (23, 17, 7.5), (15, 5, 6.5)], seed=1)
    for y in range(18, 26):
        for x in range(12, 18):
            if s.g[y][x] in "Ff" and hsh(x, y, 9) < 0.25:
                s.px(x, y, "b")                                # branches through the leaves
    return s


def cottonwood(w=34, h=48):
    """A cottonwood: a broad, open crown on a pale forked trunk."""
    def draw():
        s = Sprite(w, h)
        cx = w // 2
        s.rect(cx - 2, h // 2, cx + 1, h - 1, "C"); s.rect(cx, h // 2, cx + 1, h - 1, "d")
        for i in range(h // 5):
            s.px(cx - 3 - i // 2, h // 2 - i, "C"); s.px(cx + 2 + i // 2, h // 2 - i, "C")
        r = w / 4.2
        tree_crown(s, [(cx - r * 0.9, h * 0.32, r), (cx + r * 0.9, h * 0.3, r * 1.05), (cx, h * 0.18, r * 1.1),
                       (cx - r * 1.4, h * 0.44, r * 0.7), (cx + r * 1.4, h * 0.42, r * 0.75)], seed=w)
        return s
    return draw


def ponderosa(w=18, h=46):
    """A ponderosa pine: a tall orange-barked trunk, tufted tiers of needles."""
    def draw():
        s = Sprite(w, h)
        cx = w // 2
        s.rect(cx - 1, h // 3, cx, h - 1, "x"); s.rect(cx, h // 3, cx, h - 1, "b")
        for y in range(h // 3, h - 1, 3):
            s.px(cx - 1, y, "B")
        tiers = max(3, h // 9)
        for t in range(tiers):
            ty = 1 + t * (h * 0.62 / tiers)
            half = 2 + t * (w / 2 - 2) / max(1, tiers - 1)
            for y in range(int(ty), int(ty + h * 0.62 / tiers) + 2):
                frac = (y - ty) / (h * 0.62 / tiers + 1)
                hw = half * (0.4 + 0.6 * frac)
                for x in range(int(cx - hw), int(cx + hw) + 1):
                    k = "f" if x < cx else "F"
                    if y == int(ty) or hsh(x, y, w) < 0.12:
                        k = "F" if x >= cx else "f"
                    if x > cx + hw * 0.4 and frac < 0.5:
                        k = "l"
                    s.px(x, y, k)
        return s
    return draw


def flagpole_street(wave=0):
    """A flagpole, its big flag rippling (frames: the ripple moves along)."""
    def draw():
        s = Sprite(26, 56)
        s.rect(1, 2, 1, 55, "c"); s.rect(0, 52, 2, 55, "C"); s.px(1, 1, "e"); s.px(1, 0, "e")
        flag(s, 2, 3, 22, 12, wave)
        for x in range(2, 24):
            for y in range(s.h):
                if s.g[y][x] != ".":
                    if (x + wave * 3) % 9 in (5, 6) and s.g[y][x] in "rw":
                        for yy in range(y, y + 13):
                            if s.g[yy][x] == "r":
                                s.px(x, yy, "R")
                            elif s.g[yy][x] == "w":
                                s.px(x, yy, "W")
                    break
        return s
    return draw


FLAG_FRAMES, FLAG_MS = 4, 200


def hydrant():
    s = Sprite(7, 11)
    s.rect(2, 0, 4, 0, "e"); s.rect(1, 1, 5, 10, "e"); s.rect(0, 4, 6, 5, "e"); s.rect(4, 1, 5, 10, "E")
    s.rect(1, 2, 5, 2, "E"); s.px(3, 4, "E"); s.rect(0, 10, 6, 10, "E")
    return s


def mailbox():
    s = Sprite(10, 18)
    s.rect(1, 0, 8, 2, "H"); s.rect(0, 2, 9, 12, "H"); s.rect(7, 2, 9, 12, "U")
    s.rect(2, 4, 6, 5, "w"); s.rect(2, 7, 6, 7, "i")
    s.rect(1, 13, 2, 17, "U"); s.rect(7, 13, 8, 17, "U"); s.rect(1, 0, 4, 0, "G")
    return s


TUBE_FRAMES, TUBE_MS = 4, 170


def tube_man(frame=0):
    """An inflatable tube man, flailing (frames: the flail)."""
    s = Sprite(24, 44)
    s.rect(9, 38, 14, 43, "S"); s.rect(9, 38, 14, 38, "d")
    ph = frame * math.pi / 2
    for y in range(8, 38):
        x = 11 + int(round(math.sin(y / 5 + ph) * 2 * (38 - y) / 30))
        s.rect(x, y, x + 2, y, "r" if (y // 4) % 2 else "e")
        s.px(x + 2, y, "R" if (y // 4) % 2 else "E")
    hx = 11 + int(round(math.sin(8 / 5 + ph) * 2))
    s.disc(hx + 1.5, 5, 3.4, "r"); s.px(hx, 4, "w"); s.px(hx + 3, 4, "w"); s.rect(hx, 6, hx + 3, 6, "k")
    for i in range(9):                                         # arms, flung about
        a1 = math.sin(ph + i / 4) * 0.8
        s.px(hx - i, 14 - int(i * (0.9 + a1 * 0.4)), "r"); s.px(hx - i, 15 - int(i * (0.9 + a1 * 0.4)), "r")
        a2 = math.cos(ph + i / 4) * 0.8
        s.px(hx + 3 + i, 17 - int(i * (0.5 + a2 * 0.5)), "r"); s.px(hx + 3 + i, 18 - int(i * (0.5 + a2 * 0.5)), "r")
    return s


def cart():
    s = Sprite(14, 12)
    for y in range(0, 7):
        s.rect(1 + y // 3, y, 12, y, "c" if y % 2 else "C")
    for x in range(3, 12, 2):
        s.rect(x, 1, x, 6, "C")
    s.rect(0, 0, 1, 0, "r"); s.rect(3, 8, 12, 8, "C")
    s.px(4, 10, "n"); s.px(11, 10, "n"); s.rect(4, 9, 4, 9, "C"); s.rect(11, 9, 11, 9, "C")
    return s


def bench():
    s = Sprite(16, 9)
    s.rect(1, 0, 14, 1, "H"); s.rect(1, 1, 14, 1, "U"); s.rect(1, 4, 14, 5, "r"); s.rect(1, 5, 14, 5, "R")
    s.rect(2, 2, 2, 8, "S"); s.rect(13, 2, 13, 8, "S")
    return s


# --------------------------------------------------------------- the country
def billboard(words, field, ink, art=None):
    def draw():
        s = Sprite(52, 40)
        s.rect(8, 22, 9, 39, "b"); s.rect(42, 22, 43, 39, "b"); s.rect(9, 22, 9, 39, "B"); s.rect(43, 22, 43, 39, "B")
        for i in range(32):                                    # cross-bracing between the posts
            s.px(10 + i, 25 + int(abs((i % 16) - 8) * 0.8), "b")
        s.rect(0, 0, 51, 22, "w"); s.rect(1, 1, 50, 21, field)
        text(s, 26 - text_w(words) // 2, 14, words, ink)
        if art == "flag":
            flag(s, 14, 3, 24, 9, None)
        elif art == "burger":
            s.rect(17, 3, 34, 5, "e"); s.rect(19, 3, 26, 3, "w"); s.rect(15, 6, 36, 6, "F")
            s.rect(15, 7, 36, 9, "b"); s.rect(16, 10, 35, 11, "e")
        s.rect(0, 23, 51, 23, "S")
        for x in (12, 26, 40):                                 # the spotlights on their arms
            s.rect(x, 24, x, 25, "S"); s.rect(x - 1, 24, x + 1, 24, "d")
        return s
    return draw


PUMP_FRAMES, PUMP_MS = 6, 260


def derrick(frame=0):
    """An oil derrick: a lattice tower, a pump jack nodding beside it
    (frames: the walking beam rocks)."""
    s = Sprite(44, 56)
    for y in range(0, 56):
        half = 2 + y * 0.16
        s.px(int(10 - half), y, "S"); s.px(int(10 + half), y, "S")
        if y % 7 == 0:
            s.rect(int(10 - half), y, int(10 + half), y, "S")
        if y % 7 == 3:
            s.px(10, y, "S")
        if y % 14 < 7:                                         # the lattice's diagonals
            s.px(int(10 - half + (y % 7) * half / 3.5), y, "d")
    s.rect(7, 0, 13, 1, "S"); s.px(10, 0, "r")                  # the warning lamp in the crown
    s.rect(0, 54, 21, 55, "d")
    # The pump jack: samson post, walking beam, horsehead, crank, base.
    s.rect(28, 40, 29, 55, "S"); s.rect(26, 52, 31, 55, "S")
    a = math.sin(frame * 2 * math.pi / PUMP_FRAMES) * 0.28
    for i in range(-10, 11):
        x, y = 28.5 + i * math.cos(a), 39 - i * math.sin(a)
        s.rect(int(round(x)), int(round(y)), int(round(x)), int(round(y)) + 1, "S")
    hx, hy = 28.5 + 11 * math.cos(a), 39 - 11 * math.sin(a)
    s.rect(int(round(hx)), int(round(hy)) - 1, int(round(hx)) + 2, int(round(hy)) + 3, "e")   # the horsehead
    s.rect(int(round(hx)) + 1, int(round(hy)) + 4, int(round(hx)) + 1, 55, "d")              # the polished rod
    bx, by = 28.5 - 9 * math.cos(a), 39 + 9 * math.sin(a)
    s.rect(int(round(bx)) - 1, int(round(by)), int(round(bx)), 48, "S")                       # the pitman arm
    s.disc(19.5, 49.5, 3.2, "r"); s.disc(19.5, 49.5, 1.4, "S")                               # the crank weight
    s.rect(16, 53, 41, 55, "d"); s.rect(16, 53, 41, 53, "C")
    return s


WINDPUMP_FRAMES, WINDPUMP_MS = 6, 110


def windpump(frame=0, size=1.0):
    """A farm windpump: a lattice tower, a turning wheel of blades, a tail vane."""
    def draw():
        H = int(round(52 * size))
        W = int(round(30 * size))
        s = Sprite(W, H)
        cx, cy = W // 2, int(round(9 * size))
        r = 8.5 * size
        top = cy + 1
        for y in range(top, H):
            half = 1 + (y - top) * 0.16 * (1 / size if size < 1 else 1)
            s.px(int(cx - half), y, "C"); s.px(int(cx + half), y, "C")
            if (y - top) % 6 == 0:
                s.rect(int(cx - half), y, int(cx + half), y, "d")
        s.rect(cx, cy, cx + int(9 * size), cy, "d"); s.rect(cx + int(6 * size), cy - int(3 * size), cx + int(10 * size), cy + int(2 * size), "r")   # the tail vane
        turn = frame * (2 * math.pi / 18) / WINDPUMP_FRAMES * 3
        for y in range(s.h):
            for x in range(s.w):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                d = math.hypot(dx, dy)
                if d > r or d < 1.2:
                    continue
                ang = (math.atan2(dy, dx) - turn) % (2 * math.pi / 18)
                if d > r - 1.1:
                    s.px(x, y, "c")
                elif ang < 2 * math.pi / 18 * 0.55:
                    s.px(x, y, "W" if dx > 0 else "c")
        s.px(cx, cy, "S")
        return s
    return draw


def water_tower():
    s = Sprite(32, 60)
    s.rect(2, 8, 29, 26, "c"); s.rect(23, 8, 29, 26, "C"); s.gable(1, 30, 0, 8, "C", "d")
    s.rect(1, 8, 30, 8, "W")
    s.rect(2, 24, 29, 26, "C"); s.rect(1, 26, 30, 26, "d")
    flag(s, 8, 12, 16, 9, None)
    for x in (5, 26):
        s.rect(x, 27, x + 1, 59, "C")
    s.rect(12, 27, 13, 59, "C"); s.rect(18, 27, 19, 59, "C")
    for y in range(30, 58, 8):
        s.rect(5, y, 27, y, "C")
        for i in range(8):
            s.px(6 + i * 2 + (y // 8) % 2, y + 1 + i // 2, "d")
    s.rect(15, 27, 16, 59, "d")                                # the riser
    return s


def barn():
    """A red barn with a gambrel roof, the flag painted across its doors."""
    s = Sprite(48, 44)
    for y in range(0, 16):                                     # the gambrel: steep below, flatter above
        half = 10 + y * 1.6 if y < 7 else 21 + (y - 7) * 0.4
        s.rect(int(24 - half), y, int(23 + half), y, "S")
        s.rect(24, y, int(23 + half), y, "k")
        if y % 2:
            for x in range(int(24 - half), 24, 4):
                s.px(x, y, "d")
    s.rect(0, 15, 47, 15, "w")
    s.rect(2, 16, 45, 43, "r")
    for x in range(3, 45, 3):
        s.rect(x, 16, x, 43, "R")                              # board and batten
    s.rect(2, 16, 45, 17, "w")
    s.rect(14, 24, 33, 43, "w"); s.rect(15, 25, 32, 43, "R")
    flag(s, 15, 25, 18, 10, None)
    s.rect(15, 35, 32, 35, "w"); s.rect(23, 35, 24, 43, "w")
    for i in range(8):                                         # the doors' cross-bracing
        s.px(15 + i, 36 + i, "w"); s.px(32 - i, 36 + i, "w"); s.px(16 + i, 36 + i, "w"); s.px(31 - i, 36 + i, "w")
    s.rect(20, 5, 27, 12, "w"); s.rect(21, 6, 26, 11, "S"); s.rect(21, 8, 26, 8, "w"); s.rect(23, 6, 24, 11, "w")
    s.rect(4, 22, 9, 26, "w"); pane(s, 5, 23, 4, 3); s.rect(38, 22, 43, 26, "w"); pane(s, 39, 23, 4, 3)
    return s


def corn():
    s = Sprite(30, 26)
    for x in range(0, 30, 3):
        h = 18 + int(hsh(x, 3) * 5)
        s.rect(x + 1, 26 - h, x + 1, 25, "F")
        for y in range(26 - h + 2, 25, 4):
            s.px(x, y + 1, "F"); s.px(x - 1, y + 2, "f"); s.px(x + 2, y + 3, "F"); s.px(x + 3, y + 4, "l")
        s.rect(x + 1, 26 - h - 2, x + 1, 26 - h - 1, "e"); s.px(x, 26 - h - 1, "E"); s.px(x + 2, 26 - h - 2, "E")   # the tassel
        s.rect(x + 2, 26 - h + 7, x + 2, 26 - h + 9, "L"); s.px(x + 2, 26 - h + 6, "l")   # an ear
    return s


def longhorn():
    s = Sprite(26, 15)
    s.rect(2, 4, 18, 10, "b"); s.rect(6, 5, 10, 8, "W"); s.rect(13, 6, 15, 7, "W")
    s.rect(2, 10, 18, 10, "B"); s.rect(2, 4, 18, 4, "x")
    s.rect(18, 3, 22, 8, "b"); s.rect(21, 6, 23, 8, "q"); s.px(23, 7, "B")
    s.rect(14, 1, 26, 1, "W"); s.px(14, 0, "W"); s.px(25, 0, "W"); s.rect(19, 2, 21, 2, "W")   # the horns
    s.px(19, 4, "n")
    for x in (3, 6, 14, 17):
        s.rect(x, 11, x, 14, "b"); s.px(x, 14, "B")
    s.rect(1, 4, 1, 9, "b"); s.px(0, 9, "B")
    return s


def cactus():
    """A saguaro: ribbed arms, lit on the right."""
    s = Sprite(16, 30)
    s.rect(6, 2, 9, 29, "F"); s.rect(7, 1, 8, 1, "F")
    s.rect(1, 9, 3, 18, "F"); s.rect(1, 18, 6, 20, "F"); s.rect(2, 8, 2, 8, "F")
    s.rect(12, 5, 14, 14, "F"); s.rect(9, 14, 14, 16, "F"); s.px(13, 4, "F")
    for x, y0, y1 in ((7, 2, 29), (2, 9, 18), (13, 5, 14)):
        s.rect(x, y0, x, y1, "f")                              # ribs
    s.rect(9, 3, 9, 28, "l"); s.rect(14, 6, 14, 13, "l"); s.rect(3, 10, 3, 17, "l")
    s.px(7, 1, "p"); s.px(13, 4, "w")                          # a flower
    return s


def road_sign():
    """An interstate shield: red top, blue below, a number."""
    s = Sprite(20, 32)
    s.rect(9, 18, 10, 31, "C"); s.rect(10, 18, 10, 31, "d")
    s.rect(1, 0, 18, 4, "r"); s.rect(1, 5, 18, 14, "H")
    for y in range(15, 19):
        s.rect(1 + (y - 14) * 2, y, 18 - (y - 14) * 2, y, "H")
    s.px(1, 0, "."); s.px(18, 0, ".")
    text(s, 4, 7, "76", "w")
    return s


def power_pole():
    s = Sprite(15, 44)
    s.rect(7, 0, 8, 43, "b"); s.rect(8, 0, 8, 43, "B")
    s.rect(0, 3, 14, 4, "B"); s.rect(0, 3, 14, 3, "b")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "w")
    s.rect(10, 8, 12, 13, "C"); s.rect(12, 8, 12, 13, "d")    # a transformer
    return s


# ----------------------------------------------------------------- parked
def wheel(s, cx, cy, r, hub="C", rim="n"):
    s.disc(cx + 0.5, cy + 0.5, r, rim); s.disc(cx + 0.5, cy + 0.5, r * 0.45, hub); s.px(cx, cy, "S")


def pickup(body, shade):
    """A lifted pickup: huge tyres, a light bar, a flag in the bed."""
    def draw():
        s = Sprite(40, 20)
        s.rect(1, 7, 38, 13, body); s.rect(1, 12, 38, 13, shade)
        s.rect(1, 7, 38, 7, "w" if body != "w" else "W")
        s.rect(18, 1, 30, 6, body); pane(s, 19, 2, 5, 4); pane(s, 26, 2, 4, 4)
        s.rect(19, 0, 29, 0, "e")
        s.rect(1, 6, 16, 6, shade)
        s.rect(5, 0, 5, 6, "c"); flag(s, 6, 0, 7, 4, None)
        s.rect(37, 8, 38, 9, "e"); s.rect(1, 8, 1, 9, "r")
        s.rect(34, 10, 39, 11, "c")                            # the bull bar
        s.rect(24, 8, 25, 8, shade)
        for cx in (8, 31):
            wheel(s, cx, 15, 4.4)
            s.rect(cx - 5, 10, cx + 5, 10, "S")                # the arches
        return s
    return draw


def limo(body, shade):
    """A stretch limousine: the longest thing on the street."""
    def draw():
        s = Sprite(58, 13)
        s.rect(1, 5, 56, 10, body); s.rect(1, 9, 56, 10, shade)
        s.rect(10, 1, 44, 4, body); s.px(9, 4, body); s.px(45, 4, body)
        for x in (11, 19, 27, 35):
            s.rect(x, 2, x + 6, 4, "S"); s.px(x, 2, "d")      # tinted glass
        pane(s, 40, 2, 5, 3)
        s.rect(1, 7, 56, 7, "c")
        s.px(56, 6, "e"); s.px(1, 6, "r")
        s.rect(26, 0, 27, 0, "c")                              # a flag mount
        for cx in (8, 49):
            wheel(s, cx, 10, 2.7, "c")
        return s
    return draw


def cruiser(body, shade):
    """A fifties land yacht: tail fins, a wrap-round screen, whitewalls,
    chrome from end to end."""
    def draw():
        s = Sprite(42, 13)
        s.rect(1, 5, 40, 10, body); s.rect(1, 9, 40, 10, shade)
        s.rect(1, 2, 4, 4, body); s.px(1, 1, body); s.px(2, 3, "r")   # the fin, its lamp
        s.rect(13, 1, 26, 4, "w"); s.px(12, 4, "w"); s.px(27, 4, "w")
        pane(s, 14, 2, 5, 3); pane(s, 20, 2, 6, 3)
        s.rect(1, 7, 40, 7, "c"); s.rect(38, 5, 40, 9, "c"); s.rect(30, 6, 36, 6, "w")
        s.px(40, 6, "e")
        for cx in (9, 32):
            s.disc(cx + 0.5, 10.5, 2.8, "n"); s.disc(cx + 0.5, 10.5, 1.5, "w"); s.px(cx, 10, "c")
        return s
    return draw


def muscle_car(body, stripe):
    def draw():
        s = Sprite(36, 13)
        s.rect(1, 5, 34, 10, body); s.rect(1, 10, 34, 10, "S")
        for i, y in enumerate(range(1, 5)):
            s.rect(12 - i, y, 22 + i, y, body)
        pane(s, 12, 2, 5, 3); pane(s, 18, 2, 5, 3)
        s.rect(1, 6, 34, 6, stripe); s.rect(1, 8, 34, 8, stripe)
        s.rect(26, 4, 29, 4, "S")                              # the hood scoop
        s.px(34, 6, "e"); s.rect(0, 4, 2, 4, "S")              # spoiler
        for cx in (7, 28):
            wheel(s, cx, 10, 2.8, "c")
        return s
    return draw


def suv(body, shade):
    def draw():
        s = Sprite(38, 17)
        s.rect(1, 3, 36, 12, body); s.rect(1, 11, 36, 12, shade)
        s.rect(3, 0, 29, 3, body); s.rect(4, 0, 28, 0, "C")    # the roof rack
        for x in (4, 12, 20):
            pane(s, x, 1, 7, 4)
        s.rect(1, 8, 36, 8, "c"); s.px(36, 6, "e"); s.px(1, 6, "r")
        for cx in (8, 29):
            wheel(s, cx, 13, 3.4)
        return s
    return draw


def rv():
    s = Sprite(58, 22)
    s.rect(1, 2, 52, 17, "W"); s.rect(53, 8, 56, 17, "W"); pane(s, 52, 6, 5, 4)
    s.rect(1, 2, 52, 2, "w")
    s.rect(1, 10, 56, 11, "o"); s.rect(1, 12, 56, 12, "b")
    for x in (6, 20, 34):
        win(s, x, 4, 8, 4, "w", None, False)
    s.rect(44, 4, 48, 15, "c"); s.rect(47, 9, 47, 9, "d")
    flag(s, 26, 13, 10, 4, None)
    s.rect(4, 0, 12, 1, "c")                                   # the roof air
    for cx in (10, 46):
        wheel(s, cx, 18, 3.4)
    return s


# --------------------------------------- far off, on the plain and the ridge
def far_water_tower():
    s = Sprite(16, 30)
    s.rect(1, 3, 14, 12, "c"); s.rect(11, 3, 14, 12, "C"); s.gable(0, 15, 0, 3, "C")
    flag(s, 4, 5, 8, 5, None)
    for x in (2, 7, 12):
        s.rect(x, 13, x, 29, "C")
    return s


def far_silos():
    s = Sprite(26, 34)
    for x0, h in ((0, 30), (9, 34), (18, 26)):
        s.rect(x0 + 1, 34 - h + 3, x0 + 7, 33, "c"); s.rect(x0 + 6, 34 - h + 3, x0 + 7, 33, "C")
        s.disc(x0 + 4.5, 34 - h + 4, 3.5, "W")
    s.rect(10, 6, 16, 9, "r"); s.rect(10, 6, 12, 7, "H")
    return s


def far_rig():
    s = Sprite(16, 36)
    for y in range(36):
        half = 1 + y * 0.15
        s.px(int(8 - half), y, "S"); s.px(int(8 + half), y, "S")
        if y % 6 == 0:
            s.rect(int(8 - half), y, int(8 + half), y, "S")
    s.px(8, 0, "r")
    return s


def far_giant_flag(wave=0):
    def draw():
        s = Sprite(38, 64)
        s.rect(1, 0, 1, 63, "c"); s.px(1, 0, "e")
        flag(s, 2, 1, 34, 18, wave)
        return s
    return draw


def far_barn():
    s = Sprite(20, 16)
    for y in range(0, 7):
        half = 4 + y * 1.1 if y < 4 else 8.4 + (y - 4) * 0.4
        s.rect(int(10 - half), y, int(9 + half), y, "S")
    s.rect(1, 7, 18, 15, "r"); s.rect(13, 7, 18, 15, "R"); s.rect(7, 10, 12, 15, "w"); s.rect(8, 11, 11, 15, "R")
    return s


def drive_in():
    s = Sprite(40, 30)
    s.rect(0, 0, 39, 20, "W"); s.rect(2, 2, 37, 18, "g")
    s.rect(10, 6, 29, 14, "S"); s.rect(14, 8, 25, 12, "r")      # a monster truck on the screen
    s.disc(13, 14, 2.5, "k"); s.disc(26, 14, 2.5, "k")
    s.rect(6, 21, 7, 29, "C"); s.rect(32, 21, 33, 29, "C")
    return s


def cloud(w, h, blobs):
    """A fair-weather cumulus: round heads lit from the upper right, shade
    on their lower left, a flat sky-blue base."""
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
                    c = "i" if y == h - 1 else "g"
                s.px(x, y, c)
        return s
    return make


def blimp():
    """A blimp wrapped in the flag, trailing a banner."""
    s = Sprite(64, 16)
    for y in range(0, 13):
        half = 22 * math.sqrt(max(0, 1 - ((y - 6) / 6.5) ** 2))
        for x in range(int(40 - half), int(40 + half)):
            s.px(x, y, "r" if (y // 2) % 2 == 0 else "w")
            if y >= 9 and x > 40 - half + 2:
                s.px(x, y, "R" if (y // 2) % 2 == 0 else "W")
    for y in range(0, 7):
        half = 22 * math.sqrt(max(0, 1 - ((y - 6) / 6.5) ** 2))
        for x in range(int(40 - half), min(42, int(40 + half))):
            if x < 34:
                s.px(x, y, "H" if (x + y) % 3 else "w")
    s.rect(36, 13, 44, 15, "C"); pane(s, 38, 14, 5, 1)
    s.rect(18, 1, 21, 3, "H"); s.rect(18, 9, 21, 11, "R")      # fins
    s.rect(0, 4, 13, 9, "w"); text(s, 1, 5, "USA!", "r")
    s.rect(14, 6, 17, 6, "S")
    return s


def eagle(pose):
    """A bald eagle in profile, flying right: wings level (gliding), up or
    down - eagle, eagle_f1, eagle_f2, which js/scene.js flaps now and then."""
    s = Sprite(30, 16)
    def wing(up, rows, lead, trail):
        """The near wing from the shoulder (x 10..18, row 7), `rows` long,
        up or down, its leading and trailing edges swept back by `lead`
        and `trail` px a row; dark primaries at the tip."""
        for i in range(rows + 1):
            y = 7 - i if up else 7 + i
            x0, x1 = round(10 - i * trail), round(18 - i * lead)
            s.rect(x0, y, max(x0, x1), y, "B" if i >= rows - 1 else "b")
    s.rect(7, 7, 20, 9, "b"); s.rect(9, 10, 18, 10, "B")      # the body
    s.rect(1, 7, 6, 9, "w"); s.px(0, 8, "W")                   # the white tail, fanned
    s.rect(20, 5, 24, 8, "w"); s.px(22, 6, "k")                # the white head
    s.rect(25, 6, 26, 7, "y"); s.px(26, 8, "Y")                # the hooked beak
    s.rect(13, 11, 14, 11, "y")                                # talons tucked
    if pose == 0:
        wing(True, 4, 1.0, 1.6)                                # gliding: spread, swept back
    elif pose == 1:
        s.rect(12, 5, 16, 6, "B")                              # the far wing behind
        wing(True, 7, 1.0, 0.6)                                # the downstroke to come
    else:
        wing(False, 7, 1.1, 0.5)
    return s


SKY = {
    "cloud1": cloud(38, 16, [(9, 11, 8, 5), (17, 7, 8, 6), (26, 6, 8, 6), (32, 10, 6, 5), (19, 12, 12, 4)]),
    "cloud2": cloud(26, 12, [(7, 8, 6, 4), (13, 5, 7, 5), (20, 7, 5, 4), (13, 9, 10, 3)]),
    "cloud3": cloud(58, 20, [(9, 14, 8, 5), (18, 10, 9, 7), (29, 6, 10, 6), (40, 9, 9, 7),
                             (50, 14, 7, 5), (29, 15, 21, 4)]),
    "cloud4": cloud(46, 16, [(8, 11, 7, 5), (17, 7, 9, 6), (28, 8, 9, 6), (38, 11, 7, 5), (23, 12, 17, 4)]),
    "blimp": blimp,
    "eagle": lambda: eagle(0),
    "eagle_f1": lambda: eagle(1),
    "eagle_f2": lambda: eagle(2),
}

AMB = {"wheels": WHEELS,
       "headlamp": HEADLAMP}          # after dark its beam lights the road (js/scene.js beamArt)
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}
WIRES = {"wires": [[-6, 2], [6, 2]]}

SPRITES = {
    # Cities.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "tower_flag": (skyscraper(40, 120, "G", "H", 20), 2, "city"),
    "tower_blue": (skyscraper(34, 100, "i", "G", None, "deco"), 2, "city"),
    "tower_dark": (skyscraper(30, 84, "H", "U", 18), 2, "city"),
    "bank": (bank, 1, "city"),
    "capitol": (capitol, 1, "city", {"grand": True, "once": True}),
    "mega_mall": (mega_mall, 1, "city"),
    "stadium": (stadium, 1, "city", {"grand": True, "once": True}),
    "eagle_statue": (eagle_statue, 1, "city", {"grand": True, "once": True}),
    "soda": (soda, 1, "city", {"once": True}),
    # Small towns.
    "clinic": (urgent_care, 0, "town", {"door": 49}),
    "house_ranch": (ranch_house("w", "W", "S", "d"), 3, "town", {"door": 18}),
    "house_ranch_blue": (ranch_house("g", "i", "b", "B"), 2, "town", {"door": 18}),
    "house_colonial": (colonial, 2, "town", {"door": 25}),
    "house_trailer": (trailer, 2, "town", {"door": 22}),
    "diner": (diner, 2, "town"),
    "burger_joint": (burger_joint, 2, "town"),
    "gas_station": (gas_station, 2, "town"),
    "church": (church, 1, "town"),
    # The open road.
    "billboard_freedom": (billboard("FREEDOM", "H", "w", "flag"), 2, "country"),
    "billboard_burgers": (billboard("BURGERS 1.99", "e", "r", "burger"), 2, "country"),
    # The pump jack nods: derrick_f1.. are its other frames (js/scene.js put).
    "derrick": (derrick, 2, "country", {"frames": PUMP_FRAMES, "frame_ms": PUMP_MS}),
    "windpump": (windpump(0), 2, "country", {"frames": WINDPUMP_FRAMES, "frame_ms": WINDPUMP_MS}),
    "water_tower": (water_tower, 1, "country"),
    "barn": (barn, 2, "country"),
    "corn": (corn, 3, "country"),
    "longhorn": (longhorn, 2, "country"),
    "cactus": (cactus, 2, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", WIRES),
    "cottonwood": (cottonwood(34, 48), 1, "country"),
    "cottonwood_small": (cottonwood(24, 34), 0, "country"),
    "ponderosa": (ponderosa(18, 46), 1, "country"),
    "ponderosa_small": (ponderosa(14, 32), 0, "country"),
    # Street things.
    "maple": (maple, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "flagpole": (flagpole_street(0), 3, "street", {"frames": FLAG_FRAMES, "frame_ms": FLAG_MS}),
    "hydrant": (hydrant, 2, "street"),
    "mailbox": (mailbox, 2, "street"),
    "tube_man": (tube_man, 1, "street", {"frames": TUBE_FRAMES, "frame_ms": TUBE_MS}),
    "cart": (cart, 1, "street"),
    "bench": (bench, 1, "street"),
    # Far off, on the plain and the wooded ridge (no outline: they are distant).
    "far_water_tower": (far_water_tower, 3, "far", {"outline": False}),
    "far_silos": (far_silos, 3, "far", {"outline": False}),
    "far_barn": (far_barn, 2, "far", {"outline": False}),
    "far_windpump": (windpump(0, 0.55), 2, "far", {"outline": False, "frames": WINDPUMP_FRAMES, "frame_ms": WINDPUMP_MS}),
    "far_rig": (far_rig, 2, "far", {"outline": False}),
    "far_giant_flag": (far_giant_flag(0), 1, "far", {"outline": False, "frames": FLAG_FRAMES, "frame_ms": FLAG_MS * 2}),
    "drive_in": (drive_in, 1, "far", {"outline": False}),
    # Parked.
    "car_pickup": (pickup("r", "R"), 3, "parked"),
    "car_pickup_black": (pickup("S", "k"), 2, "parked"),
    "car_muscle": (muscle_car("H", "w"), 2, "parked"),
    "car_muscle_red": (muscle_car("r", "w"), 1, "parked"),
    "car_suv": (suv("w", "c"), 2, "parked"),
    "car_rv": (rv, 1, "parked"),
    "car_limo": (limo("S", "k"), 1, "parked"),
    "car_limo_white": (limo("w", "W"), 1, "parked"),
    "car_cruiser": (cruiser("p", "r"), 1, "parked"),
    "car_cruiser_blue": (cruiser("i", "G"), 1, "parked"),
    # Vehicles.
    "ambulance": (lambda: ambulance(None), 0, "vehicle", dict(AMB, frame="parked")),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", dict(AMB, frame="flash")),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", dict(AMB, frame="flash")),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", dict(HELI, frame="heli_parked")),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: rotor(72, "r"), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: rotor(48, "r"), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: rotor(18, "r"), 0, "rotor", {"outline": False}),
    "tail_rotor1": (lambda: tail_rotor(0), 0, "rotor", {"outline": False}),
    "tail_rotor2": (lambda: tail_rotor(1), 0, "rotor", {"outline": False}),
    "wheel1": (lambda: tank_wheel(0), 0, "wheel"),
    "wheel2": (lambda: tank_wheel(1), 0, "wheel"),
    # Rescues.
    "medic1": (lambda: medic(0), 0, "rescue"),
    "medic2": (lambda: medic(1), 0, "rescue"),
    "stretcher": (lambda: stretcher(False), 0, "rescue"),
    "stretcher_patient": (lambda: stretcher(True), 0, "rescue"),
    "rear_door": (rear_door, 0, "rescue"),
    "wreck": (wreck, 0, "rescue"),
    "fx_heart": (lambda: heart("full"), 0, "fx"),
    "fx_heart_half": (lambda: heart("half"), 0, "fx"),
    "fx_heart_broken": (lambda: heart("broken"), 0, "fx"),
    "fx_sparkle": (lambda: sparkle(True), 0, "fx"),
    "fx_sparkle_small": (lambda: sparkle(False), 0, "fx"),
    "fx_cross": (cross, 0, "fx"),
}

# The turning ones' other frames (js/scene.js put; far ones: spinners()).
SPRITES.update({"derrick_f%d" % f: ((lambda f=f: derrick(f)), 0, "country") for f in range(1, PUMP_FRAMES)})
SPRITES.update({"windpump_f%d" % f: (windpump(f), 0, "country") for f in range(1, WINDPUMP_FRAMES)})
SPRITES.update({"far_windpump_f%d" % f: (windpump(f, 0.55), 0, "far", {"outline": False}) for f in range(1, WINDPUMP_FRAMES)})
SPRITES.update({"flagpole_f%d" % f: (flagpole_street(f), 0, "street") for f in range(1, FLAG_FRAMES)})
SPRITES.update({"far_giant_flag_f%d" % f: (far_giant_flag(f), 0, "far", {"outline": False}) for f in range(1, FLAG_FRAMES)})
SPRITES.update({"tube_man_f%d" % f: ((lambda f=f: tube_man(f)), 0, "street") for f in range(1, TUBE_FRAMES)})

# Crashes of its own cars (tools/scenery.py crashed()), beside the shared `wreck`.
SPRITES.update(wrecks_of({"pickup": pickup("r", "R"), "muscle": muscle_car("H", "w"), "suv": suv("w", "c"),
                          "cruiser": cruiser("p", "r"), "limo": limo("S", "k")},
                         flips=("pickup", "muscle")))


# ------------------------------------------------------------ day and night
# As in tools/seattle.py and tools/medieval.py: the light follows the
# player's clock (js/scene.js clockPhase). Day is LOOK; late afternoon,
# sunset, dusk and night recolour the whole scene through a palette map
# and have their own look; `lights` phases keep each sprite's lit pixels
# (`lights()` below): windows, neon, signs, the canopy, the capitol's
# floodlit dome, the stadium's lights, billboards, the tank's headlamps.
INK, NAVY, FBLUE = "#1b1b22", "#22224a", "#3c3b6e"
SKY_B, GLASS, HAZE = "#4a8ad8", "#7ab4ec", "#b8dcf8"
WHITE, OFF, CON, CON2, CON3, ASPH = "#ffffff", "#e8e6e0", "#c8c8c8", "#9a9a9a", "#6a6a6a", "#3e3e3e"
LAWN, GREEN, LIME, SAND = "#2e7a3a", "#4cae4c", "#8ac85a", "#e8c890"
BRN_D, BRN, ROCK, ROCK_D = "#4a2c18", "#7a4a2a", "#d86a3a", "#a04a2a"
GOLD, GOLD_D, RED, RED_D, ORANGE = "#f2c230", "#c08a20", "#b22234", "#7a1420", "#f08a2a"
OLIVE, OLIVE_D, SKIN, PINK, CYAN, OCEAN, OCEAN_D = "#5a6a32", "#3c4622", "#f0b890", "#ff5aa0", "#3ad0e0", "#2a6ab0", "#1a3a70"

GOLDEN_MAP = ramp_map([                  # low sun: whites warm to sand, glass catches the orange sky
    (WHITE, SAND), (OFF, SAND), (HAZE, SAND), (GLASS, ORANGE), (LIME, GOLD),
])
DUSK_MAP = ramp_map([                    # the blue hour: all a step darker
    (WHITE, CON), (OFF, CON), (CON, CON2), (CON2, CON3), (CON3, ASPH), (ASPH, INK),
    (HAZE, GLASS), (GLASS, SKY_B), (SKY_B, OCEAN), (OCEAN, OCEAN_D), (OCEAN_D, NAVY), (FBLUE, NAVY), (NAVY, INK),
    (LIME, GREEN), (GREEN, LAWN), (LAWN, OLIVE_D), (OLIVE, OLIVE_D), (OLIVE_D, INK),
    (SAND, GOLD_D), (GOLD, GOLD_D), (GOLD_D, BRN), (ORANGE, ROCK), (ROCK, ROCK_D), (ROCK_D, BRN), (BRN, BRN_D), (BRN_D, INK),
    (RED, RED_D), (RED_D, BRN_D), (SKIN, ROCK), (PINK, RED), (CYAN, OCEAN),
])
NIGHT_MAP = ramp_map([                   # moonlight: whites a mid grey, the rest near black
    (WHITE, CON2), (OFF, CON3), (CON, CON3), (CON2, ASPH), (CON3, ASPH), (ASPH, INK),
    (HAZE, OCEAN), (GLASS, OCEAN_D), (SKY_B, OCEAN_D), (OCEAN, NAVY), (OCEAN_D, NAVY), (FBLUE, NAVY), (NAVY, INK),
    (LIME, LAWN), (GREEN, OLIVE_D), (LAWN, OLIVE_D), (OLIVE, OLIVE_D), (OLIVE_D, INK),
    (SAND, BRN), (GOLD, GOLD_D), (GOLD_D, BRN), (ORANGE, ROCK_D), (ROCK, ROCK_D), (ROCK_D, BRN_D), (BRN, BRN_D), (BRN_D, INK),
    (RED, RED_D), (RED_D, BRN_D), (SKIN, BRN), (PINK, RED_D), (CYAN, OCEAN),
])
# Headlamps (js/scene.js beamArt): each colour a step brighter.
LIGHT_MAP = ramp_map([
    (INK, ASPH), (ASPH, CON3), (CON3, CON2), (CON2, CON), (CON, OFF), (OFF, WHITE),
    (NAVY, FBLUE), (FBLUE, SKY_B), (OCEAN_D, OCEAN), (OCEAN, SKY_B), (SKY_B, GLASS), (GLASS, HAZE), (HAZE, WHITE),
    (OLIVE_D, OLIVE), (OLIVE, LAWN), (LAWN, GREEN), (GREEN, LIME), (LIME, SAND),
    (BRN_D, BRN), (BRN, ROCK_D), (ROCK_D, ROCK), (ROCK, ORANGE), (ORANGE, GOLD), (GOLD, SAND), (GOLD_D, GOLD), (SAND, OFF),
    (RED_D, RED), (RED, ROCK), (SKIN, SAND), (PINK, SKIN), (CYAN, HAZE),
])
DUSK_CLOUDS = ramp_map([(WHITE, CON2), (OFF, CON3), (HAZE, RED_D), (GLASS, FBLUE), (RED, RED_D)])   # the afterglow under them
MOON_CLOUDS = ramp_map([(WHITE, CON3), (OFF, ASPH), (HAZE, ASPH), (GLASS, NAVY)])                  # clouds by moonlight


def _mesa(lit, shade, dark, band, band_sh, cap, cap_sh, talus, talus_sh, foot):
    """The red-rock country recoloured: walls, pale bands, caprock, talus, floor."""
    return {"rock": lit, "rock_shade": shade, "rock_dark": dark, "tip": band, "tip_shade": band_sh,
            "snow": cap, "snow_shade": cap_sh, "ground": talus, "ground_shade": talus_sh, "foot": foot}


def _haze(c1, c2):
    """The far mesas faded into the cloud: every colour one of two greys."""
    return dict(_mesa(c1, c2, c2, c1, c2, c1, c2, c1, c2, c1), tree=c2, tree_lit=c1)


def _fields(pasture, pasture_sh, wheat, wheat_sh, hay, hay_sh, plough, plough_sh, hedge, hedge_lit, foot, fill=None):
    """The plain recoloured: each crop lit and shaded, shelterbelts, the
    colour below its base, the haze."""
    return {"ground": pasture, "ground_shade": pasture_sh, "tip": wheat, "tip_shade": wheat_sh, "snow": hay,
            "snow_shade": hay_sh, "rock": plough, "rock_shade": plough_sh, "rock_dark": plough_sh,
            "tree": hedge, "tree_lit": hedge_lit, "foot": foot, "fill": fill or foot}


def _dim(a, b, foot):
    """The plain faded into the dark: fields one tone, shelterbelts another."""
    return _fields(a, a, a, a, a, a, a, a, b, a, foot, a)


PHASES = {   # `up`: the phase holds while the sun has at most this many hours left up (< 0: down)
    "late": {"up": 2.0, "map": {}, "lights": False, "look": recolour(LOOK, {}, {
        "sky": [FBLUE, SKY_B, GLASS, SAND, GOLD],
        "sun": {"colours": [WHITE, GOLD], "halo": SAND, "slices": False, "share": 0.06, "r": [9, 17]},
        "ranges": [{"rock": GOLD, "tip": SAND, "foot": SAND}, {"rock": ORANGE, "tip": GOLD}, {}, {}],
        "glints": [SAND, GOLD, HAZE],
    })},
    "golden": {"up": 0.9, "map": GOLDEN_MAP, "lights": False, "look": recolour(LOOK, GOLDEN_MAP, {
        "sky": [NAVY, FBLUE, PINK, ORANGE, GOLD],              # purple mountains' majesty, a sky on fire
        "sun": {"colours": [SAND, ORANGE], "halo": GOLD, "slices": False, "share": 0.07, "r": [10, 18]},
        "ranges": [_mesa(PINK, FBLUE, RED_D, SKIN, FBLUE, SAND, PINK, PINK, FBLUE, GOLD),
                   _mesa(ORANGE, ROCK_D, BRN, GOLD, ROCK, SAND, ROCK, GOLD, ROCK_D, SAND),
                   _fields(GREEN, LAWN, GOLD, GOLD_D, SAND, GOLD_D, BRN, BRN_D, LAWN, GREEN, LAWN, SAND), {}],
        "glints": [GOLD, ORANGE, SAND],
    })},
    "dusk": {"up": -0.1, "map": DUSK_MAP, "sky_map": DUSK_CLOUDS, "lights": True, "look": recolour(LOOK, DUSK_MAP, {
        "sky": [INK, NAVY, FBLUE, RED_D, ROCK_D],
        "sun": {"hidden": True, "colours": [ORANGE, ORANGE], "share": 0.05, "r": [8, 14]},
        "stars": [HAZE], "star_count": 10, "sky_hide": ["eagle"],
        "light": LIGHT_MAP,
        "ranges": [_mesa(FBLUE, NAVY, INK, FBLUE, NAVY, SKIN, FBLUE, FBLUE, NAVY, BRN), {}, {}, {}],
        "glints": [PINK, GOLD, GLASS],
    })},
    "night": {"up": -0.75, "map": NIGHT_MAP, "sky_map": MOON_CLOUDS, "lights": True, "look": recolour(LOOK, NIGHT_MAP, {
        "sky": [INK, INK, NAVY, FBLUE], "sky_hide": ["eagle", "blimp"],
        "sun": {"moon": True, "colours": [WHITE, CON], "slices": False, "share": 0.03, "r": [5, 9]},
        "stars": [HAZE, WHITE, GOLD], "star_count": 70,
        "meteor": [WHITE, HAZE, GLASS],                        # a shooting star: head, trail, tail
        "light": LIGHT_MAP,
        "ranges": [_mesa(NAVY, INK, INK, NAVY, INK, OCEAN_D, NAVY, NAVY, INK, BRN_D),
                   _mesa(ROCK_D, BRN_D, INK, BRN, BRN_D, BRN, BRN_D, BRN, BRN_D, BRN_D),
                   _fields(OLIVE_D, OLIVE_D, BRN_D, BRN_D, OLIVE_D, OLIVE_D, BRN_D, BRN_D, INK, OLIVE_D, INK, NAVY), {}],
        "glints": [OCEAN, GOLD, GLASS],                        # the town's lights in the sea
    })},
}


# ------------------------------------------------------------------ weather
# Desert weather (js/scene.js weatherAt): every WEATHER_MIN minutes the
# weather may step between clear and a dust storm, by day and at night;
# late afternoon, sunset and dusk stay clear. In a dust storm the sky goes
# orange-brown, the sun a pale disc, the far buttes all but vanish, the
# headlamps come on and dust streams past on the rain canvas (`rain` with
# `dust`: short dashes blown sideways, bobbing by `wave` art px).
WEATHER_MIN = 5
WEATHER_ODDS = [["clear", 0.78], ["dusty", 0.22]]

DUST_MAP = ramp_map([(WHITE, OFF), (HAZE, SAND), (GLASS, SAND), (SKY_B, GOLD_D), (LIME, SAND),
                     (GREEN, OLIVE), (LAWN, OLIVE)])                    # everything under a film of dust
DUST_CLOUDS = ramp_map([(WHITE, SAND), (OFF, GOLD), (HAZE, ORANGE), (GLASS, ROCK)])
NIGHT_DUST_CLOUDS = ramp_map([(WHITE, BRN), (OFF, BRN), (HAZE, BRN_D), (GLASS, BRN_D)])

_NIGHT = PHASES["night"]["look"]
DUST = {"dust": {"wave": 1.5}, "drops": 340, "colours": [SAND, ORANGE, GOLD_D], "len": 3, "speed": 25,
        "slant": 14, "splashes": 0}
NIGHT_DUST = dict(DUST, colours=[BRN, BRN_D, ROCK_D])
WEATHER = {
    "dusty": {
        "day": {"map": DUST_MAP, "sky_map": DUST_CLOUDS, "lights": False, "look": look_over(recolour(LOOK, DUST_MAP, {}), {
            "sky": [BRN, ROCK_D, ROCK, ORANGE, SAND], "star_count": 0, "overcast": 0,
            "sun": {"colours": [OFF, SAND], "halo": SAND, "slices": False, "share": 0.045, "r": [7, 12]},
            "sky_hide": ["eagle", "blimp"], "light": LIGHT_MAP,
            "ranges": [_haze(SAND, ORANGE), _mesa(ROCK, ROCK_D, BRN, ORANGE, ROCK, SAND, ORANGE, SAND, ORANGE, SAND),
                       {"fill": SAND, "haze": 0.7}, {"fill": SAND, "haze": 0.35, "haze_rows": 8}],
            "sea": [OCEAN, OCEAN_D, NAVY], "glints": [SAND, GOLD, ORANGE], "rain": DUST})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_DUST_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, BRN_D, BRN], "sun": {"hidden": True, "colours": [WHITE, WHITE], "share": 0.03, "r": [5, 9]},
            "star_count": 0, "overcast": 0, "sky_hide": ["eagle", "blimp"],
            "ranges": [_haze(BRN_D, INK), _mesa(BRN_D, INK, INK, BRN_D, INK, BRN, BRN_D, BRN, INK, BRN_D),
                       _dim(BRN_D, INK, INK), {}], "rain": NIGHT_DUST})},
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

    def box(x0, y0, x1, y1, keys=None):
        where(lambda x, y, k: x0 <= x <= x1 and y0 <= y <= y1 and (keys is None or k in keys))

    def chance(i, share):
        return ((name_seed(re.sub(r"_f\d+$", "", name)) + i * 17) * 2654435761 + 12345) % 4294967296 / 4294967296 < share

    bars = getattr(s, "bars", set())

    def wins(share):
        """The panes (recorded by pane()): some lit, warm, a brighter sill row."""
        for i, (x0, y0, w, h) in enumerate(getattr(s, "wins", [])):
            if chance(i, share):
                for y in range(y0, y0 + h):
                    for x in range(x0, x0 + w):
                        if 0 <= y < H and 0 <= x < W and g[y][x] in "gGiwWlF" and (x, y) not in bars:
                            keep(x, y, "e" if y == y0 + h - 1 and h > 2 else "L")

    if role == "fx":
        where(lambda x, y, k: True)
    elif name.startswith("ambulance"):     # headlamps and the siren
        box(HEADLAMP[0] - 1, HEADLAMP[1] - 1, HEADLAMP[0] + 1, HEADLAMP[1])
        box(23, 1, 26, 2)
    elif name.startswith("helicopter"):    # beacons and the landing light
        box(3, 0, 4, 0); box(38, 20, 40, 20); keep(60, 12)
    elif name == "lamp":
        box(10, 5, 14, 5)
    elif name.startswith("billboard"):     # lit by its spotlights
        box(0, 0, 51, 22)
        for x in (12, 26, 40):
            keep(x - 1, 24); keep(x, 24); keep(x + 1, 24)
    elif name in ("far_rig",) or name.startswith("derrick"):
        where(lambda x, y, k: k == "r" and y < 3)
    elif name == "drive_in":
        box(2, 2, 37, 18)
    elif name.startswith("far_giant_flag"):
        where(lambda x, y, k: k in "rwH")
    elif role == "far":                    # farmhouse windows far off
        pass
    elif role in ("city", "town", "country"):
        wins({"city": 0.4, "town": 0.5}.get(role, 0.5))
        if name == "hospital":             # EMERGENCY, $$$, the pad's lights, the bay
            box(0, 53, 89, 58); box(3, 0, 29, 13, "wr"); where(lambda x, y, k: y == HOSPITAL_PAD and k in "ew")
            box(62, 63, 77, 71, "gGiw")
        elif name == "clinic":
            box(0, 0, 63, 8); box(3, 16, 39, 26, "gGiwr"); box(45, 15, 54, 33, "gGi")
        elif name == "diner":
            box(14, 0, 51, 10); box(4, 16, 61, 22, "gGiwqHr"); box(54, 27, 60, 31)
        elif name == "burger_joint":
            box(2, 24, 53, 30); box(5, 34, 30, 41, "gGiw"); box(45, 33, 53, 39)
        elif name == "gas_station":
            box(42, 0, 65, 18); box(1, 19, 39, 19); box(56, 27, 67, 36, "gGiw")
            for x in (11, 24):
                box(x + 1, 32, x + 3, 32)
        elif name == "church":
            where(lambda x, y, k: 54 <= y <= 65 and k in "giG"); box(17, 36, 23, 41, "w")
        elif name.startswith("house"):
            where(lambda x, y, k: k == "e" and y < 20 and x > 20)  # porch and garage lights
        elif name == "bank":
            box(14, 0, 29, 18); box(0, 105, 43, 109, "E")
        elif name == "capitol":            # the floodlit dome and lantern
            where(lambda x, y, k: y <= 52 and k in "wWc")
        elif name == "mega_mall":
            box(20, 0, 71, 11); box(5, 39, 25, 45); box(69, 39, 89, 45)
        elif name == "stadium":
            box(1, 0, 8, 4, "w"); box(101, 0, 108, 4, "w"); box(40, 6, 69, 15)
        elif name.startswith("tower"):
            where(lambda x, y, k: k == "r" and y < 2)
    return out
