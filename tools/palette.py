# -*- coding: utf-8 -*-
"""The game's one art palette: 32 colours, shared by every sprite, icon,
tile and canvas fill (tools/icons.py, tools/scenery.py, js/scene.js and the pixel
editor in js/devart.js). 32 is the usual size for a pixel-art palette.

Ramps, dark to light. New art maps its colours onto these; `check()` fails
the build on anything else. Each scenery level has its own 32 (`PALETTES`):
PALETTE is the vaporwave level's (80s vaporwave, a permanent neon dusk)
and the buttons' and logo's in every level.
"""

PALETTE = [
    "#1a0b2e",                                          # ink: outlines
    "#2d1b4e", "#4b2a7b", "#7a3fb0", "#b24bd6",         # night purple to orchid
    "#ff4fd8", "#ff77c8", "#ffb3e1",                    # neon magenta to pastel pink
    "#a3214f", "#e8417a",                               # deep red, raspberry
    "#ff9a5a", "#ffd36e", "#fff3b0",                    # sunset orange to pale yellow
    "#0b6e8a", "#00a8c6", "#00e5ff", "#6ff7ff", "#b8fbff",  # teal to ice cyan
    "#12324f", "#1f4f7a", "#3b7dd8",                    # navy to bright blue
    "#ffffff", "#e6e0f0", "#b9aecf", "#8a7fa8", "#5d5478", "#3b3552",  # white, lavender greys, asphalt
    "#12866a", "#2bd99f",                               # palm green, mint
    "#ffcf9e",                                          # skin / peach
    "#8c5a3c", "#5a3a2a",                               # palm trunk, its shade
]
assert len(PALETTE) == len(set(PALETTE)) == 32

# The Alpine level (tools/alpine.py): a clear winter-into-spring day in the
# Austrian Alps. Its scene and sprites use only these; the buttons and
# logo (tools/icons.py) keep the vaporwave palette above in every level.
ALPINE = [
    "#1c1a24",                                          # ink: outlines, tyres
    "#1d3f73", "#2f6db5", "#5c9ee0", "#9cc8f0", "#d4ecfa",   # sky: deep blue to haze; glass
    "#ffffff", "#e8eef5", "#b8c6d6",                    # snow, its shade, its shadow / silver
    "#7d8796", "#545d6b", "#363c47",                    # granite greys, asphalt
    "#1f4a2c", "#2f6b3a", "#4f9a45", "#8cc657",         # spruce to spring meadow
    "#4a2e1c", "#7a4a28", "#b07a45",                    # weathered larch, timber, fresh wood
    "#f4ead2", "#d9c49a",                               # lime plaster, ochre
    "#c8202e", "#8a1620",                               # signal red, its shade
    "#f08a24",                                          # rescue orange
    "#ffd23f", "#c99a1a",                               # air-rescue yellow, its shade
    "#1e4fd8",                                          # blue beacon
    "#f2c39b",                                          # skin
    "#5fa59a",                                          # copper verdigris (domes)
    "#2aa7b8", "#17707f",                               # glacier lake
    "#e86a9a",                                          # geraniums
]
assert len(ALPINE) == len(set(ALPINE)) == 32

# The Soviet level (tools/soviet.py): an eastern-bloc country in the 1970s
# on a smoggy afternoon - concrete greys, slate and haze, banner red and
# gold, birch and pine greens, a grey-green canal.
SOVIET = [
    "#1b1a1d",                                          # ink
    "#2a3442", "#46586e", "#6f8a98", "#a8c0c8", "#d4dcd8",   # slate to haze; glass
    "#f2efe6", "#d6d1c4", "#b9b4a6",                    # white render, its shade, light concrete
    "#8f8a7e", "#66625a", "#3e3c38",                    # concrete, dark concrete, asphalt
    "#2f4424", "#4a6634", "#6f8c44", "#a3b264",         # pine to dry grass
    "#4a3424", "#75502e", "#a87c4c",                    # wood
    "#e3d6b4", "#c4a874",                               # cream, ochre
    "#c3261f", "#861812",                               # banner red
    "#c4662a",                                          # rust
    "#e6b62e", "#9c7a1c",                               # gold, old gold
    "#2f5fd0",                                          # beacon blue
    "#e2b48e",                                          # skin
    "#4f8a80",                                          # bronze patina
    "#5a7a82", "#34505a",                               # canal
    "#d49c94",                                          # pastel pink render
]
assert len(SOVIET) == len(set(SOVIET)) == 32

