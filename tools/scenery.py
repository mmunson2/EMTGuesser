# -*- coding: utf-8 -*-
"""Pixel-art street scenery for the notecards -> js/scenery.js.

    python3 tools/scenery.py            # or: make scenery

Every scenery **level** (the `levels` in main()) swaps all of it: its own
32-colour palette (tools/palette.py PALETTES), sprites, sky sprites and
`LOOK` (the sky, sun, mountain ranges, road and shore colours that
js/scene.js paints, and which beat tree stands between the lamps). This
file is the builder and the **vaporwave** level; the others are
tools/alpine.py, soviet.py, medieval.py, murica.py and seattle.py.
A level keeps the sprite names js/scene.js asks for (hospital, clinic,
house_*, lamp, power_pole, wreck, ambulance*, helicopter*, wheel1/2,
rotor1-3, tail_rotor1/2, heli_door, medic1/2, stretcher*, rear_door,
fx_*, and its LOOK's `tree`); their sizes and anchors (wheels, door, pad,
...) are its own.

The notecards (cards.html) stand in front of a side-scrolling town: sky,
far hills, then a street of buildings on a sidewalk, and a
road where the ambulance drives a stretch each time a card is answered.
This file draws the sprites (small palette-indexed grids, built with
drawing helpers) and says what each is for; js/scene.js lays the street
out and draws it. Original art, after TimelineGuesser's tools/scenery.py.

Roles (js/scene.js deals the street from them; the road runs through
open country between towns and cities, and the two never mix):
  city      high-rises: hospital, apartments, office, tower, hotel, condo
  town      low-rise: houses, shops, pharmacy, diner, fire station
  street    on a town or city sidewalk's front edge: lamps, palms (towns),
            hydrants, benches, bus stops
  country   beside the open road: cacti, rocks, shrubs, billboards, road
            signs, power poles
  parked    cars parked along the far side of the road in towns and cities
  vehicle   the ambulance (frames: lights off, two flash states); `wheels`
            gives each wheel's centre on the body, in art px; the
            helicopter (same frames), with its rotor's hub, tail rotor,
            skids' middle and side door
  wheel     the ambulance's wheel (two frames, turning), drawn at `wheels`
  rotor     the helicopter's main rotor (three foreshortenings) and tail
            rotor (two), not outlined
  rescue    medics, stretchers (empty and with the patient), the rear
            door, the wreck
  fx        answer reactions round the ambulance: hearts, sparkles, crosses
  far       distant buildings on a painted range's knolls (other levels;
            `landmarks` on the range), not outlined
"""
import json
import math
import os
import re

import palette

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "js", "scenery.js")

PALETTE = {                           # all from tools/palette.py
    "k": "#1a0b2e",                   # outline
    "w": "#ffffff", "W": "#e6e0f0",   # white, its shade
    "e": "#ffb3e1", "E": "#ff77c8",   # pastel pink render
    "c": "#b9aecf", "C": "#8a7fa8", "d": "#5d5478",   # lavender concrete
    "s": "#5d5478", "S": "#3b3552",   # steel / asphalt
    "g": "#6ff7ff", "G": "#00a8c6", "H": "#0b6e8a",   # glass, light to dark
    "u": "#00e5ff", "U": "#1f4f7a",   # neon cyan (signs, beacon), navy
    "r": "#e8417a", "R": "#a3214f",   # raspberry
    "x": "#b24bd6", "X": "#7a3fb0",   # orchid walls, violet mortar
    "o": "#ff9a5a",                   # amber
    "y": "#ffd36e", "Y": "#ff9a5a",   # light, sunset
    "b": "#8c5a3c", "B": "#2d1b4e",   # trunk, dark doors
    "l": "#2bd99f", "L": "#12866a", "m": "#b8fbff", "v": "#0b6e8a",   # palm leaves
    "n": "#2d1b4e",                   # tyre
    "p": "#ff4fd8",                   # neon magenta
    "t": "#5a3a2a",                   # trunk shade
    "q": "#ffcf9e",                   # skin
}
palette.check(PALETTE, "scenery PALETTE")

# What js/scene.js paints around the sprites (every colour from this
# level's palette). Ranges far to near: each a sum of triangle waves
# `amp` times the usual height, `stretch` times as wide, standing `rise`
# above the base at its lowest, sliding at `depth` of the road's pace;
# `snow` caps it above `snowline` (art px over the base), `shade` fills
# its slopes facing away from the sun, `rough` roughs up the ridge.
LOOK = {
    "page": "#2d1b4e",                                # the page behind the canvas
    "sky": ["#1a0b2e", "#2d1b4e", "#4b2a7b", "#7a3fb0", "#b24bd6", "#ff4fd8", "#ff77c8", "#ff9a5a"],
    "stars": ["#ffffff", "#ffb3e1", "#b8fbff"], "star_count": 110,
    "sun": {"colours": ["#fff3b0", "#ffd36e", "#ff9a5a", "#ff77c8", "#ff4fd8"], "slices": True,
            "share": 0.14, "r": [16, 42], "x": 0.62, "y": 1.1},
    "clouds": 6,
    "ranges": [
        {"fill": "#4b2a7b", "ridge": "#00e5ff", "rise": 40, "depth": 0.06, "seed": 0.3},
        {"fill": "#2d1b4e", "ridge": "#ff4fd8", "rise": 20, "depth": 0.15, "seed": 1.1},
    ],
    "verge": "#4b2a7b", "grit": "#7a3fb0",
    "sidewalk": "#5d5478", "joint": "#3b3552", "walk_edge": "#00e5ff",
    "curb": "#2d1b4e", "road": "#3b3552", "centre": "#ffd36e", "road_edge": "#ff4fd8",
    "sand": "#ffcf9e", "flecks": ["#ff9a5a"], "surf": "#b8fbff",
    "sea": ["#00a8c6", "#0b6e8a", "#12324f"], "glints": ["#b8fbff", "#ff77c8", "#ffd36e", "#6ff7ff"],
    "wire": "#1a0b2e", "smoke": ["#b9aecf", "#8a7fa8"],
    "tree": "palm", "tree_share": {"town": 0.75, "city": 0.3},
}


