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

import palette
from scenery import Sprite, heart, sparkle, cross, wrecks_of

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
    "clouds": 7,
    "ranges": [
        {"fill": "#7fb0e0", "ridge": "#b8d8f0", "rise": 36, "amp": 1.1, "stretch": 2.2, "depth": 0.03, "seed": 0.3},
        {"fill": "#78a848", "ridge": "#a8c860", "rise": 20, "amp": 0.7, "stretch": 1.6,
         "depth": 0.06, "seed": 1.4},
        {"style": "forest", "rise": 6, "height": 16, "stretch": 1.2, "clearings": 0.6, "tree_rows": 3,
         "tree": "#2e5a2a", "tree_lit": "#4a7f34", "snow": "#a8c860", "snow_shade": "#78a848",
         "foot": "#78a848", "landmarks": {"share": 0.6}, "depth": 0.15, "seed": 2.7},
    ],
    "verge": "#4a7f34", "grit": "#78a848",
    "sidewalk": "#a09880", "joint": "#6e6658", "walk_edge": "#c8c0a8",
    "curb": "#6e6658", "road": "#8a6a48", "centre": "#9a6a3a", "road_edge": "#a8823a",
    "sand": "#78a848", "flecks": ["#f0c840", "#fbf7ea", "#b8282a"], "surf": "#c8c0a8",
    "sea": ["#3a7ab0", "#24507a", "#2b4f8c"], "glints": ["#fbf7ea", "#b8d8f0", "#7fb0e0"],
    "wire": "#a8823a", "smoke": ["#c8c0a8", "#a09880"],
    "tree": "oak", "tree_share": {"town": 0.5, "city": 0.2},
}


# ------------------------------------------------------------------ helpers
def red_cross(s, cx, cy, arm=3, bar=1, c="r"):
    s.rect(cx - arm, cy - bar, cx + arm, cy + bar, c)
    s.rect(cx - bar, cy - arm, cx + bar, cy + arm, c)


def thatch(s, x0, x1, top, base):
    """A steep thatched roof: straw, combed in lines, a darker ridge."""
    s.gable(x0, x1, top, base, "e", "E")
    for y in range(top + 2, base + 1, 3):
        for x in range(x0, x1 + 1):
            if 0 <= x < s.w and s.g[y][x] in "eE" and (x + y) % 4 == 0:
                s.px(x, y, "E" if s.g[y][x] == "e" else "b")
    s.rect(int((x0 + x1) / 2) - 1, top, int((x0 + x1) / 2) + 1, top + 1, "b")


def tiles(s, x0, x1, top, base, c="r", shade="R"):
    """A steep tiled roof in courses."""
    s.gable(x0, x1, top, base, c, shade)
    for y in range(top + 1, base + 1, 2):
        for x in range(x0, x1 + 1):
            if 0 <= x < s.w and s.g[y][x] == c:
                s.px(x, y, shade)