# The Medieval level (tools/medieval.py): a storybook summer day - sky
# blues, linen and parchment, stone, meadow greens, timber, straw and
# thatch, heraldic red, gold, blue and purple, a river.
MEDIEVAL = [
    "#1e1a16",                                          # ink
    "#2b4f8c", "#4a7cc0", "#7fb0e0", "#b8d8f0",         # sky
    "#fbf7ea", "#ecdcb0",                               # linen, parchment
    "#c8c0a8", "#a09880", "#6e6658", "#47423a",         # stone
    "#2e5a2a", "#4a7f34", "#78a848", "#a8c860",         # greens
    "#3e2716", "#6a4424", "#9a6a3a",                    # timber
    "#d8b45a", "#a8823a",                               # straw, thatch
    "#b8282a", "#7a1a1e",                               # red
    "#f08030",                                          # flame
    "#f0c840", "#fde890",                               # gold, candle glow
    "#2a4aa0",                                          # heraldic blue
    "#e8b890",                                          # skin
    "#5a8a9a",                                          # slate
    "#3a7ab0", "#24507a",                               # river
    "#6a3a8a",                                          # royal purple
    "#8a6a48",                                          # road dirt
]
assert len(MEDIEVAL) == len(set(MEDIEVAL)) == 32

# The Murica level (tools/murica.py): red, white and blue, big sky, red
# rock, lawns, burger gold, olive drab, neon, the ocean.
MURICA = [
    "#1b1b22",                                          # ink
    "#22224a", "#3c3b6e",                               # navy, flag blue
    "#4a8ad8", "#7ab4ec", "#b8dcf8",                    # sky; glass
    "#ffffff", "#e8e6e0",                               # white
    "#c8c8c8", "#9a9a9a", "#6a6a6a", "#3e3e3e",         # concrete to asphalt
    "#2e7a3a", "#4cae4c", "#8ac85a",                    # lawn, money green
    "#e8c890",                                          # sand, wheat
    "#4a2c18", "#7a4a2a",                               # browns
    "#d86a3a", "#a04a2a",                               # red rock
    "#f2c230", "#c08a20",                               # gold: buns, the yellow line
    "#b22234", "#7a1420",                               # flag red
    "#f08a2a",                                          # orange
    "#5a6a32", "#3c4622",                               # olive drab
    "#f0b890",                                          # skin
    "#ff5aa0", "#3ad0e0",                               # neon
    "#2a6ab0", "#1a3a70",                               # ocean
]
assert len(MURICA) == len(set(MURICA)) == 32

# The Seattle level (tools/seattle.py): a clear summer day in the Pacific
# Northwest, "the mountain is out" - sky and glacier blues, snow, granite,
# deep fir and cedar greens, moss, cedar wood, Pioneer Square brick, the
# Needle's orange halo, the navy and grey-green of Puget Sound.
SEATTLE = [
    "#1a1c22",                                          # ink
    "#24508a", "#3f7cc0", "#79aee0", "#b5d6f0", "#e2f0f8",   # sky: deep blue to haze; glass
    "#ffffff", "#dfe5ea", "#aab4bf",                    # snow / white, its shade, silver
    "#7a8590", "#535c66", "#363c44",                    # granite, slate, asphalt
    "#183a2a", "#24573a", "#3d7a45", "#79a85a",         # fir to moss
    "#3e2a1e", "#6e4a30", "#a8784a",                    # bark, cedar, fresh wood
    "#efe4c8", "#c9b28a",                               # terra cotta cream, driftwood / sand
    "#d02a30", "#8a1e22",                               # signal red
    "#f0862a",                                          # the Needle's orange
    "#f2c640",                                          # yellow
    "#1f2e5a",                                          # navy
    "#eebd96",                                          # skin
    "#2a6f8a", "#164a62",                               # Puget Sound
    "#9a3c2c", "#5e2a22",                               # brick
    "#e07aa0",                                          # rhododendron pink
]
assert len(SEATTLE) == len(set(SEATTLE)) == 32

PALETTES = {"vaporwave": PALETTE, "alpine": ALPINE, "soviet": SOVIET, "medieval": MEDIEVAL, "murica": MURICA, "seattle": SEATTLE}
SET = set(PALETTE)


def check(colours, where, palette=PALETTE):
    """Fail if any of `colours` (a dict's values or any iterable, nested) is
    off `palette`."""
    ok = {c.lower() for c in palette}
    flat = []

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, (tuple, list)):
            for x in v:
                walk(x)
        elif isinstance(v, str) and v.startswith("#"):
            flat.append(v)
    walk(colours)
    bad = sorted({c for c in flat if c.lower() not in ok})
    assert not bad, "%s: colours not in its tools/palette.py palette: %s" % (where, ", ".join(bad))


CODES = "0123456789abcdefghijklmnopqrstuv"   # one char per palette index; "." = clear


def code(colour, palette=PALETTE):
    """A colour's one-char code for js/ grids, or "." for None (clear)."""
    return "." if colour is None else CODES[[c.lower() for c in palette].index(colour.lower())]
