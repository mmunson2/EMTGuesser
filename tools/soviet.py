# -*- coding: utf-8 -*-
"""The Soviet scenery level -> js/scenery.js (built by tools/scenery.py).

An eastern-bloc country in the 1970s, on a smoggy late afternoon: a low
hazy sun over grey-blue hills, and on the wooded ridge behind the road a
skyline of industry (cooling towers, striped smokestacks, a television
tower, a works; role "far"). Towns of five-storey panel blocks, a
polyclinic, a Gastronom, a house of culture with a mosaic; cities of
nine- and sixteen-storey blocks, a brutalist ministry on concrete fins, a
hotel with a rooftop sign, a heroic worker's statue and a space-rocket
monument. Birches between the concrete lamps, kiosks, a kvass barrel,
phone boxes, red flags and a star obelisk on the pavements; pines,
birches, haystacks, a silo, lattice pylons, red slogan boards and a
mosaic bus shelter in the country; boxy saloons, estates, little two-doors, official saloons and off-roaders parked; a
grey canal below an embankment. A forward-control van ambulance (white,
red band, red cross, one blue beacon) and a big twin-engined helicopter.

Same roles and engine names as the other levels (tools/scenery.py), its
own sizes and anchors. Every colour is from palette.SOVIET; the keys are
the alpine level's, so the shared drawings (wheel, stretcher, wreck,
rotors, reactions) work unchanged.
"""
import math

import palette
from scenery import Sprite, wheel, heart, sparkle, cross, stretcher, rotor, tail_rotor, wreck, wrecks_of
from scenery import ramp_map, recolour, look_over, ghost, components, name_seed

PALETTE = {                           # all from palette.SOVIET
    "k": "#1b1a1d", "n": "#1b1a1d",   # outline, tyres
    "U": "#2a3442", "H": "#46586e", "G": "#6f8a98", "g": "#a8c0c8", "m": "#d4dcd8",   # slate, glass, haze
    "w": "#f2efe6", "W": "#d6d1c4", "c": "#b9b4a6",   # white render, its shade, light concrete
    "C": "#8f8a7e", "d": "#66625a", "S": "#3e3c38",   # concrete, dark concrete, iron / asphalt
    "f": "#2f4424", "F": "#4a6634", "l": "#6f8c44", "L": "#a3b264",   # pine to dry grass
    "B": "#4a3424", "b": "#75502e", "a": "#a87c4c",   # dark wood, wood, light wood
    "e": "#e3d6b4", "E": "#c4a874",   # cream, ochre
    "r": "#c3261f", "R": "#861812",   # banner red
    "o": "#c4662a",                   # rust orange
    "y": "#e6b62e", "Y": "#9c7a1c",   # gold, old gold
    "u": "#2f5fd0",                   # beacon blue
    "q": "#e2b48e",                   # skin
    "t": "#4f8a80",                   # bronze patina
    "z": "#5a7a82", "Z": "#34505a",   # canal water
    "p": "#d49c94",                   # pastel pink render
    "x": "#c3261f", "X": "#861812",   # (the shared drawings' accent: red)
}
palette.check(PALETTE, "soviet PALETTE", palette.SOVIET)

LOOK = {
    "page": "#2a3442",
    "sky": ["#46586e", "#6f8a98", "#a8c0c8", "#d4dcd8", "#e3d6b4"],
    "stars": [], "star_count": 0,
    "sun": {"colours": ["#f2efe6", "#e3d6b4"], "halo": "#d4dcd8", "slices": False,
            "share": 0.06, "r": [8, 16], "x": 0.3, "top": 0.42},
    "clouds": 6,                      # one per sky sprite in order (cloud1-3, rook), then cloud1-2 again
    # Low grey-blue hills, then a pine forest on the foothills, then a
    # wooded ridge with the works and power stations of the far side
    # standing on it (js/scene.js rangeTile).
    "ranges": [
        # Far off, worn old mountains in the haze: rounded rock faces, ribs
        # and fissures in shade, misting into the plain (no snow line).
        {"style": "massif", "rise": 40, "height": 54, "spread": 52, "snowline": 999,
         "snow": "#a8c0c8", "snow_shade": "#6f8a98", "rock": "#a8c0c8", "rock_shade": "#6f8a98",
         "rock_dark": "#46586e", "foot": "#d4dcd8", "mist": [40, 56], "depth": 0.025, "seed": 0.4},
        # Then low hills under forest, blue with distance.
        {"style": "forest", "rise": 34, "height": 24, "stretch": 2.2, "clearings": 0.8, "tree_rows": 7,
         "tree": "#46586e", "tree_lit": "#6f8a98", "snow": "#6f8a98", "snow_shade": "#46586e",
         "ground": "#6f8a98", "ground_shade": "#46586e", "tip": "#6f8a98", "tip_shade": "#46586e",
         "foot": "#a8c0c8", "mist": [30, 42], "depth": 0.05, "seed": 1.9},
        # Foothills: a taller ridge of dark pine forest between the hills
        # and the near ridge; it hides the hills' feet when the camera
        # rises with the helicopter.
        {"style": "forest", "rise": 16, "height": 32, "stretch": 1.6, "clearings": 0.95, "tree_rows": 10,
         "tree": "#2f4424", "tree_lit": "#4a6634", "snow": "#4a6634", "snow_shade": "#2f4424",
         "ground": "#4a6634", "ground_shade": "#2f4424", "tip": "#4a6634", "tip_shade": "#2f4424",
         "foot": "#46586e", "mist": [14, 28], "depth": 0.1, "seed": 6.2},
        {"style": "forest", "rise": 6, "height": 14, "stretch": 1.3, "clearings": 0.55, "tree_rows": 3,
         "tree": "#2f4424", "tree_lit": "#4a6634", "snow": "#6f8c44", "snow_shade": "#4a6634",
         "foot": "#4a6634", "landmarks": {"share": 0.8}, "depth": 0.15, "seed": 3.3},
    ],
    "verge": "#4a6634", "grit": "#75502e",
    "sidewalk": "#b9b4a6", "joint": "#8f8a7e", "walk_edge": "#d6d1c4",
    "curb": "#8f8a7e", "road": "#3e3c38", "centre": "#d6d1c4", "road_edge": "#b9b4a6",
    # A concrete embankment, then the canal.
    "sand": "#8f8a7e", "flecks": ["#66625a", "#b9b4a6"], "surf": "#b9b4a6",
    "sea": ["#5a7a82", "#34505a", "#2a3442"], "glints": ["#a8c0c8", "#d4dcd8", "#6f8a98"],
    "wire": "#1b1a1d", "smoke": ["#b9b4a6", "#8f8a7e"],
    "tree": "birch", "tree_share": {"town": 0.7, "city": 0.45},
    # Between towns, stands of pine and birch (js/scene.js countryside).
    "forest": {"trees": ["pine", "pine_small", "birch_wild", "pine_tall"], "step": [7, 15], "share": 0.6},
}


# ------------------------------------------------------------------ helpers
def red_cross(s, cx, cy, arm=3, bar=1):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, "r")
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, "r")