def stone(s, x0, y0, x1, y1, c="c", mortar="C", shade=None):
    """Coursed stone: staggered blocks."""
    s.rect(x0, y0, x1, y1, c)
    for y in range(y0, y1 + 1):
        if (y - y0) % 4 == 3:
            s.rect(x0, y, x1, y, mortar)
        else:
            off = 0 if ((y - y0) // 4) % 2 else 3
            for x in range(x0 + off, x1 + 1, 6):
                s.px(x, y, mortar)
    if shade:
        s.rect(x1 - 1, y0, x1, y1, shade)


def timber(s, x0, y0, x1, y1, fill="w", beam="B"):
    """Timber framing: posts, rails and braces over plaster."""
    s.rect(x0, y0, x1, y1, fill)
    s.rect(x0, y0, x1, y0, beam); s.rect(x0, y1, x1, y1, beam)
    s.rect(x0, y0, x0, y1, beam); s.rect(x1, y0, x1, y1, beam)
    for x in range(x0 + 6, x1, 6):
        s.rect(x, y0, x, y1, beam)
    mid = (y0 + y1) // 2
    s.rect(x0, mid, x1, mid, beam)
    for x in range(x0, x1 - 5, 12):                            # braces
        for i in range(min(6, y1 - mid)):
            s.px(x + i, mid + i, beam)


def crenels(s, x0, x1, y, c="c", mortar="C"):
    for x in range(x0, x1 + 1):
        if (x - x0) % 4 < 2:
            s.rect(x, y, x, y + 1, c)
    s.rect(x0, y + 2, x1, y + 2, mortar)


def mwin(s, x, y, w=3, h=4, glow=False):
    """A small deep window, round-headed; now and then lit."""
    c = "Y" if glow else "S"
    s.rect(x, y + 1, x + w - 1, y + h - 1, c)
    s.rect(x + 1 if w > 2 else x, y, x + w - 2 if w > 2 else x + w - 1, y, c)


def door(s, x, y, w, h, c="b"):
    s.rect(x, y + 1, x + w - 1, y + h - 1, c)
    s.rect(x + 1, y, x + w - 2, y, c)
    s.rect(x + w // 2, y + 1, x + w // 2, y + h - 1, "B")
    s.px(x + w - 2, y + h // 2, "y")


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
    # A lantern on a hook at the front.
    s.rect(34, 1, 34, 4, "B"); s.rect(35, 1, 36, 1, "B")
    glow = {1: "Y", 2: "o"}.get(frame, "E")
    s.rect(35, 2, 37, 5, "S"); s.rect(36, 3, 36, 4, glow)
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
    """A thatched cottage: whitewashed wattle and daub, small windows."""
    def draw():
        s = Sprite(40, 34)
        s.rect(4, 16, 35, 33, wall); s.rect(34, 16, 35, 33, "W")
        s.rect(4, 16, 4, 33, "B"); s.rect(35, 16, 35, 33, "B")
        thatch(s, 0, 39, 1, 17)
        s.rect(29, 2, 31, 8, "C"); s.rect(29, 2, 31, 2, "d")   # chimney
        door(s, 15, 23, 6, 11, door_c)
        mwin(s, 8, 22, 4, 4, True); mwin(s, 26, 22, 4, 4)
        s.rect(7, 26, 12, 26, "b"); s.rect(25, 26, 30, 26, "b")
        for x in (6, 9, 27, 30):                               # flowers by the door
            s.px(x, 32, "r" if x % 2 else "y"); s.px(x, 33, "F")
        return s
    return draw


def timber_house(fill="w", roof="r"):
    """A two-storey timber-framed house, its upper floor jettied out."""
    def draw():
        s = Sprite(36, 46)
        stone(s, 3, 30, 32, 45, "c", "C")
        timber(s, 1, 14, 34, 29, fill, "B")
        s.rect(0, 29, 35, 29, "B")
        if roof == "r":
            tiles(s, 0, 35, 0, 14)
        else:
            thatch(s, 0, 35, 0, 14)
        mwin(s, 4, 18, 4, 5, True); mwin(s, 26, 18, 4, 5); mwin(s, 15, 17, 4, 5)
        door(s, 14, 35, 7, 11)
        mwin(s, 6, 35, 3, 4); mwin(s, 26, 35, 3, 4, True)
        return s
    return draw


def stone_house():
    """A stone cottage with a slate roof and a lean-to."""
    s = Sprite(40, 32)
    stone(s, 3, 12, 30, 31, "c", "C", "C")
    tiles(s, 0, 33, 0, 12, "t", "d")
    s.rect(31, 20, 39, 31, "a"); s.rect(31, 18, 39, 19, "b")  # lean-to
    for x in range(32, 39, 2):
        s.rect(x, 20, x, 31, "b")
    door(s, 15, 22, 6, 10)
    mwin(s, 7, 18, 4, 4); mwin(s, 24, 18, 4, 4, True)
    s.rect(5, 3, 7, 8, "C")
    return s


def apothecary():
    """The apothecary: a timber shop, a hanging sign of a mortar, jars and
    bundles of herbs in the window."""
    s = Sprite(56, 42)
    stone(s, 2, 26, 53, 41, "c", "C")
    timber(s, 2, 10, 53, 25, "W", "B")
    tiles(s, 0, 55, 0, 10)
    s.rect(4, 29, 30, 38, "S")                                 # the shop window
    for x in range(6, 29, 4):
        s.rect(x, 33, x + 2, 36, "l" if x % 8 else "z"); s.px(x + 1, 32, "c")
    for x in range(6, 29, 5):
        s.rect(x, 29, x + 1, 31, "F")                          # herbs hung up to dry
    door(s, 36, 29, 8, 13)
    s.rect(47, 14, 55, 14, "B"); s.rect(49, 15, 49, 16, "B"); s.rect(53, 15, 53, 16, "B")
    s.rect(47, 17, 55, 24, "W")                                # the sign: a green cross
    red_cross(s, 51, 20, 2, 1, "F")
    mwin(s, 8, 14, 4, 5, True); mwin(s, 24, 14, 4, 5); mwin(s, 40, 14, 4, 5)
    return s


def tavern():
    """A tavern: thatch, a big timber front, a tankard sign, barrels."""
    s = Sprite(56, 44)
    s.rect(2, 16, 53, 43, "W")
    timber(s, 2, 16, 53, 43, "W", "B")
    thatch(s, 0, 55, 0, 17)
    s.rect(44, 3, 47, 10, "C")
    door(s, 22, 32, 9, 12)
    mwin(s, 6, 22, 5, 5, True); mwin(s, 40, 22, 5, 5, True); mwin(s, 8, 34, 5, 5, True); mwin(s, 40, 34, 5, 5)
    s.rect(0, 19, 6, 19, "B"); s.rect(1, 20, 1, 21, "B")
    s.rect(0, 22, 4, 28, "y"); s.rect(1, 23, 3, 27, "W"); s.rect(4, 24, 5, 26, "y")   # the tankard
    for x in (33, 39):
        s.rect(x, 37, x + 4, 43, "a"); s.rect(x, 39, x + 4, 39, "B"); s.rect(x, 42, x + 4, 42, "B")
    return s


def smithy():
    """A smithy: an open forge glowing under a lean-to, an anvil."""
    s = Sprite(46, 34)
    stone(s, 2, 12, 26, 33, "c", "C")
    tiles(s, 0, 28, 0, 12, "t", "d")
    s.rect(22, 0, 26, 9, "d"); s.rect(22, 0, 26, 0, "S")       # the forge chimney
    s.rect(27, 14, 45, 15, "b")                                # lean-to roof
    s.rect(27, 16, 45, 33, "S")
    s.rect(43, 16, 44, 33, "b")
    s.rect(28, 24, 34, 33, "d"); s.rect(29, 25, 33, 27, "o"); s.rect(30, 25, 32, 26, "Y")   # the forge
    s.rect(37, 28, 42, 29, "S"); s.rect(38, 30, 40, 33, "S"); s.rect(36, 28, 37, 28, "S")   # anvil
    s.rect(38, 21, 40, 22, "C")                                # tools on the wall
    door(s, 9, 22, 7, 12)
    mwin(s, 19, 19, 3, 4, True)
    return s


def chapel():
    """A village chapel: stone, a bellcote, a round-headed door."""
    s = Sprite(40, 52)
    stone(s, 3, 22, 36, 51, "c", "C", "C")
    tiles(s, 1, 38, 10, 22, "t", "d")
    s.rect(17, 0, 22, 12, "c"); s.rect(17, 0, 22, 1, "C")      # bellcote
    s.rect(18, 4, 21, 8, "S"); s.rect(19, 6, 20, 8, "y")
    s.rect(19, -1, 20, -1, "y")
    door(s, 16, 40, 8, 12)
    for x in (7, 29):
        mwin(s, x, 28, 3, 8)
    s.px(20, 31, "y"); s.rect(19, 32, 21, 32, "y"); s.rect(20, 33, 20, 35, "y")   # a gilded cross
    return s


# ----------------------------------------------------------------- the town
HOSPITAL_ROOF = 14
HOSPITAL_PAD = 12
HOSPITAL_PAD_X = 60
HOSPITAL_ROOF_DOOR = 24


def hospital():
    """The hospice: a great stone hall with a flat battlemented roof where
    the balloon comes down, a stair turret flying the red cross, the gate
    for the sick under a red-cross shield."""
    s = Sprite(90, 72)
    stone(s, 0, 16, 89, 71, "c", "C", "C")
    s.rect(0, 14, 89, 15, "d")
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
    s.rect(10, -6, 10, 3, "B")
    banner(s, 11, 1, "w", "r", 8)
    for y in (20, 34):                                         # rows of tall windows
        for x in range(5, 86, 9):
            mwin(s, x, y, 3, 8, (x + y) % 3 == 0)
    s.rect(0, 47, 89, 48, "C")
    for x in range(5, 50, 9):
        mwin(s, x, 54, 3, 7, x % 2 == 0)
    s.rect(60, 50, 80, 71, "C")                                # the gate
    s.rect(62, 54, 78, 71, "B"); s.rect(64, 52, 76, 53, "B"); s.rect(70, 54, 70, 71, "S")
    s.rect(66, 40, 74, 48, "w"); red_cross(s, 70, 44, 3, 1)    # the shield over it
    return s


def townhouse(fill, roof="r", storeys=3):
    """A tall jettied town house: a stone ground floor, timber storeys each
    overhanging the one below, a steep gable to the street."""
    def draw():
        h = 18 + storeys * 14 + 14
        s = Sprite(32, h)
        tiles(s, 2, 29, 0, 17, roof, "R" if roof == "r" else "d")
        y = 18
        for k in range(storeys):
            inset = storeys - 1 - k
            timber(s, 1 + inset // 2, y, 30 - inset // 2, y + 13, fill, "B")
            mwin(s, 6, y + 4, 4, 6, (k + h) % 3 == 0); mwin(s, 22, y + 4, 4, 6, (k * 2 + h) % 4 == 0)
            y += 14
        stone(s, 3, y, 28, h - 1, "c", "C")
        door(s, 12, y + 3, 7, h - y - 3)
        mwin(s, 22, y + 4, 3, 5, True)
        mwin(s, 14, 8, 3, 4)
        return s
    return draw


def guildhall():
    """A guildhall: an open arcade below, a great hall above, a clock."""
    s = Sprite(64, 74)
    tiles(s, 0, 63, 0, 22)
    s.rect(28, 4, 35, 22, "c"); s.disc(31.5, 12, 3.2, "w"); s.px(31, 11, "k"); s.px(32, 12, "k")
    timber(s, 1, 23, 62, 50, "W", "B")
    for x in range(6, 60, 10):
        mwin(s, x, 30, 4, 9, x % 3 == 0)
    s.rect(0, 51, 63, 53, "c")
    stone(s, 1, 54, 62, 73, "c", "C")
    for x in range(4, 60, 12):                                 # the arcade
        s.rect(x, 58, x + 8, 73, "S"); s.rect(x + 1, 57, x + 7, 57, "S")
    for x in (2, 52):
        banner(s, x + 3, 24, "u", "y", 10)
    return s


def gatehouse():
    """A town gatehouse: twin round towers, a portcullis, a stretch of wall."""
    s = Sprite(60, 82)
    stone(s, 0, 36, 59, 81, "c", "C")
    crenels(s, 0, 59, 33)
    for x0 in (2, 40):                                         # the towers
        stone(s, x0, 10, x0 + 17, 81, "c", "C", "C")
        tiles(s, x0 - 1, x0 + 18, 0, 10, "t", "d")
        for y in (18, 32, 46):
            s.rect(x0 + 8, y, x0 + 9, y + 4, "S")
    s.rect(22, 54, 37, 81, "S")                                # the gate
    s.rect(24, 52, 35, 53, "S")
    for x in range(23, 37, 3):
        s.rect(x, 54, x, 70, "d")
    for y in range(56, 70, 4):
        s.rect(22, y, 37, y, "d")
    s.rect(26, 40, 33, 48, "r"); s.rect(28, 42, 31, 46, "y")   # the town's arms
    return s


def cathedral():
    """A Gothic cathedral: twin spired towers, a rose window, pointed doors."""
    s = Sprite(74, 128)
    for x0 in (2, 54):                                         # the towers and spires
        stone(s, x0, 40, x0 + 17, 127, "c", "C", "C")
        for y in range(0, 40):
            half = (y + 1) / 40 * 9
            s.rect(int(x0 + 8.5 - half), y, int(x0 + 8.5 + half), y, "d" if (y // 3) % 2 else "C")
        for y in (52, 70, 88):
            s.rect(x0 + 7, y, x0 + 10, y + 10, "S"); s.px(x0 + 8, y - 1, "S"); s.px(x0 + 9, y - 1, "S")
    stone(s, 20, 54, 53, 127, "c", "C")
    s.gable(19, 54, 36, 54, "c", "C")
    s.disc(36.5, 70, 9, "C"); s.disc(36.5, 70, 7.5, "u")       # the rose window
    for k in range(8):
        a = k * math.pi / 4
        s.px(int(round(36 + math.cos(a) * 5)), int(round(70 + math.sin(a) * 5)), "r")
    s.disc(36.5, 70, 2, "y")
    for x0 in (26, 33, 42):                                    # pointed doors
        w = 9 if x0 == 33 else 5
        if x0 == 42:
            x0 = 43
        s.rect(x0, 106, x0 + w - 1, 127, "B")
        for i in range(w // 2 + 1):
            s.rect(x0 + i, 106 - (w // 2 - i), x0 + w - 1 - i, 106 - (w // 2 - i), "B")
    for x in (24, 47):
        s.rect(x, 84, x + 2, 98, "u"); s.px(x + 1, 83, "u")
    return s


def keep():
    """A castle keep: a square stone tower, corner turrets, banners."""
    s = Sprite(70, 112)
    stone(s, 6, 22, 63, 111, "c", "C", "C")
    crenels(s, 6, 63, 19)
    for x0 in (0, 56):                                         # corner turrets
        stone(s, x0, 14, x0 + 13, 70, "c", "C", "C")
        tiles(s, x0 - 1, x0 + 14, 0, 14, "u", "U")
        mwin(s, x0 + 5, 30, 3, 6)
    for y in (34, 56, 78):
        for x in (22, 34, 46):
            mwin(s, x, y, 3, 7, (x + y) % 4 == 0)
    door(s, 29, 92, 12, 20, "B")
    s.rect(26, 90, 43, 91, "C")
    banner(s, 24, 24, "r", "y", 14); banner(s, 40, 24, "u", "y", 14)
    return s


# ---------------------------------------------------------------- street things
def lamp():
    """A torch on an iron bracket atop a wooden post."""
    s = Sprite(10, 36)
    s.rect(2, 6, 3, 35, "b"); s.rect(3, 6, 3, 35, "B")
    s.rect(1, 33, 4, 35, "B")
    s.rect(3, 6, 6, 6, "S"); s.rect(6, 5, 6, 8, "S")
    s.rect(5, 2, 7, 4, "o"); s.px(6, 1, "y"); s.px(6, 3, "Y"); s.px(5, 0, "o")
    return s


def oak():
    """A broad oak: a thick trunk, a wide rounded crown."""
    s = Sprite(32, 44)
    s.rect(14, 24, 18, 43, "b"); s.rect(17, 24, 18, 43, "B")
    s.rect(12, 41, 20, 43, "b")
    s.px(12, 27, "b"); s.px(13, 26, "b"); s.px(19, 26, "b"); s.px(20, 27, "b")
    for cx, cy, r in ((16, 14, 11), (7, 19, 7), (25, 18, 7.5), (16, 6, 7), (9, 10, 6), (23, 10, 6)):
        s.disc(cx, cy, r, "F")
    for cx, cy, r in ((13, 10, 6), (8, 16, 3.5), (21, 8, 4), (18, 15, 3)):
        s.disc(cx, cy, r, "l")
    for x, y in ((10, 6), (15, 4), (7, 13), (13, 12), (21, 6), (25, 14)):
        s.px(x, y, "L")
    for cx, cy, r in ((6, 23, 3), (26, 23, 3), (16, 25, 3)):
        s.disc(cx, cy, r, "f")
    return s


def well():
    """A village well: a stone ring, a little roof, a bucket on a rope."""
    s = Sprite(22, 28)
    tiles(s, 0, 21, 0, 6, "r", "R")
    s.rect(3, 7, 3, 18, "b"); s.rect(18, 7, 18, 18, "b")
    s.rect(3, 9, 18, 9, "B"); s.rect(10, 10, 10, 13, "e"); s.rect(9, 14, 11, 16, "a")
    stone(s, 1, 18, 20, 27, "c", "C", "C")
    return s


def market_stall():
    """A market stall: a striped awning, a counter of produce."""
    s = Sprite(30, 28)
    for x in range(0, 30):
        s.rect(x, 0, x, 5, "r" if (x // 3) % 2 else "w")
    for x in range(0, 30, 3):
        s.px(x + 1, 6, "r" if (x // 3) % 2 else "w")
    s.rect(1, 6, 1, 27, "b"); s.rect(28, 6, 28, 27, "b")
    s.rect(1, 18, 28, 27, "a"); s.rect(1, 18, 28, 18, "b")
    for x in range(3, 27, 3):
        s.rect(x, 16, x + 1, 17, ("r", "y", "l", "o")[(x // 3) % 4])
    s.rect(10, 9, 14, 15, "b"); s.rect(11, 7, 13, 9, "q")       # the stallholder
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
    s = Sprite(20, 18)
    for y in range(18):
        half = min(9, 2 + y * 0.6)
        s.rect(int(10 - half), y, int(9 + half), y, "e" if y % 4 else "E")
    s.rect(9, 0, 10, 2, "b")
    return s


def farmhouse():
    """A farmstead: a long thatched house and byre under one roof, a cart
    wheel against the wall, chickens."""
    s = Sprite(64, 36)
    s.rect(3, 18, 60, 35, "w"); s.rect(3, 18, 60, 18, "B")
    timber(s, 3, 18, 34, 35, "w", "B")
    s.rect(35, 18, 60, 35, "a")
    for x in range(36, 60, 3):
        s.rect(x, 18, x, 35, "b")
    thatch(s, 0, 63, 2, 19)
    s.rect(42, 24, 52, 35, "B")                                # the byre door
    door(s, 15, 25, 6, 11)
    mwin(s, 7, 23, 4, 4, True); mwin(s, 26, 23, 4, 4)
    for x in (55, 58):
        s.rect(x, 33, x + 1, 34, "w"); s.px(x + 1, 32, "r")    # chickens
    return s


def windmill():
    """A post mill: a wooden body on a trestle, four sails."""
    s = Sprite(44, 60)
    s.rect(14, 18, 29, 44, "a"); s.rect(27, 18, 29, 44, "b")
    s.gable(13, 30, 12, 18, "b", "B")
    s.rect(20, 45, 23, 59, "B")                                # the post
    s.rect(14, 52, 29, 53, "B"); s.rect(12, 58, 31, 59, "B")
    for i in range(8):
        s.px(20 - i, 52 + i, "B"); s.px(23 + i, 52 + i, "B")
    door(s, 19, 36, 5, 9)
    cx, cy = 21.5, 22
    for k in range(4):                                         # the sails, lattice on a stock
        a = math.pi / 4 + k * math.pi / 2
        for r in range(2, 21):
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            s.px(int(round(x)), int(round(y)), "B")
            if r > 6:
                px, py = -math.sin(a), math.cos(a)
                for j in range(1, 5):
                    xx, yy = int(round(x + px * j)), int(round(y + py * j))
                    s.px(xx, yy, "w" if (r + j) % 3 else "W")
    s.disc(cx, cy, 1.6, "S")
    return s


def sheep(flip=False):
    def draw():
        s = Sprite(16, 12)
        for cx, cy, r in ((6, 5, 4), (10, 5, 4), (8, 4, 4)):
            s.disc(cx, cy, r, "w")
        s.rect(4, 7, 12, 8, "W")
        s.rect(12, 3, 15, 6, "S"); s.px(14, 4, "w")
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
    s = Sprite(14, 26)
    for y in range(26):
        half = 4 + math.sin(y / 26 * math.pi) * 2 - (3 if y < 3 else 0)
        s.rect(int(7 - half), y, int(6 + half), y, "C")
        s.rect(8, y, int(6 + half), y, "d")
    for y in range(18, 26, 2):
        s.px(3 + y % 3, y, "l")
    s.rect(0, 24, 13, 25, "F")
    return s


def fingerpost():
    """A wooden fingerpost: two arms, carved letters."""
    s = Sprite(26, 30)
    s.rect(12, 2, 13, 29, "b"); s.rect(13, 2, 13, 29, "B")
    s.rect(1, 4, 23, 8, "a"); s.px(24, 6, "a"); s.px(0, 6, "a")
    s.rect(3, 6, 21, 6, "B")
    s.rect(2, 11, 24, 15, "a"); s.px(25, 13, "a"); s.rect(4, 13, 22, 13, "B")
    s.rect(11, 0, 14, 1, "b")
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
                    s.px(x, y, canvas)
        for x in range(3, 30, 6):
            s.rect(x, 2, x, 9, side)
        s.rect(1, 10, 32, 14, "a"); s.rect(1, 14, 32, 14, "b")
        for cx in (7, 26):
            s.disc(cx + 0.5, 16, 3.6, "b"); s.disc(cx + 0.5, 16, 1.2, "B")
        return s
    return draw


# ------------------------------------------- far off, on the wooded ridge
def castle_far():
    """A castle on its hill: curtain walls, round towers, a tall keep."""
    s = Sprite(52, 40)
    s.rect(2, 22, 49, 39, "c"); s.rect(36, 22, 49, 39, "C")
    for x in range(2, 50, 3):
        s.px(x, 21, "c")
    s.rect(18, 4, 31, 39, "c"); s.rect(28, 4, 31, 39, "C")    # the keep
    for x in range(18, 32, 3):
        s.px(x, 3, "c")
    s.rect(24, 0, 24, 3, "B"); s.rect(25, 0, 28, 1, "r")
    for x0 in (0, 44):                                         # towers with blue cones
        s.rect(x0, 16, x0 + 7, 39, "c"); s.rect(x0 + 6, 16, x0 + 7, 39, "C")
        s.gable(x0 - 1, x0 + 8, 9, 15, "u", "U")
    for x, y in ((22, 10), (26, 10), (24, 18), (3, 22), (47, 22)):
        s.rect(x, y, x, y + 1, "S")
    s.rect(22, 31, 27, 39, "S")
    return s


def windmill_far():
    s = Sprite(20, 24)
    s.rect(7, 9, 13, 23, "a"); s.rect(12, 9, 13, 23, "b"); s.gable(6, 14, 6, 9, "b", "B")
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        for r in range(1, 9):
            s.px(int(round(10 + math.cos(a) * r)), int(round(10 + math.sin(a) * r)), "w" if r > 3 else "B")
    return s


def church_far():
    s = Sprite(26, 34)
    s.rect(1, 22, 24, 33, "c"); s.rect(20, 22, 24, 33, "C"); s.gable(0, 25, 17, 22, "R", "R")
    s.rect(3, 10, 9, 33, "c"); s.rect(8, 10, 9, 33, "C")
    for y in range(0, 10):
        half = (y + 1) / 10 * 4
        s.rect(int(6 - half), y, int(6 + half), y, "d")
    s.rect(5, 14, 6, 16, "S"); s.rect(14, 26, 15, 29, "S")
    return s


def ruin_far():
    """A ruined tower, broken off, ivy on it."""
    s = Sprite(16, 30)
    s.rect(2, 0, 13, 29, "c")
    for x, top in zip(range(2, 14), (6, 4, 4, 2, 0, 0, 3, 5, 9, 11, 8, 10)):
        for y in range(top):
            s.px(x, y, ".")
    s.rect(11, 0, 13, 29, "C")
    for x in range(2, 14):
        for y in range(10, 30):
            if s.g[y][x] != "." and (x * 5 + y * 3) % 7 < 2:
                s.px(x, y, "F")
    s.rect(6, 14, 7, 17, "S")
    return s


def cloud(w, h, blobs):
    def make():
        s = Sprite(w, h)
        for y in range(h):
            for x in range(w):
                if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in blobs):
                    s.px(x, y, "w" if y < h - 4 else "g" if y < h - 2 else "G")
        return s
    return make


SKY = {
    "cloud1": cloud(34, 14, [(9, 9, 8, 5), (18, 6, 9, 6), (27, 9, 7, 5)]),
    "cloud2": cloud(24, 10, [(7, 6, 6, 4), (13, 4, 7, 4), (19, 6, 5, 3)]),
    "cloud3": cloud(48, 16, [(9, 10, 8, 6), (20, 7, 10, 7), (32, 8, 9, 6), (41, 10, 6, 5)]),
}

AMB = {"wheels": WHEELS, "gait": True}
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
    "gatehouse": (gatehouse, 1, "city", {"grand": True}),
    "cathedral": (cathedral, 1, "city", {"grand": True}),
    "keep": (keep, 1, "city", {"grand": True}),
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
    "haystack": (haystack, 3, "country"),
    "farmhouse": (farmhouse, 2, "country"),
    "windmill": (windmill, 1, "country"),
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
    "windmill_far": (windmill_far, 3, "far", {"outline": False}),
    "church_far": (church_far, 2, "far", {"outline": False}),
    "ruin_far": (ruin_far, 1, "far", {"outline": False}),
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

# Wrecks: the level's carts and coach overturned (tools/scenery.py crashed()).
SPRITES.update(wrecks_of({"handcart": handcart, "hay": hay_wagon, "wagon": merchant_wagon("w", "u"),
                          "barrels": barrel_cart, "coach": coach},
                         flips=("handcart", "hay", "wagon", "barrels", "coach"), front=False))
