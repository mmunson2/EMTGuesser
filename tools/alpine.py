# -*- coding: utf-8 -*-
"""The Alpine scenery level -> js/scenery.js (built by tools/scenery.py).

A clear winter day in the Austrian Alps, snow on everything: a deep blue
sky; two painted massifs (faceted rock, snowfields, gullies, valley mist)
over a snowy wooded hill where a castle, chapel or farm stands now and
then (role "far"); Tyrolean villages (chalets with timber upper floors,
snow-laden roofs with icicles, an onion-domed church, a Gasthaus, bakery,
Apotheke and Feuerwehr), baroque old-town houses and a grand hotel in the
cities; snowy spruces, hay barns, woodpiles, zigzag fences and wayside
shrines along the open road, which runs beside a frozen river with holes
in its ice. A Sprinter-style high-roof van ambulance (white, red band,
red cross, blue beacons only) and a yellow air-rescue helicopter.

Same roles and engine names as the vaporwave level (see tools/scenery.py),
its own sizes and anchors. Every colour is from palette.ALPINE.
"""
import math

import palette
from scenery import Sprite, wheel, heart, sparkle, cross, stretcher, rotor, tail_rotor, wreck, wrecks_of
from scenery import ramp_map, recolour, look_over, ghost, components, name_seed

PALETTE = {                           # all from palette.ALPINE
    "k": "#1c1a24", "n": "#1c1a24",   # outline, tyres
    "U": "#1d3f73", "H": "#2f6db5", "G": "#5c9ee0", "g": "#9cc8f0", "m": "#d4ecfa",   # navy, glass
    "w": "#ffffff", "W": "#e8eef5", "c": "#b8c6d6",   # white / snow, shade, silver
    "C": "#7d8796", "d": "#545d6b", "S": "#363c47",   # granite, slate, iron
    "f": "#1f4a2c", "F": "#2f6b3a", "l": "#4f9a45", "L": "#8cc657",   # spruce, meadow
    "B": "#4a2e1c", "b": "#7a4a28", "a": "#b07a45",   # weathered larch, timber, fresh wood
    "e": "#f4ead2", "E": "#d9c49a",   # lime plaster, ochre
    "r": "#c8202e", "R": "#8a1620",   # signal red
    "o": "#f08a24",                   # rescue orange
    "y": "#ffd23f", "Y": "#c99a1a",   # air-rescue yellow, gold
    "u": "#1e4fd8",                   # blue beacon, star of life
    "q": "#f2c39b",                   # skin
    "t": "#5fa59a",                   # copper verdigris
    "z": "#2aa7b8", "Z": "#17707f",   # water
    "p": "#e86a9a",                   # geraniums
}
palette.check(PALETTE, "alpine PALETTE", palette.ALPINE)

LOOK = {
    "page": "#1d3f73",
    "sky": ["#1d3f73", "#2f6db5", "#5c9ee0", "#9cc8f0", "#d4ecfa"],
    "stars": [], "star_count": 0,
    "sun": {"colours": ["#ffffff", "#ffffff"], "halo": "#d4ecfa", "slices": False,
            "share": 0.045, "r": [7, 13], "x": 0.74, "top": 0.2},
    "clouds": 6,                      # one per sky sprite in order (cloud1-3, paraglider, chough), then cloud1 again
    # Painted ranges (js/scene.js rangeTile): heights in art rows above the
    # street; a massif's crest is rise..rise+height, snow above `snowline`
    # (but not on the steepest rock), sinking into `foot`-coloured mist
    # between mist[0] and mist[1]. The far one is hazed blue.
    "ranges": [
        {"style": "massif", "rise": 56, "height": 108, "spread": 84, "snowline": 78,
         "snow": "#ffffff", "snow_shade": "#d4ecfa", "rock": "#9cc8f0", "rock_shade": "#5c9ee0",
         "rock_dark": "#5c9ee0", "foot": "#d4ecfa", "mist": [50, 68], "depth": 0.03, "seed": 0.7},
        {"style": "massif", "rise": 42, "height": 70, "spread": 54, "snowline": 60,
         "snow": "#ffffff", "snow_shade": "#b8c6d6", "rock": "#7d8796", "rock_shade": "#545d6b",
         "rock_dark": "#363c47", "foot": "#b8c6d6", "mist": [26, 40], "depth": 0.07, "seed": 2.1},
        # Foothills: a taller wooded ridge under snow between the mountains and
        # the near hill, darker with distance; it hides the mountains' feet
        # when the camera rises with the helicopter.
        {"style": "forest", "rise": 26, "height": 40, "stretch": 1.7, "clearings": 0.8, "tree_rows": 9,
         "tree": "#1f4a2c", "tree_lit": "#2f6b3a", "snow": "#e8eef5", "snow_shade": "#b8c6d6",
         "foot": "#b8c6d6", "mist": [14, 26], "depth": 0.1, "seed": 4.4},
        {"style": "forest", "rise": 8, "height": 26, "stretch": 1.0, "clearings": 0.66, "tree_rows": 4,
         "tree": "#1f4a2c", "tree_lit": "#2f6b3a", "snow": "#ffffff", "snow_shade": "#e8eef5",
         "foot": "#e8eef5", "mist": [4, 10], "landmarks": {"share": 0.4},
         "depth": 0.15, "seed": 1.1},
    ],
    # Snow on the verge and the pavement, a ploughed road, a snowbank, then
    # the frozen river: ice with sheen and cracks, and holes of dark water.
    "verge": "#ffffff", "grit": "#d4ecfa",
    "sidewalk": "#e8eef5", "joint": "#b8c6d6", "walk_edge": "#ffffff",
    "curb": "#b8c6d6", "road": "#545d6b", "centre": "#e8eef5", "road_edge": "#ffffff",
    "sand": "#ffffff", "flecks": ["#b8c6d6", "#d4ecfa", "#e8eef5"], "surf": "#b8c6d6",
    "sea": ["#e8eef5", "#d4ecfa", "#b8c6d6"], "glints": ["#ffffff", "#9cc8f0", "#ffffff"],
    "holes": {"every": 64, "share": 0.45, "water": ["#17707f", "#1d3f73"], "lip": "#ffffff", "glint": "#2aa7b8"},
    "wire": "#1c1a24", "smoke": ["#e8eef5", "#b8c6d6"],
    "tree": "fichte", "tree_share": {"town": 0.6, "city": 0.3},
    # Between villages, stands of snowy spruce (js/scene.js countryside).
    "forest": {"trees": ["spruce", "spruce_small", "spruce_tall"], "step": [7, 15], "share": 0.65},
}


def snow_cap(s, rows=1, keep=()):
    """Snow on every column's top: its first `rows` pixels turn white
    (columns topped by a key in `keep` are left alone)."""
    for x in range(s.w):
        for y in range(s.h):
            if s.g[y][x] != ".":
                if s.g[y][x] not in keep:
                    for k in range(rows):
                        if y + k < s.h and s.g[y + k][x] != ".":
                            s.g[y + k][x] = "w" if k == 0 or x < s.w * 0.6 else "W"
                break


def icicles(s, x0, x1, y):
    """Icicles hanging from an eave on row y-1."""
    for x in range(x0, x1 + 1, 3):
        s.px(x, y, "m")
        if (x * 7) % 5 < 2:
            s.px(x, y + 1, "m")


def snow_gable(s, x0, x1, top, base, roof, shade, snow_rows=None):
    """A pitched roof deep in snow: only its edge shows, along the eave."""
    s.gable(x0, x1, top, base, "w", "W")
    cx = (x0 + x1) / 2
    for x in range(int(round(x0)), int(round(x1)) + 1):
        if (x * 5) % 7 != 0:                      # now and then the snow hangs over
            s.px(x, base, shade if x > cx else roof)


def flower_box(s, x0, x1, y):
    """A window box of fir boughs under snow."""
    s.rect(x0, y + 1, x1, y + 1, "b")
    for x in range(x0, x1 + 1):
        s.px(x, y, "F" if x % 3 == 0 else "w")


def shutters(s, x, y, w, h, colour="F"):
    """A window with a shutter either side."""
    s.window(x, y, w, h)
    s.rect(x - 2, y, x - 1, y + h - 1, colour)
    s.rect(x + w, y, x + w + 1, y + h - 1, colour)
    s.rect(x - 2, y + h, x + w + 1, y + h, "w")                # snow on the sill


# ---------------------------------------------------------------- the ambulance
# A high-roof Sprinter-style van ambulance (Austrian Red Cross style): one
# long white body, a raked windscreen and short sloping bonnet, a sliding
# side door, a red band and a red cross, blue beacons only.
AMB_W, AMB_H = 64, 27
WHEELS = [[13, 25], [51, 25]]
WHEEL_R = 5.5


def front_edge(y):
    """The van's nose: x of its front at row y (roof, windscreen, bonnet)."""
    if y <= 2:
        return 44
    if y == 3:
        return 46
    if y <= 12:
        return 47 + (y - 4)
    return {13: 58, 14: 61}.get(y, 62)


def red_cross(s, cx, cy, arm=4, bar=1):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, "r")
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, "r")


