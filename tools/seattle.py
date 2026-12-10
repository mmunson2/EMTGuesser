# -*- coding: utf-8 -*-
"""The Seattle scenery level -> js/scenery.js (built by tools/scenery.py).

A clear summer day in the Pacific Northwest, the mountain out: a lone
glaciated volcano (Rainier, now and then a smaller one) far off over the
snowy Cascades, whose lower slopes go dark with forest, then a hill of
Douglas firs where a fire lookout, a farm or a red barn stands now and
then (role "far"). Cities: the Space Needle, Smith Tower, the Public Market
with its red sign and clock, the Great Wheel, black and green glass
towers, Pioneer Square brick blocks, a coffee house and colour-panelled
apartments; neighbourhoods of Craftsman bungalows, an espresso stand, a
brewery, Saint Rat's chapel (a stained-glass window) and a fire station; Douglas firs, western
red cedars, sword ferns, mossy boulders and logs, old-growth stumps, a
berry stand and a green road sign in the country. The road runs beside
Puget Sound (a driftwood beach, grey-green water). A fire-department box
ambulance (white, red stripe, red and white beacons), a white-and-navy air
ambulance; a floatplane and gulls in the sky.

Same roles and engine names as the vaporwave level (see tools/scenery.py),
its own sizes and anchors. Every colour is from palette.SEATTLE.
"""
import math

import palette
from scenery import Sprite, wheel, heart, sparkle, cross, stretcher, rotor, tail_rotor, wrecks_of
from murica import text, text_w

PALETTE = {                           # all from palette.SEATTLE
    "k": "#1a1c22", "n": "#1a1c22",   # outline, tyres
    "U": "#24508a", "H": "#3f7cc0", "G": "#79aee0", "g": "#b5d6f0", "m": "#e2f0f8",   # blues, glass
    "w": "#ffffff", "W": "#dfe5ea", "c": "#aab4bf",   # white, shade, silver
    "C": "#7a8590", "d": "#535c66", "S": "#363c44",   # granite, slate, iron
    "f": "#183a2a", "F": "#24573a", "l": "#3d7a45", "L": "#79a85a",   # fir to moss
    "B": "#3e2a1e", "b": "#6e4a30", "a": "#a8784a",   # bark, cedar, fresh wood
    "e": "#efe4c8", "E": "#c9b28a",   # terra cotta cream, driftwood
    "r": "#d02a30", "R": "#8a1e22",   # signal red
    "o": "#f0862a",                   # the Needle's orange
    "y": "#f2c640",                   # yellow
    "u": "#1f2e5a",                   # navy
    "q": "#eebd96",                   # skin
    "z": "#2a6f8a", "Z": "#164a62",   # water
    "x": "#9a3c2c", "X": "#5e2a22",   # brick
    "p": "#e07aa0",                   # rhododendron
}
palette.check(PALETTE, "seattle PALETTE", palette.SEATTLE)

LOOK = {
    "page": "#24508a",
    "sky": ["#24508a", "#3f7cc0", "#79aee0", "#b5d6f0", "#e2f0f8"],
    "stars": [], "star_count": 0,
    "sun": {"colours": ["#ffffff", "#ffffff"], "halo": "#e2f0f8", "slices": False,
            "share": 0.045, "r": [7, 13], "x": 0.18, "top": 0.16},
    "clouds": 6,                      # one per sky sprite in order (cloud1-3, floatplane, gull), then cloud1 again
    # Painted ranges (js/scene.js rangeTile). The far one is a lone volcano
    # per slot (`volcano`), hazed blue, glaciers down its flanks; then the
    # Cascades, snow on the peaks, their feet dark with forest; then a hill
    # of firs with no snow (`ground`, `tip`).
    "ranges": [
        {"style": "massif", "volcano": {"slope": 0.72, "round": 34, "share": 0.9, "big": 0.6, "shoulder": [52, 13]},
         "spread": 640, "rise": 18, "height": 104, "snowline": 66,
         "snow": "#ffffff", "snow_shade": "#b5d6f0", "rock": "#3f7cc0", "rock_shade": "#24508a",
         "rock_dark": "#24508a", "foot": "#b5d6f0", "mist": [14, 44], "depth": 0.012, "seed": 3.3},
        {"style": "massif", "rise": 34, "height": 74, "spread": 44, "snowline": 50,
         "snow": "#ffffff", "snow_shade": "#b5d6f0", "rock": "#7a8590", "rock_shade": "#535c66",
         "rock_dark": "#363c44", "foot": "#24573a", "mist": [24, 50], "depth": 0.04, "seed": 2.6},
        # Foothills: a taller ridge thick with firs, darker with distance,
        # between the Cascades and the near hill; it hides the mountains'
        # feet when the camera rises with the helicopter.
        {"style": "forest", "rise": 22, "height": 30, "stretch": 1.7, "clearings": 0.93, "tree_rows": 10,
         "tree": "#183a2a", "tree_lit": "#24573a", "snow": "#24573a", "snow_shade": "#183a2a",
         "ground": "#24573a", "ground_shade": "#183a2a", "tip": "#24573a", "tip_shade": "#183a2a",
         "foot": "#183a2a", "mist": [18, 30], "depth": 0.08, "seed": 7.7},
        {"style": "forest", "rise": 6, "height": 24, "stretch": 1.0, "clearings": 0.86, "tree_rows": 5,
         "tree": "#183a2a", "tree_lit": "#24573a", "snow": "#3d7a45", "snow_shade": "#24573a",
         "ground": "#3d7a45", "ground_shade": "#24573a", "tip": "#3d7a45", "tip_shade": "#24573a",
         "foot": "#24573a", "landmarks": {"share": 0.4}, "depth": 0.15, "seed": 5.1},
    ],
    # A grassy verge, grey pavement, then Puget Sound: a beach of driftwood
    # and pebbles, surf, grey-green water.
    "verge": "#3d7a45", "grit": "#24573a",
    "sidewalk": "#aab4bf", "joint": "#7a8590", "walk_edge": "#dfe5ea",
    "curb": "#7a8590", "road": "#363c44", "centre": "#f2c640", "road_edge": "#ffffff",
    "sand": "#c9b28a", "flecks": ["#7a8590", "#a8784a", "#dfe5ea"], "surf": "#ffffff",
    "sea": ["#2a6f8a", "#164a62", "#1f2e5a"], "glints": ["#ffffff", "#b5d6f0", "#79aee0"],
    "wire": "#1a1c22", "smoke": ["#dfe5ea", "#aab4bf"],
    "tree": "street_fir", "tree_share": {"town": 0.3, "city": 0.12},
    # Between towns, stands of firs and cedars (js/scene.js countryside).
    "forest": {"trees": ["douglas_fir", "douglas_fir_tall", "fir_small", "cedar"], "step": [8, 17], "share": 0.7},
}


def rnd(n):
    """A fixed pseudo-random 0..1 for n."""
    return ((n * 2654435761 + 12345) % 4294967296) / 4294967296


def siding(s, x0, y0, x1, y1, c, line, step=2):
    """Lap siding: a wall of `c` with a `line` every `step` rows."""
    s.rect(x0, y0, x1, y1, c)
    for y in range(y0 + 1, y1 + 1, step):
        s.rect(x0, y, x1, y, line)


def window(s, x, y, w, h, trim=None):
    if trim:
        s.rect(x - 1, y - 1, x + w, y + h, trim)
    s.window(x, y, w, h)


# ---------------------------------------------------------------- the ambulance
# A Medic One box ambulance: a tall white box behind a pickup cab, a red
# stripe the length of it, a blue star of life on the box, red and white beacons.
AMB_W, AMB_H = 64, 27
WHEELS = [[12, 25], [52, 25]]
WHEEL_R = 5.5


STAR_OF_LIFE = [             # six blue arms, a white staff with a snake round it
    ".....HHH.....",
    ".....HwH.....",
    "HH...HwH...HH",
    "HHHH.HwH.HHHH",
    ".HHHHHwHHHHH.",
    "...HHwwHHH...",
    ".....HwH.....",
    "...HHHwwHH...",
    ".HHHHHwHHHHH.",
    "HHHH.HwH.HHHH",
    "HH...HwH...HH",
    ".....HwH.....",
    ".....HHH.....",
]


def star_of_life(s, x0, y0):
    for y, row in enumerate(STAR_OF_LIFE):
        for x, ch in enumerate(row):
            if ch != ".":
                s.px(x0 + x, y0 + y, ch)


def ambulance(lights):
    s = Sprite(AMB_W, AMB_H)
    s.rect(1, 1, 41, 23, "w"); s.rect(1, 1, 41, 1, "W")        # the box
    s.rect(41, 1, 41, 23, "W")
    # The cab: roof, raked windscreen, bonnet.
    for y in range(7, 24):
        x1 = 50 + min(y - 7, 5) if y < 14 else 62
        s.rect(42, y, x1, y, "w")
    s.rect(42, 7, 50, 7, "W")
    for y in range(8, 14):                                     # side window, windscreen edge-on
        s.rect(45, y, 48 + min(y - 8, 4), y, "g" if y < 10 else "G")
        s.px(50 + min(y - 7, 5), y, "G")
    s.rect(44, 8, 44, 22, "W")                                 # cab door seam
    s.rect(50, 11, 51, 12, "S")                                # mirror
    s.rect(2, 3, 2, 22, "W")                                   # rear door seam
    s.rect(31, 3, 31, 13, "W"); s.rect(40, 3, 40, 22, "W")     # side door
    s.rect(33, 5, 38, 9, "m"); s.rect(33, 5, 38, 5, "W")
    star_of_life(s, 9, 1)
    # The red stripe, a thin navy one under it.
    s.rect(1, 14, 62, 16, "r"); s.rect(1, 17, 62, 17, "u")
    s.rect(59, 14, 62, 15, "y")                                # headlamp
    s.rect(56, 21, 63, 23, "S"); s.rect(0, 20, 1, 23, "S")     # bumpers
    s.rect(0, 10, 0, 13, "r")                                  # tail lamps
    # Beacons: a red-and-white bar over the cab, red on the box's corners.
    lit = {1: (True, False), 2: (False, True)}.get(lights, (False, False))
    a, b = ("r" if lit[0] else "R"), ("r" if lit[1] else "R")
    s.rect(43, 5, 45, 6, a); s.rect(46, 5, 47, 6, "W" if lit[0] or lit[1] else "c"); s.rect(48, 5, 50, 6, b)
    s.rect(1, 0, 3, 0, b); s.rect(38, 0, 40, 0, a)
    if lit[0]:
        s.px(44, 5, "w"); s.px(39, 0, "w")
    if lit[1]:
        s.px(49, 5, "w"); s.px(2, 0, "w")
    for wx, wy in WHEELS:                                      # wheel arches
        for y in range(s.h):
            for x in range(s.w):
                if y >= wy - 7 and math.hypot(x + 0.5 - (wx + 0.5), y + 0.5 - (wy + 0.5)) <= WHEEL_R + 1.2:
                    s.px(x, y, "." if y > 23 else "n")
    return s