def star(s, cx, cy, c="r"):
    """A small five-pointed star (7 px across)."""
    for x, y in ((3, 0), (2, 1), (3, 1), (4, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2),
                 (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (2, 4), (3, 4), (4, 4), (1, 5), (2, 5), (4, 5), (5, 5),
                 (1, 6), (5, 6)):
        s.px(cx - 3 + x, cy - 3 + y, c)


def panels(s, x0, y0, x1, y1, wall, seam, floor_h=7, panel_w=8, lit=0):
    """A prefabricated panel facade: seams between the panels, a window
    pair in each, now and then a lit one."""
    s.rect(x0, y0, x1, y1, wall)
    for y in range(y0, y1 + 1, floor_h):
        s.rect(x0, y, x1, y, seam)
    for x in range(x0, x1 + 1, panel_w):
        s.rect(x, y0, x, y1, seam)
    for fy in range(y0 + 2, y1 - 3, floor_h):
        for px in range(x0 + 2, x1 - 3, panel_w):
            k = (px * 7 + fy * 3) % 11
            if not hasattr(s, "panes"):
                s.panes = []                                   # lit after dark by chance (lights())
            s.panes.append((px, fy, px + 3, fy + 2))
            s.rect(px, fy, px + 3, fy + 2, "y" if k < lit else "G")
            s.rect(px, fy, px + 3, fy, "g" if k >= lit else "e")


def balconies(s, x0, x1, y0, y1, floor_h, colour, every=16):
    """Balcony fronts down the facade, a column of them every `every` px."""
    for x in range(x0, x1 - 6, every):
        for y in range(y0 + 4, y1 - 2, floor_h):
            s.rect(x, y, x + 6, y + 2, colour)
            s.rect(x, y + 2, x + 6, y + 2, "S")


def flat_roof(s, x0, x1, y, h=2):
    s.rect(x0, y, x1, y + h - 1, "d")
    s.rect(x0, y, x1, y, "C")


# ---------------------------------------------------------------- the ambulance
# A forward-control van: the cab sits over the front wheels, a flat nose
# with a rounded top, a long box behind; white, a red band, red crosses on
# the frosted windows, one blue beacon on the roof.
AMB_W, AMB_H = 56, 26
WHEELS = [[12, 24], [45, 24]]
WHEEL_R = 5.5


def ambulance(lights):
    s = Sprite(AMB_W, AMB_H)
    for y in range(3, 23):
        x0 = 1 + (2 if y == 3 else 1 if y == 4 else 0)                   # rounded tail
        x1 = 54 - (4 if y == 3 else 2 if y == 4 else 1 if y in (5, 6) else 0)   # rounded nose
        s.rect(x0, y, x1, y, "w")
    s.rect(1, 20, 54, 22, "W")                                 # sill, in shade
    s.rect(1, 12, 54, 13, "r")                                 # the red band
    s.rect(1, 14, 54, 14, "R")
    for x0 in (4, 15):                                         # frosted windows, red crosses
        s.rect(x0, 5, x0 + 8, 10, "m"); red_cross(s, x0 + 4, 7, 2, 0)
    s.rect(26, 5, 33, 10, "g"); s.rect(26, 8, 33, 10, "G")    # saloon window
    s.rect(36, 4, 36, 21, "W")                                 # cab door
    s.rect(38, 5, 48, 10, "g"); s.rect(38, 8, 48, 10, "G")    # cab window
    s.rect(51, 5, 54, 10, "G"); s.px(51, 5, "g")              # windscreen, edge on
    s.rect(53, 15, 55, 16, "y")                                # headlamp
    s.rect(52, 18, 55, 19, "c")                                # chrome grille
    s.rect(49, 21, 55, 23, "S"); s.rect(0, 20, 2, 23, "S")     # bumpers
    s.rect(0, 9, 0, 12, "r")
    s.rect(46, 15, 47, 15, "S")                                # door handle
    beacon = "u" if lights in (1, 2) else "U"
    s.rect(40, 0, 44, 2, beacon); s.rect(41, 0, 43, 0, "m" if lights == 1 else beacon)
    s.rect(39, 2, 45, 2, "S")
    s.rect(6, 1, 13, 2, "c")                                   # roof vent
    for wx, wy in WHEELS:                                      # wheel arches
        for y in range(s.h):
            for x in range(s.w):
                if y >= wy - 7 and math.hypot(x + 0.5 - (wx + 0.5), y + 0.5 - (wy + 0.5)) <= WHEEL_R + 1.2:
                    s.px(x, y, "." if y > 22 else "n")
    return s


def rear_door():
    s = Sprite(5, 19)
    s.rect(1, 0, 3, 16, "w"); s.rect(1, 2, 3, 6, "m"); s.rect(1, 9, 3, 10, "r")
    return s


# ------------------------------------------------------------- the helicopter
# A big twin-engined transport helicopter: a long round fuselage, the
# engines in a hump on top, a glazed nose, fixed wheels; white over blue
# with a red cheat line and a red cross.
HELI_W, HELI_H = 62, 24
HELI_MAST = [40, 0]
HELI_TAIL = [4, 5]
HELI_SKID = 40
HELI_DOOR = 30
HELI_DOOR_AT = [22, 8]


def helicopter(lights):
    s = Sprite(HELI_W, HELI_H)
    # The tail boom, rising to a fin.
    for x in range(4, 22):
        t = (x - 4) / 17
        top = int(round(7 + t * 1)); bot = int(round(9 + t * 3))
        s.rect(x, top, x, bot, "w"); s.px(x, bot, "H")
    s.rect(2, 1, 6, 8, "w"); s.rect(3, 0, 5, 0, "w"); s.rect(2, 6, 6, 8, "H")
    s.disc(4.5, 5.5, 2.2, "S")
    # The fuselage: a long rounded tube, blue below.
    for y in range(s.h):
        for x in range(s.w):
            if ((x + 0.5 - 40) / 21) ** 2 + ((y + 0.5 - 12.5) / 7) ** 2 <= 1:
                s.px(x, y, "w" if y < 14 else "H")
    s.rect(19, 13, 60, 13, "r")                                # cheat line
    for y in range(7, 12):                                     # glazed nose
        for x in range(53, 62):
            if s.g[y][x] in "wH":
                s.px(x, y, "g" if y < 9 else "G")
    s.rect(52, 7, 52, 12, "c")
    # The engines' hump and intakes.
    s.rect(28, 3, 52, 6, "w"); s.rect(30, 2, 50, 2, "c"); s.rect(48, 4, 51, 5, "S")
    s.rect(39, 0, 41, 1, "S")
    # Square windows, the door, a red cross.
    for x in (36, 40, 44, 48):
        s.rect(x, 8, x + 2, 10, "G"); s.px(x, 8, "g")
    s.rect(23, 8, 33, 18, "W"); s.rect(24, 9, 32, 17, "w")
    red_cross(s, 28, 13, 3, 1)
    # Fixed wheels on struts.
    s.rect(26, 19, 26, 21, "S"); s.rect(52, 19, 52, 21, "S")
    s.disc(26.5, 22, 1.8, "n"); s.disc(52.5, 22, 1.8, "n")
    s.rect(38, 19, 42, 19, "S")
    # Beacons: on the tail and under the belly.
    top, belly = ("u", "U") if lights == 1 else ("U", "u") if lights == 2 else ("U", "U")
    s.rect(3, 0, 5, 0, top); s.rect(39, 20, 41, 20, belly)
    return s


def heli_door():
    """The side door slid back along the fuselage, and the dark doorway."""
    s = Sprite(22, 11)
    s.rect(0, 0, 10, 10, "w"); s.rect(0, 0, 10, 0, "W"); s.rect(1, 2, 9, 4, "G")
    s.rect(10, 0, 10, 10, "W")
    s.rect(12, 0, 21, 10, "S")
    s.rect(14, 4, 16, 9, "d"); s.rect(14, 9, 20, 9, "d")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A doctor in a white coat and a white cap with a red cross."""
    s = Sprite(9, 14)
    s.rect(3, 0, 5, 1, "w"); s.px(4, 0, "r")                   # the cap
    s.rect(3, 2, 5, 4, "q"); s.px(5, 3, "n")
    s.rect(2, 5, 6, 10, "w"); s.rect(2, 9, 6, 10, "W")
    s.rect(6, 6, 7, 7, "q")
    if step == 0:
        s.rect(2, 11, 3, 12, "S"); s.rect(5, 11, 6, 12, "S")
    else:
        s.rect(3, 11, 5, 12, "S")
    s.px(2, 13, "n"); s.px(6, 13, "n")
    return s


# ---------------------------------------------------------------- town blocks
def khrushchyovka(wall, seam, balcony):
    """A five-storey panel block: a flat roof, a door with a concrete canopy."""
    def draw():
        s = Sprite(64, 44)
        flat_roof(s, 0, 63, 0, 3)
        panels(s, 1, 3, 62, 41, wall, seam, 7, 8, 2)
        balconies(s, 5, 62, 3, 41, 7, balcony, 24)
        s.rect(0, 42, 63, 43, "C")                             # the plinth
        s.rect(26, 36, 33, 43, "S"); s.rect(27, 37, 32, 43, "B")   # the entrance
        s.rect(24, 34, 35, 35, "c"); s.rect(24, 35, 35, 35, "d")
        s.px(31, 40, "y")
        return s
    return draw


def polyclinic():
    """The district polyclinic: low, white, a long ribbon of windows, a red
    cross sign on the roof, a canopy over the entrance at the right."""
    s = Sprite(70, 34)
    flat_roof(s, 0, 69, 9, 2)
    s.rect(1, 11, 68, 33, "w"); s.rect(68, 11, 68, 33, "W")
    s.rect(4, 0, 18, 8, "w"); s.rect(4, 0, 18, 0, "W")        # the sign
    red_cross(s, 11, 4, 3, 1)
    s.rect(10, 9, 10, 9, "S"); s.rect(13, 9, 13, 9, "S")
    for y in (14, 21):                                         # ribbon windows
        s.rect(2, y, 45, y + 3, "G"); s.rect(2, y, 45, y, "g")
        for x in range(2, 46, 6):
            s.rect(x, y, x, y + 3, "W")
    s.rect(46, 24, 69, 25, "c"); s.rect(46, 26, 69, 26, "d")   # canopy on posts
    s.rect(48, 27, 48, 33, "C"); s.rect(67, 27, 67, 33, "C")
    s.rect(52, 27, 63, 33, "G"); s.rect(52, 27, 63, 28, "g"); s.rect(57, 27, 57, 33, "S")
    s.rect(1, 30, 45, 33, "c")                                 # a concrete base course
    return s


def gastronom():
    """A food store: a glass ground floor under a big red sign, a block above."""
    s = Sprite(52, 40)
    flat_roof(s, 0, 51, 0, 2)
    panels(s, 1, 2, 50, 25, "c", "C", 7, 10, 1)
    s.rect(0, 26, 51, 31, "r"); s.rect(0, 31, 51, 31, "R")    # the sign: letters as bars
    for x in range(5, 47, 5):
        s.rect(x, 27, x + 3, 29, "w")
    s.rect(1, 32, 50, 39, "G"); s.rect(1, 32, 50, 33, "g")    # the shop window
    for x in range(1, 51, 10):
        s.rect(x, 32, x, 39, "S")
    s.rect(22, 33, 28, 39, "S")
    for x in (5, 9, 37, 41):                                   # pyramids of tins in the window
        s.rect(x, 37, x + 2, 39, "y"); s.px(x + 1, 36, "y")
    return s


def dom_kultury():
    """A house of culture: a portico of square columns, a mosaic panel of
    a worker and a rising sun, a flat cornice."""
    s = Sprite(68, 56)
    s.rect(0, 0, 67, 4, "c"); s.rect(0, 4, 67, 4, "C")       # cornice
    s.rect(2, 5, 65, 55, "e"); s.rect(65, 5, 65, 55, "E")
    s.rect(10, 8, 57, 29, "C")                                 # the mosaic panel
    s.disc(33.5, 29, 12, "y"); s.disc(33.5, 29, 8, "o")       # the sun
    for i in range(0, 48, 4):
        s.rect(10 + i, 8, 11 + i, 9, "r")
    s.rect(20, 14, 23, 29, "R"); s.rect(19, 10, 24, 14, "q"); s.rect(19, 9, 24, 10, "B")   # a worker
    s.rect(24, 15, 28, 16, "R"); s.rect(28, 10, 29, 16, "S"); s.rect(27, 10, 31, 12, "S")  # a raised hammer
    s.rect(40, 14, 44, 29, "U"); s.rect(40, 10, 44, 14, "q"); s.rect(39, 9, 45, 10, "r")   # and a woman with a sheaf
    s.rect(45, 12, 49, 20, "y"); s.rect(46, 20, 48, 24, "Y")
    s.rect(10, 29, 57, 30, "S")
    s.rect(2, 31, 65, 33, "c")                                 # portico beam
    for x in range(5, 64, 8):                                  # square columns
        s.rect(x, 34, x + 2, 55, "w"); s.rect(x + 2, 34, x + 2, 55, "W")
    for x in range(8, 61, 8):
        s.rect(x, 36, x + 4, 55, "S"); s.rect(x, 36, x + 4, 41, "H")
    s.rect(0, 53, 67, 55, "C")                                 # steps
    return s


# ------------------------------------------------------------- city buildings
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """A concrete hospital block: ribbon windows between concrete bands,
    the red cross on the stair hut, a helipad, the emergency entrance under
    a canopy at the right."""
    s = Sprite(90, 72)
    s.rect(0, 16, 89, 71, "c"); s.rect(89, 16, 89, 71, "C")
    s.rect(0, 14, 89, 15, "d")
    for y in (19, 28, 37, 46):
        s.rect(1, y, 88, y + 4, "G"); s.rect(1, y, 88, y + 1, "g")
        for x in range(1, 89, 5):
            s.rect(x, y, x, y + 4, "C")
        s.rect(0, y + 6, 89, y + 7, "W")
    s.rect(0, 55, 89, 56, "d")
    s.rect(3, 0, 29, 13, "w"); s.rect(29, 0, 29, 13, "W")     # the stair hut
    red_cross(s, 11, 6, 4, 1)
    s.rect(20, 5, 28, 13, "W"); s.rect(21, 6, 27, 13, "S"); s.px(26, 10, "y")
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "C")
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "S")
    for x in range(lo, hi + 1, 5):
        s.px(x, HOSPITAL_PAD, "r" if (x - lo) % 10 == 0 else "w")
    for x in range(4, 46, 8):
        s.window(x, 60, 5, 7)
    s.rect(52, 57, 89, 59, "w"); s.rect(52, 60, 89, 60, "C")   # canopy
    red_cross(s, 58, 58, 1, 0)
    s.rect(54, 61, 54, 71, "C"); s.rect(87, 61, 87, 71, "C")
    s.window(62, 62, 16, 10)
    s.rect(70, 62, 70, 71, "S")
    return s


def panel_tower(floors, wall, seam, balcony, crown=None):
    """A tall panel block, nine or sixteen storeys; a lift tower on the
    roof, sometimes a slogan in red on top."""
    def draw():
        h = floors * 6 + 12
        s = Sprite(40, h)
        s.rect(13, 0, 26, 5, "C"); s.rect(13, 0, 26, 0, "c")   # lift machinery
        if crown:
            s.rect(2, 1, 37, 4, "r")
            for x in range(4, 36, 4):
                s.rect(x, 2, x + 2, 3, "w")
        flat_roof(s, 0, 39, 6, 2)
        panels(s, 1, 8, 38, h - 5, wall, seam, 6, 6, 2)
        balconies(s, 7, 38, 8, h - 5, 6, balcony, 18)
        s.rect(0, h - 4, 39, h - 1, "C")
        s.rect(16, h - 8, 23, h - 1, "S"); s.rect(17, h - 7, 22, h - 1, "B")
        s.rect(14, h - 10, 25, h - 9, "c")
        return s
    return draw


def ministry():
    """A brutalist ministry: an upper block cantilevered over a recessed
    floor, deep vertical concrete fins, a state star over the entrance."""
    s = Sprite(72, 92)
    s.rect(0, 0, 71, 3, "C"); s.rect(0, 0, 71, 0, "c")
    s.rect(0, 4, 71, 63, "d")
    for x in range(2, 70, 6):                                  # the fins
        s.rect(x, 4, x + 2, 63, "c"); s.rect(x + 2, 4, x + 2, 63, "C")
    for y in range(8, 62, 8):
        for x in range(5, 68, 6):
            s.rect(x, y, x + 2, y + 4, "G"); s.px(x, y, "g")
    s.rect(0, 64, 71, 67, "C")                                 # the cantilever's edge
    s.rect(8, 68, 63, 79, "S")                                 # recessed floor on pilotis
    for x in range(10, 62, 12):
        s.rect(x, 68, x + 3, 91, "c"); s.rect(x + 3, 68, x + 3, 91, "C")
    s.rect(20, 80, 51, 91, "G"); s.rect(20, 80, 51, 82, "g"); s.rect(35, 80, 35, 91, "S")
    s.rect(0, 89, 71, 91, "c")                                 # steps
    star(s, 36, 72, "r")
    return s


def hotel():
    """A slab hotel: a glazed grid, balconies, big red letters on the roof."""
    s = Sprite(56, 104)
    for x in range(2, 54, 7):                                  # the rooftop sign on a frame
        s.rect(x, 2, x + 5, 9, "r"); s.rect(x + 1, 4, x + 4, 7, "w"); s.rect(x + 2, 5, x + 3, 6, "r")
    s.rect(2, 10, 53, 11, "S"); s.rect(8, 12, 8, 13, "S"); s.rect(47, 12, 47, 13, "S")
    flat_roof(s, 0, 55, 14, 2)
    s.rect(1, 16, 54, 92, "w"); s.rect(54, 16, 54, 92, "W")
    for y in range(18, 90, 5):
        for x in range(3, 53, 5):
            s.rect(x, y, x + 3, y + 2, "G"); s.rect(x, y, x + 3, y, "g")
        s.rect(1, y + 3, 54, y + 3, "c")
    s.rect(0, 93, 55, 103, "d")                                # the podium
    s.rect(4, 95, 51, 103, "G"); s.rect(4, 95, 51, 96, "g")
    for x in range(4, 52, 8):
        s.rect(x, 95, x, 103, "S")
    s.rect(0, 92, 55, 92, "r")
    return s


def worker_monument():
    """A heroic worker in bronze on a stepped granite plinth, a hammer
    raised over his head, a banner streaming behind."""
    s = Sprite(36, 96)
    s.rect(4, 74, 31, 95, "C"); s.rect(29, 74, 31, 95, "d")   # the plinth
    s.rect(2, 90, 33, 95, "c"); s.rect(6, 70, 29, 73, "c")
    s.rect(9, 80, 26, 84, "y"); s.rect(11, 81, 24, 83, "Y")   # a gilded inscription
    star(s, 18, 87, "R")
    # The figure (patina): legs apart, torso, a raised arm with the hammer.
    s.rect(12, 50, 15, 69, "t"); s.rect(20, 50, 23, 69, "t")   # legs
    s.rect(11, 28, 24, 50, "t"); s.rect(21, 28, 24, 50, "Z")   # torso, shaded side
    s.rect(14, 20, 20, 27, "t"); s.rect(19, 20, 20, 27, "Z")   # head
    s.rect(8, 30, 10, 46, "t")                                 # the lowered arm
    s.rect(23, 10, 26, 29, "t"); s.rect(25, 10, 26, 29, "Z")   # the raised arm
    s.rect(21, 4, 30, 8, "Z"); s.rect(25, 8, 26, 12, "Z")      # the hammer
    for i, y in enumerate(range(30, 46)):                     # the banner behind
        s.rect(1 + i // 4, y, 10 - i // 3, y, "R")
    s.rect(1, 30, 4, 30, "r")
    return s


def rocket_monument():
    """A monument to the conquest of space: a rocket on a soaring trail of
    titanium, on a plinth."""
    s = Sprite(34, 120)
    s.rect(6, 108, 27, 119, "C"); s.rect(25, 108, 27, 119, "d"); s.rect(4, 116, 29, 119, "c")
    star(s, 16, 113, "y")
    for i, y in enumerate(range(16, 108)):                     # the trail: a tapering curved fin
        t = i / 92
        cx = 16 + math.sin(t * 2.2) * 6 * t
        half = 1 + t * 6
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            s.px(x, y, "w" if x < cx else "c")
    for y in range(0, 18):                                     # the rocket
        half = min(3, y // 3)
        s.rect(16 - half, y, 16 + half, y, "w" if y < 14 else "c")
    s.rect(12, 13, 13, 17, "c"); s.rect(19, 13, 20, 17, "c")
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A concrete lamp post with a curved arm."""
    s = Sprite(12, 36)
    s.rect(2, 4, 3, 35, "c"); s.rect(3, 4, 3, 35, "C")
    s.rect(1, 32, 4, 35, "C")
    s.rect(3, 2, 6, 3, "c"); s.rect(6, 1, 10, 2, "c")
    s.rect(7, 3, 11, 3, "S"); s.rect(8, 4, 10, 4, "y")
    return s


def birch():
    """A birch: a white trunk with black marks, a light airy crown."""
    s = Sprite(22, 46)
    s.rect(10, 14, 11, 45, "w"); s.rect(11, 14, 11, 45, "W")
    for y in range(16, 44, 5):
        s.rect(10, y, 10 + (y // 5) % 2, y, "S")
    s.px(9, 22, "w"); s.px(8, 21, "w"); s.px(13, 18, "w"); s.px(14, 17, "w")
    for cx, cy, r in ((11, 12, 8), (6, 18, 5), (16, 17, 5.5), (11, 5, 5)):
        s.disc(cx, cy, r, "F")
    for cx, cy, r in ((9, 9, 4.5), (14, 13, 3), (6, 16, 2.5)):
        s.disc(cx, cy, r, "l")
    for x, y in ((8, 6), (12, 4), (5, 15), (10, 11), (15, 10), (17, 16)):
        s.px(x, y, "L")
    for y in range(20, 26):                                    # trailing twigs
        s.px(4 + (y % 2), y, "F"); s.px(17 - (y % 2), y, "F")
    return s


def kiosk():
    """A newspaper kiosk: a glazed box under a sloping roof."""
    s = Sprite(18, 24)
    s.rect(0, 0, 17, 3, "r"); s.rect(0, 3, 17, 3, "R")
    s.rect(2, 1, 15, 2, "w")
    s.rect(1, 4, 16, 23, "C"); s.rect(16, 4, 16, 23, "d")
    s.rect(2, 6, 15, 14, "g"); s.rect(2, 10, 15, 14, "G")
    for x in (4, 8, 12):                                       # papers in the window
        s.rect(x, 11, x + 2, 14, "w"); s.px(x, 11, "r")
    s.rect(1, 15, 16, 16, "c")
    return s


def kvass():
    """A kvass barrel on a little trailer, a tap at its end."""
    s = Sprite(24, 16)
    for y in range(0, 11):
        half = int(round(math.sqrt(max(0, 30 - (y - 5) ** 2)) * 0.6))
        s.rect(1, y, 22, y, "y" if y < 7 else "Y")
    s.rect(2, 3, 21, 4, "r"); s.rect(4, 2, 4, 9, "Y"); s.rect(19, 2, 19, 9, "Y")
    s.rect(23, 6, 23, 8, "S")
    s.rect(4, 11, 20, 11, "S"); s.disc(8.5, 13.5, 2.2, "n"); s.disc(15.5, 13.5, 2.2, "n")
    s.rect(0, 11, 3, 11, "S")
    return s


def phone_booth():
    s = Sprite(10, 26)
    s.rect(0, 0, 9, 1, "r")
    s.rect(0, 2, 9, 25, "r"); s.rect(8, 2, 9, 25, "R")
    s.rect(2, 4, 7, 18, "g"); s.rect(2, 11, 7, 18, "G")
    s.rect(3, 8, 5, 11, "S")
    s.rect(1, 20, 8, 24, "R")
    return s


def bench():
    s = Sprite(16, 9)
    s.rect(1, 0, 14, 1, "F"); s.rect(1, 4, 14, 5, "F")
    s.rect(2, 2, 2, 8, "C"); s.rect(13, 2, 13, 8, "C"); s.rect(1, 6, 3, 8, "C"); s.rect(12, 6, 14, 8, "C")
    return s


def flags():
    """Two red flags on a tall mast."""
    s = Sprite(16, 48)
    s.rect(1, 2, 1, 47, "c"); s.rect(0, 44, 2, 47, "C")
    s.rect(2, 3, 14, 10, "r"); s.rect(2, 10, 14, 10, "R")
    for x in range(10, 15, 2):
        s.px(x, 10, ".")
    star(s, 5, 6, "y")
    s.rect(2, 14, 11, 19, "r"); s.rect(2, 19, 11, 19, "R")
    s.px(1, 0, "y"); s.px(1, 1, "y")
    return s


def obelisk():
    """A concrete obelisk topped by a red star, on a plinth."""
    s = Sprite(14, 56)
    star(s, 7, 3, "r")
    for y in range(8, 48):
        half = 2 + (y - 8) // 16
        s.rect(7 - half, y, 6 + half, y, "c"); s.rect(7, y, 6 + half, y, "C")
    s.rect(1, 48, 12, 55, "d"); s.rect(1, 48, 12, 48, "C")
    s.rect(4, 51, 9, 52, "y")
    return s


def bus_stop():
    """A concrete bus shelter with a mosaic back wall and the stop's sign."""
    s = Sprite(30, 28)
    s.rect(0, 4, 23, 6, "c"); s.rect(0, 6, 23, 6, "C")       # the roof slab
    s.rect(1, 7, 3, 27, "c"); s.rect(3, 7, 3, 27, "C")
    s.rect(4, 7, 22, 22, "C")                                  # mosaic: a sun, waves, a gull
    for y in range(7, 23):
        for x in range(4, 23):
            k = (x * 3 + y * 5) % 7
            if y < 13:
                s.px(x, y, "y" if math.hypot(x - 13, y - 12) < 4 else "t" if k else "g")
            else:
                s.px(x, y, "z" if (x + y) % 4 else "g")
    s.rect(4, 23, 22, 24, "F"); s.rect(6, 25, 20, 25, "S")    # the bench
    s.rect(27, 6, 27, 27, "C")
    s.rect(24, 0, 29, 5, "w"); s.rect(24, 0, 29, 0, "S")
    s.rect(25, 2, 28, 3, "y")
    return s


def hydrant():
    s = Sprite(7, 11)
    s.rect(2, 0, 4, 0, "S")
    s.rect(1, 1, 5, 10, "r"); s.rect(0, 4, 6, 5, "r"); s.rect(4, 1, 5, 10, "R")
    s.rect(1, 1, 5, 1, "S")
    return s


# --------------------------------------------------------------- the country
def pine(w, h):
    """A pine: a tall bare trunk, a ragged dark crown."""
    def draw():
        s = Sprite(w, h)
        cx = w // 2
        s.rect(cx, h // 3, cx + 1, h - 1, "b"); s.rect(cx + 1, h // 3, cx + 1, h - 1, "B")
        for cx2, cy, r in ((cx, h * 0.18, w * 0.36), (cx - w * 0.2, h * 0.3, w * 0.24), (cx + w * 0.22, h * 0.27, w * 0.26)):
            s.disc(cx2 + 0.5, cy, r, "f")
        for cx2, cy, r in ((cx - 1, h * 0.14, w * 0.2), (cx - w * 0.22, h * 0.27, w * 0.12)):
            s.disc(cx2 + 0.5, cy, r, "F")
        return s
    return draw


def wild_birch():
    s = birch()
    return s


def haystack():
    s = Sprite(20, 18)
    for y in range(18):
        half = min(9, 2 + y * 0.6)
        s.rect(int(10 - half), y, int(9 + half), y, "E" if y % 4 else "a")
    s.rect(9, 0, 10, 3, "B")
    return s


def silo():
    """A collective farm's concrete silo and its shed."""
    s = Sprite(36, 50)
    s.rect(2, 8, 15, 49, "c"); s.rect(12, 8, 15, 49, "C")
    for y in range(12, 49, 6):
        s.rect(2, y, 15, y, "C")
    for y in range(0, 8):
        half = int(round(math.sqrt(max(0, 49 - (y - 8) ** 2))))
        s.rect(max(2, 9 - half), y, min(15, 8 + half), y, "C")
    s.rect(16, 28, 35, 49, "c"); s.rect(16, 24, 35, 27, "R")  # the shed
    s.rect(20, 34, 30, 49, "S"); s.rect(21, 35, 29, 49, "d")
    star(s, 26, 30, "r")
    return s


def pylon():
    """A lattice steel pylon."""
    s = Sprite(24, 60)
    for y in range(0, 60):
        half = 1 + y * 0.17
        l, r = int(round(12 - half)), int(round(11 + half))
        s.px(l, y, "d"); s.px(r, y, "d")
        if y % 6 == 0:
            s.rect(l, y, r, y, "d")
        if y % 6 < 3:
            s.px(l + (y % 6) * 2, y, "d"); s.px(r - (y % 6) * 2, y, "d")
    for y, half in ((8, 11), (18, 11)):
        s.rect(12 - half, y, 11 + half, y, "d")
        s.rect(12 - half, y + 1, 12 - half, y + 3, "c"); s.rect(11 + half, y + 1, 11 + half, y + 3, "c")
    return s


def slogan():
    """A red slogan board on posts: white letters and a star."""
    s = Sprite(44, 30)
    s.rect(6, 16, 7, 29, "C"); s.rect(36, 16, 37, 29, "C")
    s.rect(0, 0, 43, 16, "r"); s.rect(0, 16, 43, 16, "R")
    star(s, 6, 6, "y")
    for x in range(13, 41, 4):                                 # letters as blocks
        s.rect(x, 4, x + 2, 7, "w")
    for x in range(4, 40, 3):
        s.rect(x, 11, x + 1, 13, "w")
    return s


def izba():
    """A village log house: carved window frames, a tin roof."""
    s = Sprite(34, 28)
    s.gable(0, 33, 0, 9, "t", "Z")
    s.rect(2, 10, 31, 27, "b")
    for y in range(11, 28, 2):
        s.rect(2, y, 31, y, "B")
    for x in (7, 20):
        s.rect(x - 1, 13, x + 6, 22, "w"); s.rect(x, 14, x + 5, 20, "G"); s.rect(x, 14, x + 5, 16, "g")
        s.rect(x - 1, 12, x + 6, 12, "u")
    s.rect(15, 3, 18, 7, "w")                                  # a carved gable window
    return s


def road_sign():
    """A place-name sign: blue, white letters, on a post."""
    s = Sprite(26, 26)
    s.rect(12, 10, 13, 25, "c")
    s.rect(0, 0, 25, 11, "w"); s.rect(1, 1, 24, 10, "U")
    s.rect(4, 4, 21, 6, "w")
    return s


def power_pole():
    """A concrete pole with a crossarm."""
    s = Sprite(15, 44)
    s.rect(6, 0, 8, 43, "c"); s.rect(8, 0, 8, 43, "C")
    s.rect(0, 3, 14, 4, "d")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "w")
    return s


# ----------------------------------------------------------------- parked cars
def boxy(body, shade):
    """A boxy three-box saloon with chrome bumpers."""
    def draw():
        s = Sprite(34, 13)
        s.rect(1, 5, 32, 10, body); s.rect(1, 10, 32, 10, shade)
        s.rect(9, 0, 23, 4, body)
        s.rect(10, 1, 15, 4, "g"); s.rect(17, 1, 22, 4, "g")
        s.rect(0, 9, 33, 9, "c")
        s.rect(31, 6, 32, 7, "y"); s.rect(1, 6, 1, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 10.5, 2.6, "n"); s.px(cx, 10, "c")
        return s
    return draw


def kombi(body, shade):
    """The boxy saloon's estate: the flat roof runs to a square tail."""
    def draw():
        s = Sprite(34, 13)
        s.rect(1, 5, 32, 10, body); s.rect(1, 10, 32, 10, shade)
        s.rect(1, 0, 23, 4, body)
        s.rect(2, 1, 7, 4, "g"); s.rect(9, 1, 15, 4, "g"); s.rect(17, 1, 22, 4, "g")
        s.rect(0, 9, 33, 9, "c")
        s.rect(31, 6, 32, 7, "y"); s.rect(1, 5, 1, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 10.5, 2.6, "n"); s.px(cx, 10, "c")
        return s
    return draw


def trabi(body, shade):
    """A small square two-door: a white lid on thin pillars, a slab nose."""
    def draw():
        s = Sprite(26, 12)
        s.rect(1, 4, 24, 9, body); s.rect(1, 9, 24, 9, shade)
        s.rect(7, 0, 18, 3, "w")
        s.rect(8, 1, 11, 3, "g"); s.rect(13, 1, 17, 3, "g")
        s.rect(0, 8, 25, 8, "C")
        s.rect(23, 5, 24, 6, "y"); s.rect(1, 5, 1, 6, "r")
        for cx in (5, 20):
            s.disc(cx + 0.5, 9.5, 2.3, "n"); s.px(cx, 9, "c")
        return s
    return draw


def volga(body, shade):
    """A long, square-cut official saloon: flat bonnet and boot, chrome
    bumpers and side strip, a mascot on the bonnet."""
    def draw():
        s = Sprite(38, 13)
        s.rect(1, 5, 36, 10, body); s.rect(1, 10, 36, 10, shade)
        s.rect(11, 0, 25, 4, body); s.px(10, 4, body); s.px(26, 4, body)
        s.rect(12, 1, 17, 4, "g"); s.rect(19, 1, 24, 4, "g")
        s.rect(0, 9, 37, 9, "c"); s.rect(1, 7, 36, 7, "c")
        s.rect(36, 5, 36, 8, "c"); s.px(35, 6, "y")
        s.rect(1, 5, 1, 6, "r")
        s.px(33, 4, "c")
        for cx in (8, 29):
            s.disc(cx + 0.5, 10.5, 2.7, "n"); s.disc(cx + 0.5, 10.5, 1.2, "c")
        return s
    return draw


def jeep(body, shade, top):
    """A square army-style off-roader: a canvas top, flat panels, an upright
    screen, a spare wheel on the back, high off the ground."""
    def draw():
        s = Sprite(31, 16)
        s.rect(3, 0, 21, 6, top)
        s.rect(5, 1, 9, 4, "g"); s.rect(12, 1, 17, 4, "g")
        s.rect(22, 0, 22, 6, "S"); s.rect(23, 1, 23, 5, "g")
        s.rect(2, 7, 29, 11, body); s.rect(2, 11, 29, 11, shade)
        s.rect(24, 6, 29, 6, body)
        s.rect(28, 8, 29, 9, "y"); s.rect(2, 8, 2, 9, "r")
        s.disc(1.5, 8.5, 2.4, "n"); s.px(1, 8, "c")
        for cx in (7, 24):
            s.disc(cx + 0.5, 12.5, 3.0, "n"); s.px(cx, 12, "C")
        return s
    return draw


def niva(body, shade):
    """A boxy three-door off-roader: a tall glasshouse, black bumpers."""
    def draw():
        s = Sprite(28, 14)
        s.rect(1, 5, 26, 10, body); s.rect(1, 10, 26, 10, shade)
        s.rect(2, 0, 18, 4, body); s.rect(19, 1, 19, 4, body); s.rect(20, 3, 20, 4, body)
        s.rect(3, 1, 8, 4, "g"); s.rect(10, 1, 17, 4, "g"); s.rect(18, 2, 18, 4, "g")
        s.rect(0, 9, 27, 9, "S")
        s.rect(25, 6, 26, 7, "y"); s.rect(1, 6, 1, 7, "r")
        for cx in (6, 21):
            s.disc(cx + 0.5, 11, 2.8, "n"); s.px(cx, 11, "c")
        return s
    return draw


# ------------------------------------------ far off, the works on the ridge
# Small and plain, no outline: drawn into the wooded ridge (js/scene.js).
def cooling_tower():
    """A power station's cooling tower; its steam (anchor `plumes`) is
    drawn live by js/scene.js, billowing up and drifting off."""
    s = Sprite(30, 46)
    for y in range(16, 46):                                    # the hyperbolic shell
        t = (y - 16) / 29
        half = 6 + 6 * abs(t - 0.62) ** 1.3 * 2.2
        for x in range(int(round(15 - half)), int(round(14 + half)) + 1):
            s.px(x, y, "c" if x < 17 else "C")
    s.rect(9, 16, 20, 16, "d")
    return s


def chimneys():
    """Two tall red-and-white striped stacks over a works shed, smoking
    (anchor `plumes`, drawn live by js/scene.js)."""
    s = Sprite(26, 66)
    s.rect(0, 50, 25, 65, "C"); s.rect(0, 47, 25, 49, "d")
    for x in range(2, 24, 4):
        s.rect(x, 53, x + 2, 56, "g")
    for cx, top in ((7, 14), (18, 20)):
        for y in range(top, 50):
            s.rect(cx - 1, y, cx + 1, y, "r" if (y // 5) % 2 else "w")
    return s


def tv_tower():
    """A concrete television tower: a slim shaft, a pod, a red-white mast."""
    s = Sprite(16, 80)
    for y in range(28, 80):
        half = 1 + (y - 28) // 18
        s.rect(8 - half, y, 7 + half, y, "c"); s.rect(8, y, 7 + half, y, "C")
    s.rect(3, 22, 12, 27, "c"); s.rect(9, 22, 12, 27, "C")    # the pod
    s.rect(3, 24, 12, 24, "G")
    for y in range(0, 22):
        s.px(7, y, "r" if (y // 3) % 2 else "w")
    s.rect(2, 76, 13, 79, "d")
    return s


def kombinat():
    """A works: saw-tooth shed roofs, a gantry, a stack."""
    s = Sprite(40, 30)
    for i in range(4):                                         # saw-tooth roofs
        x0 = 2 + i * 9
        for j in range(5):
            s.rect(x0 + j, 14 - j, x0 + 8, 14 - j, "C")
        s.rect(x0, 9, x0, 14, "g")
    s.rect(2, 15, 37, 29, "c"); s.rect(30, 15, 37, 29, "C")
    for x in range(4, 36, 5):
        s.rect(x, 18, x + 2, 21, "G")
    s.rect(36, 0, 38, 15, "d")                                 # a stack
    s.rect(34, 0, 37, 0, "C")
    s.rect(0, 6, 1, 29, "S"); s.rect(0, 6, 12, 6, "S")        # a gantry crane
    return s


def cloud(w, h, blobs):
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "m" if y < h - 4 else "g" if y < h - 2 else "G")
        return s
    return make


def rook(pose):
    """A rook, black with a pale grey beak: gliding (pose 0), wings up (1)
    or down (2), fingered wingtips."""
    s = Sprite(15, 8)
    s.rect(5, 3, 9, 4, "k"); s.rect(10, 3, 11, 3, "k"); s.px(12, 3, "d")   # body, head, beak
    s.px(3, 3, "k"); s.px(3, 4, "k"); s.px(4, 4, "k")                     # tail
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
    "cloud1": cloud(40, 12, [(10, 8, 9, 4), (21, 6, 11, 5), (31, 8, 8, 4)]),
    "cloud2": cloud(26, 8, [(8, 5, 7, 3), (16, 4, 8, 3), (22, 6, 4, 2)]),
    "cloud3": cloud(54, 12, [(10, 8, 9, 4), (22, 6, 11, 5), (36, 6, 10, 5), (46, 8, 7, 4)]),
    "rook": lambda: rook(0),
    "rook_f1": lambda: rook(1),
    "rook_f2": lambda: rook(2),
}

AMB = {"wheels": WHEELS,
       "headlamp": [55, 15]}          # after dark its beam lights the road (js/scene.js beamArt)
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}
WIRES = {"wires": [[-6, 2], [6, 2]]}

SPRITES = {
    # Cities: the hospital, panel towers, a ministry, a hotel, monuments.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "panel9": (panel_tower(9, "c", "C", "w"), 3, "city"),
    "panel9_blue": (panel_tower(9, "g", "G", "w"), 2, "city"),
    "panel16": (panel_tower(16, "W", "c", "r", crown=True), 2, "city"),
    "panel16_ochre": (panel_tower(16, "e", "E", "w"), 1, "city"),
    "ministry": (ministry, 1, "city", {"grand": True, "once": True}),
    "hotel": (hotel, 1, "city"),
    "worker_monument": (worker_monument, 1, "city", {"grand": True, "once": True}),
    "rocket_monument": (rocket_monument, 1, "city", {"grand": True, "once": True}),
    # Towns.
    "clinic": (polyclinic, 0, "town", {"door": 57}),
    "house_panel": (khrushchyovka("c", "C", "w"), 4, "town", {"door": 29}),
    "house_panel_ochre": (khrushchyovka("e", "E", "w"), 3, "town", {"door": 29}),
    "house_panel_pink": (khrushchyovka("p", "E", "w"), 2, "town", {"door": 29}),
    "house_panel_blue": (khrushchyovka("m", "g", "r"), 2, "town", {"door": 29}),
    "gastronom": (gastronom, 2, "town"),
    "dom_kultury": (dom_kultury, 1, "town", {"grand": True}),
    # Open country.
    "pine": (pine(18, 46), 4, "country"),
    "pine_small": (pine(12, 28), 3, "country"),
    "pine_tall": (pine(22, 64), 2, "country"),
    "birch_wild": (wild_birch, 4, "country"),
    "haystack": (haystack, 3, "country"),
    "silo": (silo, 1, "country"),
    "pylon": (pylon, 1, "country"),
    "slogan": (slogan, 1, "country"),
    "izba": (izba, 2, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", WIRES),
    # Street things.
    "birch": (birch, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "kiosk": (kiosk, 2, "street"),
    "kvass": (kvass, 1, "street"),
    "phone_booth": (phone_booth, 2, "street"),
    "bench": (bench, 2, "street"),
    "flags": (flags, 1, "street"),
    "obelisk": (obelisk, 1, "street"),
    "bus_stop": (bus_stop, 1, "street"),
    "hydrant": (hydrant, 1, "street"),
    # Far off, on the wooded ridge (no outline: they are distant).
    "cooling_tower": (cooling_tower, 3, "far", {"outline": False,
                      "plumes": [{"at": [15, 15], "r": 6, "rise": 26, "c": ["w", "m"]}]}),
    "chimneys": (chimneys, 3, "far", {"outline": False, "plumes": [
        {"at": [7, 13], "r": 2, "rise": 14, "c": ["c", "C"]}, {"at": [18, 19], "r": 2, "rise": 14, "c": ["c", "C"]}]}),
    "tv_tower": (tv_tower, 1, "far", {"outline": False}),
    "kombinat": (kombinat, 3, "far", {"outline": False}),
    # Parked.
    "car_boxy": (boxy("w", "W"), 3, "parked"),
    "car_boxy_red": (boxy("R", "B"), 2, "parked"),
    "car_boxy_ochre": (boxy("E", "b"), 1, "parked"),
    "car_kombi": (kombi("G", "H"), 2, "parked"),
    "car_trabi": (trabi("g", "G"), 2, "parked"),
    "car_trabi_cream": (trabi("e", "E"), 1, "parked"),
    "car_volga": (volga("S", "k"), 1, "parked"),
    "car_volga_white": (volga("w", "W"), 1, "parked"),
    "car_jeep": (jeep("F", "f", "l"), 1, "parked"),
    "car_niva": (niva("o", "B"), 1, "parked"),
    # Vehicles.
    "ambulance": (lambda: ambulance(None), 0, "vehicle", dict(AMB, frame="parked")),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", dict(AMB, frame="flash")),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", dict(AMB, frame="flash")),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", dict(HELI, frame="heli_parked")),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", dict(HELI, frame="heli_flash")),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: rotor(74, "r"), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: rotor(50, "r"), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: rotor(18, "r"), 0, "rotor", {"outline": False}),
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
SPRITES.update(wrecks_of({"boxy": boxy("w", "W"), "volga": volga("S", "k"), "trabi": trabi("e", "E"),
                          "jeep": jeep("F", "f", "l"), "kombi": kombi("G", "H")},
                         flips=("boxy", "trabi")))


# ------------------------------------------------------------ day and night
# As in tools/seattle.py and tools/alpine.py: the light follows the
# player's clock (js/scene.js clockPhase). Day is LOOK; late afternoon,
# sunset, dusk and night recolour the whole scene through a palette map and
# have their own look; `lights` phases keep each sprite's lit pixels
# (`lights()` below): panel-block windows, sodium lamps, signs, red stars,
# warning lamps on the far stacks and TV mast, beacons and headlamps.
INK = "#1b1a1d"
SLATE_D, SLATE, STEEL, GLASS, HAZE = "#2a3442", "#46586e", "#6f8a98", "#a8c0c8", "#d4dcd8"
WHITE, WHITE_SH, LCON = "#f2efe6", "#d6d1c4", "#b9b4a6"
CON, DCON, ASPH = "#8f8a7e", "#66625a", "#3e3c38"
PINE, FIR, GRASS, DRY = "#2f4424", "#4a6634", "#6f8c44", "#a3b264"
DWOOD, WOOD, LWOOD = "#4a3424", "#75502e", "#a87c4c"
CREAM, OCHRE = "#e3d6b4", "#c4a874"
RED, REDD, RUST, GOLD, OGOLD = "#c3261f", "#861812", "#c4662a", "#e6b62e", "#9c7a1c"
BEACON, SKIN, PATINA, CANAL, CANALD, PINK = "#2f5fd0", "#e2b48e", "#4f8a80", "#5a7a82", "#34505a", "#d49c94"

GOLDEN_MAP = ramp_map([                  # low sun: white render and haze warm to cream
    (WHITE, CREAM), (HAZE, CREAM), (WHITE_SH, OCHRE),
])
DUSK_MAP = ramp_map([                    # the blue hour: all a step darker
    (WHITE, WHITE_SH), (WHITE_SH, LCON), (LCON, CON), (CON, DCON), (DCON, ASPH), (ASPH, INK),
    (HAZE, GLASS), (GLASS, STEEL), (STEEL, SLATE), (SLATE, SLATE_D), (SLATE_D, INK),
    (CREAM, OCHRE), (OCHRE, LWOOD), (LWOOD, WOOD), (WOOD, DWOOD), (DWOOD, INK),
    (DRY, GRASS), (GRASS, FIR), (FIR, PINE),
    (RED, REDD), (REDD, DWOOD), (RUST, WOOD), (GOLD, OGOLD), (OGOLD, WOOD),
    (SKIN, LWOOD), (PATINA, CANALD), (CANAL, CANALD), (CANALD, SLATE_D), (PINK, LWOOD), (BEACON, SLATE_D),
])
NIGHT_MAP = ramp_map([                   # moonlight through the smog: the whites a cold blue-grey, the rest near black
    (WHITE, STEEL), (WHITE_SH, SLATE), (LCON, SLATE), (HAZE, STEEL), (GLASS, SLATE), (STEEL, SLATE_D),
    (SLATE, SLATE_D), (SLATE_D, INK), (CON, DCON), (DCON, ASPH), (ASPH, INK),
    (CREAM, CON), (OCHRE, DCON), (LWOOD, DWOOD), (WOOD, DWOOD), (DWOOD, INK),
    (DRY, FIR), (GRASS, PINE), (FIR, PINE), (PINE, INK),
    (RED, REDD), (REDD, DWOOD), (RUST, REDD), (GOLD, OGOLD), (OGOLD, DWOOD),
    (SKIN, WOOD), (PATINA, CANALD), (CANAL, CANALD), (CANALD, SLATE_D), (PINK, DCON), (BEACON, SLATE_D),
])
# Headlamp light (js/scene.js beamArt): each colour a step brighter, the
# greys warming to amber; the beam applies it up to three times.
LIGHT_MAP = ramp_map([
    (INK, DWOOD), (ASPH, WOOD), (DCON, LWOOD), (CON, OCHRE), (LCON, CREAM), (WHITE_SH, CREAM),
    (WHITE, WHITE), (CREAM, WHITE), (OCHRE, CREAM), (LWOOD, OCHRE), (WOOD, LWOOD), (DWOOD, WOOD),
    (SLATE_D, SLATE), (SLATE, STEEL), (STEEL, GLASS), (GLASS, HAZE), (HAZE, WHITE),
    (PINE, FIR), (FIR, GRASS), (GRASS, DRY), (DRY, CREAM),
    (REDD, RED), (RED, RUST), (RUST, GOLD), (GOLD, CREAM), (OGOLD, GOLD),
    (CANALD, CANAL), (CANAL, GLASS), (PATINA, GRASS), (SKIN, CREAM), (PINK, SKIN), (BEACON, GLASS),
])

def ghost_rock(lit, shade, dark, foot):
    """The far range's rock recoloured (lit face, shade, fissures, mist)."""
    return {"snow": lit, "snow_shade": shade, "rock": lit, "rock_shade": shade, "rock_dark": dark, "foot": foot}


def _fog(lit, shade, foot):
    """The distant forest hills recoloured: trees and ground in two tones, `foot` mist."""
    return {"tree": shade, "tree_lit": lit, "snow": lit, "snow_shade": shade, "ground": lit,
            "ground_shade": shade, "tip": lit, "tip_shade": shade, "foot": foot}


_NIGHT_FOREST = {"tree": INK, "tree_lit": PINE, "snow": PINE, "snow_shade": INK, "ground": PINE,
                 "ground_shade": INK, "tip": PINE, "tip_shade": INK, "foot": SLATE_D}
PHASES = {   # `up`: the phase holds while the sun has at most this many hours left up (< 0: down)
    "late": {"up": 2.0, "map": {}, "lights": False, "look": recolour(LOOK, {}, {
        "sky": [SLATE, STEEL, GLASS, CREAM, GOLD],
        "sun": {"colours": [GOLD, RUST], "halo": CREAM, "slices": False, "share": 0.07, "r": [9, 18]},
        "glints": [CREAM, GOLD, HAZE],
    })},
    "golden": {"up": 0.9, "map": GOLDEN_MAP, "lights": False, "look": recolour(LOOK, GOLDEN_MAP, {
        "sky": [SLATE, STEEL, PINK, RUST, GOLD],   # the sun low and red through the smog
        "sun": {"colours": [RUST, REDD], "halo": GOLD, "slices": False, "share": 0.075, "r": [10, 20]},
        "ranges": [{"rock": PINK, "rock_shade": STEEL, "rock_dark": SLATE, "foot": CREAM}, _fog(STEEL, SLATE, PINK), {}, {}],
        "smoke": [PINK, OCHRE],
        "glints": [GOLD, RUST, CREAM],
    })},
    "dusk": {"up": -0.1, "map": DUSK_MAP, "lights": True, "look": recolour(LOOK, DUSK_MAP, {
        "sky": [INK, SLATE_D, SLATE, PINK, RUST],
        "sun": {"hidden": True, "colours": [RUST, RUST], "share": 0.05, "r": [8, 14]},
        "stars": [HAZE], "star_count": 8,
        "light": LIGHT_MAP,
        "ranges": [ghost_rock(STEEL, SLATE, SLATE_D, PINK), _fog(SLATE, SLATE_D, SLATE), {}, {}],
        "glints": [PINK, GOLD, GLASS],
    })},
    "night": {"up": -0.75, "map": NIGHT_MAP, "lights": True, "look": recolour(LOOK, NIGHT_MAP, {
        "sky_hide": ["rook"],                                  # the rooks gone to roost
        "sky": [INK, SLATE_D, SLATE_D, SLATE],
        "sun": {"moon": True, "colours": [CREAM, CREAM], "slices": False, "share": 0.03, "r": [5, 9]},
        "stars": [HAZE, WHITE, GOLD], "star_count": 40,        # few through the smog
        "meteor": [WHITE, HAZE, STEEL],                        # a shooting star: head, trail, tail
        "light": LIGHT_MAP,
        "ranges": [ghost_rock(SLATE, SLATE_D, INK, SLATE_D), _fog(SLATE_D, INK, SLATE_D), _NIGHT_FOREST, {}],
        "glints": [SLATE, GOLD, STEEL],                        # the lamps in the canal
    })},
}


# ------------------------------------------------------------------ weather
# As in tools/seattle.py (js/scene.js weatherAt): every WEATHER_MIN minutes
# the weather may step along clear, cloudy, rain, snow (the rain turning to
# snow as it gets colder) by day and at night; late afternoon, sunset and
# dusk stay clear. Rain falls on the rain canvas, snow too (look.rain with
# `flake`) and lies white on the verge, the pavement, the hills and the
# birches; both turn the headlamps on.
WEATHER_MIN = 5
WEATHER_ODDS = [["clear", 0.4], ["cloudy", 0.27], ["rainy", 0.19], ["snowy", 0.14]]


def _then(a, b):
    """Map a then map b, over the whole palette."""
    return {c: b.get(a.get(c, c), a.get(c, c)) for c in palette.SOVIET if b.get(a.get(c, c), a.get(c, c)) != c}


GREY_DAY = ramp_map([(DRY, GRASS), (HAZE, GLASS)])                    # flat light
WET_MAP = ramp_map([(WHITE, WHITE_SH), (HAZE, GLASS), (DRY, GRASS), (GRASS, FIR), (CREAM, OCHRE), (PINK, SKIN)])
SNOW_MAP = ramp_map([(DRY, WHITE), (GRASS, WHITE_SH), (HAZE, WHITE)])  # snow on the grass and the birches' crowns
NIGHT_SNOW_MAP = _then(SNOW_MAP, NIGHT_MAP)
GREY_CLOUDS = ramp_map([(HAZE, LCON), (GLASS, CON), (STEEL, DCON)])
RAIN_CLOUDS = ramp_map([(HAZE, CON), (GLASS, DCON), (STEEL, ASPH)])
SNOW_CLOUDS = ramp_map([(HAZE, WHITE_SH), (GLASS, LCON), (STEEL, CON)])
NIGHT_CLOUDS = ramp_map([(HAZE, ASPH), (GLASS, ASPH), (STEEL, INK)])

_DAY, _NIGHT = LOOK, PHASES["night"]["look"]
_NO_SUN = {"hidden": True, "colours": [WHITE, WHITE], "share": 0.04, "r": [7, 13]}
RAIN = {"drops": 170, "colours": [LCON, HAZE], "len": 4, "speed": 310, "slant": 0.35, "splashes": 30}
NIGHT_RAIN = dict(RAIN, colours=[DCON, CON])
SNOW = {"drops": 380, "colours": [WHITE, HAZE], "len": 1, "speed": 80, "slant": 0.35, "splashes": 0,
        "flake": {"sway": 1.5, "big": 0.2}}
NIGHT_SNOW = dict(SNOW, colours=[STEEL, GLASS])
_SNOW_FOREST = {"snow": WHITE, "snow_shade": LCON, "ground": WHITE, "ground_shade": LCON, "tip": WHITE_SH,
                "tip_shade": LCON, "foot": LCON}
_NIGHT_SNOW_FOREST = {"tree": INK, "tree_lit": PINE, "snow": STEEL, "snow_shade": SLATE, "ground": STEEL,
                      "ground_shade": SLATE, "tip": SLATE, "tip_shade": SLATE_D, "foot": SLATE}
WEATHER = {
    "cloudy": {
        "day": {"map": GREY_DAY, "sky_map": GREY_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, GREY_DAY, {}), {
            "sky": [DCON, CON, LCON, WHITE_SH], "sun": _NO_SUN, "overcast": 12,
            "ranges": [ghost_rock(WHITE_SH, LCON, CON, WHITE_SH), _fog(LCON, CON, WHITE_SH), {}, {}],
            "glints": [LCON, CON, GLASS]})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, ASPH], "sun": _NO_SUN, "star_count": 0, "overcast": 12,
            "ranges": [ghost(ASPH, ASPH), _fog(ASPH, INK, ASPH), {}, {}]})},
    },
    "rainy": {
        "day": {"map": WET_MAP, "sky_map": RAIN_CLOUDS, "lights": False, "look": look_over(recolour(_DAY, WET_MAP, {}), {
            "sky": [ASPH, DCON, CON, LCON], "sun": _NO_SUN, "overcast": 16,
            "sky_hide": ["rook"], "light": LIGHT_MAP,
            "ranges": [ghost_rock(LCON, CON, DCON, LCON), _fog(CON, DCON, LCON), {"foot": DCON}, {}],
            "verge": FIR, "sea": [CANALD, SLATE_D, INK], "glints": [CON, LCON, GLASS], "rain": RAIN})},
        "night": {"map": NIGHT_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, INK, ASPH], "sun": _NO_SUN, "star_count": 0, "overcast": 16,
            "ranges": [ghost(ASPH, ASPH), _fog(ASPH, INK, ASPH), {}, {}], "rain": NIGHT_RAIN})},
    },
    "snowy": {
        "day": {"map": _then(GREY_DAY, SNOW_MAP), "sky_map": SNOW_CLOUDS, "lights": False,
                "look": look_over(recolour(_DAY, _then(GREY_DAY, SNOW_MAP), {}), {
            "sky": [CON, LCON, WHITE_SH, HAZE], "sun": _NO_SUN, "overcast": 16,
            "sky_hide": ["rook"], "light": LIGHT_MAP,
            "ranges": [dict(ghost_rock(WHITE, LCON, CON, HAZE), snow=WHITE, snow_shade=WHITE_SH, snowline=30),
                       dict(_SNOW_FOREST, tree=CON, tree_lit=LCON, foot=HAZE), _SNOW_FOREST,
                       dict(_SNOW_FOREST, foot=WHITE_SH)],
            "verge": WHITE, "grit": LCON, "sidewalk": WHITE_SH, "walk_edge": WHITE, "sand": LCON,
            "flecks": [WHITE, CON], "glints": [WHITE, HAZE, LCON], "smoke": [WHITE_SH, LCON], "rain": SNOW})},
        "night": {"map": NIGHT_SNOW_MAP, "sky_map": NIGHT_CLOUDS, "lights": True, "look": look_over(_NIGHT, {
            "sky": [INK, ASPH, ASPH, DCON], "sun": _NO_SUN, "star_count": 0, "overcast": 16,
            "ranges": [dict(ghost_rock(CON, DCON, ASPH, DCON), snow=CON, snow_shade=DCON, snowline=30),
                       dict(_NIGHT_SNOW_FOREST, tree=ASPH, tree_lit=DCON, foot=DCON), _NIGHT_SNOW_FOREST,
                       dict(_NIGHT_SNOW_FOREST, foot=SLATE)],
            "verge": STEEL, "grit": SLATE, "sidewalk": SLATE, "walk_edge": STEEL, "sand": SLATE,
            "rain": NIGHT_SNOW})},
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
        return ((name_seed(name) + i * 17) * 2654435761 + 12345) % 4294967296 / 4294967296 < share

    def panes(share):
        """The panel facades' windows (recorded by panels()): those lit by
        day always, the rest by chance; the glass left after balconies."""
        for i, (x0, y0, x1, y1) in enumerate(getattr(s, "panes", [])):
            on = g[y0 + 1][x0] in "ye" or chance(i, share)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if on and g[y][x] in "gGye":
                        keep(x, y, "e" if y == y0 else "y")

    def windows(share=0.6, keys="gG", most=None, box=None):
        """Runs of glass (`most` pixels at most, inside `box`) lit by chance."""
        for i, comp in enumerate(components(g, set(keys))):
            if most and len(comp) > most:
                continue
            if box and not all(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in comp):
                continue
            if chance(i, share):
                top = min(y for _, y in comp)
                for x, y in comp:
                    keep(x, y, "e" if y == top else "y")

    def glow(x0, y0, x1, y1, keys="gG"):
        """Glass in a box lit right through (shop windows, doors)."""
        for y in range(max(0, y0), min(H - 1, y1) + 1):
            for x in range(max(0, x0), min(W - 1, x1) + 1):
                if g[y][x] in keys:
                    keep(x, y, "e" if g[y][x] == "g" else "y")

    if role == "fx":
        where(lambda x, y, k: True)
    elif name.startswith("ambulance"):     # the beacon, headlamp, tail lamp
        where(lambda x, y, k: (y <= 2 and 38 <= x <= 46 and k in "uUm") or k == "y" or (x == 0 and k == "r"))
    elif name.startswith("helicopter"):
        where(lambda x, y, k: k in "uU" and y in (0, 20))
    elif role == "parked":
        where(lambda x, y, k: k == "y" and x >= W - 3 or (k == "r" and x <= 2))
    elif name == "lamp":                   # sodium orange
        where(lambda x, y, k: k == "y")
    elif name in ("kiosk", "phone_booth"):
        glow(0, 0, W - 1, 18)
        if name == "kiosk":
            where(lambda x, y, k: y <= 2 and k in "rw")
    elif name == "bus_stop":
        where(lambda x, y, k: k == "y" and x >= 24)
    elif name == "obelisk":                # the red star lit
        where(lambda x, y, k: y <= 6 and k == "r")
    elif name == "flags":
        where(lambda x, y, k: y <= 1 and k == "y")
    elif name == "izba":
        windows(share=0.8)
    elif role == "far":
        if name == "tv_tower":             # warning lamps up the mast, windows in the pod
            keep(7, 0, "r"); keep(7, 1, "r"); keep(7, 12, "r")
            where(lambda x, y, k: y == 24 and k == "G", "y")
        elif name == "chimneys":
            for cx, top in ((7, 14), (18, 20)):
                keep(cx, top, "r")
            windows(share=0.9, keys="g")
        elif name == "kombinat":
            windows(share=0.9, keys="G")
            keep(37, 0, "r")
    elif role in ("city", "town"):
        panes(0.55 if role == "town" else 0.5)
        if name == "hospital":             # the red cross on the stair hut, the wards, the entrance
            where(lambda x, y, k: 6 <= x <= 16 and 1 <= y <= 11 and k in "rw")
            windows(share=0.7, most=30)
            glow(62, 62, 78, 71)
        elif name == "clinic":
            where(lambda x, y, k: 4 <= x <= 18 and y <= 8 and k in "rw")
            windows(share=0.6, most=30)
            glow(52, 27, 63, 33)
        elif name == "gastronom":          # the sign and the shop window
            where(lambda x, y, k: 26 <= y <= 31 and k in "rRw")
            glow(1, 32, 50, 39)
            where(lambda x, y, k: y >= 36 and k == "y")
        elif name == "dom_kultury":        # lit doors under the portico
            where(lambda x, y, k: 36 <= y <= 41 and k == "H", "y")
        elif name == "hotel":              # the rooftop letters, rooms, the lobby
            where(lambda x, y, k: y <= 9 and k in "rw")
            windows(share=0.45, most=12)
            glow(4, 95, 51, 103)
        elif name == "ministry":           # a few working late; the star
            windows(share=0.3, most=15)
            glow(20, 80, 51, 91)
            where(lambda x, y, k: 68 <= y <= 76 and k == "r")
        elif name.startswith("panel16") or name.startswith("panel9"):
            where(lambda x, y, k: y <= 4 and k in "rw" and name == "panel16")   # the crown slogan
            where(lambda x, y, k: k == "y" and y >= H - 10)
        elif name.startswith("house_panel"):
            where(lambda x, y, k: k == "y" and y >= 38)
        elif name == "worker_monument":    # the gilded inscription, floodlit
            where(lambda x, y, k: k in "yY")
    return out