def ambulance(lights):
    s = Sprite(AMB_W, AMB_H)
    for y in range(2, 24):
        s.rect(1, y, front_edge(y), y, "w")
    s.rect(1, 2, 44, 2, "W")                                   # the high roof's top
    s.rect(1, 21, 62, 23, "W")                                 # the sill, in shade
    for y in range(4, 13):                                     # the windscreen, edge on
        s.px(front_edge(y), y, "G"); s.px(front_edge(y) - 1, y, "g")
    for y in range(5, 12):                                     # the cab's side window
        s.rect(42, y, front_edge(y) - 3, y, "g" if y < 8 else "G")
    s.rect(40, 4, 40, 22, "W")                                 # cab door
    s.rect(52, 9, 53, 10, "S")                                 # mirror
    s.rect(24, 4, 24, 22, "W"); s.rect(37, 4, 37, 22, "W")     # the sliding door
    s.rect(27, 5, 34, 9, "m"); s.rect(27, 5, 34, 5, "W")       # its frosted window
    s.rect(2, 4, 2, 22, "W")                                   # rear door seam
    red_cross(s, 13, 9)                                        # the red cross
    # Livery: a red band the length of it, a red-and-white check under it.
    s.rect(1, 15, 58, 17, "r")
    for x in range(1, 59, 2):
        s.px(x, 19, "r" if (x // 2) % 2 else "w"); s.px(x + 1, 19, "r" if (x // 2) % 2 else "w")
    # Lamps, grille, bumpers.
    s.rect(59, 15, 62, 16, "y")
    s.rect(60, 17, 62, 19, "S")
    s.rect(55, 21, 63, 23, "S")
    s.rect(0, 20, 1, 23, "S")
    s.rect(0, 11, 0, 14, "r")
    # Blue beacons: a bar over the windscreen, one on each rear corner.
    lit = {1: (True, False), 2: (False, True)}.get(lights, (False, False))
    a, b = ("u" if lit[0] else "U"), ("u" if lit[1] else "U")
    s.rect(37, 0, 40, 1, a); s.rect(41, 0, 44, 1, b)
    s.rect(1, 0, 3, 1, b); s.rect(32, 0, 34, 1, a)
    if lit[0]:
        s.px(38, 0, "m"); s.px(33, 0, "m")
    if lit[1]:
        s.px(42, 0, "m"); s.px(2, 0, "m")
    for wx, wy in WHEELS:                                      # wheel arches
        for y in range(s.h):
            for x in range(s.w):
                if y >= wy - 7 and math.hypot(x + 0.5 - (wx + 0.5), y + 0.5 - (wy + 0.5)) <= WHEEL_R + 1.2:
                    s.px(x, y, "." if y > 23 else "n")
    return s


def rear_door():
    """The open rear door, seen edge-on past the box (rows to match the body)."""
    s = Sprite(5, 21)
    s.rect(1, 0, 3, 18, "w"); s.rect(1, 2, 3, 6, "m"); s.rect(1, 11, 3, 13, "r")
    return s


# ------------------------------------------------------------- the helicopter
# A yellow air-rescue helicopter with a shrouded tail rotor.
HELI_W, HELI_H = 58, 22
HELI_MAST = [34, 0]
HELI_TAIL = [6, 7]
HELI_SKID = 38
HELI_DOOR = 32
HELI_DOOR_AT = [16, 6]


def helicopter(lights):
    s = Sprite(HELI_W, HELI_H)
    # Tail boom, the round shroud round the tail rotor, a fin on top.
    s.rect(6, 8, 24, 10, "y"); s.rect(6, 10, 24, 10, "Y")
    s.disc(6.5, 7.5, 5.2, "y")
    s.disc(6.5, 7.5, 3.4, "S")
    s.rect(4, 0, 8, 2, "y"); s.rect(5, 0, 8, 0, "Y")
    # The cabin: an egg, its nose glazed.
    for y in range(s.h):
        for x in range(s.w):
            if ((x + 0.5 - 38) / 18) ** 2 + ((y + 0.5 - 11) / 7.6) ** 2 <= 1:
                s.px(x, y, "y")
    for x in range(20, 57):
        for y in range(16, 19):
            if s.g[y][x] == "y" and (y == 18 or s.g[y + 1][x] == "."):
                s.px(x, y, "Y")
    for y in range(5, 12):
        for x in range(45, 57):
            if s.g[y][x] == "y":
                s.px(x, y, "g" if y < 8 else "G")
    s.rect(44, 5, 44, 11, "Y")
    s.rect(24, 2, 43, 4, "y"); s.rect(26, 2, 41, 2, "w")       # cowling
    s.rect(24, 3, 25, 3, "S")
    s.rect(33, 0, 34, 1, "S")
    # The side door, a red cross on a white panel (as on the ambulance), a white and red band.
    s.rect(27, 6, 37, 6, "Y"); s.rect(27, 6, 27, 16, "Y"); s.rect(37, 6, 37, 16, "Y")
    s.rect(29, 7, 35, 9, "G"); s.rect(29, 7, 35, 7, "g")
    s.rect(28, 10, 36, 16, "w")
    red_cross(s, 32, 13, 3, 1)
    s.rect(38, 13, 56, 13, "w"); s.rect(38, 14, 55, 14, "r")
    s.rect(18, 13, 26, 13, "w"); s.rect(18, 14, 26, 14, "r")
    # Skids.
    s.rect(30, 18, 30, 19, "S"); s.rect(46, 18, 46, 19, "S")
    s.rect(24, 20, 52, 20, "S"); s.px(53, 19, "S"); s.px(54, 18, "S")
    # Beacons on the fin and the belly.
    top, belly = ("u", "U") if lights == 1 else ("U", "u") if lights == 2 else ("U", "U")
    s.rect(5, 0, 7, 0, top); s.rect(37, 18, 39, 18, belly)
    if lights == 1:
        s.px(6, 0, "m")
    elif lights == 2:
        s.px(38, 18, "m")
    return s


def heli_door():
    s = Sprite(22, 11)
    s.rect(0, 0, 9, 10, "y"); s.rect(1, 1, 7, 3, "G"); s.rect(1, 1, 7, 1, "g")
    s.rect(1, 4, 8, 10, "w"); red_cross(s, 4, 7, 2, 1)        # its panel, slid back
    s.rect(9, 0, 9, 10, "Y")
    s.rect(11, 0, 21, 10, "S")
    s.rect(13, 3, 15, 8, "d"); s.rect(13, 8, 20, 8, "d")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A paramedic in a red jacket with yellow reflective bands."""
    s = Sprite(9, 14)
    s.rect(3, 1, 5, 1, "B")                                    # hair
    s.rect(3, 2, 5, 4, "q"); s.px(5, 3, "n")
    s.rect(2, 5, 6, 9, "r")
    s.rect(2, 7, 6, 7, "y")
    s.rect(6, 6, 7, 7, "q")
    if step == 0:
        s.rect(2, 10, 3, 12, "U"); s.rect(5, 10, 6, 12, "U")
        s.px(2, 11, "y"); s.px(6, 11, "y")
    else:
        s.rect(3, 10, 5, 12, "U"); s.px(4, 11, "y")
    return s


# ---------------------------------------------------------------- town houses
def chalet(wall, wall_shade, wood, shutter, roof):
    """A Tyrolean house: plastered ground floor, timber upper floor with a
    geranium balcony, a wide shallow roof with snow on it."""
    def draw():
        s = Sprite(40, 38)
        s.rect(3, 22, 36, 37, wall); s.rect(36, 22, 36, 37, wall_shade)
        s.rect(3, 12, 36, 21, wood)
        for y in range(13, 22, 2):                              # log courses
            s.rect(3, y, 36, y, "B")
        snow_gable(s, 0, 39, 1, 11, roof, "S")
        s.rect(0, 12, 39, 12, "B")                              # eaves
        icicles(s, 1, 38, 13)
        s.window(8, 14, 4, 4, "W"); s.window(28, 14, 4, 4, "W")
        s.rect(2, 18, 37, 18, "a")                              # balcony rail
        for x in range(3, 37, 2):
            s.rect(x, 19, x, 21, "a")
        flower_box(s, 3, 36, 16)
        shutters(s, 8, 26, 4, 5, shutter); shutters(s, 28, 26, 4, 5, shutter)
        s.rect(17, 27, 22, 37, "b"); s.rect(18, 26, 21, 26, "b"); s.px(21, 32, "y")
        s.rect(16, 25, 23, 25, wall_shade)
        return s
    return draw


def clinic():
    """A village medical centre: plaster, a blue H sign, an entrance canopy."""
    s = Sprite(66, 38)
    s.rect(1, 12, 64, 37, "e"); s.rect(64, 12, 64, 37, "E")
    snow_gable(s, 0, 65, 2, 11, "d", "S")
    s.rect(0, 11, 65, 11, "S")
    icicles(s, 2, 63, 12)
    s.rect(5, 15, 16, 24, "U")                                 # the hospital sign
    s.rect(7, 17, 8, 22, "w"); s.rect(13, 17, 14, 22, "w"); s.rect(9, 19, 12, 20, "w")
    for x in (21, 30):
        shutters(s, x, 16, 4, 5, "F")
    s.rect(34, 23, 65, 25, "r"); s.rect(34, 26, 65, 26, "R")   # canopy
    s.rect(36, 27, 36, 37, "c"); s.rect(63, 27, 63, 37, "c")
    s.window(42, 28, 12, 10)
    s.rect(47, 28, 47, 37, "S")
    s.window(6, 29, 6, 5); s.window(20, 29, 6, 5)
    return s


def church(twin):
    """White plaster, a slate roof, and an onion-domed tower (two in a city)."""
    w, h = (64, 104) if twin else (42, 84)
    s = Sprite(w, h)

    def tower(x0, tw):
        top = 22
        s.rect(x0, top, x0 + tw - 1, h - 1, "e"); s.rect(x0 + tw - 1, top, x0 + tw - 1, h - 1, "E")
        s.rect(x0, top, x0 + tw - 1, top + 1, "c")
        cx = x0 + tw / 2
        s.disc(cx, top + 6.5, 3.2, "y"); s.px(int(cx), top + 6, "k")   # clock
        s.rect(int(cx) - 1, top + 12, int(cx), top + 17, "S")   # belfry
        # The onion: a bulb, a neck, a small lantern, a gold cross.
        for y in range(0, 22):
            if y < 5:
                half = 0
            elif y < 13:
                half = math.sin((y - 5) / 8 * math.pi * 0.62) * (tw / 2 + 1)
            elif y < 17:
                half = (tw / 2 + 1) * (1 - (y - 13) / 6)
            else:
                half = tw / 2 - 1 + (y - 17) * 0.25
            if half > 0:
                for x in range(int(round(cx - half)), int(round(cx + half))):
                    if y < 9:                                   # snow on the bulb's shoulders
                        s.px(x, y, "w" if x < cx else "W")
                    else:
                        s.px(x, y, "t" if x < cx else "F")
        s.rect(int(cx) - 1, 1, int(cx), 5, "Y"); s.rect(int(cx) - 2, 2, int(cx) + 1, 2, "Y")   # the cross

    if twin:
        tower(2, 14); tower(w - 16, 14)
        nave = (18, w - 17)
    else:
        tower(2, 14)
        nave = (16, w - 1)
    # The nave: a steep slate roof, tall arched windows.
    nt = h - 50
    s.rect(nave[0], nt + 14, nave[1], h - 1, "e")
    snow_gable(s, nave[0] - 1, nave[1], nt, nt + 13, "d", "S")
    for x in range(nave[0] + 4, nave[1] - 3, 8):
        s.rect(x, nt + 20, x + 2, nt + 30, "G"); s.rect(x, nt + 20, x + 2, nt + 22, "g"); s.px(x, nt + 19, "G")
    door = (nave[0] + nave[1]) // 2
    s.rect(door - 3, h - 11, door + 3, h - 1, "B"); s.rect(door - 2, h - 12, door + 2, h - 12, "B")
    s.rect(door, h - 11, door, h - 1, "b")
    return s


def gasthaus():
    """An inn: three storeys of shuttered windows and geraniums, an iron sign."""
    s = Sprite(54, 48)
    s.rect(4, 12, 49, 47, "e"); s.rect(49, 12, 49, 47, "E")
    for y in range(12, 48, 2):                                 # painted ochre corners
        s.rect(4, y, 5, y, "E"); s.rect(48, y, 49, y, "E")
    snow_gable(s, 0, 53, 0, 11, "b", "B", 2)
    s.rect(2, 12, 51, 12, "B")
    for y in (16, 27):
        for x in (10, 21, 32, 41):
            shutters(s, x, y, 4, 5, "F")
            flower_box(s, x - 1, x + 4, y + 5)
    s.rect(14, 36, 39, 37, "F")                                # name board
    for x in range(16, 38, 3):
        s.rect(x, 36, x + 1, 36, "y")
    s.rect(23, 39, 30, 47, "b"); s.rect(24, 38, 29, 38, "b"); s.px(29, 43, "y")
    s.window(9, 40, 6, 5); s.window(38, 40, 6, 5)
    s.rect(0, 22, 4, 22, "S"); s.px(1, 23, "S")                # the sign on its bracket
    s.disc(2, 26, 2.6, "Y"); s.px(2, 26, "y")
    return s


def baeckerei():
    """A bakery: a shop window under a green awning, a pretzel sign."""
    s = Sprite(38, 36)
    s.rect(1, 10, 36, 35, "e"); s.rect(36, 10, 36, 35, "E")
    snow_gable(s, 0, 37, 0, 9, "d", "S", 2)
    shutters(s, 8, 12, 4, 4, "R"); shutters(s, 25, 12, 4, 4, "R")
    for x in range(1, 37):                                     # awning
        s.rect(x, 19, x, 21, "F" if (x // 3) % 2 == 0 else "w")
    s.window(3, 23, 20, 10)
    for x in (6, 11, 16):                                      # loaves in the window
        s.rect(x, 30, x + 3, 31, "a"); s.px(x + 1, 30, "E")
    s.rect(26, 23, 33, 35, "b"); s.window(28, 25, 4, 5)
    s.rect(33, 16, 37, 16, "S")                                # pretzel on a bracket
    for x, y in ((34, 17), (36, 17), (33, 18), (37, 18), (34, 19), (35, 18), (36, 19), (33, 20), (37, 20), (34, 21), (36, 21)):
        s.px(x, y, "a")
    return s


def apotheke():
    """A pharmacy: the red A sign, a shop window."""
    s = Sprite(34, 38)
    s.rect(1, 10, 32, 37, "w"); s.rect(32, 10, 32, 37, "W")
    snow_gable(s, 0, 33, 0, 9, "R", "R", 2)
    s.rect(22, 11, 31, 20, "r")                                # the A
    for y in range(13, 19):
        k = (y - 13) / 2
        s.px(int(26.5 - k), y, "w"); s.px(int(26.5 + k), y, "w")
    s.rect(25, 17, 28, 17, "w")
    shutters(s, 7, 13, 4, 5, "F")
    s.window(3, 23, 16, 11)
    s.rect(22, 23, 29, 37, "G"); s.rect(22, 23, 29, 28, "g"); s.rect(25, 23, 25, 37, "S")
    return s


def feuerwehr():
    """A fire station: red doors, a hose tower with a pointed roof."""
    s = Sprite(62, 52)
    s.rect(14, 16, 61, 51, "e"); s.rect(61, 16, 61, 51, "E")
    snow_gable(s, 12, 61, 6, 15, "d", "S", 2)
    s.rect(0, 10, 12, 51, "e"); s.rect(12, 10, 12, 51, "E")    # the tower
    snow_gable(s, 0, 12, 0, 9, "R", "R")
    for y in (14, 24, 34):
        s.window(4, y, 4, 5)
    for x0 in (17, 40):
        s.rect(x0, 28, x0 + 18, 51, "r")
        for y in range(30, 51, 4):
            s.rect(x0, y, x0 + 18, y, "R")
        s.rect(x0 + 2, 31, x0 + 16, 33, "g")
    for x in (22, 34, 46):
        shutters(s, x, 18, 4, 5, "R")
    return s


# ------------------------------------------------------------- city buildings
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """A white clinic block: the blue H on the stair hut, a helipad, the
    emergency entrance under a red canopy at the right."""
    s = Sprite(90, 72)
    s.rect(0, 16, 89, 71, "w"); s.rect(89, 16, 89, 71, "W")
    s.rect(0, 14, 89, 15, "c")
    for y in (19, 28, 37, 46):
        for x in range(4, 86, 8):
            s.window(x, y, 5, 5)
        s.rect(0, y + 7, 89, y + 7, "W")
    s.rect(0, 55, 89, 56, "c")
    s.rect(3, 0, 29, 13, "W"); s.rect(29, 0, 29, 13, "c")
    s.rect(5, 2, 16, 11, "U")
    s.rect(7, 4, 8, 9, "w"); s.rect(13, 4, 14, 9, "w"); s.rect(9, 6, 12, 7, "w")
    s.rect(20, 5, 28, 13, "c"); s.rect(21, 6, 27, 13, "S"); s.px(26, 10, "y")
    s.rect(3, 0, 29, 0, "w")                                   # snow on the hut
    s.rect(0, 14, 34, 14, "w"); s.rect(86, 14, 89, 14, "w")    # and the roof edge, clear of the pad
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "d")
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "S")
    for x in range(lo, hi + 1, 5):
        s.px(x, HOSPITAL_PAD, "y" if (x - lo) % 10 == 0 else "w")
    for x in range(4, 46, 8):
        s.window(x, 60, 5, 7)
    s.rect(52, 57, 89, 59, "r"); s.rect(52, 60, 89, 60, "R")
    s.rect(54, 61, 54, 71, "c"); s.rect(87, 61, 87, 71, "c")
    s.window(62, 62, 16, 10)
    s.rect(70, 62, 70, 71, "S")
    return s


def altbau(wall, shade, trim):
    """A narrow baroque old-town house: a curved gable, framed windows,
    an arcade on the ground floor."""
    def draw():
        s = Sprite(30, 74)
        s.rect(1, 14, 28, 73, wall); s.rect(28, 14, 28, 73, shade)
        for y in range(0, 14):                                 # the curved gable
            half = 4 + 10 * math.sin(min(1, y / 13) * math.pi / 2)
            if y < 3:
                half = 3
            s.rect(int(15 - half), y, int(14 + half), y, wall)
        s.rect(13, 0, 16, 0, trim)
        s.disc(15, 7, 2.2, "G"); s.px(14, 6, "g")
        s.rect(1, 13, 28, 13, trim)
        for y in (18, 29, 40):
            for x in (5, 13, 21):
                s.rect(x - 1, y - 1, x + 4, y + 7, trim)
                s.window(x, y, 4, 7)
            s.rect(1, y + 9, 28, y + 9, shade)
        s.rect(1, 52, 28, 53, trim)
        for x in (3, 16):                                      # the arcade
            s.rect(x, 57, x + 10, 73, "S")
            s.rect(x + 1, 56, x + 9, 56, "S")
            s.window(x + 2, 60, 7, 6)
        s.rect(1, 12, 28, 12, "w")                             # snow on the cornice
        snow_cap(s, 2)
        return s
    return draw


def grand_hotel():
    """A grand hotel: cream, a copper mansard roof with corner domes."""
    s = Sprite(64, 88)
    s.rect(2, 20, 61, 87, "e"); s.rect(61, 20, 61, 87, "E")
    s.rect(2, 10, 61, 19, "t")                                 # mansard
    s.rect(2, 10, 61, 10, "F")
    for x in (10, 22, 34, 46):
        s.rect(x, 13, x + 4, 18, "e"); s.window(x + 1, 14, 3, 4)
    for cx in (6, 57):                                         # corner domes
        s.disc(cx + 0.5, 10, 5.5, "t"); s.rect(cx - 5, 10, cx + 6, 19, "t")
        s.rect(cx, 0, cx + 1, 4, "Y")
    s.rect(2, 19, 61, 20, "w")
    for y in range(24, 72, 9):
        for x in range(6, 58, 8):
            s.rect(x - 1, y - 1, x + 4, y - 1, "w")
            s.window(x, y, 4, 6)
        s.rect(2, y + 7, 61, y + 7, "E")
    s.rect(18, 74, 45, 76, "r"); s.rect(18, 77, 45, 77, "R")   # entrance canopy
    s.window(24, 78, 16, 10)
    s.rect(32, 78, 32, 87, "S")
    for x in (10, 52):                                         # flags
        s.rect(x, 69, x, 79, "S"); s.rect(x + 1, 69, x + 4, 70, "r"); s.rect(x + 1, 71, x + 4, 71, "w"); s.rect(x + 1, 72, x + 4, 72, "r")
    s.rect(2, 10, 61, 12, "w"); s.rect(40, 10, 61, 12, "W")    # snow on the mansard
    snow_cap(s, 2, keep="Y")
    icicles(s, 3, 60, 21)
    return s


def wohnblock():
    """A plastered city apartment block: windows with geraniums."""
    s = Sprite(48, 64)
    s.rect(1, 8, 46, 63, "E"); s.rect(46, 8, 46, 63, "b")
    s.rect(0, 3, 47, 7, "d")                                   # a flat roof under deep snow
    s.rect(0, 0, 47, 3, "w"); s.rect(30, 0, 47, 3, "W")
    icicles(s, 1, 46, 8)
    for y in range(12, 52, 10):
        for x in (5, 16, 27, 38):
            s.rect(x - 1, y - 1, x + 5, y + 6, "e")
            s.window(x, y, 5, 6)
            flower_box(s, x - 1, x + 5, y + 6)
    s.rect(18, 53, 29, 63, "e"); s.rect(20, 55, 27, 63, "b"); s.px(26, 59, "y")
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """An iron lantern on a post."""
    s = Sprite(9, 34)
    s.rect(1, 6, 1, 33, "S")
    s.rect(0, 30, 2, 33, "S")
    s.rect(2, 5, 4, 5, "S")
    s.rect(4, 3, 8, 3, "S"); s.rect(5, 2, 7, 2, "S")
    s.rect(4, 4, 8, 9, "S"); s.rect(5, 5, 7, 8, "y")
    s.rect(5, 10, 7, 10, "S")
    snow_cap(s)
    return s


def snowy_spruce(w, h, tiers=None):
    """A spruce with snow lying on every tier of boughs."""
    def draw():
        s = Sprite(w, h)
        cx = (w - 1) / 2
        trunk = max(3, h // 9)
        s.rect(int(cx), h - trunk, int(cx) + 1, h - 1, "B"); s.px(int(cx), h - trunk, "b")
        n = tiers or max(3, h // 8)
        body = h - trunk
        for y in range(body):
            t = y / body
            tier = (y * n / body) % 1                          # 0 at a tier's top
            half = (0.12 + 0.88 * t) * (w / 2) * (0.5 + 0.5 * tier)
            lo, hi = int(round(cx - half)), int(round(cx + half))
            for x in range(lo, hi + 1):
                c = "F" if x <= cx else "f"
                if tier < 0.36 or (tier > 0.8 and x in (lo, hi)):   # snow on the bough, drooping tips
                    c = "w" if x <= cx + half * 0.25 else "W"
                s.px(x, y, c)
        s.px(int(round(cx)), 0, "w")
        return s
    return draw


fichte = snowy_spruce(18, 46, 6)          # the street tree between the lamps


def hydrant():
    s = Sprite(7, 11)
    s.rect(2, 0, 4, 0, "c")
    s.rect(1, 1, 5, 10, "r")
    s.rect(0, 4, 6, 5, "r")
    s.rect(4, 1, 5, 10, "R")
    s.rect(1, 1, 5, 1, "c")
    s.px(3, 3, "w")
    snow_cap(s)
    return s


def bench():
    s = Sprite(16, 9)
    s.rect(1, 0, 14, 1, "a"); s.rect(1, 4, 14, 5, "a")
    s.rect(1, 1, 14, 1, "b")
    s.rect(2, 2, 2, 8, "b"); s.rect(13, 2, 13, 8, "b")
    snow_cap(s)
    s.rect(1, 4, 14, 4, "w")                                   # and on the seat
    return s


def bus_stop():
    """A wooden shelter and the stop's sign: a green H on yellow."""
    s = Sprite(24, 30)
    snow_gable(s, 0, 17, 6, 10, "b", "B")
    s.rect(1, 11, 1, 29, "b"); s.rect(16, 11, 16, 29, "b")
    s.rect(2, 11, 15, 22, "g"); s.rect(2, 17, 15, 22, "m")
    s.rect(4, 24, 13, 25, "a")
    s.rect(21, 7, 21, 29, "c")
    s.disc(21.5, 4, 3.6, "y")
    s.rect(20, 2, 20, 6, "F"); s.rect(22, 2, 22, 6, "F"); s.px(21, 4, "F")
    return s


def flower_trough():
    s = Sprite(16, 9)
    s.rect(0, 4, 15, 8, "a"); s.rect(0, 8, 15, 8, "b"); s.rect(0, 4, 15, 4, "b")
    for x in range(1, 15):
        s.px(x, 3, "F" if x % 2 else "f")                    # fir boughs under snow
        s.px(x, 2, "w")
        if x % 3 != 2:
            s.px(x, 1, "w" if x < 10 else "W")
    return s


def brunnen():
    """A village fountain: a log trough and a spout post."""
    s = Sprite(22, 16)
    s.rect(2, 9, 21, 15, "b"); s.rect(2, 9, 21, 9, "a"); s.rect(2, 15, 21, 15, "B")
    s.rect(3, 10, 20, 10, "m")                                 # frozen over
    s.rect(4, 0, 6, 15, "a"); s.rect(6, 0, 6, 15, "b")
    s.rect(7, 3, 10, 3, "S")
    s.rect(10, 4, 10, 9, "g")
    flower_box(s, 3, 7, -1)
    return s


def maibaum():
    """A maypole: a tall peeled trunk, wreaths and a crest."""
    s = Sprite(15, 88)
    s.rect(6, 8, 8, 87, "a"); s.rect(8, 8, 8, 87, "b")
    for y in range(14, 80, 4):
        s.px(6 + (y // 4) % 3, y, "w")
    for y in (20, 44):
        s.rect(4, y, 10, y + 1, "F"); s.px(4, y + 2, "F"); s.px(10, y + 2, "F")
    for y in range(26, 60, 8):                                 # crest boards
        s.rect(1, y, 4, y + 4, "w"); s.rect(1, y + 2, 4, y + 2, "r")
        s.rect(10, y + 3, 13, y + 7, "w"); s.rect(10, y + 5, 13, y + 5, "r")
    for i, y in enumerate(range(0, 9)):                        # the green top, snowy
        s.rect(7 - i // 2, y, 7 + i // 2, y, "F" if i % 2 else "w")
    return s


def schneemann():
    """A snowman: coal eyes and buttons, a carrot nose, a red scarf."""
    s = Sprite(14, 22)
    s.disc(7, 16.5, 5.5, "w"); s.disc(7, 8.5, 4, "w"); s.disc(7, 3.5, 2.8, "w")
    for y in range(4, 22):                                     # shade on the right
        for x in range(8, 14):
            if s.g[y][x] == "w" and (x - 7) ** 2 * 1.4 + 0 > 9 + (y % 3):
                s.px(x, y, "W")
    s.px(6, 3, "k"); s.px(8, 3, "k"); s.rect(9, 4, 10, 4, "o")
    s.rect(4, 6, 10, 6, "r"); s.rect(9, 7, 9, 9, "r")
    s.px(7, 9, "k"); s.px(7, 11, "k"); s.px(7, 15, "k"); s.px(7, 18, "k")
    s.rect(5, 0, 9, 1, "S"); s.rect(4, 1, 10, 1, "S")          # a pot for a hat
    s.rect(1, 8, 3, 9, "b"); s.rect(11, 7, 13, 8, "b")         # twig arms
    return s


# --------------------------------------------------------------- the country
spruce = snowy_spruce


def granite():
    s = Sprite(24, 13)
    for y in range(13):
        for x in range(24):
            if ((x - 11.5) / 11.5) ** 2 + ((y - 12.5) / 12) ** 2 <= 1:
                s.px(x, y, "d" if x > 13 or y > 9 else "C")
    for x in range(5, 15):
        s.px(x, 3 if 8 < x < 13 else 4, "w")
    s.px(9, 2, "w"); s.px(10, 2, "w")
    return s


def heustadel():
    """A hay barn of weathered larch boards."""
    s = Sprite(32, 26)
    s.rect(2, 9, 29, 25, "B")
    for x in range(3, 29, 3):
        s.rect(x, 9, x, 25, "b")
    snow_gable(s, 0, 31, 0, 9, "S", "S", 2)
    s.rect(12, 15, 19, 25, "b"); s.rect(15, 15, 15, 25, "B")
    s.rect(0, 25, 31, 25, "B")
    s.rect(0, 22, 11, 25, "w"); s.rect(20, 23, 31, 25, "w")   # drifted up the walls
    icicles(s, 2, 29, 10)
    return s


def fence():
    """A zigzag rail fence."""
    s = Sprite(36, 10)
    for x0 in range(0, 34, 6):
        for i in range(8):
            s.px(x0 + i // 2 + 1, 9 - i, "a")
        s.rect(x0, 2, x0, 9, "b")
    s.rect(0, 4, 35, 4, "b")
    snow_cap(s)
    s.rect(0, 3, 35, 3, "w")                                   # snow along the rail
    s.rect(0, 8, 35, 9, "w")                                   # and drifted at its foot
    return s


def holzstoss():
    """A woodpile under a snowy board roof: log ends stacked against posts."""
    s = Sprite(26, 16)
    s.rect(1, 3, 24, 3, "b"); s.rect(0, 0, 25, 2, "w"); s.rect(14, 0, 25, 2, "W")
    s.rect(1, 4, 1, 15, "B"); s.rect(24, 4, 24, 15, "B")
    for y in range(5, 16, 2):
        for x in range(2 + (y // 2) % 2, 24, 2):
            s.px(x, y, "a"); s.px(x, y + 1 if y < 15 else y, "b")
    s.rect(0, 14, 25, 15, "w")                                 # drifted at its foot
    return s


def marterl():
    """A wayside shrine: a little roofed box on a post."""
    s = Sprite(12, 28)
    s.rect(5, 12, 6, 27, "b"); s.rect(6, 12, 6, 27, "B")
    snow_gable(s, 0, 11, 0, 4, "S", "S")
    s.rect(2, 5, 9, 12, "e"); s.rect(9, 5, 9, 12, "E")
    s.rect(4, 6, 7, 10, "U"); s.rect(5, 7, 6, 9, "y")
    flower_box(s, 2, 9, 12)
    return s


def road_sign():
    """A yellow place-name sign on two posts."""
    s = Sprite(24, 26)
    s.rect(4, 10, 4, 25, "c"); s.rect(19, 10, 19, 25, "c")
    s.rect(0, 0, 23, 11, "y")
    s.rect(1, 1, 22, 10, "k"); s.rect(2, 2, 21, 9, "y")
    s.rect(4, 4, 19, 5, "k"); s.rect(7, 7, 16, 7, "k")
    snow_cap(s)
    return s


def power_pole():
    s = Sprite(15, 44)
    s.rect(7, 0, 8, 43, "b"); s.rect(8, 0, 8, 43, "B")
    s.rect(0, 3, 14, 4, "B")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "w")
    s.rect(0, 3, 14, 3, "w")                                   # snow on the crossarm
    return s


# ----------------------------------------------------------------- parked cars
def kombi(body, shade):
    """An estate car: the roof runs straight back."""
    def draw():
        s = Sprite(34, 14)
        s.rect(1, 6, 32, 11, body); s.rect(1, 11, 32, 11, shade)
        s.rect(2, 1, 21, 5, body)
        for i, y in enumerate(range(1, 6)):
            s.rect(22, y, 22 + i, y, body)
        s.rect(3, 2, 7, 5, "g"); s.rect(9, 2, 14, 5, "g"); s.rect(16, 2, 21 + 0, 5, "g")
        s.px(32, 7, "y"); s.px(1, 7, "r")
        s.rect(1, 9, 32, 9, shade)
        for cx in (7, 26):
            s.disc(cx + 0.5, 11.5, 2.6, "n"); s.px(cx, 11, "c")
        snow_cap(s, 2)
        return s
    return draw


def hatch(body, shade):
    """A compact hatchback: short, upright tail."""
    def draw():
        s = Sprite(28, 14)
        s.rect(1, 6, 26, 11, body); s.rect(1, 11, 26, 11, shade)
        for i, y in enumerate(range(1, 6)):
            s.rect(2, y, 15 + i, y, body)
        s.rect(3, 2, 7, 5, "g"); s.rect(9, 2, 14, 5, "g")
        s.px(26, 7, "y"); s.rect(1, 6, 1, 7, "r")
        for cx in (6, 21):
            s.disc(cx + 0.5, 11.5, 2.6, "n"); s.px(cx, 11, "c")
        snow_cap(s, 2)
        return s
    return draw


def sedan(body, shade):
    """A three-box saloon: bonnet, cabin, boot."""
    def draw():
        s = Sprite(34, 14)
        s.rect(1, 6, 32, 11, body); s.rect(1, 11, 32, 11, shade)
        for i, y in enumerate(range(1, 6)):
            s.rect(10 - i, y, 22 + i, y, body)
        s.rect(10, 2, 15, 5, "g"); s.rect(17, 2, 22, 5, "g")
        s.rect(1, 8, 32, 8, "c")                               # chrome strip
        s.px(32, 7, "y"); s.px(1, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 11.5, 2.6, "n"); s.px(cx, 11, "c")
        snow_cap(s, 2)
        return s
    return draw


NEUNELFER = [                         # B body, S its shade, g glass, m lamp
    "............BBBBBBB.............",
    "..........BBgggBBgggB...........",
    "........BBBggggBBggggB..........",
    "......BBBBBBBBBBBBBBBBB.........",
    "....BBBBBBBBBBBBBBBBBBBBBBB.mB..",
    "..BBBBBBBBBBBBBBBBBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    ".rBBBBBBBBBBBBBBBBBBBBBBBBBBBByB",
    ".BBBBBSSBBBBBBBBBBBBBBBBBSSBBBBB",
    ".SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",
]


def neunelfer(body, shade, wing=False):
    """A rear-engined sports coupe: low, one curve from the screen down to
    the tail, round lamps standing up on the front wings, flared arches
    (a whale-tail spoiler with `wing`)."""
    def draw():
        s = Sprite(32, 12)
        for y, row in enumerate(NEUNELFER):
            for x, c in enumerate(row):
                if c != ".":
                    s.px(x, y, {"B": body, "S": shade}.get(c, c))
        for cx in (6, 25):
            s.disc(cx + 0.5, 9.5, 2.6, "n"); s.px(cx, 9, "c"); s.px(cx + 1, 9, "C")
        if wing:
            s.rect(0, 3, 5, 3, "S"); s.rect(2, 4, 3, 4, "S")
        snow_cap(s, 1)
        return s
    return draw


def kaefer(body, shade):
    """A round people's car: a domed body, separate wings over the wheels,
    running boards."""
    def draw():
        s = Sprite(28, 13)
        for y, (a, b) in enumerate(((10, 15), (7, 17), (6, 18), (5, 20), (4, 21), (3, 23))):
            s.rect(a, y, b, y, body)
        s.rect(8, 2, 12, 4, "g"); s.rect(14, 2, 17, 4, "g"); s.px(18, 4, "g")
        s.rect(2, 6, 25, 8, body); s.rect(1, 7, 26, 8, body)
        s.rect(2, 9, 25, 9, shade)                             # running board
        for cx in (5, 21):                                     # wings
            s.rect(cx - 3, 6, cx + 3, 9, body); s.rect(cx - 2, 5, cx + 2, 5, body)
            s.disc(cx + 0.5, 10.5, 2.5, "n"); s.px(cx, 10, "c")
        s.px(24, 5, "m"); s.px(2, 6, "r")
        s.px(0, 9, "c"); s.px(27, 9, "c")                      # bumpers
        snow_cap(s, 1)
        return s
    return draw


def bulli(lower, shade):
    """A split-screen microbus: two-tone, white over colour, a V on its nose."""
    def draw():
        s = Sprite(34, 17)
        s.rect(2, 0, 31, 7, "w"); s.rect(1, 1, 32, 7, "w")
        s.rect(1, 8, 32, 13, lower); s.rect(2, 13, 31, 13, shade)
        for x in (4, 10, 16, 22):
            s.rect(x, 2, x + 4, 5, "g")
        s.rect(29, 2, 31, 5, "g")                              # the split screen, edge-on
        s.rect(26, 2, 27, 6, "g")
        s.rect(1, 7, 32, 7, lower)                             # the V's sweep
        s.rect(31, 6, 32, 9, lower); s.px(32, 9, "w")
        s.px(32, 10, "m"); s.px(1, 9, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 14.5, 2.6, "n"); s.px(cx, 14, "c")
        s.rect(0, 12, 0, 12, "c"); s.rect(33, 12, 33, 12, "c")
        snow_cap(s, 2)
        return s
    return draw


# ------------------------------------------------- far off, on the wooded hill
# Small and plain, no outline: drawn into the hill range (js/scene.js).
def burg():
    """A castle: a curtain wall on a crag, a keep, a hall, a round tower."""
    s = Sprite(36, 30)
    s.rect(1, 26, 34, 29, "C"); s.rect(20, 27, 34, 29, "d")   # the crag
    s.rect(2, 16, 33, 26, "e"); s.rect(28, 16, 33, 26, "E")   # curtain wall
    for x in range(2, 34, 2):
        s.px(x, 15, "e")
    s.rect(8, 5, 15, 26, "e"); s.rect(14, 5, 15, 26, "E")     # the keep
    s.gable(7, 16, 0, 5, "w", "W"); s.rect(7, 5, 16, 5, "R")
    s.rect(17, 10, 29, 26, "e"); s.rect(27, 10, 29, 26, "E")  # the hall
    s.gable(16, 30, 4, 10, "w", "W"); s.rect(16, 10, 30, 10, "R")
    s.rect(30, 12, 34, 26, "e"); s.rect(33, 12, 34, 26, "E")  # a round tower
    s.gable(29, 35, 6, 12, "w", "W"); s.rect(29, 12, 35, 12, "R")
    for x, y in ((10, 8), (13, 8), (11, 13), (11, 19), (32, 16)):
        s.rect(x, y, x, y + 1, "S")
    for x in range(19, 28, 3):
        s.px(x, 13, "S"); s.px(x, 18, "S")
    s.rect(21, 22, 24, 26, "S"); s.rect(22, 21, 23, 21, "S")  # the gate
    return s


def fernchalet():
    """A farmhouse far off: plaster below, timber above, a snowy roof."""
    s = Sprite(17, 12)
    s.rect(1, 8, 15, 11, "e"); s.rect(14, 8, 15, 11, "E")
    s.rect(1, 5, 15, 7, "b")
    s.gable(0, 16, 0, 5, "w", "W"); s.rect(0, 5, 16, 5, "B")
    for x in (4, 8, 12):
        s.px(x, 9, "S"); s.px(x, 6, "a")
    return s


def kapelle():
    """A chapel: white walls, a slim tower with a pointed snowy cap."""
    s = Sprite(14, 19)
    s.rect(1, 12, 12, 18, "e"); s.rect(11, 12, 12, 18, "E")
    s.gable(0, 13, 8, 12, "w", "W"); s.rect(0, 12, 13, 12, "S")
    s.rect(2, 5, 5, 18, "e"); s.rect(5, 5, 5, 18, "E")
    s.gable(1, 6, 0, 5, "w", "W"); s.px(3, 0, "Y")
    s.px(3, 7, "S"); s.rect(8, 14, 8, 15, "S"); s.rect(3, 15, 4, 18, "B")
    return s


def cloud(w, h, blobs):
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "w" if y < h - 4 else "W" if y < h - 2 else "c")
        return s
    return make


def paraglider():
    """A paraglider seen side-on, flying right: the wing's profile, an
    arched airfoil with its blunt leading edge ahead and thin trailing
    edge behind, in red and yellow cells; the lines fanning down to the
    pilot sitting back in his harness, legs out in front."""
    s = Sprite(24, 19)
    x0, x1 = 1, 22                                             # trailing edge .. leading edge
    for x in range(x0, x1 + 1):
        u = (x1 - x) / (x1 - x0)                               # 0 at the nose, 1 at the tail
        mid = 2.6 - 1.4 * math.sin(math.pi * min(1, u * 1.15)) + 1.2 * u   # arched, the tail drooping
        half = 0.6 + 1.6 * math.sqrt(u) * (1 - u) * 1.9 if u > 0.03 else 0.9
        top, bot = int(round(mid - half)), int(round(mid + half))
        c = "r" if (x // 3) % 2 == 0 else "y"
        s.rect(x, top, x, bot, c)
        s.px(x, bot, "R" if c == "r" else "Y")                 # the shaded underside
        if x == x1:
            s.px(x, top, "w")                                  # light on the nose
    for xa, ya in ((4, 5), (9, 4), (15, 3), (20, 3)):          # the lines, from under the wing to his risers
        for y in range(ya + 1, 11):
            t = (y - ya) / (11 - ya)
            s.px(int(round(xa + (13.5 - xa) * t)), y, "c")
    PILOT = [                      # sitting in his harness, facing right: helmet, orange jacket,
        "...ww..",                 # a hand up on the brake, thighs out level, shins hanging, boots
        "...wq..",
        "..oooq.",
        "..ooo..",
        ".ddSSSS",                 # (d: the harness's seat, S: dark trousers)
        ".ddd..S",
        "......kk",
    ]
    for dy, row in enumerate(PILOT):
        for dx, k in enumerate(row):
            if k != ".":
                s.px(10 + dx, 11 + dy, k)
    return s


def chough(pose):
    """An alpine chough, black with a yellow beak: gliding (pose 0), wings
    up (1) or down (2), fingered wingtips."""
    s = Sprite(15, 8)
    s.rect(5, 3, 9, 4, "k"); s.rect(10, 3, 11, 3, "k"); s.px(12, 3, "y")   # body, head, beak
    s.px(3, 3, "k"); s.px(3, 4, "k"); s.px(4, 4, "k")                     # tail
    s.px(7, 5, "r")                                                        # legs tucked
    if pose == 1:
        for i in range(5):
            s.px(6 - i, 2 - i // 2, "k"); s.px(8 + i, 2 - i // 2, "k")
        s.px(1, 0, "S"); s.px(13, 0, "S")
    elif pose == 2:
        for i in range(5):
            s.px(6 - i, 5 + i // 2, "k"); s.px(8 + i, 5 + i // 2, "k")
        s.px(1, 7, "S"); s.px(13, 7, "S")
    else:
        for i in range(6):
            s.px(6 - i, 2, "k"); s.px(8 + i, 2, "k")
        s.px(0, 1, "S"); s.px(14, 1, "S")
    return s


SKY = {
    "cloud1": cloud(34, 13, [(10, 8, 8, 5), (19, 6, 9, 6), (27, 8, 6, 5)]),
    "cloud2": cloud(22, 9, [(7, 6, 6, 3), (13, 4, 7, 4), (18, 6, 4, 3)]),
    "cloud3": cloud(46, 14, [(9, 9, 8, 5), (19, 6, 9, 7), (30, 7, 9, 6), (39, 9, 6, 4)]),
    "paraglider": (paraglider, {"glide": 4}),   # flies right, 4 art px/s (js/scene.js); by day only (sky_hide)
    "chough": lambda: chough(0),
    "chough_f1": lambda: chough(1),
    "chough_f2": lambda: chough(2),
}

AMB = {"wheels": WHEELS,
       "headlamp": [62, 15]}          # after dark its beam lights the road (js/scene.js beamArt)
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}
WIRES = {"wires": [[-6, 2], [6, 2]]}

SPRITES = {
    # Cities: the hospital, old-town houses, a grand hotel, a cathedral, blocks.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "altbau_ochre": (altbau("E", "b", "w"), 3, "city"),
    "altbau_cream": (altbau("e", "E", "w"), 3, "city"),
    "altbau_blue": (altbau("m", "g", "w"), 2, "city"),
    "altbau_green": (altbau("L", "l", "e"), 1, "city"),
    "grand_hotel": (grand_hotel, 2, "city"),
    "dom": (lambda: church(True), 1, "city", {"grand": True, "once": True}),
    "wohnblock": (wohnblock, 3, "city"),
    # Villages.
    "clinic": (clinic, 0, "town", {"door": 48}),
    "house_chalet": (chalet("e", "E", "b", "F", "B"), 4, "town", {"door": 19}),
    "house_larch": (chalet("w", "W", "B", "R", "S"), 3, "town", {"door": 19}),
    "house_ochre": (chalet("E", "b", "b", "F", "d"), 3, "town", {"door": 19}),
    "church": (lambda: church(False), 1, "town"),
    "gasthaus": (gasthaus, 2, "town"),
    "baeckerei": (baeckerei, 2, "town"),
    "apotheke": (apotheke, 2, "town"),
    "feuerwehr": (feuerwehr, 1, "town"),
    # Open country.
    "spruce": (spruce(20, 44), 5, "country"),
    "spruce_small": (spruce(13, 26), 4, "country"),
    "spruce_tall": (spruce(24, 62), 2, "country"),
    "granite": (granite, 2, "country"),
    "heustadel": (heustadel, 2, "country"),
    "fence": (fence, 3, "country"),
    "holzstoss": (holzstoss, 2, "country"),
    "schneemann": (schneemann, 1, "country"),
    "marterl": (marterl, 1, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", WIRES),
    # Street things.
    "fichte": (fichte, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "hydrant": (hydrant, 2, "street"),
    "bench": (bench, 2, "street"),
    "bus_stop": (bus_stop, 1, "street"),
    "flower_trough": (flower_trough, 2, "street"),
    "brunnen": (brunnen, 1, "street"),
    "maibaum": (maibaum, 1, "street"),
    # Far off, on the wooded hill (no outline: they are distant).
    "burg": (burg, 2, "far", {"outline": False}),
    "fernchalet": (fernchalet, 4, "far", {"outline": False}),
    "kapelle": (kapelle, 2, "far", {"outline": False}),
    # Parked.
    "car_kombi": (kombi("c", "C"), 3, "parked"),
    "car_hatch": (hatch("r", "R"), 2, "parked"),
    "car_sedan": (sedan("H", "U"), 2, "parked"),
    "car_kombi_green": (kombi("F", "f"), 1, "parked"),
    "car_neunelfer": (neunelfer("r", "R"), 2, "parked"),
    "car_neunelfer_silver": (neunelfer("c", "C", wing=True), 1, "parked"),
    "car_neunelfer_yellow": (neunelfer("y", "Y"), 1, "parked"),
    "car_kaefer": (kaefer("G", "H"), 2, "parked"),
    "car_kaefer_cream": (kaefer("e", "E"), 1, "parked"),
    "car_bulli": (bulli("o", "b"), 1, "parked"),
    "car_bulli_green": (bulli("F", "f"), 1, "parked"),
    # Vehicles.
    "ambulance": (lambda: ambulance(None), 0, "vehicle", dict(AMB, frame="parked")),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", dict(AMB, frame="flash")),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", dict(AMB, frame="flash")),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", dict(HELI, frame="heli_parked")),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: rotor(66, "r"), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: rotor(44, "r"), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: rotor(16, "r"), 0, "rotor", {"outline": False}),
    "tail_rotor1": (lambda: tail_rotor(0), 0, "rotor", {"outline": False}),
    "tail_rotor2": (lambda: tail_rotor(1), 0, "rotor", {"outline": False}),
    "wheel1": (lambda: wheel(0), 0, "wheel"),
    "wheel2": (lambda: wheel(1), 0, "wheel"),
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
# Crashes of its own cars (tools/scenery.py crashed()), beside the shared `wreck`.
SPRITES.update(wrecks_of({"neunelfer": neunelfer("r", "R"), "kaefer": kaefer("G", "H"),
                          "kombi": kombi("c", "C"), "bulli": bulli("o", "b"), "sedan": sedan("H", "U")},
                         flips=("kaefer", "sedan")))



# ------------------------------------------------------------ day and night
# As in tools/seattle.py: the light follows the player's clock (js/scene.js
# clockPhase). Day is LOOK; late afternoon, sunset (alpenglow on the
# peaks: the Alps' own word), dusk and night recolour the whole scene
# through a palette map and have their own look; `lights` phases keep each
# sprite's lit pixels (`lights()` below): windows, lanterns, signs, beacons.
INK = "#1c1a24"
NAVY, BLUE, SKYB, PALE, HAZE = "#1d3f73", "#2f6db5", "#5c9ee0", "#9cc8f0", "#d4ecfa"
WHITE, SNOWSH, SILVER = "#ffffff", "#e8eef5", "#b8c6d6"
GRANITE, SLATE, IRON = "#7d8796", "#545d6b", "#363c47"
SPRUCE, FOREST, MEADOW, SPRING = "#1f4a2c", "#2f6b3a", "#4f9a45", "#8cc657"
LARCH, TIMBER, WOOD = "#4a2e1c", "#7a4a28", "#b07a45"
PLASTER, OCHRE = "#f4ead2", "#d9c49a"
RED, REDSH, ORANGE, YELLOW, GOLD = "#c8202e", "#8a1620", "#f08a24", "#ffd23f", "#c99a1a"
BEACON, SKIN, VERDI, LAKE, LAKED, PINK = "#1e4fd8", "#f2c39b", "#5fa59a", "#2aa7b8", "#17707f", "#e86a9a"

GOLDEN_MAP = ramp_map([                  # low sun: the snow warms to cream, its shade to ochre
    (WHITE, PLASTER), (HAZE, PLASTER), (SNOWSH, OCHRE), (SILVER, OCHRE),
])
DUSK_MAP = ramp_map([                    # the blue hour: snow goes blue-grey, all a step darker
    (WHITE, SILVER), (SNOWSH, PALE), (HAZE, PALE), (PALE, SKYB), (SKYB, BLUE), (BLUE, NAVY),
    (SILVER, GRANITE), (GRANITE, SLATE), (SLATE, IRON), (IRON, INK),
    (FOREST, SPRUCE), (MEADOW, FOREST), (SPRING, MEADOW),
    (TIMBER, LARCH), (WOOD, TIMBER), (PLASTER, OCHRE), (OCHRE, WOOD),
    (RED, REDSH), (REDSH, LARCH), (ORANGE, TIMBER), (YELLOW, GOLD), (GOLD, TIMBER),
    (SKIN, WOOD), (VERDI, LAKED), (LAKE, LAKED), (LAKED, NAVY), (PINK, REDSH), (BEACON, NAVY),
])
NIGHT_MAP = ramp_map([                   # moonlight: the snow a cold grey-blue, the rest near black
    (WHITE, GRANITE), (SNOWSH, SLATE), (SILVER, SLATE), (HAZE, BLUE), (PALE, BLUE), (SKYB, NAVY),
    (BLUE, NAVY), (NAVY, INK), (GRANITE, IRON), (SLATE, IRON), (IRON, INK),
    (SPRUCE, INK), (FOREST, SPRUCE), (MEADOW, SPRUCE), (SPRING, FOREST),
    (LARCH, INK), (TIMBER, LARCH), (WOOD, LARCH), (PLASTER, GRANITE), (OCHRE, SLATE),
    (RED, REDSH), (REDSH, LARCH), (ORANGE, REDSH), (YELLOW, GOLD), (GOLD, TIMBER),   # the helicopter stays yellow
    (BEACON, NAVY), (SKIN, TIMBER), (VERDI, LAKED), (LAKE, LAKED), (LAKED, NAVY), (PINK, REDSH),
])
# Headlamp light (js/scene.js beamArt): each colour a step brighter, the
# greys warming to amber; the beam applies it up to three times.
LIGHT_MAP = ramp_map([
    (INK, LARCH), (IRON, TIMBER), (SLATE, WOOD), (GRANITE, OCHRE), (SILVER, PLASTER), (SNOWSH, PLASTER),
    (PLASTER, WHITE), (OCHRE, PLASTER), (WOOD, OCHRE), (TIMBER, WOOD), (LARCH, TIMBER), (WHITE, WHITE),
    (NAVY, BLUE), (BLUE, SKYB), (SKYB, PALE), (PALE, HAZE), (HAZE, WHITE),
    (SPRUCE, FOREST), (FOREST, MEADOW), (MEADOW, SPRING), (SPRING, OCHRE),
    (REDSH, RED), (RED, ORANGE), (ORANGE, YELLOW), (YELLOW, PLASTER), (GOLD, YELLOW),
    (LAKED, LAKE), (LAKE, HAZE), (VERDI, SPRING), (PINK, SKIN), (SKIN, PLASTER), (BEACON, SKYB),
])

NIGHT_SKY = {"sky_hide": ["paraglider"]}
PHASES = {   # `up`: the phase holds while the sun has at most this many hours left up (< 0: down)
    "late": {"up": 2.0, "map": {}, "lights": False, "look": recolour(LOOK, {}, {
        "sky": [NAVY, BLUE, SKYB, PLASTER, YELLOW],
        "sun": {"colours": [WHITE, YELLOW], "halo": PLASTER, "slices": False, "share": 0.047, "r": [7, 13]},
        "ranges": [{"snow": PLASTER, "snow_shade": HAZE}, {"snow": PLASTER}, {}, {}],
        "glints": [WHITE, YELLOW, PLASTER],
    })},
    "golden": {"up": 0.9, "map": GOLDEN_MAP, "lights": False, "look": recolour(LOOK, GOLDEN_MAP, {
        "sky": [NAVY, SKYB, PINK, ORANGE, YELLOW],
        "sun": {"colours": [YELLOW, ORANGE], "halo": YELLOW, "slices": False, "share": 0.05, "r": [8, 14]},
        "ranges": [   # Alpenglühen: the far peaks pink, the near ones rose and rust
            {"snow": SKIN, "snow_shade": PINK, "rock": PINK, "rock_shade": REDSH, "rock_dark": REDSH, "foot": SKIN},
            {"snow": PLASTER, "snow_shade": PINK, "rock": TIMBER, "rock_shade": SLATE, "rock_dark": IRON, "foot": OCHRE},
            {},
            {},
        ],
        "glints": [YELLOW, ORANGE, PLASTER],
    })},
    "dusk": {"up": -0.1, "map": DUSK_MAP, "lights": True, "look": recolour(LOOK, DUSK_MAP, dict(NIGHT_SKY, **{
        "sky": [INK, NAVY, BLUE, PINK, ORANGE],
        "sun": {"hidden": True, "colours": [ORANGE, ORANGE], "share": 0.05, "r": [8, 14]},
        "stars": [HAZE], "star_count": 14,
        "light": LIGHT_MAP,
        "ranges": [   # the last light still pink on the highest snow, blue shadow below
            {"snow": PINK, "snow_shade": SKYB, "rock": BLUE, "rock_shade": NAVY, "rock_dark": NAVY, "foot": BLUE},
            {"snow": PALE, "snow_shade": SKYB, "rock": SLATE, "rock_shade": IRON, "rock_dark": INK, "foot": SKYB},
            {},
            {},
        ],
        "glints": [PINK, ORANGE, PALE],
    }))},
    "night": {"up": -0.75, "map": NIGHT_MAP, "lights": True, "look": recolour(LOOK, NIGHT_MAP, {
        "sky_hide": ["paraglider", "chough"],                  # the choughs gone to roost
        "sky": [INK, NAVY, NAVY, BLUE],
        "sun": {"moon": True, "colours": [HAZE, HAZE], "slices": False, "share": 0.03, "r": [5, 9]},
        "stars": [HAZE, SNOWSH, YELLOW, SILVER], "star_count": 80,
        "meteor": [HAZE, SNOWSH, SILVER],                      # a shooting star: head, trail, tail
        "light": LIGHT_MAP,
        "ranges": [   # moonlit snow on the peaks, a pale glow over the dark valleys
            {"snow": SILVER, "snow_shade": GRANITE, "rock": BLUE, "rock_shade": NAVY, "rock_dark": INK, "foot": NAVY},
            {"snow": GRANITE, "snow_shade": SLATE, "rock": IRON, "rock_shade": INK, "rock_dark": INK, "foot": IRON},
            {"tree": INK, "tree_lit": INK, "snow": IRON, "snow_shade": INK, "foot": INK},
            {"tree": INK, "tree_lit": SPRUCE, "snow": SLATE, "snow_shade": IRON, "foot": IRON},
        ],
        "glints": [HAZE, SKYB, YELLOW],
    })},
}


# ------------------------------------------------------------------ weather
# As in tools/seattle.py (js/scene.js weatherAt): every WEATHER_MIN minutes
# the weather may change - clear, cloudy, snowing, a blizzard - by day and
# at night; late afternoon, sunset and dusk stay clear. Snow falls on the
# rain canvas (look.rain with `flake`: drifting flakes, no splashes); snow
# and blizzards turn the headlamps on (`light`), a blizzard the windows too.
WEATHER_MIN = 5
WEATHER_ODDS = [["clear", 0.42], ["cloudy", 0.26], ["snowy", 0.2], ["blizzard", 0.12]]

GREY_DAY = ramp_map([(SPRING, MEADOW), (HAZE, SNOWSH)])   # flat light: no glare off the snow
GREY_CLOUDS = ramp_map([(WHITE, SNOWSH), (SNOWSH, SILVER), (SILVER, GRANITE)])
SNOW_CLOUDS = ramp_map([(WHITE, SILVER), (SNOWSH, GRANITE), (SILVER, SLATE)])
STORM_CLOUDS = ramp_map([(WHITE, GRANITE), (SNOWSH, SLATE), (SILVER, IRON), (HAZE, SLATE), (PALE, IRON)])
NIGHT_CLOUDS = ramp_map([(WHITE, IRON), (SNOWSH, IRON), (SILVER, INK)])

_DAY, _NIGHT = LOOK, PHASES["night"]["look"]
_NO_SUN = {"hidden": True, "colours": [WHITE, WHITE], "share": 0.04, "r": [7, 13]}
SNOW = {"drops": 360, "colours": [WHITE, SNOWSH], "len": 1, "speed": 75, "slant": 0.25, "splashes": 0,
        "flake": {"sway": 1.6, "big": 0.18}}
BLIZZARD = {"drops": 900, "colours": [WHITE, SNOWSH, WHITE], "len": 1, "speed": 170, "slant": 1.4, "splashes": 0,
            "flake": {"sway": 0.8, "big": 0.3}}
NIGHT_SNOW = dict(SNOW, colours=[SILVER, GRANITE])
NIGHT_BLIZZARD = dict(BLIZZARD, colours=[SILVER, GRANITE, SLATE])
WEATHER = {
    "cloudy": {
        "day": {"map": GREY_DAY, "sky_map": GREY_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, GREY_DAY, {}), {
            "sky": [SLATE, GRANITE, SILVER, SNOWSH], "sun": _NO_SUN, "overcast": 12,
            "ranges": [ghost(SNOWSH, SILVER), {"snow": SNOWSH, "snow_shade": SILVER}, {}, {}],
            "glints": [SNOWSH, SILVER, GRANITE]})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, IRON], "sun": _NO_SUN, "star_count": 0, "overcast": 12,
            "ranges": [ghost(IRON, IRON), {}, {}, {}]})},
    },
    "snowy": {
        "day": {"map": GREY_DAY, "sky_map": SNOW_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, GREY_DAY, {}), {
            "sky": [GRANITE, SILVER, SNOWSH, SNOWSH], "sun": _NO_SUN, "overcast": 16,
            "sky_hide": ["paraglider"], "light": LIGHT_MAP,
            "ranges": [ghost(SNOWSH, SNOWSH), {"snow": SNOWSH, "snow_shade": SILVER, "rock": SILVER,
                                               "rock_shade": GRANITE, "rock_dark": GRANITE, "foot": SNOWSH}, {}, {}],
            "road": GRANITE, "glints": [SNOWSH, SILVER, WHITE], "rain": SNOW})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, IRON], "sun": _NO_SUN, "star_count": 0, "overcast": 16,
            "ranges": [ghost(IRON, IRON), {}, {}, {}], "rain": NIGHT_SNOW})},
    },
    "blizzard": {
        "day": {"map": DUSK_MAP, "sky_map": STORM_CLOUDS, "lights": True, "look": look_over(PHASES["dusk"]["look"], {
            "sky": [SLATE, GRANITE, SILVER, SILVER], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "sky_hide": ["paraglider", "chough"],
            "ranges": [ghost(SILVER, SILVER), ghost(SILVER, GRANITE), {}, {}],
            "glints": [GRANITE, SLATE, SILVER], "rain": BLIZZARD})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, IRON, IRON], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "sky_hide": ["paraglider", "chough"],
            "ranges": [ghost(IRON, IRON), ghost(IRON, INK), {}, {}], "rain": NIGHT_BLIZZARD})},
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

    def windows(share=0.6, keys="gG", lit=("e", "y"), most=None):
        """Panes (runs of glass, `most` pixels at most) lit by chance."""
        for i, comp in enumerate(components(g, set(keys))):
            if most and len(comp) > most:
                continue
            if ((name_seed(name) + i * 17) * 2654435761 + 12345) % 4294967296 / 4294967296 < share:
                top = min(y for _, y in comp)
                for x, y in comp:
                    keep(x, y, lit[0] if y == top else lit[1])

    if role == "fx":
        where(lambda x, y, k: True)
    elif name.startswith("ambulance"):     # beacons, headlamps, the tail lamp
        where(lambda x, y, k: (y <= 1 and k in "uUm") or k == "y" or (x == 0 and k == "r"))
    elif name.startswith("helicopter"):
        where(lambda x, y, k: k in "uUm" and y in (0, 18))
    elif role == "parked":
        where(lambda x, y, k: k == "y" and x >= W - 3 or (k == "r" and x <= 2))
    elif name == "lamp":
        where(lambda x, y, k: k == "y")
    elif name == "marterl":                # a candle in the shrine
        where(lambda x, y, k: k == "y")
    elif name == "bus_stop":
        where(lambda x, y, k: k in "gm" or k == "y")
    elif role == "far":                    # pinpricks of window in the distance
        windows(share=0.9, keys="S", lit=("y", "y"), most=2)
    elif role in ("city", "town"):
        if name in ("hospital", "clinic"):     # the H sign
            top = 2 if name == "hospital" else 15
            where(lambda x, y, k: 5 <= x <= 16 and top <= y <= top + 9 and k in "Uw")
        elif name == "apotheke":               # the red A
            where(lambda x, y, k: 22 <= x <= 31 and 11 <= y <= 20 and k in "rw")
        elif name == "gasthaus":
            where(lambda x, y, k: k == "y" and y >= 36 or (k == "y" and x <= 4))
        elif name in ("church", "dom"):        # the clock faces
            where(lambda x, y, k: k == "y")
        windows(share=0.65 if role == "town" else 0.55)
    return out