def rear_door():
    """The open rear door, edge-on (rows to match the box)."""
    s = Sprite(5, 23)
    s.rect(1, 0, 3, 21, "w"); s.rect(1, 3, 3, 7, "m"); s.rect(1, 13, 3, 15, "r"); s.rect(1, 16, 3, 16, "u")
    return s


# ------------------------------------------------------------- the helicopter
# A white air ambulance with a navy belly and a sky-blue stripe.
HELI_W, HELI_H = 58, 22
HELI_MAST = [34, 0]
HELI_TAIL = [6, 7]
HELI_SKID = 38
HELI_DOOR = 32
HELI_DOOR_AT = [16, 6]


def helicopter(lights):
    s = Sprite(HELI_W, HELI_H)
    s.rect(6, 8, 24, 10, "w"); s.rect(6, 10, 24, 10, "u")      # tail boom
    s.disc(6.5, 7.5, 5.2, "w"); s.disc(6.5, 7.5, 3.4, "S")     # the shrouded tail rotor
    s.rect(4, 0, 8, 2, "u"); s.rect(5, 0, 8, 0, "H")           # fin
    for y in range(s.h):                                       # the cabin
        for x in range(s.w):
            if ((x + 0.5 - 38) / 18) ** 2 + ((y + 0.5 - 11) / 7.6) ** 2 <= 1:
                s.px(x, y, "w")
    for x in range(20, 57):                                    # navy belly
        for y in range(14, 19):
            if s.g[y][x] == "w":
                s.px(x, y, "u")
    for y in range(5, 12):                                     # glazed nose
        for x in range(45, 57):
            if s.g[y][x] == "w":
                s.px(x, y, "g" if y < 8 else "G")
    s.rect(44, 5, 44, 11, "W")
    s.rect(24, 2, 43, 4, "w"); s.rect(26, 2, 41, 2, "W")       # cowling
    s.rect(24, 3, 25, 3, "S"); s.rect(33, 0, 34, 1, "S")
    s.rect(27, 6, 37, 6, "W"); s.rect(27, 6, 27, 13, "W"); s.rect(37, 6, 37, 13, "W")   # door
    s.rect(29, 7, 35, 9, "G"); s.rect(29, 7, 35, 7, "g")
    s.rect(31, 11, 33, 11, "r"); s.px(32, 10, "r"); s.px(32, 12, "r")
    s.rect(18, 12, 26, 12, "H"); s.rect(38, 12, 56, 12, "H")   # the sky-blue stripe
    s.rect(30, 18, 30, 19, "d"); s.rect(46, 18, 46, 19, "d")   # skids
    s.rect(24, 20, 52, 20, "d"); s.px(53, 19, "d"); s.px(54, 18, "d")
    top, belly = ("r", "R") if lights == 1 else ("R", "r") if lights == 2 else ("R", "R")
    s.rect(5, 0, 7, 0, top); s.rect(37, 19, 39, 19, belly)
    if lights == 1:
        s.px(6, 0, "w")
    elif lights == 2:
        s.px(38, 19, "w")
    return s


def heli_door():
    s = Sprite(22, 11)
    s.rect(0, 0, 9, 10, "w"); s.rect(1, 1, 7, 3, "G"); s.rect(1, 1, 7, 1, "g")
    s.rect(1, 8, 8, 10, "u")
    s.rect(9, 0, 9, 10, "W")
    s.rect(11, 0, 21, 10, "S")
    s.rect(13, 3, 15, 8, "d"); s.rect(13, 8, 20, 8, "d")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A fire-department paramedic: navy uniform, yellow reflective band."""
    s = Sprite(9, 14)
    s.rect(3, 1, 5, 1, "B")
    s.rect(3, 2, 5, 4, "q"); s.px(5, 3, "n")
    s.rect(2, 5, 6, 9, "u")
    s.rect(2, 8, 6, 8, "y")
    s.rect(6, 6, 7, 7, "q")
    if step == 0:
        s.rect(2, 10, 3, 12, "S"); s.rect(5, 10, 6, 12, "S")
    else:
        s.rect(3, 10, 5, 12, "S")
    return s


# ------------------------------------------------------------------ the city
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """An art deco brick hospital on the hill: piers of brick between
    window strips, cream trim, a helipad, the emergency entrance."""
    s = Sprite(90, 72)
    s.rect(0, 16, 89, 71, "x"); s.rect(89, 16, 89, 71, "X")
    s.rect(0, 14, 89, 15, "e")
    for x in range(4, 86, 8):                                  # window strips between piers
        s.rect(x, 19, x + 4, 52, "G")
        for y in range(19, 53, 9):
            s.rect(x, y, x + 4, y + 2, "g")
            s.rect(x, y + 7, x + 4, y + 8, "X")
    s.rect(0, 55, 89, 56, "e")
    s.rect(3, 0, 29, 13, "x"); s.rect(29, 0, 29, 13, "X"); s.rect(3, 0, 29, 1, "e")
    s.rect(5, 3, 16, 12, "H")                                  # the H
    s.rect(7, 5, 8, 10, "w"); s.rect(13, 5, 14, 10, "w"); s.rect(9, 7, 12, 8, "w")
    s.rect(20, 5, 28, 13, "e"); s.rect(21, 6, 27, 13, "S"); s.px(26, 10, "y")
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


def space_needle():
    """The Space Needle, all white: a spire, the top house's sloped roof
    under a thin white halo, the glass observation deck and the restaurant
    under it, the ribbed underside narrowing to the core, and three pairs
    of legs pinched at the waist (an hourglass) with ties between them,
    the 100-foot ring low down."""
    W, H = 46, 138
    s = Sprite(W, H)
    cx = (W - 1) / 2
    WAIST, TOP = 76, 34                                        # the legs' narrowest row; where they meet the top

    def span(y, half, c, shade=None, edge=None):
        x0, x1 = int(round(cx - half)), int(round(cx + half))
        for x in range(x0, x1 + 1):
            s.px(x, y, edge if edge and x in (x0, x1) else shade if shade and x > cx + half * 0.45 else c)

    def half_at(y):                                            # the outer legs' line: an hourglass
        if y < WAIST:
            return 4 + ((WAIST - y) / (WAIST - TOP)) ** 1.4 * 5
        return 4 + ((y - WAIST) / (H - 3 - WAIST)) ** 1.6 * 17.5

    s.rect(int(cx) - 1, TOP, int(cx) + 1, H - 3, "c")          # the core, shaded right
    s.rect(int(cx) + 1, TOP, int(cx) + 1, H - 3, "C")
    s.rect(int(cx) - 1, 92, int(cx), 94, "y")                  # an elevator on its way up
    for y in range(TOP, H - 2):                                # legs: outer pair, inner (front) pair
        hw = half_at(y)
        for sx in (-1, 1):
            x = int(round(cx + sx * hw))
            s.px(x, y, "w" if sx < 0 else "W"); s.px(x - sx, y, "W" if sx < 0 else "c")
            if y > WAIST - 6:
                s.px(int(round(cx + sx * (2 + (hw - 2) * 0.45))), y, "W" if sx < 0 else "c")
    for y in range(WAIST + 10, H - 6, 11):                     # ties between the legs
        hw = half_at(y)
        for x in range(int(round(cx - hw)) + 2, int(round(cx + hw)) - 1):
            if abs(x - cx) > 1.5:
                s.px(x, y, "c")
    for y in range(116, 119):                                  # the 100-foot level
        span(y, half_at(y) + 2, "w", "W", "c")
    s.rect(1, H - 2, W - 2, H - 1, "C"); s.rect(1, H - 2, W - 2, H - 2, "c")   # the plinth
    # The top.
    s.rect(int(cx), 0, int(cx) + 1, 7, "c"); s.px(int(cx), 0, "r"); s.px(int(cx) + 1, 0, "r")   # spire, a beacon
    for y in range(8, 12):                                     # its housing
        span(y, 1.5 + (y - 8) * 0.8, "w", "W")
    for y in range(12, 18):                                    # the roof, sloping out
        span(y, 5 + (y - 12) * 2.6, "w", "W")
    span(18, 22, "w", "W"); span(19, 22, "W", "c")            # the halo
    for y in range(20, 24):                                    # the observation deck: glass, mullions
        span(y, 19, "g", "G")
        for x in range(int(cx - 18), int(cx + 19), 3):
            s.px(x, y, "c")
    span(24, 19, "W", "c")
    for y in range(25, 28):                                    # the restaurant, darker glass
        span(y, 18, "G", "H")
        for x in range(int(cx - 17), int(cx + 18), 3):
            s.px(x, y, "c")
    for y in range(28, TOP + 2):                               # the underside: ribs narrowing to the core
        half = 18 - (y - 28) * (18 - 5) / (TOP + 1 - 28)
        span(y, half, "W", "c")
        for r in range(-5, 6):
            s.px(int(round(cx + r * half / 5.5)), y, "c")
    return s


def smith_tower():
    """Smith Tower: a wide white terra cotta block, and rising from its
    middle a narrow tower column, a pyramid crown of windows and a glass
    globe on top. Windows between the piers, one per floor, so they light
    one by one at night."""
    W, H = 38, 126
    s = Sprite(W, H)
    T0, T1 = 10, 27                                            # the tower column's sides
    BASE = 64                                                  # the block's roof row

    def bays(x0, x1, y0, y1):                                  # 2x2 windows between 1px piers, a floor every 3 rows
        for x in range(x0, x1 - 1, 3):
            for y in range(y0, y1 - 1, 3):
                s.rect(x, y, x + 1, y + 1, "G"); s.px(x, y, "g")

    # The block.
    s.rect(0, BASE, W - 1, H - 1, "e"); s.rect(W - 3, BASE, W - 1, H - 1, "E")
    s.rect(0, BASE, W - 1, BASE + 1, "W"); s.rect(0, BASE + 2, W - 1, BASE + 2, "E")   # cornice
    bays(2, W - 3, BASE + 5, 113)
    s.rect(0, 114, W - 1, 115, "E")                            # the ground floor
    s.rect(12, 117, 25, 125, "S"); s.rect(13, 116, 24, 116, "S"); s.window(14, 118, 10, 4)
    # The tower column.
    s.rect(T0, 26, T1, BASE - 1, "e"); s.rect(T1 - 2, 26, T1, BASE - 1, "E")
    s.rect(T0 - 1, 24, T1 + 1, 25, "W"); s.rect(T0 - 1, 26, T1 + 1, 26, "E")   # its cornice
    bays(T0 + 2, T1 - 2, 29, BASE - 2)
    # The pyramid and the globe.
    mid = (T0 + T1) / 2
    for y in range(6, 24):
        half = 1 + (y - 6) * (T1 - T0) / 2 / 17
        for x in range(int(round(mid - half)), int(round(mid + half)) + 1):
            s.px(x, y, "W" if x > mid else "w")
        if y % 3 == 0 and half > 3:
            s.px(int(round(mid - half / 2)), y, "G"); s.px(int(round(mid + half / 2)), y, "G")
    s.disc(mid, 3, 2.4, "g"); s.px(int(mid), 2, "m"); s.px(int(mid), 0, "c")
    return s


def public_market():
    """The Public Market: the red PUBLIC MARKET sign and its clock on the
    roof, a cream arcade of produce stalls under it."""
    W = 98
    s = Sprite(W, 62)
    s.rect(0, 26, W - 1, 61, "e"); s.rect(W - 1, 26, W - 1, 61, "E")
    s.rect(0, 26, W - 1, 27, "E")
    for x in range(5, W - 6, 9):
        window(s, x, 31, 5, 6)
    s.rect(0, 41, W - 1, 42, "F")                              # the market's green trim
    s.rect(1, 44, W - 2, 61, "S")                              # the arcade
    for x in range(1, W - 1, 12):
        s.rect(x, 43, x + 1, 61, "e")
    for x in range(4, W - 4):                                  # produce piled on the stalls
        if (x % 12) > 2:
            s.px(x, 54, "rolyLp"[x % 6]); s.px(x, 53, "rolyLp"[(x * 7) % 6] if x % 3 else "S")
            s.px(x, 55, "a")
    s.rect(2, 56, W - 3, 57, "b")
    for x in range(3, W - 3, 4):                               # flower buckets
        s.px(x, 58, "p" if x % 8 else "y")
    # The sign: two posts, a board, red letters.
    words = "PUBLIC MARKET"
    tw = text_w(words)
    bx0 = (W - tw) // 2 - 3
    s.rect(bx0 + 6, 14, bx0 + 7, 25, "S"); s.rect(bx0 + tw - 1, 14, bx0 + tw, 25, "S")
    s.rect(bx0, 4, bx0 + tw + 5, 13, "w"); s.rect(bx0, 13, bx0 + tw + 5, 13, "W")
    text(s, bx0 + 3, 6, words, "r")
    s.rect(bx0 + 4, 12, bx0 + tw + 1, 12, "r")
    # The clock on its post.
    cx = bx0 - 8
    s.rect(cx, 10, cx + 1, 25, "S")
    s.disc(cx + 1, 7, 6, "r"); s.disc(cx + 1, 7, 4.6, "w")
    s.rect(cx + 1, 4, cx + 1, 7, "k"); s.rect(cx + 1, 7, cx + 3, 7, "k")
    return s


MARKET_ROOF = 26                       # the market building's top row, under its sign


def public_market_plain():
    """The market building alone, no sign or clock: a second market in a
    city (the sign shows once; see "once" in SPRITES)."""
    full = public_market()
    s = Sprite(full.w, full.h - MARKET_ROOF)
    s.g = [row[:] for row in full.g[MARKET_ROOF:]]
    return s


WHEEL_FRAMES = 12                # great_wheel frames over one spoke's turn (js/scene.js put: `frames`)
WHEEL_FRAME_MS = 500             # so a turn round takes 16 * 12 * 0.5 s = 96 s


def great_wheel(frame=0):
    """The Great Wheel on the waterfront: a white rim and spokes, gondolas
    round it, an A-frame. `frame` of WHEEL_FRAMES turns it on by part of
    one spoke's angle (16 spokes, 16 gondolas: the frames loop)."""
    s = Sprite(64, 70)
    cx, cy, r = 31.5, 31.5, 28
    turn = frame * (math.pi / 8) / WHEEL_FRAMES
    for k in range(16):                                        # spokes
        a = k * math.pi / 8 + turn
        for t in range(4, 27):
            s.px(int(cx + math.cos(a) * t), int(cy + math.sin(a) * t), "c")
    for y in range(64):
        for x in range(64):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r - 1.6 <= d <= r:
                s.px(x, y, "w" if x < cx else "W")
    for y in range(int(cy), 68):                               # A-frame legs
        t = (y - cy) / (68 - cy)
        for sx in (-1, 1):
            x = int(round(cx + sx * (2 + t * 17)))
            s.px(x, y, "c"); s.px(x + sx, y, "C")
    s.disc(cx, cy, 3, "C"); s.disc(cx, cy, 1.5, "w")
    for k in range(16):                                        # gondolas, hanging level
        a = k * math.pi / 8 + turn + math.pi / 16
        gx, gy = int(round(cx + math.cos(a) * r - 0.5)), int(round(cy + math.sin(a) * r - 0.5))
        s.rect(gx - 1, gy, gx + 2, gy + 3, "w"); s.rect(gx - 1, gy + 1, gx + 2, gy + 1, "G")
        s.px(gx + 2, gy + 3, "W")
    s.rect(6, 67, 57, 69, "C"); s.rect(6, 67, 57, 67, "c")
    return s


