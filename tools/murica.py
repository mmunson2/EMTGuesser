# -*- coding: utf-8 -*-
"""The Murica scenery level -> js/scenery.js (built by tools/scenery.py).

A satirical, star-spangled United States, turned up to eleven: a big blue
sky where a flag blimp and a bald eagle drift among the clouds, red mesas,
a wooded ridge of water towers, grain silos, oil rigs and a drive-in
screen (role "far"). Small towns of ranch houses, colonials and a trailer
(flags on everything), a diner, a burger joint with a giant burger on the
roof, a gas station, a white church and an urgent care that wants your
card first; cities of glass towers hung with giant flags, a bank, a domed
capitol, a mega mall, a stadium, a giant eagle and a giant soda, and a
medical center whose sign is simply "$$$". Cobra-head streetlights,
flagpoles, mailboxes, inflatable tube men and shopping carts; billboards
for FREEDOM and BURGERS, oil derricks, longhorns, cactus and an interstate
shield out on the open road; lifted pickups, muscle cars, SUVs and an RV
parked; a beach and the ocean. The "ambulance" is a tank (a red cross on
its turret, a flag on its whip, a siren; its road wheels turn), the
helicopter an olive-drab military one with the flag on its tail.

Same roles and engine names as the other levels (tools/scenery.py), its
own sizes and anchors. Every colour is from palette.MURICA.
"""
import math

import palette
from scenery import Sprite, heart, sparkle, cross, stretcher, rotor, tail_rotor, wreck, wrecks_of

PALETTE = {                           # all from palette.MURICA
    "k": "#1b1b22", "n": "#1b1b22",   # ink, tyres
    "U": "#22224a", "H": "#3c3b6e",   # navy, flag blue
    "G": "#4a8ad8", "i": "#7ab4ec", "g": "#b8dcf8",   # sky, glass
    "w": "#ffffff", "m": "#ffffff", "W": "#e8e6e0",   # white
    "c": "#c8c8c8", "C": "#9a9a9a", "d": "#6a6a6a", "S": "#3e3e3e",   # concrete to asphalt
    "f": "#2e7a3a", "F": "#4cae4c", "l": "#8ac85a",   # greens, money
    "L": "#e8c890",                   # sand, wheat
    "B": "#4a2c18", "b": "#7a4a2a",   # browns, patty
    "a": "#d86a3a", "x": "#a04a2a",   # red rock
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
    "clouds": 7,
    "ranges": [
        {"fill": "#d86a3a", "shade": "#a04a2a", "ridge": "#f08a2a", "rise": 30, "amp": 0.9, "stretch": 1.4,
         "depth": 0.04, "seed": 0.9},
        {"style": "forest", "rise": 6, "height": 12, "stretch": 1.4, "clearings": 0.5, "tree_rows": 2,
         "tree": "#2e7a3a", "tree_lit": "#4cae4c", "snow": "#e8c890", "snow_shade": "#8ac85a",
         "foot": "#8ac85a", "landmarks": {"share": 0.8}, "depth": 0.12, "seed": 4.4},
    ],
    "verge": "#4cae4c", "grit": "#2e7a3a",
    "sidewalk": "#c8c8c8", "joint": "#9a9a9a", "walk_edge": "#e8e6e0",
    "curb": "#9a9a9a", "road": "#3e3e3e", "centre": "#f2c230", "road_edge": "#ffffff",
    "sand": "#e8c890", "flecks": ["#b22234", "#ffffff", "#3c3b6e"], "surf": "#ffffff",
    "sea": ["#4a8ad8", "#2a6ab0", "#1a3a70"], "glints": ["#ffffff", "#b8dcf8", "#7ab4ec"],
    "wire": "#1b1b22", "smoke": ["#9a9a9a", "#6a6a6a"],
    "tree": "maple", "tree_share": {"town": 0.4, "city": 0.2},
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


def flagpole(s, x, y_top, y_bot, fw=11, fh=6, wave=0):
    s.rect(x, y_top, x, y_bot, "c")
    s.px(x, y_top - 1, "e")
    flag(s, x + 1, y_top, fw, fh, wave)


def red_cross(s, cx, cy, arm=2, bar=1):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, "r")
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, "r")


def glass_tower(s, x0, y0, x1, y1, glass="G", mull="H"):
    s.rect(x0, y0, x1, y1, glass)
    for x in range(x0, x1 + 1, 4):
        s.rect(x, y0, x, y1, mull)
    for y in range(y0, y1 + 1, 4):
        s.rect(x0, y, x1, y, mull)
    for y in range(y0 + 1, y1, 4):                             # the sky in the glass
        for x in range(x0 + 1, x1, 4):
            if (x + y) % 11 < 3:
                s.rect(x, y, x + 2, y, "g")


