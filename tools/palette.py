# -*- coding: utf-8 -*-
"""The game's one art palette: 32 colours, shared by every sprite, icon,
tile and canvas fill (tools/icons.py, tools/scenery.py, js/scene.js and the pixel
editor in js/devart.js). 32 is the usual size for a pixel-art palette.

Ramps, dark to light. New art maps its colours onto these; `check()` fails
the build on anything else. 80s vaporwave: a permanent neon dusk.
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

SET = set(PALETTE)


def check(colours, where):
    """Fail if any of `colours` (a dict's values or any iterable) is off-palette."""
    vals = colours.values() if hasattr(colours, "values") else colours
    flat = []
    for v in vals:
        flat.extend(v if isinstance(v, (tuple, list)) else [v])
    bad = sorted({c for c in flat if c.lower() not in SET})
    assert not bad, "%s: colours not in tools/palette.py: %s" % (where, ", ".join(bad))


CODES = "0123456789abcdefghijklmnopqrstuv"   # one char per palette index; "." = clear


def code(colour):
    """A colour's one-char code for js/ grids, or "." for None (clear)."""
    return "." if colour is None else CODES[PALETTE.index(colour.lower())]