def glass_tower(w, h, glass, mull, lit, steps=True):
    """A downtown glass tower, stepped back near the top (or cut on a slant)."""
    def draw():
        s = Sprite(w, h)
        tiers = [(0, h // 3), (3, h // 3 - 18), (7, h // 3 - 34)] if steps else [(0, 10)]
        for inset, top in tiers:
            s.rect(inset, max(0, top), w - 1 - inset, h - 1, glass)
        if not steps:                                          # a slanted roof
            for x in range(w):
                for y in range(0, 10 - (x * 10) // w):
                    s.px(x, y, ".")
        for y in range(0, h, 3):
            for x in range(w):
                if s.g[y][x] == glass:
                    s.px(x, y, mull)
        for y in range(h):                                     # the sky's reflection, a diagonal sheen
            for x in range(w):
                if s.g[y][x] == glass and 0 <= (x + y * 0.6) % 37 < 5:
                    s.px(x, y, lit)
        s.rect(w - 2, 0, w - 1, h - 1, ".")
        for y in range(h):
            for x in (w - 3,):
                if s.g[y][x] != ".":
                    s.px(x, y, mull)
        s.rect(2, h - 10, w - 5, h - 1, "S"); s.window(5, h - 8, w - 12, 8)
        return s
    return draw


def brick_block(wall, shade, trim):
    """A Pioneer Square block: brick, arched windows, a cornice, a
    storefront with an awning."""
    def draw():
        s = Sprite(40, 60)
        s.rect(0, 4, 39, 59, wall); s.rect(38, 4, 39, 59, shade)
        s.rect(0, 0, 39, 3, trim); s.rect(0, 3, 39, 3, shade)  # cornice
        for x in range(2, 38, 5):
            s.px(x, 1, shade)
        for y in (8, 20, 32):
            for x in (4, 13, 22, 31):
                s.rect(x, y, x + 4, y + 7, "G"); s.rect(x, y, x + 4, y + 2, "g")
                s.rect(x, y - 1, x + 4, y - 1, trim); s.px(x - 1, y, trim); s.px(x + 5, y, trim)
            s.rect(0, y + 9, 39, y + 9, shade)
        s.rect(0, 42, 39, 43, trim)
        for x in range(0, 40):                                 # striped awning
            s.rect(x, 45, x, 47, "r" if (x // 3) % 2 == 0 else "w")
        s.window(3, 49, 20, 10)
        s.rect(27, 49, 34, 59, "b"); s.window(29, 51, 4, 5)
        return s
    return draw


def coffee_house():
    """A corner coffee house in a brick building: a green awning, COFFEE
    over the door, a big window with a cup in it."""
    s = Sprite(38, 48)
    s.rect(0, 4, 37, 47, "X"); s.rect(36, 4, 37, 47, "B")
    s.rect(0, 0, 37, 3, "e")
    for y in (8, 19):
        for x in (4, 14, 24):
            window(s, x, y, 6, 7, "e")
    s.rect(0, 29, 37, 32, "F"); s.rect(0, 32, 37, 32, "f")
    text(s, 7, 28, "COFFEE", "w")
    s.window(2, 35, 20, 11)
    s.rect(8, 40, 11, 43, "w"); s.px(12, 41, "w"); s.rect(9, 38, 9, 39, "W")   # a cup, steaming
    s.rect(26, 34, 33, 47, "b"); s.window(28, 36, 4, 5)
    return s


def apartments():
    """A new mid-rise: colour panels and big windows over shops."""
    s = Sprite(46, 64)
    s.rect(0, 2, 45, 63, "W"); s.rect(44, 2, 45, 63, "c")
    s.rect(0, 0, 45, 1, "S")
    panels = "oHLwCoxH"
    for i, y in enumerate(range(4, 48, 9)):
        for j, x in enumerate(range(2, 44, 7)):
            c = panels[(i * 3 + j * 5) % len(panels)]
            s.rect(x, y, x + 5, y + 7, c)
            if (i + j) % 2 == 0:
                s.window(x + 1, y + 1, 4, 5)
    s.rect(0, 49, 45, 50, "S")
    s.window(2, 52, 18, 11); s.window(24, 52, 18, 11)
    s.rect(21, 52, 22, 63, "S")
    return s


# --------------------------------------------------------- the neighbourhoods
def craftsman(wall, shade, trim, roof):
    """A Craftsman bungalow: a low, wide gable with rafter tails, lap
    siding, a deep porch on tapered columns over stone piers."""
    def draw():
        s = Sprite(42, 34)
        siding(s, 3, 12, 38, 33, wall, shade)
        s.rect(38, 12, 38, 33, shade)
        s.gable(0, 41, 1, 11, roof, "S" if roof != "S" else "B")
        s.rect(0, 11, 41, 11, trim)
        for x in range(1, 41, 4):                              # rafter tails
            s.px(x, 12, trim)
        window(s, 18, 5, 6, 3, trim)                           # attic vent window
        s.rect(1, 17, 40, 18, trim)                            # the porch roof's beam
        for x in (4, 35):                                      # tapered columns on stone piers
            s.rect(x, 19, x + 2, 26, trim); s.rect(x - 1, 23, x + 3, 26, trim)
            s.rect(x - 1, 27, x + 3, 33, "C"); s.px(x, 29, "c"); s.px(x + 2, 31, "c")
        window(s, 9, 21, 6, 6, trim)
        window(s, 27, 21, 5, 6, trim)
        s.rect(17, 21, 23, 33, "b"); s.window(18, 22, 5, 3); s.px(22, 28, "y")
        s.rect(16, 20, 24, 20, trim)
        s.rect(8, 28, 15, 28, "a"); s.rect(26, 28, 33, 28, "a")   # porch rail
        return s
    return draw


def clinic():
    """A neighbourhood clinic: cedar siding and glass, a flat roof, the H."""
    s = Sprite(66, 38)
    siding(s, 1, 8, 64, 37, "a", "b")
    s.rect(64, 8, 64, 37, "b")
    s.rect(0, 5, 65, 7, "S"); s.rect(0, 5, 65, 5, "d")
    s.rect(5, 11, 16, 21, "H")
    s.rect(7, 13, 8, 19, "w"); s.rect(13, 13, 14, 19, "w"); s.rect(9, 15, 12, 16, "w")
    s.window(20, 11, 12, 8); s.window(36, 11, 12, 8)
    s.rect(34, 23, 65, 25, "F"); s.rect(34, 26, 65, 26, "f")   # entrance canopy
    s.rect(36, 27, 36, 37, "c"); s.rect(63, 27, 63, 37, "c")
    s.window(42, 28, 12, 10)
    s.rect(47, 28, 47, 37, "S")
    s.window(5, 27, 8, 7); s.window(18, 27, 8, 7)
    for x in (4, 14, 26):                                      # rhododendrons
        s.disc(x, 35.5, 2.6, "F"); s.px(x - 1, 34, "p"); s.px(x + 1, 35, "p")
    return s


def espresso_stand():
    """A drive-up espresso stand: a little hut, a window each side."""
    s = Sprite(34, 26)
    s.gable(0, 33, 0, 7, "r", "R")
    s.rect(2, 8, 31, 25, "w"); s.rect(31, 8, 31, 25, "W")
    s.rect(2, 8, 31, 14, "F")
    text(s, 1, 9, "ESPRESSO", "w")
    s.window(4, 16, 8, 6); s.rect(3, 22, 13, 22, "a")
    s.window(22, 16, 7, 6); s.rect(21, 22, 30, 22, "a")
    s.rect(15, 16, 19, 25, "b")
    return s


def brewery():
    """A brewery in an old warehouse: corrugated metal, roll-up doors, a
    big copper tank outside."""
    s = Sprite(58, 42)
    s.gable(0, 45, 0, 9, "C", "d")
    s.rect(1, 10, 44, 41, "c")
    for x in range(1, 45, 2):
        s.rect(x, 10, x, 41, "W")
    s.rect(1, 10, 44, 11, "S")
    for x0 in (5, 25):
        s.rect(x0, 24, x0 + 15, 41, "S")
        for y in range(25, 41, 3):
            s.rect(x0 + 1, y, x0 + 14, y, "d")
        s.rect(x0 + 1, 33, x0 + 14, 34, "y")                   # string lights
    s.rect(8, 14, 37, 19, "u"); text(s, 8 + (30 - text_w("BEER")) // 2, 15, "BEER", "y")
    s.rect(46, 8, 56, 39, "o"); s.rect(54, 8, 56, 39, "a")     # the tank
    s.disc(51, 8, 5, "o"); s.rect(50, 1, 51, 3, "C")
    s.rect(47, 38, 47, 41, "S"); s.rect(55, 38, 55, 41, "S")
    return s


def st_rat():
    """A stone chapel whose gable end is one tall pointed window of stained
    glass: Saint Rat, haloed, in a red robe with a gold crozier, on a field
    of leaded blue panes; ST RAT on a plaque beneath."""
    W, H = 48, 78
    s = Sprite(W, H)
    cx = (W - 1) / 2
    s.rect(2, 12, W - 3, H - 1, "e"); s.rect(W - 4, 12, W - 3, H - 1, "E")
    for y in range(0, 13):                                     # the gable, slate-edged
        half = 3 + y * 1.7
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            s.px(x, y, "e" if x < cx + half - 2 else "E")
        s.px(int(round(cx - half)), y, "S"); s.px(int(round(cx + half)), y, "S")
    s.rect(1, 12, 2, 13, "S"); s.rect(W - 3, 12, W - 2, 13, "S")
    s.rect(int(cx), 0, int(cx) + 1, 4, "y"); s.rect(int(cx) - 1, 1, int(cx) + 2, 1, "y")   # gold cross
    for y in range(16, H, 5):                                  # stone courses
        for x in range(3 + (y // 5) % 2 * 3, W - 4, 6):
            s.px(x, y, "E")
    # The window: a pointed arch, a stone frame round it.
    x0, x1, top, bot = 9, 38, 16, 60
    def inside(x, y):
        if y < top or y > bot or x < x0 or x > x1:
            return False
        if y < top + 15:                                       # the pointed head: two arcs
            r = (x1 - x0) * 0.85
            return math.hypot(x - (x1 - r), y - (top + 15)) <= r and math.hypot(x - (x0 + r), y - (top + 15)) <= r
        return True
    for y in range(top - 2, bot + 3):
        for x in range(x0 - 2, x1 + 3):
            if any(inside(x + dx, y + dy) for dx in (-2, 0, 2) for dy in (-2, 0, 2)):
                s.px(x, y, "c")
    field = "HUGHzU"
    for y in range(top, bot + 1):                              # leaded panes, diamonds of blues
        for x in range(x0, x1 + 1):
            if inside(x, y):
                d1, d2 = (x + y) // 4, (x - y) // 4
                lead = (x + y) % 4 == 0 or (x - y) % 4 == 0
                s.px(x, y, "S" if lead else field[(d1 * 3 + d2 * 5) % len(field)])
    # Saint Rat.
    s.disc(23.5, 27.5, 8.2, "y"); s.disc(23.5, 27.5, 6.8, "o"); s.disc(23.5, 27.5, 5.6, "y")   # the halo
    s.disc(18.5, 22.5, 2.6, "c"); s.disc(18.5, 22.5, 1.3, "p")     # ears
    s.disc(26.5, 22.5, 2.6, "c"); s.disc(26.5, 22.5, 1.3, "p")
    s.disc(22.5, 28, 4.6, "c")                                 # head
    for y, (a_, b_) in enumerate(((25, 30), (25, 31), (25, 29))):  # the snout, to the right
        s.rect(a_, 27 + y, b_, 27 + y, "c")
    s.px(32, 28, "p"); s.px(31, 28, "p")                       # nose
    s.px(25, 26, "k"); s.px(24, 26, "w")                       # eye, its glint
    s.rect(28, 30, 33, 30, "w"); s.rect(29, 26, 33, 26, "w")   # whiskers
    s.rect(19, 25, 21, 31, "C")                                # the far cheek in shade
    for y in range(33, 55):                                    # the robe
        half = 4 + (y - 33) * 0.3
        for x in range(int(round(22.5 - half)), int(round(22.5 + half)) + 1):
            s.px(x, y, "r" if x < 22.5 + half * 0.4 else "R")
    s.rect(19, 33, 26, 34, "y")                                # gold collar
    s.rect(16, 54, 29, 54, "y")                                # gold hem
    for y in range(36, 54, 4):                                 # the orphrey down the front
        s.rect(22, y, 23, y + 2, "y")
    s.rect(25, 39, 28, 40, "r"); s.rect(28, 38, 29, 39, "p")   # an arm, a paw on the crozier
    s.rect(30, 30, 30, 58, "y")                                # the crozier
    s.rect(30, 27, 33, 27, "y"); s.rect(33, 28, 33, 30, "y"); s.px(32, 30, "y")
    s.rect(19, 55, 21, 56, "p"); s.rect(24, 55, 26, 56, "p")   # feet
    for i, (x, y) in enumerate(((16, 53), (15, 54), (14, 55), (13, 56), (12, 56), (11, 55), (11, 54), (12, 53))):
        s.px(x, y, "p")                                        # the tail, curled
    # The plaque and the door.
    text_x = int(cx - text_w("ST RAT") / 2)
    s.rect(text_x - 2, 63, text_x + text_w("ST RAT") + 1, 69, "S")
    text(s, text_x, 64, "ST RAT", "y")
    s.rect(19, 71, 28, H - 1, "B"); s.rect(20, 70, 27, 70, "B"); s.rect(23, 71, 24, H - 1, "b")
    return s


def fire_station():
    """A brick fire station: two red bay doors, a hose tower."""
    s = Sprite(62, 52)
    s.rect(14, 14, 61, 51, "x"); s.rect(60, 14, 61, 51, "X")
    s.rect(14, 12, 61, 13, "e")
    s.rect(0, 2, 13, 51, "x"); s.rect(12, 2, 13, 51, "X"); s.rect(0, 0, 13, 1, "e")
    for y in (6, 16, 26):
        s.window(4, y, 5, 6)
    for x0 in (17, 40):
        s.rect(x0, 28, x0 + 18, 51, "r")
        for y in range(30, 51, 4):
            s.rect(x0, y, x0 + 18, y, "R")
        s.rect(x0 + 2, 31, x0 + 16, 33, "g")
        s.rect(x0 - 1, 27, x0 + 19, 27, "e")
    for x in (20, 32, 44):
        window(s, x, 17, 5, 6, "e")
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A dark green post with an acorn globe."""
    s = Sprite(9, 34)
    s.rect(4, 9, 4, 33, "f"); s.rect(3, 29, 5, 33, "f")
    s.rect(3, 8, 5, 8, "f")
    s.disc(4.5, 4.5, 3.6, "m"); s.rect(3, 2, 4, 4, "w")
    s.rect(3, 0, 5, 0, "f"); s.px(4, 1, "f")
    return s


def conifer(w, h, kind="fir", seed=0):
    """A conifer, lit from the left. 'fir': a Douglas fir, narrow and ragged,
    tiers of drooping boughs; 'cedar': a western red cedar, a broad skirt of
    boughs sweeping down and turning up at the tips, a nodding leader and a
    flared red trunk."""
    def draw():
        s = Sprite(w, h)
        cx = (w - 1) / 2
        trunk = max(3, h // 8)
        tc = "b" if kind == "cedar" else "B"
        s.rect(int(cx), h - trunk - 2, int(cx) + 1, h - 1, tc)
        if kind == "cedar":
            s.rect(int(cx) - 1, h - 2, int(cx) + 2, h - 1, tc)
        n = max(4, h // 7)
        body = h - trunk
        for y in range(body):
            t = y / body
            tier = (y * n / body) % 1
            j = (rnd(y * 31 + seed) - 0.5) * 1.6
            if kind == "cedar":
                half = (0.18 + 0.82 * t ** 0.8) * (w / 2) * (0.62 + 0.38 * tier) + j
            else:
                half = (0.1 + 0.9 * t) * (w / 2) * (0.45 + 0.55 * tier) + j
            lo, hi = int(round(cx - half)), int(round(cx + half))
            for x in range(lo, hi + 1):
                if kind == "cedar":
                    c = "l" if x <= cx - half * 0.3 else "F" if x <= cx + half * 0.4 else "f"
                    if tier < 0.2 and x < cx:
                        c = "L"
                else:
                    c = "F" if x <= cx - half * 0.2 else "f"
                    if tier < 0.22 and x <= cx:
                        c = "l"
                s.px(x, y, c)
            if tier > 0.75 and half > 2:                       # bough tips drooping (or, cedar, turned up)
                s.px(lo - 1, y + (-1 if kind == "cedar" else 1), "F" if kind == "cedar" else "f")
                s.px(hi + 1, y + (-1 if kind == "cedar" else 1), "f")
        if kind == "cedar":                                    # the nodding leader
            s.px(int(cx) + 1, 0, "F"); s.px(int(cx) + 2, 1, "F")
        else:
            s.rect(int(round(cx)), 0, int(round(cx)), 2, "F")
        return s
    return draw


street_fir = conifer(18, 46, "fir", 3)


def hydrant():
    s = Sprite(7, 11)
    s.rect(2, 0, 4, 0, "W")
    s.rect(1, 1, 5, 10, "y"); s.rect(0, 4, 6, 5, "y")
    s.rect(4, 1, 5, 10, "E")
    s.rect(1, 1, 5, 1, "W"); s.px(3, 3, "w")
    return s


def bench():
    s = Sprite(16, 9)
    s.rect(1, 0, 14, 1, "a"); s.rect(1, 4, 14, 5, "a")
    s.rect(1, 1, 14, 1, "b")
    s.rect(2, 2, 2, 8, "S"); s.rect(13, 2, 13, 8, "S")
    return s


def bus_stop():
    """A bus shelter, glass and a dark green frame, the stop's sign."""
    s = Sprite(24, 30)
    s.rect(0, 7, 17, 9, "f")
    s.rect(1, 10, 1, 29, "f"); s.rect(16, 10, 16, 29, "f")
    s.rect(2, 10, 15, 22, "g"); s.rect(2, 16, 15, 22, "m")
    s.rect(4, 24, 13, 25, "a")
    s.rect(21, 7, 21, 29, "c")
    s.rect(19, 1, 23, 7, "w"); s.rect(19, 1, 23, 2, "u"); s.rect(20, 4, 22, 5, "y")
    return s


def planter():
    """A planter of rhododendrons."""
    s = Sprite(16, 11)
    s.rect(0, 6, 15, 10, "C"); s.rect(0, 6, 15, 6, "c")
    for x in range(1, 15):
        s.rect(x, 2 + (x * 3) % 3, x, 5, "F" if x % 3 else "l")
    for x, y in ((2, 2), (5, 1), (8, 2), (11, 1), (13, 3), (6, 3), (10, 4)):
        s.px(x, y, "p"); s.px(x + 1, y, "p")
    return s


def news_box():
    s = Sprite(8, 12)
    s.rect(0, 0, 7, 8, "H"); s.rect(0, 0, 7, 0, "U")
    s.rect(1, 2, 6, 5, "g"); s.rect(2, 3, 5, 3, "C")
    s.rect(1, 9, 1, 11, "S"); s.rect(6, 9, 6, 11, "S")
    return s


def bike_rack():
    s = Sprite(20, 10)
    for x0 in (1, 8, 15):
        s.rect(x0, 2, x0, 9, "c"); s.rect(x0 + 4, 2, x0 + 4, 9, "c"); s.rect(x0, 1, x0 + 4, 1, "c")
    s.disc(5, 6.5, 3.2, "n"); s.disc(5, 6.5, 2, "."); s.disc(13, 6.5, 3.2, "n"); s.disc(13, 6.5, 2, ".")
    s.rect(5, 4, 13, 4, "r"); s.rect(9, 4, 9, 6, "r")
    return s


# --------------------------------------------------------------- the country
def boulder():
    s = Sprite(24, 13)
    for y in range(13):
        for x in range(24):
            if ((x - 11.5) / 11.5) ** 2 + ((y - 12.5) / 12) ** 2 <= 1:
                s.px(x, y, "d" if x > 13 or y > 9 else "C")
    for x in range(3, 17):                                     # moss on top
        s.px(x, 3 if 8 < x < 13 else 4, "L")
        if x % 3:
            s.px(x, 5, "l")
    s.px(9, 2, "L"); s.px(10, 2, "L")
    return s


def fern():
    """A sword fern: fronds arching out of a clump."""
    s = Sprite(16, 10)
    for i, (dx, top) in enumerate(((-7, 6), (-5, 3), (-3, 1), (-1, 0), (1, 0), (3, 1), (5, 3), (7, 6))):
        x0, x1 = 7.5, 7.5 + dx
        for k in range(10):
            t = k / 9
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(9 - (9 - top) * math.sin(t * math.pi * 0.75)))
            s.px(x, y, "l" if dx < 0 else "F")
    return s


def stump():
    """An old-growth stump with a springboard notch, moss and a sapling."""
    s = Sprite(18, 16)
    s.rect(2, 4, 15, 15, "b"); s.rect(12, 4, 15, 15, "B")
    s.rect(1, 13, 16, 15, "b"); s.rect(13, 13, 16, 15, "B")
    s.rect(2, 3, 15, 3, "a")
    s.rect(5, 8, 7, 9, "B")                                    # the notch
    for x in range(2, 16):
        if x % 3:
            s.px(x, 2, "L")
    s.rect(9, 0, 9, 2, "F"); s.px(8, 0, "l"); s.px(10, 1, "l")
    return s


def log():
    """A fallen mossy log."""
    s = Sprite(36, 9)
    s.rect(2, 3, 33, 8, "b"); s.rect(2, 7, 33, 8, "B")
    s.disc(32.5, 5.5, 3.2, "a"); s.disc(32.5, 5.5, 1.4, "b")
    for x in range(2, 30):
        s.px(x, 3, "L" if x % 4 else "l")
        if x % 5 < 2:
            s.px(x, 2, "l")
    return s


def berry_stand():
    """A roadside berry stand: a little roof, flats of berries, a sign."""
    s = Sprite(32, 24)
    s.gable(0, 25, 0, 6, "r", "R")
    s.rect(2, 7, 2, 23, "b"); s.rect(23, 7, 23, 23, "b")
    s.rect(1, 15, 24, 17, "a"); s.rect(1, 17, 24, 17, "b")
    for x in range(3, 23):
        s.px(x, 14, "u" if x % 4 < 2 else "r")
    s.rect(26, 12, 31, 18, "w"); s.rect(28, 19, 28, 23, "b")
    s.px(28, 14, "u"); s.px(29, 15, "r"); s.px(27, 16, "u")
    return s


def road_sign():
    """A green highway sign on two posts: a white mountain and an arrow, no words."""
    s = Sprite(36, 26)
    s.rect(6, 12, 6, 25, "c"); s.rect(29, 12, 29, 25, "c")
    s.rect(0, 0, 35, 13, "F")
    s.rect(1, 1, 34, 12, "w"); s.rect(2, 2, 33, 11, "F")
    for y in range(4, 11):                                     # the mountain, snow on its top
        half = (y - 4) * 1.4
        s.rect(int(11 - half), y, int(11 + half), y, "w" if y < 7 else "L")
    for x in range(21, 31):                                    # the arrow
        s.px(x, 7, "w")
    for i in range(3):
        s.px(30 - i, 7 - i - 1, "w"); s.px(30 - i, 7 + i + 1, "w")
    return s


def fence():
    """A split-rail fence: a whole run, end post to end post (as long as
    fits between two power poles), so it never looks cut off."""
    s = Sprite(62, 10)
    s.rect(0, 3, 61, 3, "a"); s.rect(0, 4, 61, 4, "b")
    s.rect(0, 6, 61, 6, "a"); s.rect(0, 7, 61, 7, "b")
    for x0 in range(0, 62, 15):
        s.rect(x0, 1, x0 + 1, 9, "b")
    return s


def barn():
    """A red barn with a gambrel roof."""
    s = Sprite(36, 32)
    s.rect(2, 12, 33, 31, "r"); s.rect(31, 12, 33, 31, "R")
    for y in range(0, 12):                                     # gambrel roof
        half = 9 + y * 0.8 if y < 6 else 13.8 + (y - 6) * 0.75
        for x in range(int(round(17.5 - half)), int(round(17.5 + half)) + 1):
            s.px(x, y, "S" if x > 17.5 else "d")
    s.rect(11, 17, 24, 31, "R")
    for i in range(14):                                        # the X on the door
        s.px(11 + i, 17 + i, "w"); s.px(24 - i, 17 + i, "w")
    s.rect(10, 16, 25, 16, "w"); s.rect(10, 16, 10, 31, "w"); s.rect(25, 16, 25, 31, "w")
    s.rect(15, 6, 20, 10, "w"); s.rect(16, 7, 19, 9, "S")
    return s


def power_pole():
    s = Sprite(15, 44)
    s.rect(7, 0, 8, 43, "b"); s.rect(8, 0, 8, 43, "B")
    s.rect(0, 3, 14, 4, "B")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "W")
    return s


# ----------------------------------------------------------------- parked cars
def wagon(body, shade):
    """A rugged estate car: roof rails, dark cladding low down."""
    def draw():
        s = Sprite(34, 14)
        s.rect(1, 6, 32, 11, body); s.rect(1, 11, 32, 11, shade)
        s.rect(2, 1, 21, 5, body)
        for i, y in enumerate(range(1, 6)):
            s.rect(22, y, 22 + i, y, body)
        s.rect(3, 2, 7, 5, "g"); s.rect(9, 2, 14, 5, "g"); s.rect(16, 2, 21, 5, "g")
        s.rect(3, 0, 20, 0, "S")                               # roof rails
        s.rect(1, 10, 32, 10, "d")                             # cladding
        s.px(32, 7, "y"); s.px(1, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 11.5, 2.6, "n"); s.px(cx, 11, "c")
        return s
    return draw


def hybrid(body, shade):
    """A hybrid hatch: one arc from the bonnet over the roof to a cut-off tail."""
    def draw():
        s = Sprite(30, 13)
        for x in range(1, 29):
            top = 1 + int(round(((x - 13) / 12) ** 2 * 4)) if x < 25 else 5 + (x - 25) // 2
            top = min(top, 6)
            s.rect(x, top, x, 10, body)
        s.rect(1, 10, 28, 10, shade)
        for x in range(4, 21):
            for y in range(2, 6):
                if s.g[y][x] == body and s.g[y - 1][x] != "." and x not in (10, 11):
                    s.px(x, y, "g")
        s.px(28, 7, "y"); s.px(1, 6, "r")
        for cx in (6, 23):
            s.disc(cx + 0.5, 10.5, 2.6, "n"); s.px(cx, 10, "c")
        return s
    return draw


def pickup(body, shade):
    """A pickup truck: a cab, a long bed with a toolbox."""
    def draw():
        s = Sprite(38, 15)
        s.rect(1, 6, 36, 12, body); s.rect(1, 12, 36, 12, shade)
        s.rect(16, 1, 27, 6, body)
        s.rect(18, 2, 21, 5, "g"); s.rect(23, 2, 26, 5, "g")
        s.rect(1, 5, 14, 5, body); s.rect(2, 6, 14, 6, shade)  # the bed's rail
        s.rect(3, 4, 6, 5, "S")
        s.px(36, 7, "y"); s.px(1, 7, "r")
        s.rect(0, 10, 0, 11, "c"); s.rect(37, 10, 37, 11, "c")
        for cx in (8, 30):
            s.disc(cx + 0.5, 12.5, 2.8, "n"); s.px(cx, 12, "c")
        return s
    return draw


def camper_van(lower, upper):
    """A boxy camper van, two-tone, its pop-top roof up."""
    def draw():
        s = Sprite(34, 19)
        s.rect(4, 0, 22, 1, "e"); s.rect(3, 2, 23, 2, "E")      # the pop-top tent
        s.rect(1, 3, 32, 9, upper); s.rect(1, 10, 32, 15, lower); s.rect(2, 15, 31, 15, "d")
        for x in (4, 10, 16, 22):
            s.rect(x, 5, x + 4, 8, "g")
        s.rect(28, 4, 31, 8, "g")
        s.px(32, 11, "y"); s.px(1, 11, "r")
        s.rect(1, 9, 32, 9, "w")
        for cx in (7, 26):
            s.disc(cx + 0.5, 16, 2.6, "n"); s.px(cx, 16, "c")
        return s
    return draw


def ev(body, shade):
    """A sleek electric saloon: a long glass roof, no grille."""
    def draw():
        s = Sprite(34, 13)
        s.rect(1, 6, 32, 10, body); s.rect(1, 10, 32, 10, shade)
        for i, y in enumerate(range(1, 6)):
            s.rect(10 - i, y, 23 + i * 2, y, body)
        s.rect(10, 2, 23, 5, "S"); s.rect(10, 2, 23, 2, "G")
        s.px(32, 7, "w"); s.rect(1, 7, 2, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 10.5, 2.6, "n"); s.px(cx, 10, "C")
        return s
    return draw


# ------------------------------------------------- far off, on the wooded hill
def lookout():
    """A fire lookout: a cabin on a tall timber tower."""
    s = Sprite(14, 28)
    s.gable(0, 13, 0, 3, "d", "S")
    s.rect(1, 4, 12, 9, "W"); s.rect(2, 5, 11, 7, "G"); s.rect(1, 9, 12, 9, "b")
    for y in range(10, 28):
        t = (y - 10) / 17
        s.px(int(3 - t * 2), y, "b"); s.px(int(10 + t * 2), y, "B")
        if y % 5 == 0:
            s.rect(int(3 - t * 2), y, int(10 + t * 2), y, "b")
    return s


def farmhouse():
    s = Sprite(17, 12)
    s.rect(1, 5, 15, 11, "w"); s.rect(14, 5, 15, 11, "W")
    s.gable(0, 16, 0, 5, "d", "S")
    for x in (4, 8, 12):
        s.px(x, 7, "U")
    s.rect(7, 9, 8, 11, "b")
    return s


def far_barn():
    s = Sprite(18, 13)
    s.rect(1, 6, 16, 12, "r"); s.rect(15, 6, 16, 12, "R")
    for y in range(0, 6):
        half = 4 + y * 0.9
        for x in range(int(round(8.5 - half)), int(round(8.5 + half)) + 1):
            s.px(x, y, "d" if x < 9 else "S")
    s.rect(6, 8, 10, 12, "R"); s.px(6, 8, "w"); s.px(10, 8, "w")
    return s


# --------------------------------------------------------------------- the sky
def cloud(w, h, blobs):
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "w" if y < h - 4 else "W" if y < h - 2 else "c")
        return s
    return make


def floatplane(frame):
    """A floatplane flying right: a high wing, a radial nose, two floats.
    Frames turn the propeller."""
    s = Sprite(36, 16)
    s.rect(4, 5, 28, 9, "y"); s.rect(4, 9, 28, 9, "E")
    for x in range(0, 6):                                      # the tail rising
        s.rect(x, 2 + x // 2, x, 7, "y")
    s.rect(0, 0, 3, 4, "r")                                    # the fin
    s.rect(15, 3, 30, 4, "W"); s.rect(15, 3, 30, 3, "w")       # the wing
    s.rect(20, 5, 24, 7, "G"); s.rect(25, 5, 27, 7, "g")       # windows
    s.rect(29, 5, 31, 9, "r")                                  # the cowling
    if frame == 0:
        s.rect(33, 3, 33, 11, "c")
    elif frame == 1:
        s.rect(32, 6, 34, 8, "c")
    else:
        s.px(33, 4, "c"); s.px(33, 10, "c")
    s.px(32, 7, "S")
    s.rect(14, 10, 14, 12, "S"); s.rect(25, 10, 25, 12, "S")   # struts and floats
    s.rect(9, 13, 31, 14, "W"); s.rect(9, 14, 31, 14, "c"); s.px(32, 13, "W")
    return s


def gull(pose):
    """A seagull gliding (pose 0), wings up (1) or down (2)."""
    s = Sprite(15, 7)
    s.rect(5, 3, 9, 4, "w"); s.px(10, 3, "w"); s.px(11, 3, "y"); s.px(4, 4, "W")
    if pose == 1:
        for i in range(5):
            s.px(6 - i, 3 - i // 2, "W"); s.px(8 + i, 3 - i // 2, "W")
        s.px(1, 1, "S"); s.px(13, 1, "S")
    elif pose == 2:
        for i in range(5):
            s.px(6 - i, 4 + i // 2, "W"); s.px(8 + i, 4 + i // 2, "W")
        s.px(1, 6, "S"); s.px(13, 6, "S")
    else:
        for i in range(6):
            s.px(6 - i, 3 - (1 if 1 < i < 4 else 0), "W"); s.px(8 + i, 3 - (1 if 1 < i < 4 else 0), "W")
        s.px(0, 3, "S"); s.px(14, 3, "S")
    return s


def crow(pose):
    """A crow, black against the dusk: gliding (pose 0), wings up (1) or
    down (2), fingered wingtips, a wedge tail."""
    s = Sprite(15, 8)
    s.rect(5, 3, 9, 4, "S"); s.rect(10, 3, 11, 3, "S"); s.px(12, 3, "d")   # body, head, beak
    s.px(3, 3, "S"); s.px(2, 4, "S"); s.px(3, 4, "S"); s.px(4, 4, "S")       # tail
    if pose == 1:
        for i in range(5):
            s.px(6 - i, 2 - i // 2, "S"); s.px(8 + i, 2 - i // 2, "S")
        s.px(1, 0, "d"); s.px(13, 0, "d")
    elif pose == 2:
        for i in range(5):
            s.px(6 - i, 5 + i // 2, "S"); s.px(8 + i, 5 + i // 2, "S")
        s.px(1, 7, "d"); s.px(13, 7, "d")
    else:
        for i in range(6):
            s.px(6 - i, 2, "S"); s.px(8 + i, 2, "S")
        s.px(0, 1, "d"); s.px(14, 1, "d")
    s.px(11, 3, "C")                                           # an eye's glint
    return s


SKY = {
    "cloud1": cloud(34, 13, [(10, 8, 8, 5), (19, 6, 9, 6), (27, 8, 6, 5)]),
    "cloud2": cloud(22, 9, [(7, 6, 6, 3), (13, 4, 7, 4), (18, 6, 4, 3)]),
    "cloud3": cloud(46, 14, [(9, 9, 8, 5), (19, 6, 9, 7), (30, 7, 9, 6), (39, 9, 6, 4)]),
    "floatplane": lambda: floatplane(0),
    "floatplane_f1": lambda: floatplane(1),
    "floatplane_f2": lambda: floatplane(2),
    "gull": lambda: gull(0),
    "gull_f1": lambda: gull(1),
    "gull_f2": lambda: gull(2),
    "crow": lambda: crow(0),          # dusk and night's gull (PHASES sky_swap), never dealt itself
    "crow_f1": lambda: crow(1),
    "crow_f2": lambda: crow(2),
}

AMB = {"wheels": WHEELS,
       "headlamp": [62, 14]}          # after dark its beam lights the road (js/scene.js lightUp)
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}
WIRES = {"wires": [[-6, 2], [6, 2]]}

SPRITES = {
    # The city: the hospital, landmarks, glass towers, brick blocks.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "space_needle": (space_needle, 1, "city", {"grand": True, "once": True}),
    "smith_tower": (smith_tower, 1, "city", {"grand": True, "once": True}),
    # Landmarks stand once a city (`once`); another pick of the signed market
    # there is the plain one.
    "public_market": (public_market, 1, "city", {"grand": True, "once": "public_market_plain"}),
    "public_market_plain": (public_market_plain, 0, "city", {"grand": True}),
    # The wheel turns: great_wheel_f1.. are its other frames (js/scene.js put).
    "great_wheel": (great_wheel, 1, "city", {"grand": True, "once": True,
                                             "frames": WHEEL_FRAMES, "frame_ms": WHEEL_FRAME_MS}),
    "tower_black": (glass_tower(36, 120, "S", "k", "d"), 2, "city"),
    "tower_green": (glass_tower(30, 100, "z", "Z", "G", steps=False), 2, "city"),
    "tower_blue": (glass_tower(32, 92, "H", "U", "g"), 1, "city"),
    "brick_red": (brick_block("x", "X", "e"), 3, "city"),
    "brick_dark": (brick_block("X", "B", "E"), 2, "city"),
    "brick_cream": (brick_block("e", "E", "w"), 2, "city"),
    "coffee_house": (coffee_house, 2, "city", {"grand": True}),   # signs: nothing in front
    "apartments": (apartments, 2, "city"),
    # Neighbourhoods.
    "clinic": (clinic, 0, "town", {"door": 48}),
    "house_craftsman_green": (craftsman("l", "F", "e", "S"), 3, "town", {"door": 20}),
    "house_craftsman_blue": (craftsman("G", "H", "w", "S"), 3, "town", {"door": 20}),
    "house_craftsman_tan": (craftsman("E", "a", "e", "B"), 3, "town", {"door": 20}),
    "house_craftsman_grey": (craftsman("c", "C", "w", "R"), 2, "town", {"door": 20}),
    "house_craftsman_red": (craftsman("x", "X", "e", "S"), 2, "town", {"door": 20}),
    "espresso_stand": (espresso_stand, 2, "town", {"grand": True}),
    "brewery": (brewery, 1, "town", {"grand": True}),
    "st_rat": (st_rat, 1, "town", {"grand": True}),   # nothing stands in front of the window
    "fire_station": (fire_station, 1, "town"),
    # The open road: forest.
    "douglas_fir": (conifer(22, 62, "fir", 1), 5, "country"),
    "douglas_fir_tall": (conifer(26, 80, "fir", 7), 3, "country"),
    "fir_small": (conifer(13, 28, "fir", 11), 3, "country"),
    "cedar": (conifer(28, 52, "cedar", 5), 3, "country"),
    "fern": (fern, 3, "country"),
    "boulder": (boulder, 2, "country"),
    "stump": (stump, 1, "country"),
    "log": (log, 2, "country"),
    "fence": (fence, 2, "country"),
    "barn": (barn, 1, "country"),
    "berry_stand": (berry_stand, 1, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", WIRES),
    # Street things.
    "street_fir": (street_fir, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "hydrant": (hydrant, 2, "street"),
    "bench": (bench, 2, "street"),
    "bus_stop": (bus_stop, 1, "street"),
    "planter": (planter, 2, "street"),
    "news_box": (news_box, 1, "street"),
    "bike_rack": (bike_rack, 1, "street"),
    # Far off, on the wooded hill.
    "lookout": (lookout, 2, "far", {"outline": False}),
    "farmhouse": (farmhouse, 3, "far", {"outline": False}),
    "far_barn": (far_barn, 2, "far", {"outline": False}),
    # Parked.
    "car_wagon_green": (wagon("F", "f"), 3, "parked"),
    "car_wagon_silver": (wagon("c", "C"), 2, "parked"),
    "car_wagon_blue": (wagon("H", "U"), 2, "parked"),
    "car_hybrid": (hybrid("W", "c"), 2, "parked"),
    "car_hybrid_red": (hybrid("r", "R"), 1, "parked"),
    "car_pickup": (pickup("u", "S"), 2, "parked"),
    "car_pickup_red": (pickup("x", "X"), 1, "parked"),
    "car_camper": (camper_van("o", "w"), 1, "parked"),
    "car_camper_green": (camper_van("l", "e"), 1, "parked"),
    "car_ev": (ev("w", "W"), 2, "parked"),
    "car_ev_black": (ev("S", "k"), 1, "parked"),
    # Vehicles.
    "ambulance": (lambda: ambulance(None), 0, "vehicle", dict(AMB, frame="parked")),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", dict(AMB, frame="flash")),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", dict(AMB, frame="flash")),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", dict(HELI, frame="heli_parked")),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: rotor(66, "H"), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: rotor(44, "H"), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: rotor(16, "H"), 0, "rotor", {"outline": False}),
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
    "fx_heart": (lambda: heart("full"), 0, "fx"),
    "fx_heart_half": (lambda: heart("half"), 0, "fx"),
    "fx_heart_broken": (lambda: heart("broken"), 0, "fx"),
    "fx_sparkle": (lambda: sparkle(True), 0, "fx"),
    "fx_sparkle_small": (lambda: sparkle(False), 0, "fx"),
    "fx_cross": (cross, 0, "fx"),
}
SPRITES.update({"great_wheel_f%d" % f: ((lambda f=f: great_wheel(f)), 0, "city", {"grand": True})
                for f in range(1, WHEEL_FRAMES)})
# Crashes of its own cars (tools/scenery.py crashed()).
SPRITES.update(wrecks_of({"wagon": wagon("F", "f"), "hybrid": hybrid("W", "c"), "pickup": pickup("u", "S"),
                          "ev": ev("w", "W"), "camper": camper_van("o", "w")},
                         flips=("wagon", "ev")))


# ------------------------------------------------------------ day and night
# The light follows the player's clock (js/scene.js clockPhase): sunrise
# and sunset for Seattle (47.6N) on today's date. Day is LOOK; each other
# phase (late afternoon, sunset, dusk, night) recolours the whole scene through `map` (palette colour -> palette
# colour, so it never leaves the palette) and has its own look: the sky's
# ramp, the sun (the moon at night) and the ranges. `lights` phases keep
# each sprite's lit pixels (`lights()` below) in their day colours: windows,
# lamps, signs, beacons, Saint Rat's glass. golden: the sun low, warm light,
# alpenglow on Rainier; dusk: the sun just down, a pink-and-orange
# afterglow, the peak still pink over blue shadow, lights coming on; night:
# deep blue, moonlit snow, stars and the moon.
def _ramp_map(pairs):
    return {a: b for a, b in pairs}


GOLDEN_MAP = _ramp_map([
    ("#ffffff", "#efe4c8"), ("#e2f0f8", "#efe4c8"), ("#dfe5ea", "#c9b28a"),
])
DUSK_MAP = _ramp_map([
    ("#24508a", "#1f2e5a"), ("#3f7cc0", "#24508a"), ("#79aee0", "#3f7cc0"), ("#b5d6f0", "#79aee0"),
    ("#e2f0f8", "#b5d6f0"), ("#ffffff", "#dfe5ea"), ("#dfe5ea", "#aab4bf"), ("#aab4bf", "#7a8590"),
    ("#7a8590", "#535c66"), ("#535c66", "#363c44"), ("#24573a", "#183a2a"), ("#3d7a45", "#24573a"),
    ("#79a85a", "#3d7a45"), ("#6e4a30", "#3e2a1e"), ("#a8784a", "#6e4a30"), ("#efe4c8", "#c9b28a"),
    ("#c9b28a", "#a8784a"), ("#d02a30", "#8a1e22"), ("#8a1e22", "#5e2a22"), ("#f0862a", "#9a3c2c"),
    ("#f2c640", "#a8784a"), ("#eebd96", "#a8784a"), ("#2a6f8a", "#164a62"), ("#164a62", "#1f2e5a"),
    ("#9a3c2c", "#5e2a22"), ("#5e2a22", "#3e2a1e"), ("#e07aa0", "#9a3c2c"),
])
NIGHT_MAP = _ramp_map([
    ("#24508a", "#1f2e5a"), ("#3f7cc0", "#1f2e5a"), ("#79aee0", "#24508a"), ("#b5d6f0", "#24508a"),
    ("#e2f0f8", "#3f7cc0"), ("#ffffff", "#7a8590"), ("#dfe5ea", "#535c66"), ("#aab4bf", "#535c66"),
    ("#7a8590", "#363c44"), ("#535c66", "#363c44"), ("#363c44", "#1a1c22"), ("#183a2a", "#1a1c22"),
    ("#24573a", "#183a2a"), ("#3d7a45", "#183a2a"), ("#79a85a", "#24573a"), ("#3e2a1e", "#1a1c22"),
    ("#6e4a30", "#3e2a1e"), ("#a8784a", "#3e2a1e"), ("#efe4c8", "#7a8590"), ("#c9b28a", "#535c66"),
    ("#d02a30", "#5e2a22"), ("#8a1e22", "#3e2a1e"), ("#f0862a", "#5e2a22"), ("#f2c640", "#6e4a30"),
    ("#1f2e5a", "#1a1c22"), ("#eebd96", "#6e4a30"), ("#2a6f8a", "#164a62"), ("#164a62", "#1f2e5a"),
    ("#9a3c2c", "#5e2a22"), ("#5e2a22", "#3e2a1e"), ("#e07aa0", "#5e2a22"),
])


# Headlamp light (js/scene.js lightUp): each colour one step brighter, the
# greys warming to amber (halogen); the beam applies it once or twice.
LIGHT_MAP = _ramp_map([
    ("#1a1c22", "#3e2a1e"), ("#363c44", "#6e4a30"), ("#535c66", "#a8784a"), ("#7a8590", "#c9b28a"),
    ("#aab4bf", "#efe4c8"), ("#dfe5ea", "#efe4c8"), ("#ffffff", "#ffffff"), ("#efe4c8", "#ffffff"),
    ("#1f2e5a", "#24508a"), ("#24508a", "#3f7cc0"), ("#3f7cc0", "#79aee0"), ("#79aee0", "#b5d6f0"),
    ("#b5d6f0", "#e2f0f8"), ("#e2f0f8", "#ffffff"), ("#183a2a", "#24573a"), ("#24573a", "#3d7a45"),
    ("#3d7a45", "#79a85a"), ("#79a85a", "#c9b28a"), ("#3e2a1e", "#6e4a30"), ("#6e4a30", "#a8784a"),
    ("#a8784a", "#c9b28a"), ("#c9b28a", "#efe4c8"), ("#5e2a22", "#9a3c2c"), ("#9a3c2c", "#d02a30"),
    ("#8a1e22", "#d02a30"), ("#d02a30", "#e07aa0"), ("#e07aa0", "#eebd96"), ("#eebd96", "#efe4c8"),
    ("#164a62", "#2a6f8a"), ("#2a6f8a", "#79aee0"), ("#f0862a", "#f2c640"), ("#f2c640", "#efe4c8"),
])


def _phase_look(cmap, over):
    """LOOK with every colour mapped through cmap, then `over` laid on
    (`ranges` by index)."""
    def walk(v):
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, str) and v.startswith("#"):
            return cmap.get(v, v)
        return v
    look = walk(LOOK)
    for k, v in over.items():
        if k == "ranges":
            for i, rg in enumerate(v):
                look["ranges"][i].update(rg)
        else:
            look[k] = v
    return look


PHASES = {   # `up`: the phase holds while the sun has at most this many hours left up (< 0: down)
    "late": {"up": 2.0, "map": {}, "lights": False, "look": _phase_look({}, {
        "sky": ["#24508a", "#3f7cc0", "#79aee0", "#efe4c8", "#f2c640"],
        "sun": {"colours": ["#ffffff", "#f2c640"], "halo": "#efe4c8", "slices": False,
                "share": 0.047, "r": [7, 13]},
        "ranges": [
            {"snow": "#efe4c8", "snow_shade": "#b5d6f0"},
            {"snow": "#efe4c8"},
            {},
            {},
        ],
        "glints": ["#ffffff", "#f2c640", "#efe4c8"],
    })},
    "golden": {"up": 0.9, "map": GOLDEN_MAP, "lights": False, "look": _phase_look(GOLDEN_MAP, {
        "sky": ["#24508a", "#79aee0", "#e07aa0", "#f0862a", "#f2c640"],
        "sun": {"colours": ["#f2c640", "#f0862a"], "halo": "#f2c640", "slices": False,
                "share": 0.05, "r": [8, 14]},
        "ranges": [
            {"snow": "#efe4c8", "snow_shade": "#e07aa0", "rock": "#e07aa0", "rock_shade": "#24508a",
             "rock_dark": "#24508a", "foot": "#e07aa0"},
            {"snow": "#efe4c8", "snow_shade": "#e07aa0", "rock": "#9a3c2c", "rock_shade": "#535c66",
             "rock_dark": "#363c44"},
            {},
            {},
        ],
        "glints": ["#f2c640", "#f0862a", "#efe4c8"],
    })},
    "dusk": {"up": -0.1, "map": DUSK_MAP, "lights": True, "look": _phase_look(DUSK_MAP, {
        "sky": ["#1a1c22", "#1f2e5a", "#24508a", "#e07aa0", "#f0862a"],
        "sun": {"hidden": True, "colours": ["#f0862a", "#f0862a"], "share": 0.05, "r": [8, 14]},
        "stars": ["#e2f0f8"], "star_count": 14,
        "sky_hide": ["floatplane"], "sky_swap": {"gull": "crow"},
        "light": LIGHT_MAP,
        "ranges": [
            {"snow": "#e07aa0", "snow_shade": "#3f7cc0", "rock": "#24508a", "rock_shade": "#1f2e5a",
             "rock_dark": "#1f2e5a", "foot": "#24508a"},
            {"snow": "#79aee0", "snow_shade": "#3f7cc0", "rock": "#535c66", "rock_shade": "#363c44",
             "rock_dark": "#1a1c22", "foot": "#183a2a"},
            {},
            {},
        ],
        "glints": ["#e07aa0", "#f0862a", "#b5d6f0"],
    })},
    "night": {"up": -0.75, "map": NIGHT_MAP, "lights": True, "look": _phase_look(NIGHT_MAP, {
        "sky": ["#1a1c22", "#1f2e5a", "#1f2e5a", "#24508a"],
        "sun": {"moon": True, "colours": ["#e2f0f8", "#e2f0f8"], "slices": False, "share": 0.03, "r": [5, 9]},
        "stars": ["#e2f0f8", "#dfe5ea", "#f2c640", "#aab4bf"], "star_count": 70,
        "sky_hide": ["floatplane"], "sky_swap": {"gull": "crow"},
        "light": LIGHT_MAP,
        "ranges": [
            {"snow": "#aab4bf", "snow_shade": "#7a8590", "rock": "#24508a", "rock_shade": "#1f2e5a",
             "rock_dark": "#1a1c22", "foot": "#1f2e5a"},
            {"snow": "#7a8590", "snow_shade": "#535c66", "rock": "#363c44", "rock_shade": "#1a1c22",
             "rock_dark": "#1a1c22", "foot": "#1a1c22"},
            {"tree": "#1a1c22", "tree_lit": "#183a2a", "ground": "#183a2a", "ground_shade": "#1a1c22",
             "tip": "#183a2a", "tip_shade": "#1a1c22", "snow": "#183a2a", "snow_shade": "#1a1c22",
             "foot": "#1a1c22"},
            {"tree": "#1a1c22", "tree_lit": "#183a2a", "ground": "#183a2a", "ground_shade": "#1a1c22",
             "tip": "#183a2a", "tip_shade": "#1a1c22", "snow": "#183a2a", "snow_shade": "#1a1c22",
             "foot": "#1a1c22"},
        ],
        "glints": ["#e2f0f8", "#79aee0", "#f2c640"],
    })},
}


# ------------------------------------------------------------------ weather
# A randomized sky over the clock's light (js/scene.js weatherAt): every
# WEATHER_MIN minutes the weather may change, on a slow noise so it drifts
# (clear, then cloudy, then rain...), picked by WEATHER_ODDS. Only by day
# and at night: the late afternoon, sunset and dusk (and the same hours
# round sunrise) stay clear, being the pretty ones. Each weather is a
# whole scene like a phase - its own look over that phase's, a `map` for
# the sprites and a `sky_map` for the sky's (the clouds greying) - so the
# palette holds. Rain (`rain`: drops, their colours, length, speed and
# slant, splashes on the pavement) is drawn live; rainy and stormy turn
# the headlamps on (`light`), stormy the windows too (`lights`).
WEATHER_MIN = 5
WEATHER_ODDS = [["clear", 0.42], ["cloudy", 0.26], ["rainy", 0.2], ["stormy", 0.12]]

WET_MAP = _ramp_map([                    # a wet, grey day: whites dulled, grass darkened
    ("#ffffff", "#dfe5ea"), ("#e2f0f8", "#b5d6f0"), ("#b5d6f0", "#79aee0"), ("#79a85a", "#3d7a45"),
    ("#3d7a45", "#24573a"), ("#efe4c8", "#c9b28a"),
])
GREY_CLOUDS = _ramp_map([("#ffffff", "#dfe5ea"), ("#dfe5ea", "#aab4bf"), ("#aab4bf", "#7a8590")])
RAIN_CLOUDS = _ramp_map([("#ffffff", "#aab4bf"), ("#dfe5ea", "#7a8590"), ("#aab4bf", "#535c66")])
STORM_CLOUDS = _ramp_map([("#ffffff", "#7a8590"), ("#dfe5ea", "#535c66"), ("#aab4bf", "#363c44"),
                          ("#e2f0f8", "#535c66"), ("#79aee0", "#363c44")])
NIGHT_CLOUDS = _ramp_map([("#ffffff", "#363c44"), ("#dfe5ea", "#363c44"), ("#aab4bf", "#1a1c22")])


def _over(base, over):
    """A copy of look `base` with `over` laid on (`ranges` by index)."""
    import copy
    look = copy.deepcopy(base)
    for k, v in over.items():
        if k == "ranges":
            for i, rg in enumerate(v):
                look["ranges"][i].update(rg)
        else:
            look[k] = v
    return look


def _ghost(c1, c2):
    """A range faded into the cloud: every colour one of two greys."""
    return {"snow": c1, "snow_shade": c2, "rock": c2, "rock_shade": c2, "rock_dark": c2, "foot": c1}


_DAY, _NIGHT = LOOK, PHASES["night"]["look"]
_NO_SUN = {"hidden": True, "colours": ["#ffffff", "#ffffff"], "share": 0.04, "r": [7, 13]}
WEATHER = {
    "cloudy": {
        "day": {"map": {}, "sky_map": GREY_CLOUDS, "lights": False, "look": _over(_DAY, {
            "sky": ["#535c66", "#7a8590", "#aab4bf", "#dfe5ea"], "sun": _NO_SUN, "overcast": 12,
            "ranges": [_ghost("#dfe5ea", "#aab4bf"), {"snow": "#dfe5ea", "snow_shade": "#aab4bf"}, {}, {}],
            "sea": ["#2a6f8a", "#164a62", "#363c44"], "glints": ["#dfe5ea", "#aab4bf", "#7a8590"]})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": _over(_NIGHT, {
            "sky": ["#1a1c22", "#1a1c22", "#363c44"], "sun": _NO_SUN, "star_count": 0, "overcast": 12,
            "ranges": [_ghost("#1a1c22", "#1a1c22"), {}, {}, {}]})},
    },
    "rainy": {
        "day": {"map": WET_MAP, "sky_map": RAIN_CLOUDS, "lights": False, "look": _over(_DAY, {
            "sky": ["#363c44", "#535c66", "#7a8590", "#aab4bf"], "sun": _NO_SUN, "overcast": 16,
            "sky_hide": ["floatplane"], "light": LIGHT_MAP,
            "ranges": [_ghost("#aab4bf", "#7a8590"), {"snow": "#aab4bf", "snow_shade": "#7a8590", "foot": "#183a2a"}, {}, {}],
            "verge": "#24573a", "sea": ["#164a62", "#1f2e5a", "#363c44"], "glints": ["#aab4bf", "#7a8590", "#dfe5ea"],
            "rain": {"drops": 150, "colours": ["#aab4bf", "#dfe5ea"], "len": 4, "speed": 300, "slant": 0.3,
                     "splashes": 26}})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": _over(_NIGHT, {
            "sky": ["#1a1c22", "#1a1c22", "#363c44"], "sun": _NO_SUN, "star_count": 0, "overcast": 16,
            "ranges": [_ghost("#1a1c22", "#1a1c22"), {}, {}, {}],
            "rain": {"drops": 150, "colours": ["#535c66", "#7a8590"], "len": 4, "speed": 300, "slant": 0.3,
                     "splashes": 26}})},
    },
    "stormy": {
        "day": {"map": DUSK_MAP, "sky_map": STORM_CLOUDS, "lights": True, "look": _over(PHASES["dusk"]["look"], {
            "sky": ["#1a1c22", "#363c44", "#535c66", "#7a8590"], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "sky_hide": ["floatplane", "gull"],
            "ranges": [_ghost("#535c66", "#535c66"),
                       {"snow": "#7a8590", "snow_shade": "#535c66", "rock": "#363c44", "rock_shade": "#1a1c22",
                        "rock_dark": "#1a1c22", "foot": "#183a2a"}, {}, {}],
            "sea": ["#164a62", "#1f2e5a", "#1a1c22"], "glints": ["#7a8590", "#535c66", "#aab4bf"],
            "rain": {"drops": 300, "colours": ["#7a8590", "#aab4bf"], "len": 5, "speed": 380, "slant": 0.45,
                     "splashes": 70}})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": _over(_NIGHT, {
            "sky": ["#1a1c22", "#1a1c22", "#1a1c22", "#363c44"], "sun": _NO_SUN, "star_count": 0, "overcast": 22,
            "sky_hide": ["floatplane", "gull"],
            "ranges": [_ghost("#1a1c22", "#1a1c22"), {"snow": "#363c44", "snow_shade": "#1a1c22"}, {}, {}],
            "rain": {"drops": 300, "colours": ["#535c66", "#7a8590"], "len": 5, "speed": 380, "slant": 0.45,
                     "splashes": 70}})},
    },
}
# The dusk look stormy days build on has its sky birds; keep the crow off.
WEATHER["stormy"]["day"]["look"].pop("sky_swap", None)


def _components(g, keys):
    """4-connected runs of pixels whose key is in `keys`: lists of (x, y)."""
    h, w = len(g), len(g[0])
    seen, out = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or g[y][x] not in keys:
                continue
            comp, stack = [], [(x, y)]
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and g[ny][nx] in keys:
                        seen.add((nx, ny)); stack.append((nx, ny))
            out.append(comp)
    return out


def _seed(name):
    return sum(ord(c) * (i + 7) for i, c in enumerate(name))


def lights(name, s, role):
    """A sprite's lit pixels at dusk and night: {index: palette key}."""
    g, W, H = s.g, s.w, s.h
    out = {}

    def keep(x, y, k=None):
        if 0 <= x < W and 0 <= y < H and g[y][x] != ".":
            out[y * W + x] = k or g[y][x]

    def where(test):
        for y in range(H):
            for x in range(W):
                if g[y][x] != "." and test(x, y, g[y][x]):
                    keep(x, y)

    def windows(keys="gGm", share=0.6, lit=("e", "y")):
        for i, comp in enumerate(_components(g, set(keys))):
            if rnd(_seed(name) + i * 17) < share:
                top = min(y for _, y in comp)
                for x, y in comp:
                    keep(x, y, lit[0] if y == top else lit[1])

    if role == "fx":
        where(lambda x, y, k: True)
    elif name.startswith("ambulance"):
        where(lambda x, y, k: k != "k" and (y == 0 or (5 <= y <= 6 and 43 <= x <= 50) or k == "y"))
    elif name.startswith("helicopter"):
        where(lambda x, y, k: k in "rRw" and (y == 0 or y == 19))
    elif role == "parked":
        where(lambda x, y, k: k in "ym" or (k == "r" and x <= 2))
    elif name == "lamp":
        where(lambda x, y, k: y <= 8 and k in "mw")
    elif name == "space_needle":
        where(lambda x, y, k: k == "y" or (k == "r" and y < 2) or (18 <= y <= 19 and k in "wWc"))   # the halo glows
        for x, y in [(x, y) for y in range(20, 28) for x in range(W) if g[y][x] in "GgH"]:
            keep(x, y, "y" if (x + y) % 3 else "e")
    elif name.startswith("great_wheel"):
        windows(share=1.0)                                     # every gondola lit, in every frame
    elif name.startswith("public_market"):
        roof = MARKET_ROOF if name == "public_market" else 0
        where(lambda x, y, k: (y < roof and k in "rw") or (y >= roof + 26 and k in "rolyLpa"))
        windows(share=0.7)
    elif name == "st_rat":
        where(lambda x, y, k: (9 <= x <= 38 and 16 <= y <= 60 and k not in "ckeE") or (y >= 63 and k == "y"))
    elif name.startswith("tower_"):
        glass = g[H // 2][W // 2]
        for y in range(H):
            for x in range(W - 3):
                if g[y][x] not in ".k" and y < H - 10 and y % 3 and rnd(_seed(name) + (y // 3) * 101 + x // 3) < 0.38:
                    keep(x, y, "y" if (x // 3 + y // 3) % 2 else "e")
        windows(share=1.0)
    elif role in ("city", "town", "far"):
        if name == "coffee_house":
            where(lambda x, y, k: 28 <= y <= 32 and k == "w")
        elif name == "espresso_stand":
            where(lambda x, y, k: 9 <= y <= 13 and k == "w")
        elif name == "brewery":
            where(lambda x, y, k: k == "y")
        elif name == "hospital":
            where(lambda x, y, k: 3 <= y <= 12 and 5 <= x <= 16 and k in "Hw")
        elif name == "farmhouse":
            where(lambda x, y, k: k == "U")
            for i in list(out):
                out[i] = "y"
        windows(share=0.65 if role != "far" else 0.9)
    elif name == "bus_stop":
        where(lambda x, y, k: k in "gm")
        for i in list(out):
            out[i] = "e"
    return out