class Sprite:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [["."] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def gable(self, x0, x1, top, base, c, shade=None):
        """A pitched roof from top (apex row) to base, spanning x0..x1 at the base."""
        cx = (x0 + x1) / 2
        rows = base - top + 1
        for i, y in enumerate(range(top, base + 1)):
            half = (x1 - x0) / 2 * (i + 1) / rows
            for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
                self.px(x, y, shade if shade and x > cx else c)

    def disc(self, cx, cy, r, c):
        for y in range(self.h):
            for x in range(self.w):
                if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r:
                    self.px(x, y, c)

    def window(self, x, y, w=4, h=4, frame=None):
        """A pane: light glass on top, darker below (a sky reflection)."""
        if frame:
            self.rect(x - 1, y - 1, x + w, y + h, frame)
        self.rect(x, y, x + w - 1, y + h - 1, "G")
        self.rect(x, y, x + w - 1, y + (h - 1) // 2, "g")

    def outline(self):
        out = [row[:] for row in self.g]
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != ".":
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and self.g[yy][xx] not in ".k":
                        out[y][x] = "k"
                        break
        self.g = out
        return self

    def data(self, keys=None):
        px = "".join("".join(r) for r in self.g)
        bad = set(px) - set(keys or PALETTE) - {"."}
        if bad:
            raise SystemExit("sprite uses keys not in PALETTE: %s" % "".join(sorted(bad)))
        return {"w": self.w, "h": self.h, "px": px}


# ---------------------------------------------------------------- the ambulance
# A box ambulance driving right: patient box behind, cab in front. The
# body is drawn without wheels; js/scene.js puts a wheel sprite at each of
# WHEELS (centres, art px), turning while it drives, and bobs the body.
AMB_W, AMB_H = 58, 25
WHEELS = [[12, 23], [47, 23]]
WHEEL_R = 5.5


STAR_OF_LIFE = [          # the blue six-armed star, a white staff up the middle
    "....u....",
    "uu..u..uu",
    ".uuuuuuu.",
    "...uwu...",
    ".uuuwuuu.",
    "uu..w..uu",
    "....u....",
]


def star_of_life(s, x0, y0):
    for y, row in enumerate(STAR_OF_LIFE):
        for x, ch in enumerate(row):
            if ch != ".":
                s.px(x0 + x, y0 + y, ch)


def ambulance(lights):
    """lights: None (off), 1 (red side lit) or 2 (blue side lit)."""
    s = Sprite(AMB_W, AMB_H)
    # The patient box.
    s.rect(1, 5, 36, 22, "w")
    s.rect(1, 22, 36, 22, "W")
    s.rect(1, 4, 36, 4, "W")                                   # roof edge
    s.rect(2, 6, 2, 20, "W")                                   # rear door seam
    s.window(29, 7, 5, 4)                                      # side window by the cab
    star_of_life(s, 13, 6)
    # The cab: roof a little lower, windscreen raked, then the hood.
    s.rect(37, 9, 49, 22, "w")
    s.rect(37, 22, 49, 22, "W")
    for i, y in enumerate(range(9, 15)):                        # raked windscreen
        s.rect(49, y, 49 + i, y, "g" if y < 14 else "w")
    s.rect(49, 14, 56, 22, "w")
    s.rect(49, 22, 56, 22, "W")
    s.rect(39, 10, 47, 13, "G"); s.rect(39, 10, 47, 11, "g")   # side window
    s.rect(48, 10, 48, 13, "W")                                # pillar
    s.px(46, 15, "S")                                          # door handle
    s.rect(38, 14, 38, 21, "W")                                # door seam
    # Red stripe along the side, a thin one under it.
    s.rect(1, 16, 56, 17, "p")                                 # neon magenta stripe ...
    s.rect(1, 19, 56, 19, "u")                                 # ... and a cyan one
    # Lamps and bumpers.
    s.rect(56, 15, 57, 16, "y")                                # headlamp
    s.px(57, 19, "o")
    s.rect(54, 21, 57, 22, "S")
    s.rect(0, 20, 1, 22, "S")
    s.rect(0, 14, 0, 16, "r")                                  # tail lamp
    # Beacons: a bar on the cab roof, one on each top corner of the box.
    red, blue = ("r", "U") if lights == 1 else ("R", "u") if lights == 2 else ("R", "U")
    s.rect(40, 7, 43, 8, red); s.rect(44, 7, 47, 8, blue)
    s.rect(1, 2, 3, 3, red); s.rect(33, 2, 35, 3, blue)
    if lights == 1:
        s.px(41, 7, "y"); s.px(2, 2, "y")
    elif lights == 2:
        s.px(45, 7, "g"); s.px(34, 2, "g")
    # Wheel arches: dark hollows the wheels sit in.
    for wx, wy in WHEELS:
        for y in range(s.h):
            for x in range(s.w):
                if y >= wy - 7 and math.hypot(x + 0.5 - (wx + 0.5), y + 0.5 - (wy + 0.5)) <= WHEEL_R + 1.2:
                    s.px(x, y, "." if y > 22 else "n")
    return s


def wheel(turn):
    """A tyre and hub, 11x11; turn 0 or 1 puts the spokes a quarter turn on."""
    s = Sprite(11, 11)
    s.disc(5.5, 5.5, 5.5, "n")
    s.disc(5.5, 5.5, 3.2, "c")
    s.disc(5.5, 5.5, 1.2, "S")
    spokes = ((0, -2), (0, 2), (-2, 0), (2, 0)) if turn == 0 else ((-2, -2), (2, 2), (-2, 2), (2, -2))
    for dx, dy in spokes:
        s.px(5 + dx, 5 + dy, "C")
    return s


# ------------------------------------------------------------- the helicopter
# An air ambulance flying right: tail boom and fin behind, a rounded cabin,
# skids. Drawn without rotors: js/scene.js puts the main rotor (rotor1-3,
# a blade foreshortened as it turns) over HELI_MAST and the tail rotor
# (tail_rotor1/2) at HELI_TAIL, and the open side door (heli_door) at
# HELI_DOOR_AT while the crew loads.
HELI_W, HELI_H = 56, 22
HELI_MAST = [32, 0]        # the main rotor's hub
HELI_TAIL = [4, 4]         # the tail rotor's centre
HELI_SKID = 36             # the skids' middle, set on a helipad's centre
HELI_DOOR = 30             # the side door's middle, where the stretcher goes in
HELI_DOOR_AT = [14, 6]     # where heli_door is drawn


def helicopter(lights):
    """lights: None (off), 1 or 2 (the beacons alternate)."""
    s = Sprite(HELI_W, HELI_H)
    # Tail boom and fin.
    s.rect(4, 8, 22, 10, "w"); s.rect(4, 10, 22, 10, "W")
    s.rect(4, 9, 22, 9, "p")
    for i, y in enumerate(range(1, 10)):                       # the fin, raked back
        s.rect(2 + max(0, 3 - i // 2), y, 7, y, "w")
    s.rect(7, 2, 7, 9, "W")
    # The cabin: an egg, its nose glazed.
    for y in range(s.h):
        for x in range(s.w):
            if ((x + 0.5 - 36) / 17.5) ** 2 + ((y + 0.5 - 11) / 7.6) ** 2 <= 1:
                s.px(x, y, "w")
    for x in range(19, 54):
        for y in range(16, 19):
            if s.g[y][x] == "w" and (y == 18 or s.g[y + 1][x] == "."):
                s.px(x, y, "W")
    for y in range(5, 12):                                     # windscreen
        for x in range(43, 55):
            if s.g[y][x] == "w":
                s.px(x, y, "g" if y < 8 else "G")
    s.rect(42, 5, 42, 11, "W")                                 # pillar
    s.rect(22, 2, 41, 4, "W"); s.rect(24, 2, 39, 2, "c")       # engine cowling
    s.rect(22, 3, 23, 3, "S")                                  # exhaust
    s.rect(31, 0, 32, 1, "S")                                  # mast
    # The side door: a seam, a window, the star of life.
    s.rect(25, 6, 35, 6, "W"); s.rect(25, 6, 25, 16, "W"); s.rect(35, 6, 35, 16, "W")
    s.rect(27, 7, 33, 9, "G"); s.rect(27, 7, 33, 7, "g")
    star_of_life(s, 26, 10)
    s.rect(36, 13, 54, 13, "p"); s.rect(36, 14, 53, 14, "u")   # stripes to the nose
    s.rect(19, 13, 24, 13, "p"); s.rect(19, 14, 24, 14, "u")
    # Skids.
    s.rect(28, 18, 28, 19, "S"); s.rect(44, 18, 44, 19, "S")
    s.rect(22, 20, 50, 20, "S"); s.px(51, 19, "S"); s.px(52, 18, "S")
    # Beacons: the fin's top and the belly.
    top, belly = ("r", "U") if lights == 1 else ("R", "u") if lights == 2 else ("R", "U")
    s.rect(4, 0, 6, 0, top); s.rect(35, 18, 37, 18, belly)
    if lights == 1:
        s.px(5, 0, "y")
    elif lights == 2:
        s.px(36, 18, "g")
    return s


def heli_door():
    """The side door slid back along the tail, the dark cabin behind it."""
    s = Sprite(22, 11)
    s.rect(0, 0, 9, 10, "w"); s.rect(1, 1, 7, 3, "G"); s.rect(1, 1, 7, 1, "g")
    s.rect(9, 0, 9, 10, "W")
    s.rect(11, 0, 21, 10, "B")
    s.rect(13, 3, 15, 8, "U"); s.rect(13, 8, 20, 8, "U")      # a seat inside
    return s


def rotor(length, tip="p"):
    """The main rotor seen side-on: one blade's span, shortened as it turns."""
    s = Sprite(length, 2)
    s.rect(0, 0, length - 1, 0, "c"); s.rect(0, 1, length - 1, 1, "C")
    if length > 30:
        s.rect(0, 0, 1, 1, tip); s.rect(length - 2, 0, length - 1, 1, tip)   # painted tips
    s.rect(length // 2 - 2, 0, length // 2 + 1, 1, "d")
    return s


def tail_rotor(turn):
    s = Sprite(7, 7)
    arms = [(x, 3) for x in range(7)] + [(3, y) for y in range(7)] if turn == 0 else \
        [(i, i) for i in range(7)] + [(6 - i, i) for i in range(7)]
    for x, y in arms:
        s.px(x, y, "c")
    s.px(3, 3, "S")
    return s


# ------------------------------------------------------------------ buildings
HOSPITAL_ROOF = 14         # the hospital's roof row (the parapet's top) ...
HOSPITAL_PAD = 12          # ... the helipad deck's top, where skids rest ...
HOSPITAL_PAD_X = 58        # ... its centre ...
HOSPITAL_ROOF_DOOR = 23    # ... and the stair hut's door, where the crew goes in


def hospital():
    """A pink ward block: a stair hut with the H sign and a helipad on the
    roof, the emergency entrance under a red canopy at the right."""
    s = Sprite(86, 66)
    s.rect(0, 16, 85, 65, "e")
    s.rect(0, 14, 85, 15, "c")                                 # parapet
    s.rect(85, 16, 85, 65, "E")
    for y in (20, 29, 38):                                     # wards: rows of windows
        for x in range(4, 82, 8):
            s.window(x, y, 5, 5)
    s.rect(0, 47, 85, 48, "c")                                 # band over the ground floor
    # The stair hut with the hospital sign (a neon square, a white H) and
    # the door the crew wheels the stretcher through.
    s.rect(3, 0, 27, 13, "e"); s.rect(27, 0, 27, 13, "E")
    s.rect(5, 2, 17, 11, "p")
    s.rect(7, 4, 8, 9, "w"); s.rect(14, 4, 15, 9, "w"); s.rect(9, 6, 13, 6, "w")
    s.rect(20, 5, 26, 13, "c"); s.rect(21, 6, 25, 13, "B"); s.rect(21, 6, 25, 6, "S")
    s.px(24, 10, "y")                                          # handle
    # The helipad: a dark deck on short legs, edged in lights.
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "d")
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "S")
    for x in range(lo, hi + 1, 5):
        s.px(x, HOSPITAL_PAD, "y" if (x - lo) % 10 == 0 else "u")
    # Ground floor: windows left, the emergency entrance right under a red canopy.
    for x in range(4, 46, 8):
        s.window(x, 53, 5, 7)
    s.rect(50, 49, 85, 51, "r"); s.rect(50, 52, 85, 52, "R")
    s.rect(52, 53, 52, 65, "c"); s.rect(83, 53, 83, 65, "c")   # canopy posts
    s.window(60, 54, 14, 12)
    s.rect(67, 54, 67, 65, "s")                                # door split
    return s


def fire_station():
    s = Sprite(62, 46)
    s.rect(12, 8, 61, 45, "x")
    for y in range(10, 45, 3):                                 # mortar courses
        for x in range(12 + (y % 2) * 2, 62, 5):
            s.px(x, y, "X")
    s.rect(12, 6, 61, 7, "c")
    s.rect(0, 0, 11, 45, "x"); s.rect(0, 0, 11, 1, "c")        # hose tower
    for y in (4, 14, 24):
        s.window(4, y, 4, 5)
    for x in (18, 30, 42, 52):                                 # upper windows
        s.window(x, 12, 5, 6)
    for x0 in (15, 39):                                        # two bay doors, roller shutters
        s.rect(x0, 24, x0 + 19, 45, "r")
        for y in range(26, 45, 3):
            s.rect(x0, y, x0 + 19, y, "R")
        s.rect(x0 + 2, 28, x0 + 17, 30, "g")
    s.rect(35, 22, 38, 45, "c")
    return s


def apartments():
    s = Sprite(44, 60)
    s.rect(0, 2, 43, 59, "x")
    s.rect(0, 0, 43, 1, "c")
    s.rect(43, 2, 43, 59, "X")
    for y in range(5, 50, 9):
        for x in (4, 15, 26, 36):
            s.window(x, y, 5, 6)
        s.rect(2, y + 7, 41, y + 7, "S")                        # balcony rails
        for x in range(2, 42, 3):
            s.px(x, y + 6, "S")
    s.rect(17, 51, 26, 59, "c")
    s.rect(19, 53, 24, 59, "B")                                # door
    s.px(23, 56, "y")
    return s


def office():
    s = Sprite(38, 80)
    s.rect(2, 6, 35, 79, "G")
    for y in range(8, 78, 4):                                  # floors
        s.rect(2, y, 35, y, "H")
    for x in range(2, 36, 6):                                  # mullions
        s.rect(x, 6, x, 79, "s")
    for y in range(9, 76, 8):                                  # sky in the glass
        s.rect(4, y, 10 + (y % 3), y + 1, "g")
    s.rect(0, 2, 37, 5, "c"); s.rect(8, 0, 29, 1, "c")         # crown
    s.rect(12, 70, 25, 79, "d")
    s.window(14, 72, 10, 8)
    return s


def house(wall, wall_shade, roof, roof_shade):
    def draw():
        s = Sprite(32, 30)
        s.rect(2, 13, 29, 29, wall)
        for y in range(15, 29, 2):                              # siding
            s.rect(2, y, 29, y, wall_shade)
        s.gable(0, 31, 1, 13, roof, roof_shade)
        s.rect(24, 2, 26, 8, "x")                               # chimney
        s.window(5, 17, 6, 5, "w")
        s.window(20, 17, 6, 5, "w")
        s.rect(13, 19, 17, 29, "b"); s.px(16, 24, "y")          # door
        s.rect(12, 18, 18, 18, "w")
        return s
    return draw


def shop():
    s = Sprite(36, 32)
    s.rect(0, 4, 35, 31, "c")
    s.rect(0, 2, 35, 3, "C")
    s.rect(3, 6, 32, 10, "U")                                  # sign board
    for x in range(6, 30, 4):
        s.rect(x, 8, x + 1, 8, "w")
    for x in range(0, 36):                                     # striped awning
        s.rect(x, 12, x, 15, "r" if (x // 3) % 2 == 0 else "w")
    for x in range(1, 36, 3):
        s.px(x, 16, "r")
    s.window(3, 18, 18, 11)
    s.rect(25, 18, 32, 31, "B"); s.window(27, 20, 4, 6)
    return s


def pharmacy():
    s = Sprite(32, 32)
    s.rect(0, 6, 31, 31, "w")
    s.rect(31, 6, 31, 31, "W")
    s.rect(0, 4, 31, 5, "c")
    # A green cross sign on an arm.
    s.rect(22, 0, 30, 8, "L")
    s.rect(25, 1, 27, 7, "m"); s.rect(23, 3, 29, 5, "m")
    s.rect(2, 10, 18, 12, "l")                                 # name band
    s.window(2, 15, 17, 12)
    s.rect(22, 14, 29, 31, "G"); s.rect(22, 14, 29, 20, "g"); s.rect(25, 14, 25, 31, "s")
    return s


def townhouse():
    s = Sprite(22, 44)
    s.rect(1, 4, 20, 43, "X")
    for y in range(6, 43, 3):
        for x in range(1 + (y % 2) * 2, 21, 4):
            s.px(x, y, "x")
    s.rect(0, 2, 21, 3, "c")
    for y in (7, 18):
        s.window(4, y, 5, 7, "c"); s.window(13, y, 5, 7, "c")
    s.rect(12, 30, 18, 43, "u"); s.rect(13, 31, 17, 33, "g")   # door
    s.window(3, 31, 6, 6, "c")
    s.rect(10, 41, 20, 43, "c")                                # stoop
    return s


# ---------------------------------------------------------------- street things
def palm():
    """A palm: a gently curved, banded trunk and drooping fronds."""
    s = Sprite(30, 44)
    for y in range(12, 44):                                    # trunk, leaning right as it rises
        t = (43 - y) / 31
        x = int(round(13 + 3 * t * t))
        s.rect(x, y, x + 1, y, "t" if y % 3 == 0 else "b")
    cx, cy = 16, 11
    for ang, ln, droop in ((170, 14, 0.55), (10, 14, 0.55), (140, 11, 0.35), (40, 11, 0.35),
                           (200, 9, 0.2), (-20, 9, 0.2), (95, 7, 0.1)):
        a = math.radians(ang)
        for i in range(0, 41):
            t = i / 40
            x = cx + math.cos(a) * ln * t
            y = cy - math.sin(a) * ln * t + droop * ln * t * t
            s.px(int(round(x)), int(round(y)), "l")
            if t > 0.2 and t < 0.9:
                s.px(int(round(x)), int(round(y)) + 1, "L")
    s.rect(15, 10, 17, 12, "L")                                # where the fronds meet
    s.px(15, 13, "t"); s.px(17, 13, "t")                       # coconuts
    return s


def lamp():
    s = Sprite(9, 34)
    s.rect(1, 3, 1, 33, "S")
    s.rect(0, 31, 2, 33, "S")
    s.rect(2, 1, 6, 1, "S")
    s.rect(5, 2, 8, 3, "S")
    s.rect(6, 4, 7, 4, "y")
    return s


def hydrant():
    s = Sprite(7, 9)
    s.rect(2, 0, 4, 0, "r")
    s.rect(1, 1, 5, 8, "r")
    s.rect(0, 3, 6, 4, "r")
    s.rect(4, 1, 5, 8, "R")
    s.px(3, 2, "y")
    return s


def bench():
    s = Sprite(16, 8)
    s.rect(1, 0, 14, 1, "b"); s.rect(1, 3, 14, 4, "b")
    s.rect(1, 1, 14, 1, "B")
    s.rect(2, 2, 2, 7, "S"); s.rect(13, 2, 13, 7, "S")
    return s


def bus_stop():
    s = Sprite(22, 30)
    s.rect(0, 6, 21, 7, "S")                                   # roof
    s.rect(1, 8, 1, 29, "S"); s.rect(20, 8, 20, 29, "S")
    s.rect(2, 9, 19, 24, "g"); s.rect(2, 17, 19, 24, "W")      # glass panel
    s.rect(4, 25, 15, 26, "b")                                 # seat
    s.rect(18, 0, 21, 5, "u"); s.rect(19, 1, 20, 4, "w")       # sign
    return s


def traffic_light():
    s = Sprite(8, 32)
    s.rect(3, 10, 4, 31, "S")
    s.rect(1, 0, 6, 11, "d")
    s.disc(4, 2.5, 1.6, "R")
    s.disc(4, 5.9, 1.6, "Y")
    s.disc(4, 9.2, 1.6, "l")
    return s


def car(body, shade):
    def draw():
        s = Sprite(32, 14)
        s.rect(1, 6, 30, 11, body)
        s.rect(1, 11, 30, 11, shade)
        for i, y in enumerate(range(1, 6)):                     # cabin
            s.rect(8 - i, y, 22 + i, y, body)
        s.rect(9, 2, 14, 5, "g"); s.rect(16, 2, 21, 5, "g")
        s.rect(15, 2, 15, 5, body)
        s.px(30, 7, "y"); s.px(1, 7, "r")
        for cx in (7, 24):
            s.disc(cx + 0.5, 11.5, 2.6, "n")
            s.px(cx, 11, "c")
        return s
    return draw


def wedge(body, shade):
    """An 80s wedge supercar: a knife-edge nose with pop-up lamps, a low
    glass canopy, side strakes, a neon stripe."""
    def draw():
        s = Sprite(36, 11)
        for x in range(1, 35):                                 # the wedge: tall at the back
            top = 3 + (x * 3) // 34
            s.rect(x, top, x, 8, body)
        for y, (a, b) in enumerate(((14, 19), (12, 22), (10, 25))):   # the canopy, raked
            s.rect(a, y, b, y, body)
        s.rect(13, 1, 21, 2, "g"); s.rect(12, 2, 12, 2, "g"); s.rect(17, 1, 17, 2, body)
        for x in range(6, 12, 2):
            s.rect(x, 5, x, 6, shade)                          # strakes
        s.rect(1, 7, 34, 7, "p")
        s.rect(1, 8, 34, 8, shade)
        s.rect(28, 4, 30, 4, "w")                              # lamps popped up
        s.rect(1, 3, 3, 3, shade); s.px(1, 4, "r")             # the wing
        for cx in (7, 28):
            s.disc(cx + 0.5, 8.5, 2.4, "n"); s.px(cx, 8, "c")
        return s
    return draw


def convertible(body, shade):
    """A soft-top down: a windscreen frame, two heads, a rolled hood."""
    def draw():
        s = Sprite(32, 13)
        s.rect(1, 5, 30, 10, body); s.rect(1, 10, 30, 10, shade)
        s.rect(7, 4, 10, 4, "S")                               # the hood, folded
        s.rect(20, 1, 20, 4, "S"); s.rect(21, 2, 21, 4, "g")   # the windscreen
        s.rect(12, 2, 14, 4, "q"); s.rect(12, 1, 14, 1, "y")   # two heads
        s.rect(16, 2, 18, 4, "q"); s.rect(16, 1, 18, 1, "B")
        s.rect(1, 7, 30, 7, "w")
        s.px(30, 6, "y"); s.px(1, 6, "r")
        for cx in (7, 24):
            s.disc(cx + 0.5, 10.5, 2.6, "n"); s.px(cx, 10, "c")
        return s
    return draw


def minivan(body, shade):
    """A boxy 80s people carrier with wood-grain sides."""
    def draw():
        s = Sprite(34, 15)
        s.rect(2, 0, 25, 5, body); s.rect(26, 2, 28, 5, body); s.px(26, 1, body)
        s.rect(3, 1, 8, 4, "g"); s.rect(10, 1, 16, 4, "g"); s.rect(18, 1, 24, 4, "g"); s.rect(26, 2, 27, 4, "g")
        s.rect(1, 6, 32, 11, body); s.rect(1, 11, 32, 11, shade)
        s.rect(2, 7, 25, 9, "b"); s.rect(2, 8, 25, 8, "t")     # wood-grain panel
        s.px(32, 7, "y"); s.px(1, 7, "r")
        for cx in (7, 26):
            s.disc(cx + 0.5, 11.5, 2.6, "n"); s.px(cx, 11, "c")
        return s
    return draw


# ------------------------------------------------------------- city high-rises
def tower():
    """A slim glass tower with a neon magenta spine and an antenna."""
    s = Sprite(30, 108)
    s.rect(14, 0, 15, 9, "s"); s.px(14, 0, "p")              # antenna, red light
    s.rect(4, 10, 25, 15, "S")                                # crown
    s.rect(2, 16, 27, 107, "H")
    for y in range(18, 106, 4):
        for x in range(4, 26, 3):
            s.rect(x, y, x + 1, y + 1, "G" if (x + y) % 7 else "g")
    s.rect(14, 16, 15, 107, "p")                              # neon spine
    s.rect(9, 98, 20, 107, "d"); s.window(11, 100, 8, 8)
    return s


def hotel():
    """A Miami art-deco hotel: stepped top, cyan bands, a vertical neon sign."""
    s = Sprite(52, 86)
    s.rect(4, 14, 47, 85, "e")
    s.rect(47, 14, 47, 85, "E")
    s.rect(12, 6, 39, 13, "e"); s.rect(19, 0, 32, 5, "e")    # steps
    s.rect(12, 12, 39, 12, "u"); s.rect(19, 4, 32, 4, "u")
    for y in range(18, 76, 8):
        s.rect(4, y + 6, 47, y + 6, "u")                       # bands
        for x in (8, 16, 32, 40):
            s.window(x, y, 4, 4)
    s.rect(23, 14, 28, 72, "p")                                # the sign, lit
    for y in range(17, 70, 7):
        s.rect(24, y, 27, y + 3, "w")
    s.rect(14, 76, 37, 85, "c"); s.window(20, 78, 12, 8)
    s.rect(12, 75, 39, 75, "p")
    return s


def condo():
    """Teal and white condos, balconies the whole way up."""
    s = Sprite(42, 94)
    s.rect(2, 4, 39, 93, "w")
    s.rect(39, 4, 39, 93, "W")
    s.rect(0, 0, 41, 3, "G")
    for y in range(7, 86, 6):
        s.window(5, y, 7, 3); s.window(17, y, 7, 3); s.window(29, y, 7, 3)
        s.rect(2, y + 4, 39, y + 4, "G")                       # balcony slabs
    s.rect(15, 86, 26, 93, "d"); s.window(17, 87, 8, 7)
    return s


# ---------------------------------------------------------------- town extras
def diner():
    """A chrome roadside diner with a neon sign on the roof."""
    s = Sprite(46, 32)
    s.rect(6, 0, 39, 6, "B"); s.rect(8, 2, 37, 4, "p")         # sign board, neon
    s.rect(18, 7, 19, 10, "S"); s.rect(26, 7, 27, 10, "S")
    s.rect(1, 12, 44, 31, "c")
    s.rect(0, 11, 45, 11, "C")
    s.rect(1, 13, 44, 13, "w")
    s.window(4, 15, 37, 7)
    for x in range(10, 41, 6):
        s.rect(x, 15, x, 21, "C")
    s.rect(1, 24, 44, 25, "u")                                 # cyan stripe
    s.rect(1, 27, 44, 27, "p")
    s.rect(20, 23, 25, 31, "C"); s.rect(21, 24, 24, 30, "g")   # door
    return s


# ------------------------------------------------------------- rescue scenes
# The crew and what they carry, for the stops between cards (js/scene.js):
# a pickup at a house door or a car wreck, a drop-off at a hospital or
# clinic. Figures face right; js/scene.js mirrors them walking left.
def medic(step):
    """A paramedic in navy with a cyan reflective band; step 0 or 1 swaps the legs."""
    s = Sprite(9, 14)
    s.rect(3, 1, 5, 1, "U")                                    # cap
    s.rect(3, 2, 5, 4, "q"); s.px(5, 3, "n")                   # face, eye
    s.rect(2, 5, 6, 9, "U")
    s.rect(2, 8, 6, 8, "u")                                    # reflective band
    s.rect(6, 6, 7, 7, "q")                                    # hands, forward
    if step == 0:
        s.rect(2, 10, 3, 12, "S"); s.rect(5, 10, 6, 12, "S")
    else:
        s.rect(3, 10, 5, 12, "S")
    return s


def stretcher(loaded):
    s = Sprite(20, 10)
    if loaded:
        s.rect(2, 3, 14, 4, "e"); s.rect(2, 4, 14, 4, "E")     # blanket
        s.rect(15, 2, 17, 4, "q"); s.px(16, 2, "n")            # head on the pillow
    s.rect(1, 5, 18, 5, "w"); s.rect(14, 4, 18, 4, "w")        # mattress, pillow
    s.rect(1, 6, 18, 6, "c")                                   # frame
    s.rect(3, 7, 3, 8, "S"); s.rect(16, 7, 16, 8, "S")         # legs
    s.px(3, 9, "n"); s.px(16, 9, "n")                          # wheels
    return s


def rear_door():
    """The ambulance's open rear door, seen edge-on at its back."""
    s = Sprite(5, 19)
    s.rect(1, 1, 3, 17, "w"); s.rect(1, 4, 3, 8, "g"); s.rect(1, 13, 3, 13, "p")
    return s


def wreck():
    """A crashed car: crumpled bonnet, cracked glass, a wheel off, debris."""
    s = Sprite(36, 16)
    s.rect(2, 7, 25, 12, "r"); s.rect(2, 12, 25, 12, "R")
    for i, y in enumerate(range(2, 7)):                        # cabin, knocked askew
        s.rect(9 - i, y, 21 + i, y, "r")
    s.rect(10, 3, 14, 6, "H"); s.rect(16, 3, 20, 6, "H")
    s.px(12, 4, "g"); s.px(11, 5, "g"); s.px(18, 4, "g"); s.px(19, 3, "g")   # cracks
    for x, top in ((26, 6), (27, 4), (28, 7), (29, 5), (30, 8), (31, 6)):     # crumpled front
        s.rect(x, top, x, 12, "R" if x % 2 else "r")
    s.rect(26, 3, 28, 4, "r")                                  # the bonnet sprung up
    s.disc(7.5, 13, 2.6, "n"); s.px(7, 12, "c")
    s.rect(24, 13, 27, 14, "n")                                # a wheel off its axle
    for x in (31, 33, 34):
        s.px(x, 14, "c")                                       # glass on the road
    s.px(1, 9, "o")                                            # hazard lamp
    return s


def crashed(draw, flip=False):
    """A level's own parked car (`draw`, facing right) as a wreck: the front
    crumpled with the bonnet sprung, the glass dark and cracked, the front
    wheel knocked off and lying by it, glass on the road and a hazard lamp
    at the back; or (`flip`) overturned on its roof, wheels in the air.
    Uses only keys every level's palette has (k n w c G g o)."""
    def make():
        car = draw()
        g = [row[:] for row in car.g]
        if flip:
            g = g[::-1]
            while g and all(c == "." for c in g[-1]):           # roof down on the road
                g = [["."] * car.w] + g[:-1]
        cols = [x for x in range(car.w) if any(r[x] != "." for r in g)]
        x0, x1 = cols[0], cols[-1]
        counts = {}
        for r in g:
            for c in r:
                if c not in ".nkgGm":
                    counts[c] = counts.get(c, 0) + 1
        body = max(counts, key=counts.get) if counts else "c"
        top = lambda x: next((y for y in range(len(g)) if g[y][x] != "."), len(g))
        out = Sprite(car.w + 6, len(g) + 2)
        for y, r in enumerate(g):
            for x, c in enumerate(r):
                if c in "gm":                                   # dark glass, cracked
                    c = "w" if (x - y) % 5 == 0 or (x + y) % 7 == 0 else "G"
                out.px(x, y + 2, c)
        h = out.h
        if not flip:
            # Front wheel off: its tyre pixels in the front half go, and it lies flat ahead.
            gone = [(x, y) for y in range(h - 6, h) for x in range((x0 + x1) // 2 + 2, x1 + 1)
                    if out.g[y][x] == "n" or out.g[y][x - 1] == "n" and x + 1 < out.w and out.g[y][x + 1] == "n"]
            for x, y in gone:
                out.g[y][x] = "." if y >= h - 3 else body
            out.rect(x1 - 3, h - 2, x1 + 1, h - 1, "n")
            shade = out.g[h - 4][x0 + 3] if out.g[h - 4][x0 + 3] not in ".nkc" else body
            for i, d in enumerate((4, 3, 3, 2, 1, 1)):            # the nose, pushed in and down
                x = x1 - i
                t = top(x) + 2
                for y in range(t, t + d):
                    out.px(x, y, ".")
                for y in range(t + d, h - 2):
                    if out.g[y][x] not in ".n" and (i < 2 or (x + y) % 3 == 0):
                        out.px(x, y, shade)                     # folds
            out.rect(x1 - 1, h - 3, x1, h - 3, ".")
            bx = x1 - 7                                         # the bonnet, sprung up at its back edge
            bt = top(bx) + 2
            for i in range(4):
                out.px(bx + i, bt - 1 - (3 - i) // 2, body)
        else:
            out.px(x1 - 2, 1, "n"); out.px(x0 + 4, 0, "n")      # bits flung off
        for x in (x1 + 2, x1 + 4, x1 + 5):
            out.px(x, h - 1, "c")                               # glass on the road
        out.px(x0, h - 5, "o")                                  # hazard lamp
        return out
    return make


def wrecks_of(cars, flips=(), front=True):
    """Wreck sprites (role rescue) from a level's parked cars: {name: draw}
    -> {wreck_<name>: ...} crumpled (unless not `front`), and
    wreck_<name>_roof overturned for the names in `flips`."""
    table = {}
    for name, draw in cars.items():
        if front:
            table["wreck_" + name] = (crashed(draw), 0, "rescue")
        if name in flips:
            table["wreck_" + name + "_roof"] = (crashed(draw, True), 0, "rescue")
    return table


def clinic():
    """A low-rise town clinic: a pink single storey, an H sign, an ER canopy."""
    s = Sprite(66, 36)
    s.rect(1, 8, 64, 35, "e"); s.rect(64, 8, 64, 35, "E")
    s.rect(0, 6, 65, 7, "c")
    s.rect(4, 0, 15, 7, "p")                                   # the sign
    s.rect(6, 2, 7, 6, "w"); s.rect(12, 2, 13, 6, "w"); s.rect(8, 4, 11, 4, "w")
    for x in (4, 13, 22):
        s.window(x, 13, 6, 6)
    s.rect(32, 18, 65, 20, "r"); s.rect(32, 21, 65, 21, "R")   # canopy
    s.rect(34, 22, 34, 35, "c"); s.rect(63, 22, 63, 35, "c")
    s.window(42, 23, 12, 13)
    s.rect(47, 23, 47, 35, "s")
    s.rect(18, 26, 26, 27, "u")                                # cyan band
    return s


# ---------------------------------------------------------- answer reactions
# Shown round the ambulance when a card is graded (js/scene.js `react`).
HEART = [
    "..rrr...rrr..",
    ".rpprr.rrrrr.",
    "rpwprrrrrrrrr",
    "rppprrrrrrrrr",
    "rrrrrrrrrrrrr",
    ".rrrrrrrrrrr.",
    "..rrrrrrrrr..",
    "...rrrrrrr...",
    "....rrrrr....",
    ".....rrr.....",
    "......r......",
]


def heart(kind):
    """kind: 'full' (right), 'half' (partly right) or 'broken' (wrong: two
    halves pulled apart, the right one dropped)."""
    s = Sprite(17, 14)
    for y, row in enumerate(HEART):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            dx, dy = 2, 1
            if kind == "half" and x > 6:
                ch = "c"                                       # the missing half, grey
            if kind == "broken":
                if x <= 6:
                    if x == 6 and y % 2 == 0:
                        continue                               # a jagged edge
                    dx = 1
                else:
                    if x == 7 and y % 2 == 1:
                        continue
                    dx, dy = 3, 2
            s.px(x + dx, y + dy, ch)
    return s


def sparkle(big):
    s = Sprite(9, 9) if big else Sprite(7, 7)
    c = 4 if big else 3
    r = 3 if big else 2
    s.rect(c, c - r, c, c + r, "y"); s.rect(c - r, c, c + r, c, "y")
    s.px(c, c, "w")
    if big:
        s.px(c - 1, c - 1, "y"); s.px(c + 1, c + 1, "y"); s.px(c - 1, c + 1, "y"); s.px(c + 1, c - 1, "y")
    return s


def cross():
    s = Sprite(9, 9)
    for i in range(1, 8):
        s.px(i, i, "r"); s.px(8 - i, i, "r")
    for i in range(1, 7):
        s.px(i + 1, i, "R"); s.px(7 - i, i, "R")
    return s


# --------------------------------------------------------------- the country
def cactus():
    s = Sprite(14, 24)
    s.rect(5, 0, 8, 23, "l"); s.rect(8, 1, 8, 23, "L")
    s.rect(1, 8, 2, 14, "l"); s.rect(1, 14, 5, 15, "l")       # arms
    s.rect(11, 5, 12, 11, "l"); s.rect(8, 11, 12, 12, "l")
    s.rect(12, 5, 12, 11, "L"); s.px(6, 4, "m"); s.px(6, 12, "m")
    return s


def billboard():
    """A roadside billboard of a sunset on two posts."""
    s = Sprite(44, 38)
    s.rect(8, 22, 9, 37, "b"); s.rect(34, 22, 35, 37, "b")
    s.rect(0, 0, 43, 23, "B")
    s.rect(2, 2, 41, 21, "X")
    for i, c in enumerate(("X", "x", "p", "E", "Y")):
        s.rect(2, 2 + i * 3, 41, 4 + i * 3, c)
    s.disc(22, 18, 7, "y")
    for y in (14, 17, 20):                                     # slices
        s.rect(14, y, 30, y, "E")
    s.rect(2, 19, 41, 21, "U")                                 # the sea
    s.rect(2, 19, 41, 19, "u")
    return s


def power_pole():
    s = Sprite(15, 44)
    s.rect(7, 0, 8, 43, "b"); s.rect(8, 0, 8, 43, "t")
    s.rect(0, 3, 14, 4, "b")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "c")
    return s


def rock():
    s = Sprite(22, 11)
    for y in range(11):
        for x in range(22):
            if ((x - 10.5) / 10.5) ** 2 + ((y - 10.5) / 10) ** 2 <= 1:
                s.px(x, y, "d" if x > 12 or y > 7 else "c")
    return s


def shrub():
    s = Sprite(14, 8)
    for y in range(8):
        for x in range(14):
            if ((x - 6.5) / 6.5) ** 2 + ((y - 7.5) / 7) ** 2 <= 1:
                s.px(x, y, "L" if y > 4 or x > 9 else "l")
    return s


def road_sign():
    """A green road sign on a post."""
    s = Sprite(16, 28)
    s.rect(7, 10, 8, 27, "s")
    s.rect(0, 0, 15, 10, "L")
    s.rect(2, 2, 13, 2, "w"); s.rect(2, 5, 10, 5, "w"); s.rect(2, 8, 12, 8, "w")
    return s


def cloud(w, h, blobs):
    """A flat-bottomed pixel cloud from overlapping ellipses (cx, cy, rx, ry)."""
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "e" if y < h - 3 else "E")
        return s
    return make


# Sky sprites: drawn by the sky layer, never on the street; no outline.
SKY = {
    "cloud1": cloud(30, 11, [(9, 6, 7, 5), (17, 5, 8, 5), (24, 7, 5, 4)]),
    "cloud2": cloud(20, 8, [(6, 5, 5, 3), (12, 3.5, 6, 4), (16, 5, 3.5, 3)]),
    "cloud3": cloud(40, 12, [(8, 8, 7, 4), (17, 5, 8, 6), (27, 6, 8, 5), (34, 8, 5, 3)]),
}


# name: (draw, weight, role[, extra])
# Weight is how often a kind is picked among those of its role.
SPRITES = {
    # Cities: high-rises only.
    "hospital": (hospital, 1, "city", {"door": 67, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),   # one in every city
    "apartments": (apartments, 3, "city"),
    "office": (office, 3, "city"),
    "tower": (tower, 2, "city"),
    "hotel": (hotel, 2, "city"),
    "condo": (condo, 3, "city"),
    # Towns: low-rise only.
    "clinic": (clinic, 0, "town", {"door": 48}),   # one in every town (js/scene.js)
    "fire_station": (fire_station, 2, "town"),
    "diner": (diner, 2, "town"),
    "house_cream": (house("e", "E", "x", "X"), 4, "town", {"door": 15}),
    "house_blue": (house("W", "g", "S", "d"), 3, "town", {"door": 15}),
    "house_yellow": (house("y", "Y", "R", "X"), 3, "town", {"door": 15}),
    "shop": (shop, 3, "town"),
    "pharmacy": (pharmacy, 2, "town"),
    "townhouse": (townhouse, 3, "town"),
    # Open country between them.
    "cactus": (cactus, 4, "country"),
    "rock": (rock, 3, "country"),
    "shrub": (shrub, 4, "country"),
    "billboard": (billboard, 1, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", {"wires": [[-6, 2], [6, 2]]}),   # placed on a beat; wires (dx from its middle, dy from its top)
    "palm": (palm, 0, "street"),            # placed on a beat, between lamps
    "lamp": (lamp, 0, "street"),            # placed on a beat, not picked
    "hydrant": (hydrant, 2, "street"),
    "bench": (bench, 2, "street"),
    "bus_stop": (bus_stop, 1, "street"),
    "traffic_light": (traffic_light, 1, "street"),
    "car_blue": (car("u", "U"), 3, "parked"),
    "car_red": (car("r", "R"), 2, "parked"),
    "car_white": (car("w", "W"), 2, "parked"),
    "car_wedge": (wedge("r", "R"), 2, "parked"),
    "car_wedge_white": (wedge("w", "W"), 1, "parked"),
    "car_convertible": (convertible("e", "E"), 2, "parked"),
    "car_minivan": (minivan("c", "C"), 1, "parked"),
    "ambulance": (lambda: ambulance(None), 0, "vehicle", {"frame": "parked", "wheels": WHEELS}),
    "ambulance_flash1": (lambda: ambulance(1), 0, "vehicle", {"frame": "flash", "wheels": WHEELS}),
    "ambulance_flash2": (lambda: ambulance(2), 0, "vehicle", {"frame": "flash", "wheels": WHEELS}),
    "helicopter": (lambda: helicopter(None), 0, "vehicle", {"frame": "heli_parked", "skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}),
    "helicopter_flash1": (lambda: helicopter(1), 0, "vehicle", {"frame": "heli_flash", "skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}),
    "helicopter_flash2": (lambda: helicopter(2), 0, "vehicle", {"frame": "heli_flash", "skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}),
    "heli_door": (heli_door, 0, "rescue"),
    "rotor1": (lambda: rotor(64), 0, "rotor", {"outline": False}),
    "rotor2": (lambda: rotor(42), 0, "rotor", {"outline": False}),
    "rotor3": (lambda: rotor(16), 0, "rotor", {"outline": False}),
    "tail_rotor1": (lambda: tail_rotor(0), 0, "rotor", {"outline": False}),
    "tail_rotor2": (lambda: tail_rotor(1), 0, "rotor", {"outline": False}),
    "wheel1": (lambda: wheel(0), 0, "wheel"),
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
    "wheel2": (lambda: wheel(1), 0, "wheel"),
}

# Crashes of its own cars (crashed()), beside the hand-drawn `wreck`.
SPRITES.update(wrecks_of({"car": car("u", "U"), "wedge": wedge("w", "W"), "convertible": convertible("e", "E"),
                          "minivan": minivan("c", "C")}, flips=("car", "minivan")))


# Sprite names js/scene.js draws by name, so every level must have them.
NEEDED = ["hospital", "clinic", "lamp", "power_pole", "ambulance", "ambulance_flash1",
          "ambulance_flash2", "helicopter", "helicopter_flash1", "helicopter_flash2", "heli_door",
          "rotor1", "rotor2", "rotor3", "tail_rotor1", "tail_rotor2", "wheel1", "wheel2", "medic1",
          "medic2", "stretcher", "stretcher_patient", "rear_door", "fx_heart", "fx_heart_half",
          "fx_heart_broken", "fx_sparkle", "fx_sparkle_small", "fx_cross"]


# ------------------------------------------------ day, night and weather
# Shared by the levels with `phases` and `weather` (every level but
# vaporwave): palette maps, recoloured looks, lit pixels.
def ramp_map(pairs):
    """A palette map {hex: hex} from (from, to) pairs."""
    return {a: b for a, b in pairs}


def recolour(look, cmap, over):
    """A copy of `look` with every colour mapped through cmap, then `over`
    laid on (`ranges` by index)."""
    def walk(v):
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, str) and v.startswith("#"):
            return cmap.get(v, v)
        return v
    return look_over(walk(look), over)


def look_over(base, over):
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


def ghost(c1, c2):
    """A range faded into the cloud: every colour one of two greys."""
    return {"snow": c1, "snow_shade": c2, "rock": c2, "rock_shade": c2, "rock_dark": c2, "foot": c1}


def components(g, keys):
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


def name_seed(name):
    return sum(ord(c) * (i + 7) for i, c in enumerate(name))



def build(level, keys, colours, sprite_table, sky_table, look, phases=None, lights=None, weather=None):
    """One level's data for js/scenery.js, checked against its palette.
    `phases` (optional): {name: {map: {hex: hex}, look: LOOK, lights: bool}},
    the light by the clock (js/scene.js clockPhase); `lights(name, art,
    role)` gives a sprite's lit pixels {index: key}, kept unmapped while a
    phase has `lights`."""
    palette.check(keys, level + " keys", colours)
    palette.check(look, level + " LOOK", colours)
    for pname, ph in (phases or {}).items():
        palette.check(ph, "%s phase %s" % (level, pname), colours)
    if weather:
        palette.check(weather, level + " weather", colours)
    missing = [n for n in NEEDED + [look["tree"]] if n not in sprite_table]
    assert not missing, "%s: no sprite for %s" % (level, ", ".join(missing))
    assert any(n.startswith("house_") for n in sprite_table), level + ": no house_ sprite for pickups"
    assert any(re.match(r"wreck(_|$)", n) for n in sprite_table), level + ": no wreck or wreck_ sprite for pickups"
    sprites = {}
    for name, (draw, weight, role, *extra) in sprite_table.items():
        extra = dict(extra[0]) if extra else {}
        art = draw().outline() if extra.pop("outline", True) else draw()
        d = art.data(keys)
        if lights:
            lit = lights(name, art, role)
            if lit:
                d["lit"] = [[i, k] for i, k in sorted(lit.items())]
        d.update({"weight": weight, "role": role})
        d.update(extra)
        sprites[name] = d
    sky = {}
    for name, entry in sky_table.items():       # draw, or (draw, extra): e.g. {"glide": art px/s}
        draw, extra = entry if isinstance(entry, tuple) else (entry, {})
        sky[name] = dict(draw().data(keys), **extra)
    out = {"palette": keys, "colours": colours, "sprites": sprites, "sky": sky, "look": look}
    if phases:
        out["phases"] = phases
    if weather:
        out["weather"] = weather
    return out


def main():
    import alpine
    import soviet
    import medieval
    import murica
    import seattle
    levels = {
        "vaporwave": build("vaporwave", PALETTE, palette.PALETTES["vaporwave"], SPRITES, SKY, LOOK),
        "alpine": build("alpine", alpine.PALETTE, palette.PALETTES["alpine"], alpine.SPRITES, alpine.SKY, alpine.LOOK,
                        alpine.PHASES, alpine.lights,
                        {"every": alpine.WEATHER_MIN, "odds": alpine.WEATHER_ODDS, "kinds": alpine.WEATHER}),
        "soviet": build("soviet", soviet.PALETTE, palette.PALETTES["soviet"], soviet.SPRITES, soviet.SKY, soviet.LOOK,
                        soviet.PHASES, soviet.lights,
                        {"every": soviet.WEATHER_MIN, "odds": soviet.WEATHER_ODDS, "kinds": soviet.WEATHER}),
        "medieval": build("medieval", medieval.PALETTE, palette.PALETTES["medieval"], medieval.SPRITES, medieval.SKY, medieval.LOOK,
                          medieval.PHASES, medieval.lights,
                          {"every": medieval.WEATHER_MIN, "odds": medieval.WEATHER_ODDS, "kinds": medieval.WEATHER}),
        "murica": build("murica", murica.PALETTE, palette.PALETTES["murica"], murica.SPRITES, murica.SKY, murica.LOOK,
                        murica.PHASES, murica.lights,
                        {"every": murica.WEATHER_MIN, "odds": murica.WEATHER_ODDS, "kinds": murica.WEATHER}),
        "seattle": build("seattle", seattle.PALETTE, palette.PALETTES["seattle"], seattle.SPRITES, seattle.SKY, seattle.LOOK,
                         seattle.PHASES, seattle.lights,
                         {"every": seattle.WEATHER_MIN, "odds": seattle.WEATHER_ODDS, "kinds": seattle.WEATHER}),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("/* Generated by tools/scenery.py - do not edit by hand. Pixel-art street\n"
                " * scenery for the notecards, one entry per level: palette, sprites\n"
                " * (row-major palette keys, '.' clear) and their roles, sky sprites and the\n"
                " * look (colours and shapes js/scene.js paints). Drawn by js/scene.js. */\n")
        f.write("window.SCENERY_LEVELS = %s;\n" % json.dumps(levels, separators=(",", ":")))
    for name, d in levels.items():
        print("%s: %d sprites" % (name, len(d["sprites"])))
    print("-> %s" % os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
