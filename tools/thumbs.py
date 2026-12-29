"""The Scenery screen's tiles: a view of each level's own terrain, shot
from the real street (js/scene.js) at midday in clear weather with the
ambulance parked, read back from the canvas at 1x (one pixel an art
pixel) and saved as img/scenery/<level>.png. Run after a change to a
level's art (`make thumbs`); `make check` fails a level without one.

    make thumbs                 every level
    make thumbs ARGS=seattle    one
"""

import base64
import sys

from playwright.sync_api import sync_playwright

from paths import CARDS_HTML, ROOT

OUT = ROOT / "img" / "scenery"
W, H = 176, 104            # art px saved
VIEW = (640, 640)          # css px: under 700 wide, so the art is 2x
# Drawn in software, so a tile is the same on any computer: GRAB halves the 2x
# canvas by sampling right between two pixels, and a GPU may take the other
# one (the far ranges, which move in half art px, come out different).
CHROME_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
# Where each level is shot: the sprite put mid-screen (EMT_SCENE.show),
# the art px to move the frame right of it (+) or left, and (optional)
# the art px to raise it (Seattle: up the Space Needle to its top), and
# (optional) a height to shoot it from the helicopter at (EMT_SCENE.fly(h): the
# camera up - 90 of its 150 for Soviet, so the far ridge's stacks clear the
# trees while the ground still shows - so the far ridge shows over the forest, not behind the
# street's trees; the frame's bottom then sits `up` px above the canvas's),
# and (optional) which one of that sprite along the street to go to (1:
# the first; far sprites are sparse, so Soviet's 8th chimneys stands by a
# cooling tower and a works). Every shot freezes the clock and animation
# frames on a fresh page, so it comes out the same every run.
SPOTS = {
    "seattle": ("public_market", 0),
    "alpine": ("heustadel", 0, 40),
    "soviet": ("chimneys", 60, 0, 90, 8),
    "medieval": ("windmill", 0),
    "murica": ("windpump", 0),
    "vaporwave": ("cactus", 44),
}

GRAB = """([w, h, shift, up, air]) => {
  const c = document.getElementById('scene'), s = c.width / innerWidth * 2;   // device px per art px
  const out = Object.assign(document.createElement('canvas'), { width: w, height: h });
  const g = out.getContext('2d');
  g.imageSmoothingEnabled = false;
  // The country's horizon: the frame's bottom on the far side of the road
  // (GROUND art rows of street and shore under it), centred (plus shift).
  const art = c.width / s, x0 = Math.round(art / 2 - w / 2 + shift), y0 = Math.round(c.height / s - (air ? 0 : 54) - up - h);
  g.drawImage(c, x0 * s, y0 * s, w * s, h * s, 0, 0, w, h);
  return out.toDataURL('image/png');
}"""


def main():
    want = sys.argv[1:] or list(SPOTS)
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True, args=CHROME_ARGS)
        for level in want:
            spot = SPOTS[level]
            name, shift, up, air, nth = spot + (0, False, 1)[len(spot) - 2:]   # defaults for what's left out
            # A fresh page per level, its clock and animation frames frozen,
            # so a shot never depends on another's or on timing.
            page = browser.new_page(viewport={"width": VIEW[0], "height": VIEW[1]})
            page.add_init_script("performance.now = () => 1000; window.requestAnimationFrame = () => 0;")
            page.goto(CARDS_HTML.as_uri())
            page.wait_for_function("window.EMT_SCENE")
            page.evaluate("document.body.classList.add('demo')")    # the street alone
            page.evaluate("""([lv, name, air, nth]) => { EMT_SCENE.setLevel(lv); EMT_SCENE.setHour(12);
              EMT_SCENE.setWeather('clear'); for (let i = 0; i < nth; i++) EMT_SCENE.show(name);
              if (air) EMT_SCENE.fly(air); EMT_SCENE.draw(); }""", [level, name, air, nth])
            page.wait_for_timeout(200)
            url = page.evaluate(GRAB, [W, H, shift, up, air])
            path = OUT / f"{level}.png"
            path.write_bytes(base64.b64decode(url.split(",", 1)[1]))
            print(f"-> {path.relative_to(ROOT)}")
            page.evaluate("localStorage.removeItem('emtguesser.level')")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