def window(s, x, y, w=4, h=4):
    s.rect(x, y, x + w - 1, y + h - 1, "G")
    s.rect(x, y, x + w - 1, y + (h - 1) // 2, "g")


# ------------------------------------------------- the "ambulance": a tank
# An olive-drab tank on tracks: a red cross on the turret, a siren, a big
# flag on a whip aerial, a long gun. Its road wheels turn (WHEELS); the
# flag ripples and the siren flashes in the two driving frames.
AMB_W, AMB_H = 74, 27
WHEELS = [[11, 23], [20, 23], [29, 23], [38, 23], [47, 23], [56, 23]]


def ambulance(frame):
    s = Sprite(AMB_W, AMB_H)
    # The tracks: a long rounded belt.
    for y in range(17, 27):
        inset = {17: 3, 18: 1, 25: 1, 26: 3}.get(y, 0)
        s.rect(4 + inset, y, 64 - inset, y, "S")
    for x in range(5, 64, 3):
        s.px(x, 17, "d"); s.px(x + 1, 26, "d")
    # The hull, its glacis sloping to the front.
    s.rect(2, 12, 60, 17, "t"); s.rect(2, 16, 60, 17, "X")
    for i, y in enumerate(range(12, 18)):
        s.rect(61, y, 61 + i, y, "t" if y < 16 else "X")
    s.rect(4, 10, 56, 11, "t")
    s.rect(2, 14, 60, 14, "X")                                 # the fender line
    for x in (8, 50):                                          # stowage boxes
        s.rect(x, 9, x + 6, 11, "X")
    # The turret, its red cross, the gun.
    for y in range(3, 11):
        inset = {3: 3, 4: 1}.get(y, 0)
        s.rect(20 + inset, y, 46 - (2 if y < 6 else 0), y, "t")
    s.rect(20, 9, 46, 10, "X")
    s.rect(27, 4, 35, 9, "w"); red_cross(s, 31, 6, 2, 1)
    s.rect(45, 5, 72, 6, "t"); s.rect(45, 6, 72, 6, "X")       # the gun
    s.rect(70, 4, 73, 7, "X")                                  # muzzle brake
    s.rect(44, 4, 46, 8, "X")                                  # mantlet
    # The commander: sunglasses, a flag bandana.
    s.rect(37, 0, 41, 1, "r"); s.px(38, 0, "w"); s.px(40, 0, "w")
    s.rect(37, 2, 41, 3, "q"); s.rect(38, 2, 41, 2, "k")
    # A siren and the flag on a whip aerial.
    lit = {1: ("r", "U"), 2: ("R", "u")}.get(frame, ("R", "U"))
    s.rect(23, 1, 24, 2, lit[0]); s.rect(25, 1, 26, 2, lit[1])
    s.rect(18, 0, 18, 9, "S")
    flag(s, 4, 0, 14, 7, {1: 0, 2: 1}.get(frame))
    return s


def tank_wheel(turn):
    """A road wheel, 7x7, turning."""
    s = Sprite(7, 7)
    s.disc(3.5, 3.5, 3.5, "d"); s.disc(3.5, 3.5, 2.2, "C"); s.px(3, 3, "S")
    for dx, dy in (((0, -2), (0, 2)) if turn == 0 else ((-2, 0), (2, 0))):
        s.px(3 + dx, 3 + dy, "S")
    return s


def rear_door():
    """The rear hatch, swung open."""
    s = Sprite(5, 12)
    s.rect(1, 0, 3, 10, "t"); s.rect(1, 0, 3, 0, "X"); s.rect(2, 4, 2, 6, "w")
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
    s.rect(2, 1, 7, 9, "t"); s.rect(3, 0, 6, 0, "t")           # fin
    flag(s, 9, 6, 9, 4, None)
    for y in range(s.h):                                       # the cabin
        for x in range(s.w):
            if ((x + 0.5 - 40) / 20) ** 2 + ((y + 0.5 - 12.5) / 7.5) ** 2 <= 1:
                s.px(x, y, "t" if y < 15 else "X")
    for y in range(6, 12):                                     # the nose glazing
        for x in range(52, 62):
            if s.g[y][x] in "tX":
                s.px(x, y, "g" if y < 9 else "G")
    s.rect(28, 3, 50, 5, "t"); s.rect(30, 2, 46, 2, "X"); s.rect(35, 0, 37, 1, "S")
    s.rect(23, 8, 33, 18, "w"); red_cross(s, 28, 13, 3, 1)     # the door, a red cross
    s.rect(40, 8, 44, 11, "g"); s.rect(46, 8, 49, 11, "g")
    s.rect(26, 20, 26, 21, "S"); s.rect(50, 20, 50, 21, "S")   # skids
    s.rect(22, 22, 54, 22, "S"); s.px(55, 21, "S")
    top, belly = ("r", "U") if lights == 1 else ("R", "u") if lights == 2 else ("R", "U")
    s.rect(3, 0, 4, 0, top); s.rect(38, 20, 40, 20, belly)
    return s


def heli_door():
    s = Sprite(22, 11)
    s.rect(0, 0, 10, 10, "t"); s.rect(1, 2, 9, 4, "G"); s.rect(10, 0, 10, 10, "X")
    s.rect(12, 0, 21, 10, "S"); s.rect(14, 4, 16, 9, "d")
    return s


# --------------------------------------------------------------------- crew
def medic(step):
    """A combat medic: camo, a red-cross armband, aviators."""
    s = Sprite(9, 14)
    s.rect(3, 0, 5, 1, "t")                                    # helmet
    s.rect(3, 2, 5, 4, "q"); s.rect(3, 2, 5, 2, "k")
    s.rect(2, 5, 6, 9, "t"); s.px(3, 6, "X"); s.px(5, 8, "X"); s.px(2, 8, "b")
    s.rect(2, 6, 2, 7, "w"); s.px(2, 6, "r")                   # armband
    s.rect(6, 6, 7, 7, "q")
    if step == 0:
        s.rect(2, 10, 3, 12, "X"); s.rect(5, 10, 6, 12, "X")
    else:
        s.rect(3, 10, 5, 12, "X")
    s.px(2, 13, "n"); s.px(6, 13, "n")
    return s


# --------------------------------------------------------------- small towns
def ranch_house(wall, roof):
    """A ranch house: low and wide, a garage, a porch flag, a picket fence."""
    def draw():
        s = Sprite(58, 30)
        s.gable(0, 57, 4, 13, roof, "S" if roof != "S" else "k")
        s.rect(2, 14, 55, 29, wall)
        for y in range(16, 29, 2):
            s.rect(2, y, 55, y, "W" if wall == "w" else "c")
        s.rect(36, 17, 53, 29, "c"); s.rect(37, 18, 52, 29, "W")   # the garage
        for y in range(20, 29, 3):
            s.rect(37, y, 52, y, "c")
        s.rect(16, 18, 21, 29, "r"); s.px(20, 24, "e")         # the door
        window(s, 6, 18, 7, 6); window(s, 25, 18, 7, 6)
        s.rect(4, 23, 13, 23, "W"); s.rect(24, 23, 33, 23, "W")
        flagpole(s, 23, 14, 22, 7, 4, None)
        for x in range(0, 36, 3):                              # the picket fence
            s.rect(x, 26, x, 29, "w"); s.px(x, 25, "w")
        s.rect(0, 27, 35, 27, "w")
        return s
    return draw


def colonial():
    """A white two-storey colonial: columns, shutters, a big flag."""
    s = Sprite(52, 44)
    s.gable(0, 51, 0, 10, "S", "k")
    s.rect(2, 11, 49, 43, "w")
    for x in (8, 18, 33, 43):
        window(s, x - 2, 14, 5, 6); s.rect(x - 4, 14, x - 3, 19, "H"); s.rect(x + 3, 14, x + 4, 19, "H")
    s.rect(14, 23, 37, 25, "w"); s.rect(14, 25, 37, 25, "c")   # the portico
    for x in (15, 21, 30, 36):
        s.rect(x, 26, x + 1, 43, "W")
    s.rect(23, 32, 28, 43, "H"); s.px(27, 38, "e")
    window(s, 5, 30, 5, 7); window(s, 42, 30, 5, 7)
    flag(s, 18, 27, 14, 5, None)
    return s


def trailer():
    """A mobile home: flags, a plastic flamingo, a grill."""
    s = Sprite(52, 26)
    s.rect(1, 6, 50, 22, "W"); s.rect(1, 6, 50, 7, "c")
    s.rect(1, 14, 50, 15, "G")
    window(s, 6, 9, 6, 4); window(s, 36, 9, 8, 4)
    s.rect(20, 9, 25, 22, "c"); s.px(24, 16, "e")
    s.rect(2, 23, 49, 25, "S")
    for x in (8, 42):
        s.rect(x, 23, x + 1, 25, "C")
    flag(s, 28, 0, 13, 6, 0)
    s.rect(28, 0, 28, 12, "c")
    s.rect(0, 19, 1, 25, "p"); s.rect(0, 17, 2, 18, "p"); s.px(3, 18, "k")   # a flamingo
    s.rect(46, 18, 51, 21, "S"); s.rect(47, 22, 47, 25, "S"); s.rect(50, 22, 50, 25, "S")   # the grill
    return s


def diner():
    """A chrome diner: a neon sign, a long row of windows."""
    s = Sprite(66, 34)
    s.rect(2, 12, 63, 33, "c"); s.rect(2, 12, 63, 13, "W")
    for y in range(26, 33, 2):
        s.rect(2, y, 63, y, "C")
    s.rect(4, 16, 61, 23, "g"); s.rect(4, 20, 61, 23, "G")
    for x in range(4, 62, 8):
        s.rect(x, 16, x, 23, "c")
    s.rect(2, 24, 63, 24, "r")
    s.rect(14, 0, 51, 10, "U"); s.rect(15, 1, 50, 9, "H")      # the neon sign
    text(s, 16 + (34 - text_w("DINER")) // 2, 3, "DINER", "p")
    s.rect(20, 10, 20, 11, "S"); s.rect(45, 10, 45, 11, "S")
    s.rect(28, 26, 35, 33, "S"); s.rect(29, 27, 34, 33, "g")
    return s


def burger_joint():
    """A burger joint: a drive-thru box with a giant burger on the roof."""
    s = Sprite(56, 46)
    layers = [("e", 0, 7), ("F", 7, 8), ("b", 8, 11), ("o", 11, 12), ("r", 12, 13), ("e", 13, 17)]
    for c, y0, y1 in layers:                                   # the giant burger, layer by layer
        for y in range(y0, y1):
            half = 6 + y * 2.6 if y < 6 else 21 if y < 13 else 20 - (y - 13)
            s.rect(int(28 - half), y, int(27 + half), y, c)
    for x in range(12, 44, 4):                                 # drips of cheese, a ruffle of lettuce
        s.px(x, 12, "o"); s.px(x + 2, 8, "F")
    for x in (18, 24, 30, 36):
        s.px(x, 2, "W"); s.px(x + 2, 4, "W")                   # sesame
    s.rect(24, 17, 25, 23, "S"); s.rect(31, 17, 32, 23, "S")
    s.rect(2, 24, 53, 45, "r"); s.rect(2, 24, 53, 30, "e")
    text(s, 2 + (52 - text_w("BURGERS")) // 2, 25, "BURGERS", "r")
    s.rect(5, 33, 30, 41, "g"); s.rect(5, 37, 30, 41, "G")
    s.rect(36, 33, 43, 45, "S"); s.rect(37, 34, 42, 45, "g")
    s.rect(45, 33, 53, 39, "w"); text(s, 46, 34, "24", "r")
    return s


def gas_station():
    """A gas station: a canopy, two pumps, a tall price sign."""
    s = Sprite(70, 44)
    s.rect(52, 4, 53, 43, "C")                                  # the price sign
    s.rect(42, 0, 65, 18, "w"); s.rect(42, 0, 65, 4, "r")
    text(s, 44, 6, "$9.99", "k"); text(s, 54 - text_w("GAS") // 2, 12, "GAS", "H")
    s.rect(0, 14, 40, 18, "w"); s.rect(0, 17, 40, 18, "r"); s.rect(0, 14, 40, 14, "H")
    s.rect(4, 19, 5, 43, "c"); s.rect(35, 19, 36, 43, "c")
    for x in (11, 24):                                          # pumps
        s.rect(x, 31, x + 5, 43, "r"); s.rect(x + 1, 33, x + 4, 35, "g")
    s.rect(54, 24, 69, 43, "W"); s.rect(56, 28, 67, 36, "g"); s.rect(54, 22, 69, 23, "r")
    return s


def church():
    """A white clapboard church, a tall steeple, a flag on the lawn."""
    s = Sprite(40, 76)
    for y in range(0, 22):                                     # the spire
        half = y * 0.25
        s.rect(int(20 - half), y, int(20 + half), y, "w")
    s.rect(15, 22, 25, 44, "w"); s.rect(17, 26, 23, 32, "S")
    s.gable(14, 26, 18, 22, "S")
    s.gable(2, 37, 38, 50, "S", "k")
    s.rect(4, 50, 35, 75, "w")
    for y in range(52, 75, 2):
        s.rect(4, y, 35, y, "W")
    s.rect(17, 62, 22, 75, "r")
    for x in (7, 27):
        s.rect(x, 55, x + 4, 64, "i"); s.px(x + 2, 54, "i")
    return s


def urgent_care():
    """Urgent care in a strip mall: the sign asks for your card first."""
    s = Sprite(64, 34)
    s.rect(0, 10, 63, 33, "W"); s.rect(0, 10, 63, 11, "c")
    s.rect(0, 0, 63, 9, "w"); s.rect(1, 1, 12, 8, "r")
    red_cross(s, 6, 4, 2, 1)
    s.rect(6, 7, 6, 8, "r")
    text(s, 15, 2, "CARE $$$", "r")
    s.rect(2, 14, 40, 26, "g"); s.rect(2, 20, 40, 26, "G")
    for x in range(2, 41, 10):
        s.rect(x, 14, x, 26, "c")
    s.rect(44, 14, 55, 33, "S"); s.rect(45, 15, 54, 33, "g"); s.rect(49, 15, 49, 33, "c")
    s.rect(1, 28, 40, 32, "c")
    return s


# ----------------------------------------------------------------- big cities
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """The medical center: glass and white, and on the roof, in red, $$$."""
    s = Sprite(90, 72)
    s.rect(0, 16, 89, 71, "w"); s.rect(89, 16, 89, 71, "W")
    s.rect(0, 14, 89, 15, "c")
    glass_tower(s, 3, 18, 86, 52, "G", "H")
    s.rect(0, 53, 89, 55, "r")
    s.rect(3, 0, 29, 13, "w"); s.rect(29, 0, 29, 13, "W")      # the sign on the stair hut
    text(s, 4, 2, "$$$", "r"); text(s, 4, 7, "$$$", "r")
    s.rect(20, 5, 28, 13, "W"); s.rect(21, 6, 27, 13, "S"); s.px(26, 10, "e")
    lo, hi = HOSPITAL_PAD_X - 25, HOSPITAL_PAD_X + 25
    s.rect(lo, HOSPITAL_PAD, hi, HOSPITAL_PAD, "C")
    s.rect(lo, HOSPITAL_PAD + 1, hi, HOSPITAL_PAD + 1, "S")
    for x in range(lo, hi + 1, 5):
        s.px(x, HOSPITAL_PAD, "e" if (x - lo) % 10 == 0 else "w")
    for x in range(4, 46, 8):
        window(s, x, 59, 5, 7)
    s.rect(52, 57, 89, 59, "r"); s.rect(52, 60, 89, 60, "R")
    s.rect(54, 61, 54, 71, "c"); s.rect(87, 61, 87, 71, "c")
    s.rect(62, 62, 77, 71, "g"); s.rect(70, 62, 70, 71, "S")
    return s


def skyscraper(w, h, glass, mull, flag_at=None):
    """A glass tower; some wear a giant flag down their face."""
    def draw():
        s = Sprite(w, h)
        s.rect(w // 2, 0, w // 2, 8, "C"); s.px(w // 2, 0, "r")
        s.rect(2, 8, w - 3, 12, "c")
        glass_tower(s, 1, 13, w - 2, h - 8, glass, mull)
        s.rect(0, h - 7, w - 1, h - 1, "c")
        s.rect(w // 2 - 4, h - 6, w // 2 + 3, h - 1, "g")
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
    s.rect(4, 19, 39, 22, "c")
    glass_tower(s, 3, 23, 40, 108, "F", "f")
    s.rect(0, 109, 43, 117, "c")
    for x in range(4, 42, 6):
        s.rect(x, 110, x + 2, 117, "w")
    text(s, 22 - text_w("BANK") // 2, 104, "BANK", "e")
    return s


def capitol():
    """A domed capitol: a white dome on a drum, columns, a flag on top."""
    s = Sprite(86, 84)
    flagpole(s, 42, 4, 16, 11, 6, 0)
    for y in range(17, 40):                                    # the dome
        half = math.sqrt(max(0, 1 - ((y - 40) / 23) ** 2)) * 18
        s.rect(int(43 - half), y, int(42 + half), y, "w" if y % 4 else "W")
    s.rect(24, 40, 61, 52, "w")
    for x in range(26, 61, 4):
        s.rect(x, 42, x + 1, 52, "W")
    s.rect(2, 53, 83, 56, "w"); s.rect(2, 56, 83, 56, "c")
    s.rect(4, 57, 81, 83, "w")
    for x in range(6, 81, 5):
        s.rect(x, 60, x + 1, 80, "W")
    s.rect(0, 80, 85, 83, "c")
    s.gable(30, 55, 49, 57, "w", "W")
    return s


def mega_mall():
    s = Sprite(92, 50)
    s.rect(0, 14, 91, 49, "W"); s.rect(0, 12, 91, 13, "r")
    s.rect(20, 0, 71, 11, "H")
    text(s, 46 - text_w("MEGA MALL") // 2, 3, "MEGA MALL", "w")
    for x in range(22, 70, 8):
        s.px(x, 1, "w"); s.px(x + 4, 9, "w")
    s.rect(4, 20, 87, 34, "g"); s.rect(4, 28, 87, 34, "G")
    for x in range(4, 88, 12):
        s.rect(x, 20, x, 34, "c")
    s.rect(36, 36, 55, 49, "S"); s.rect(37, 37, 54, 49, "g"); s.rect(45, 37, 45, 49, "c")
    for x in (6, 70):
        text(s, x, 40, "SALE!", "r")
    return s


def stadium():
    s = Sprite(110, 52)
    for x in (4, 104):                                         # light towers
        s.rect(x, 0, x + 1, 30, "C"); s.rect(x - 3, 0, x + 4, 4, "w")
    for y in range(14, 52):                                    # the bowl
        inset = max(0, 14 - (y - 14)) // 2
        s.rect(inset, y, 109 - inset, y, "c")
    for y in range(18, 40, 4):
        s.rect(8, y, 101, y, "r" if (y // 4) % 2 else "H")
    s.rect(40, 6, 69, 15, "U"); s.rect(41, 7, 68, 14, "S")      # the scoreboard
    text(s, 43, 8, "USA 1776", "e")
    s.rect(46, 40, 63, 51, "S")
    flag(s, 12, 42, 20, 8, None); flag(s, 78, 42, 20, 8, None)
    return s


def eagle_statue():
    """A giant bald eagle on a plinth, wings spread, a flag behind."""
    s = Sprite(56, 76)
    s.rect(16, 56, 39, 75, "c"); s.rect(37, 56, 39, 75, "C"); s.rect(12, 72, 43, 75, "W")
    text(s, 28 - text_w("FREEDOM") // 2, 62, "FREEDOM", "e")
    for x in range(0, 56):                                     # the wings
        dy = int(abs(x - 27.5) * 0.45)
        top = 20 - dy
        s.rect(x, top, x, top + 9 - (abs(x - 27.5) > 20) * 3, "b")
        if abs(x - 27.5) > 10:
            for k in range(0, 3):
                s.px(x, top + 9 + k - (abs(x - 27.5) > 20) * 3, "b" if (x + k) % 3 else ".")
    s.rect(22, 18, 33, 44, "b")                                # body
    s.rect(22, 38, 33, 46, "w")                                # tail
    s.disc(28, 12, 6, "w"); s.rect(24, 16, 31, 20, "w")        # the white head
    s.rect(32, 11, 36, 13, "e"); s.px(36, 14, "E")             # beak
    s.px(29, 10, "k"); s.rect(28, 9, 30, 9, "W")               # a stern brow
    s.rect(24, 47, 26, 55, "e"); s.rect(29, 47, 31, 55, "e")   # talons
    return s


def soda():
    """A giant soda cup monument (64 oz, with a straw)."""
    s = Sprite(30, 78)
    s.rect(18, 0, 19, 14, "r"); s.rect(14, 0, 19, 1, "r")       # the straw
    s.rect(2, 12, 27, 15, "w")                                 # lid
    for y in range(16, 66):
        inset = (y - 16) // 10
        s.rect(3 + inset, y, 26 - inset, y, "r" if (y // 6) % 2 else "w")
    s.rect(8, 30, 21, 44, "w"); text(s, 9, 32, "64", "r"); text(s, 11, 38, "OZ", "r")
    s.rect(4, 66, 25, 77, "c"); s.rect(2, 74, 27, 77, "W")
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A cobra-head streetlight."""
    s = Sprite(16, 40)
    s.rect(2, 4, 3, 39, "C"); s.rect(3, 4, 3, 39, "d"); s.rect(1, 37, 4, 39, "d")
    s.rect(3, 3, 10, 4, "C")
    s.rect(9, 2, 15, 4, "d"); s.rect(10, 5, 14, 5, "e")
    return s


def maple():
    """A big leafy street tree."""
    s = Sprite(30, 44)
    s.rect(13, 24, 16, 43, "b"); s.rect(15, 24, 16, 43, "B")
    for cx, cy, r in ((15, 13, 11), (7, 18, 7), (23, 17, 7.5), (15, 5, 6.5)):
        s.disc(cx, cy, r, "f")
    for cx, cy, r in ((12, 10, 6.5), (7, 15, 4), (20, 9, 4.5)):
        s.disc(cx, cy, r, "F")
    for x, y in ((9, 6), (14, 4), (6, 13), (12, 11), (20, 7), (24, 14)):
        s.px(x, y, "l")
    return s


def flagpole_street():
    s = Sprite(26, 56)
    s.rect(1, 2, 1, 55, "c"); s.rect(0, 52, 2, 55, "C"); s.px(1, 1, "e"); s.px(1, 0, "e")
    flag(s, 2, 3, 22, 12, 1)
    return s


def hydrant():
    s = Sprite(7, 11)
    s.rect(2, 0, 4, 0, "e"); s.rect(1, 1, 5, 10, "e"); s.rect(0, 4, 6, 5, "e"); s.rect(4, 1, 5, 10, "E")
    return s


def mailbox():
    s = Sprite(10, 18)
    s.rect(1, 0, 8, 2, "H"); s.rect(0, 2, 9, 12, "H"); s.rect(7, 2, 9, 12, "U")
    s.rect(2, 4, 6, 5, "w"); s.rect(1, 13, 2, 17, "U"); s.rect(7, 13, 8, 17, "U")
    return s


def tube_man():
    """An inflatable tube man, flailing (frozen mid-flail)."""
    s = Sprite(20, 44)
    s.rect(7, 38, 12, 43, "S")
    for y in range(8, 38):
        x = 9 + int(round(math.sin(y / 5) * 2))
        s.rect(x, y, x + 2, y, "r" if (y // 4) % 2 else "e")
    s.disc(10.5, 5, 3.4, "r"); s.px(9, 4, "w"); s.px(12, 4, "w"); s.rect(9, 6, 12, 6, "k")
    for i in range(9):                                         # arms, flung up
        s.px(8 - i, 14 - i, "r"); s.px(8 - i, 15 - i, "r")
        s.px(13 + i, 18 - i // 2, "r"); s.px(13 + i, 19 - i // 2, "r")
    return s


def cart():
    s = Sprite(14, 12)
    for y in range(0, 7):
        s.rect(1 + y // 3, y, 12, y, "c" if y % 2 else "C")
    s.rect(0, 0, 1, 0, "r"); s.rect(3, 8, 12, 8, "C")
    s.px(4, 10, "n"); s.px(11, 10, "n"); s.rect(4, 9, 4, 9, "C"); s.rect(11, 9, 11, 9, "C")
    return s


def bench():
    s = Sprite(16, 9)
    s.rect(1, 0, 14, 1, "H"); s.rect(1, 4, 14, 5, "r")
    s.rect(2, 2, 2, 8, "S"); s.rect(13, 2, 13, 8, "S")
    return s


# --------------------------------------------------------------- the country
def billboard(words, field, ink, art=None):
    def draw():
        s = Sprite(52, 40)
        s.rect(8, 22, 9, 39, "b"); s.rect(42, 22, 43, 39, "b")
        s.rect(0, 0, 51, 22, "w"); s.rect(1, 1, 50, 21, field)
        text(s, 26 - text_w(words) // 2, 14, words, ink)
        if art == "flag":
            flag(s, 14, 3, 24, 9, None)
        elif art == "burger":
            s.rect(16, 3, 35, 5, "e"); s.rect(15, 6, 36, 6, "F"); s.rect(15, 7, 36, 9, "b"); s.rect(16, 10, 35, 11, "e")
        s.rect(0, 23, 51, 23, "S")
        return s
    return draw


def derrick():
    """An oil derrick: a lattice tower, a nodding pump beside it."""
    s = Sprite(40, 56)
    for y in range(0, 56):
        half = 2 + y * 0.16
        s.px(int(10 - half), y, "S"); s.px(int(10 + half), y, "S")
        if y % 7 == 0:
            s.rect(int(10 - half), y, int(10 + half), y, "S")
    s.rect(7, 0, 13, 1, "S")
    s.rect(26, 40, 27, 55, "S"); s.rect(20, 39, 37, 41, "S")   # the pump jack
    s.rect(16, 38, 20, 44, "S"); s.rect(36, 42, 37, 55, "S"); s.rect(22, 50, 35, 55, "d")
    return s


def water_tower():
    s = Sprite(32, 60)
    s.rect(2, 8, 29, 26, "c"); s.gable(1, 30, 0, 8, "C")
    s.rect(2, 24, 29, 26, "C")
    flag(s, 8, 12, 16, 9, None)
    for x in (5, 26):
        s.rect(x, 27, x + 1, 59, "C")
    s.rect(12, 27, 13, 59, "C"); s.rect(18, 27, 19, 59, "C")
    for y in range(30, 58, 8):
        s.rect(5, y, 27, y, "C")
    return s


def barn():
    """A red barn with the flag painted across its doors."""
    s = Sprite(48, 42)
    s.gable(0, 47, 0, 14, "S", "k")
    s.rect(2, 14, 45, 41, "r"); s.rect(2, 14, 45, 15, "w")
    s.rect(14, 22, 33, 41, "R")
    flag(s, 15, 23, 18, 10, None)
    s.rect(14, 34, 33, 34, "w"); s.rect(23, 34, 23, 41, "w")
    for i in range(7):                                         # the doors' cross-bracing
        s.px(15 + i, 35 + i, "w"); s.px(32 - i, 35 + i, "w")
    s.rect(21, 5, 26, 10, "w")
    return s


def corn():
    s = Sprite(30, 24)
    for x in range(0, 30, 3):
        h = 16 + (x * 7) % 6
        s.rect(x + 1, 24 - h, x + 1, 23, "F")
        for y in range(24 - h, 23, 4):
            s.px(x, y + 1, "F"); s.px(x + 2, y + 3, "f")
        s.px(x + 1, 24 - h - 1, "e")
        s.rect(x + 2, 24 - h + 6, x + 2, 24 - h + 8, "e")
    return s


def longhorn():
    s = Sprite(26, 15)
    s.rect(2, 4, 18, 10, "b"); s.rect(6, 5, 10, 8, "W")
    s.rect(18, 3, 22, 8, "b"); s.rect(21, 6, 23, 8, "q")
    s.rect(14, 1, 26, 1, "W"); s.px(14, 0, "W"); s.px(25, 0, "W")   # the horns
    s.px(19, 4, "n")
    for x in (3, 6, 14, 17):
        s.rect(x, 11, x, 14, "b")
    s.rect(1, 4, 1, 9, "b")
    return s


def cactus():
    s = Sprite(16, 30)
    s.rect(6, 2, 9, 29, "F"); s.rect(8, 2, 9, 29, "f")
    s.rect(1, 10, 3, 18, "F"); s.rect(1, 18, 6, 20, "F")
    s.rect(12, 6, 14, 14, "F"); s.rect(9, 14, 14, 16, "F")
    return s


def road_sign():
    """An interstate shield: red top, blue below, a number."""
    s = Sprite(20, 32)
    s.rect(9, 18, 10, 31, "C")
    s.rect(1, 0, 18, 4, "r"); s.rect(1, 5, 18, 14, "H")
    for y in range(15, 19):
        s.rect(1 + (y - 14) * 2, y, 18 - (y - 14) * 2, y, "H")
    s.px(1, 0, "."); s.px(18, 0, ".")
    text(s, 4, 7, "76", "w")
    return s


def power_pole():
    s = Sprite(15, 44)
    s.rect(7, 0, 8, 43, "b"); s.rect(8, 0, 8, 43, "B")
    s.rect(0, 3, 14, 4, "B")
    for x in (1, 6, 9, 13):
        s.px(x, 2, "w")
    return s


# ----------------------------------------------------------------- parked
def pickup(body, shade):
    """A lifted pickup: huge tyres, a light bar, a flag in the bed."""
    def draw():
        s = Sprite(40, 20)
        s.rect(1, 7, 38, 13, body); s.rect(1, 13, 38, 13, shade)
        s.rect(18, 1, 30, 6, body); s.rect(19, 2, 24, 5, "g"); s.rect(26, 2, 29, 5, "g")
        s.rect(19, 0, 29, 0, "e")
        s.rect(1, 6, 16, 6, shade)
        s.rect(5, 0, 5, 6, "c"); flag(s, 6, 0, 7, 4, None)
        s.rect(37, 8, 38, 9, "e"); s.rect(1, 8, 1, 9, "r")
        for cx in (8, 31):
            s.disc(cx + 0.5, 15.5, 4.4, "n"); s.disc(cx + 0.5, 15.5, 1.6, "C")
        return s
    return draw


def limo(body, shade):
    """A stretch limousine: the longest thing on the street."""
    def draw():
        s = Sprite(58, 13)
        s.rect(1, 5, 56, 10, body); s.rect(1, 10, 56, 10, shade)
        s.rect(10, 1, 44, 4, body); s.px(9, 4, body); s.px(45, 4, body)
        for x in (11, 19, 27, 35):
            s.rect(x, 2, x + 6, 4, "S")                        # tinted glass
        s.rect(40, 2, 44, 4, "g")
        s.rect(1, 7, 56, 7, "c")
        s.px(56, 6, "e"); s.px(1, 6, "r")
        s.rect(26, 0, 27, 0, "c")                              # a flag mount
        for cx in (8, 49):
            s.disc(cx + 0.5, 10.5, 2.7, "n"); s.disc(cx + 0.5, 10.5, 1.2, "c")
        return s
    return draw


def cruiser(body, shade):
    """A fifties land yacht: tail fins, a wrap-round screen, whitewalls,
    chrome from end to end."""
    def draw():
        s = Sprite(42, 13)
        s.rect(1, 5, 40, 10, body); s.rect(1, 10, 40, 10, shade)
        s.rect(1, 2, 4, 4, body); s.px(1, 1, body); s.px(2, 3, "r")   # the fin, its lamp
        s.rect(13, 1, 26, 4, "w"); s.px(12, 4, "w"); s.px(27, 4, "w")
        s.rect(14, 2, 18, 4, "g"); s.rect(20, 2, 25, 4, "g")
        s.rect(1, 7, 40, 7, "c"); s.rect(38, 5, 40, 9, "c")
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
        s.rect(12, 2, 16, 4, "g"); s.rect(18, 2, 22, 4, "g")
        s.rect(1, 6, 34, 6, stripe); s.rect(1, 8, 34, 8, stripe)
        s.rect(26, 4, 29, 4, "S")                              # the hood scoop
        s.px(34, 6, "e"); s.rect(0, 5, 1, 5, "S")              # spoiler
        for cx in (7, 28):
            s.disc(cx + 0.5, 10.5, 2.8, "n"); s.px(cx, 10, "c")
        return s
    return draw


def suv(body, shade):
    def draw():
        s = Sprite(38, 17)
        s.rect(1, 3, 36, 12, body); s.rect(1, 12, 36, 12, shade)
        s.rect(3, 0, 29, 3, body)
        for x in (4, 12, 20):
            s.rect(x, 1, x + 6, 5, "g")
        s.rect(1, 8, 36, 8, "c")
        for cx in (8, 29):
            s.disc(cx + 0.5, 13.5, 3.4, "n"); s.px(cx, 13, "c")
        return s
    return draw


def rv():
    s = Sprite(58, 22)
    s.rect(1, 2, 52, 17, "W"); s.rect(53, 8, 56, 17, "W"); s.rect(52, 6, 56, 9, "g")
    s.rect(1, 10, 56, 11, "o"); s.rect(1, 12, 56, 12, "b")
    for x in (6, 20, 34):
        window(s, x, 4, 8, 4)
    s.rect(44, 4, 48, 15, "c")
    flag(s, 26, 13, 10, 4, None)
    for cx in (10, 46):
        s.disc(cx + 0.5, 18.5, 3.4, "n"); s.px(cx, 18, "c")
    return s


# --------------------------------------- far off, on the wooded ridge
def far_water_tower():
    s = Sprite(16, 30)
    s.rect(1, 3, 14, 12, "c"); s.gable(0, 15, 0, 3, "C")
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
    return s


def far_giant_flag():
    s = Sprite(38, 64)
    s.rect(1, 0, 1, 63, "c"); s.px(1, 0, "e")
    flag(s, 2, 1, 34, 18, 0)
    return s


def drive_in():
    s = Sprite(40, 30)
    s.rect(0, 0, 39, 20, "W"); s.rect(2, 2, 37, 18, "g")
    s.rect(10, 6, 29, 14, "S"); s.rect(14, 8, 25, 12, "r")      # a monster truck on the screen
    s.rect(6, 21, 7, 29, "C"); s.rect(32, 21, 33, 29, "C")
    return s


def cloud(w, h, blobs):
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "w" if y < h - 4 else "g" if y < h - 2 else "i")
        return s
    return make


def blimp():
    """A blimp wrapped in the flag, trailing a banner."""
    s = Sprite(64, 16)
    for y in range(0, 13):
        half = 22 * math.sqrt(max(0, 1 - ((y - 6) / 6.5) ** 2))
        for x in range(int(40 - half), int(40 + half)):
            s.px(x, y, "r" if (y // 2) % 2 == 0 else "w")
    for y in range(0, 7):
        half = 22 * math.sqrt(max(0, 1 - ((y - 6) / 6.5) ** 2))
        for x in range(int(40 - half), min(42, int(40 + half))):
            if x < 34:
                s.px(x, y, "H" if (x + y) % 3 else "w")
    s.rect(36, 13, 44, 15, "C")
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
    "cloud1": cloud(34, 13, [(10, 8, 8, 5), (19, 6, 9, 6), (27, 8, 6, 5)]),
    "cloud2": cloud(24, 10, [(7, 6, 6, 4), (13, 4, 7, 4), (19, 6, 5, 3)]),
    "blimp": blimp,
    "cloud3": cloud(48, 15, [(9, 10, 8, 5), (20, 7, 10, 7), (32, 8, 9, 6), (41, 10, 6, 4)]),
    "eagle": lambda: eagle(0),
    "eagle_f1": lambda: eagle(1),
    "eagle_f2": lambda: eagle(2),
}

AMB = {"wheels": WHEELS}
HELI = {"skid": HELI_SKID, "door": HELI_DOOR, "mast": HELI_MAST, "tail": HELI_TAIL, "door_at": HELI_DOOR_AT}
WIRES = {"wires": [[-6, 2], [6, 2]]}

SPRITES = {
    # Cities.
    "hospital": (hospital, 1, "city", {"door": 70, "roof": HOSPITAL_ROOF, "pad": HOSPITAL_PAD_X,
                                       "pad_top": HOSPITAL_PAD, "roof_door": HOSPITAL_ROOF_DOOR}),
    "tower_flag": (skyscraper(40, 120, "G", "H", 20), 2, "city"),
    "tower_blue": (skyscraper(34, 100, "i", "G"), 2, "city"),
    "tower_dark": (skyscraper(30, 84, "H", "U", 18), 2, "city"),
    "bank": (bank, 1, "city"),
    "capitol": (capitol, 1, "city", {"grand": True}),
    "mega_mall": (mega_mall, 1, "city"),
    "stadium": (stadium, 1, "city", {"grand": True}),
    "eagle_statue": (eagle_statue, 1, "city", {"grand": True}),
    "soda": (soda, 1, "city"),
    # Small towns.
    "clinic": (urgent_care, 0, "town", {"door": 49}),
    "house_ranch": (ranch_house("w", "S"), 3, "town", {"door": 18}),
    "house_ranch_blue": (ranch_house("g", "H"), 2, "town", {"door": 18}),
    "house_colonial": (colonial, 2, "town", {"door": 25}),
    "house_trailer": (trailer, 2, "town", {"door": 22}),
    "diner": (diner, 2, "town"),
    "burger_joint": (burger_joint, 2, "town"),
    "gas_station": (gas_station, 2, "town"),
    "church": (church, 1, "town"),
    # The open road.
    "billboard_freedom": (billboard("FREEDOM", "H", "w", "flag"), 2, "country"),
    "billboard_burgers": (billboard("BURGERS 1.99", "e", "r", "burger"), 2, "country"),
    "derrick": (derrick, 2, "country"),
    "water_tower": (water_tower, 1, "country"),
    "barn": (barn, 2, "country"),
    "corn": (corn, 3, "country"),
    "longhorn": (longhorn, 2, "country"),
    "cactus": (cactus, 2, "country"),
    "road_sign": (road_sign, 1, "country"),
    "power_pole": (power_pole, 0, "country", WIRES),
    # Street things.
    "maple": (maple, 0, "street"),
    "lamp": (lamp, 0, "street"),
    "flagpole": (flagpole_street, 3, "street"),
    "hydrant": (hydrant, 2, "street"),
    "mailbox": (mailbox, 2, "street"),
    "tube_man": (tube_man, 1, "street"),
    "cart": (cart, 1, "street"),
    "bench": (bench, 1, "street"),
    # Far off, on the wooded ridge.
    "far_water_tower": (far_water_tower, 3, "far", {"outline": False}),
    "far_silos": (far_silos, 3, "far", {"outline": False}),
    "far_rig": (far_rig, 2, "far", {"outline": False}),
    "far_giant_flag": (far_giant_flag, 2, "far", {"outline": False}),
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

# Crashes of its own cars (tools/scenery.py crashed()), beside the shared `wreck`.
SPRITES.update(wrecks_of({"pickup": pickup("r", "R"), "muscle": muscle_car("H", "w"), "suv": suv("w", "c"),
                          "cruiser": cruiser("p", "r"), "limo": limo("S", "k")},
                         flips=("pickup", "muscle")))
