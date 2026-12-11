"""Time the pages' hot paths in headless Chrome, to find and prove speedups.

    make perf                 # everything
    make perf ARGS="--scene"  # one section: --scene, --cards, --viewer
    make perf ARGS="--pixels <scratchpad>/scene.json"   # scene pixels: save, then compare
    make perf ARGS="--profile \"EMT_SCENE.setLevel('seattle'); EMT_SCENE.setWeather('stormy')\""

Scene: ms per draw() of the notecards' street (js/scene.js) cruising in
the country, in a city, at a rescue and in the air, after a
long drive (the street dealt far, as after an hour of play). Cards: the
start screen, a deck and Browse over a full results history
(js/stats.js). Viewer: load time to a usable body, and how many frames
it renders while nothing moves. Headless Chrome draws in software, so
compare runs with each other, not with a real browser.

--pixels draws the scene in fixed states (clock and dice frozen) and saves
a hash of each; run it again after a change to the drawing, and it lists
the states whose pixels differ, to prove a speedup changed nothing seen.

--profile runs the setup JS, then samples draw() at 2x and lists the
functions by self time (in software, the raster shows as getImageData).
"""

import argparse
import sys

from playwright.sync_api import sync_playwright

from browser import app
from paths import CARDS_HTML

TIME = r"""([fn, n]) => {
  const f = new Function(fn);
  f();                                    // warm up
  const t0 = performance.now();
  for (let i = 0; i < n; i++) f();
  return (performance.now() - t0) / n;
}"""


# A draw, then a one-pixel read so the canvases are really painted (Chrome
# defers a 2D canvas's drawing until something needs the pixels).
DRAW = ("EMT_SCENE.draw(); document.querySelectorAll('canvas.scene')"
        ".forEach((c) => c.getContext('2d').getImageData(0, 0, 1, 1))")


def timed(page, label, fn, n=40):
    ms = page.evaluate(TIME, [fn, n])
    print(f"  {label:<44} {ms:8.2f} ms")
    return ms


def scene(browser, dpr):
    print(f"scene (1400x900 at {dpr}x, draw() per call):")
    page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=dpr)
    page.goto(CARDS_HTML.as_uri())
    page.wait_for_function("window.EMT_SCENE")
    timed(page, "cruising at the start", DRAW)
    page.evaluate("EMT_SCENE.show('hospital')")
    timed(page, "in a city (hospital)", DRAW)
    # A long session: many trips, the street dealt far ahead.
    page.evaluate("for (let i = 0; i < 300; i++) { EMT_SCENE.drive(); EMT_SCENE.arrive(); }")
    print(f"  (after 300 stops: pos {page.evaluate('EMT_SCENE.pos')} art px)")
    timed(page, "at a rescue, far along", DRAW)
    page.evaluate("EMT_SCENE.show('hospital')")
    timed(page, "in a city, far along", DRAW)
    page.evaluate("EMT_SCENE.fly()")
    timed(page, "in the air", DRAW)
    fps = page.evaluate("""() => new Promise((done) => {
      let n = 0; const t0 = performance.now();
      (function f() { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(f); else done(n / 2); })();
    })""")
    print(f"  {'animation frames a second, cruising':<44} {fps:8.1f}")
    # Seattle at night: the recoloured phase and the headlamps' beam. Many
    # frames in a row, so a cost that builds up frame on frame shows.
    page.evaluate("EMT_SCENE.setLevel('seattle'); EMT_SCENE.setHour(22); EMT_SCENE.show('hospital')")
    timed(page, "seattle at night (headlamps)", DRAW)
    timed(page, "seattle at night, 400 frames on", DRAW, n=400)
    page.evaluate("EMT_SCENE.setHour(12); EMT_SCENE.setWeather('stormy')")
    timed(page, "seattle in a storm (rain drawn live)", DRAW)
    timed(page, "  its rain alone (every frame while it rains)",
          "EMT_SCENE.drawRain(); document.getElementById('scene-rain').getContext('2d').getImageData(0, 0, 1, 1)", 200)
    # A change of weather builds that scene's canvases (then kept): a
    # stall of a frame or two the first time, nothing the next.
    page.evaluate("EMT_SCENE.setWeather('clear')")
    timed(page, "a change of weather, storm and back", DRAW.replace("EMT_SCENE.draw()", "EMT_SCENE.setWeather('stormy'); EMT_SCENE.setWeather('clear')"), 10)
    # Alpine: night, and a blizzard (the most flakes drawn live).
    page.evaluate("EMT_SCENE.setLevel('alpine'); EMT_SCENE.setHour(22); EMT_SCENE.setWeather('clear'); EMT_SCENE.show('hospital')")
    timed(page, "alpine at night (headlamps)", DRAW)
    page.evaluate("EMT_SCENE.setHour(12); EMT_SCENE.setWeather('blizzard')")
    timed(page, "alpine in a blizzard (snow drawn live)", DRAW)
    timed(page, "  its snow alone (every frame while it snows)",
          "EMT_SCENE.drawRain(); document.getElementById('scene-rain').getContext('2d').getImageData(0, 0, 1, 1)", 200)
    page.evaluate("EMT_SCENE.setWeather(null); EMT_SCENE.setHour(null); EMT_SCENE.setLevel('vaporwave')")
    page.close()


def cards(browser):
    print("cards (with a result for every question):")
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    page.goto(CARDS_HTML.as_uri())
    page.wait_for_function("window.CARDS_DEBUG")
    page.evaluate("""() => {
      const all = {};
      CARDS_DEBUG.pool.forEach((q, i) => { all[q.id] = [1, 0, 0.5, 1, i % 2]; });
      localStorage.setItem('emtguesser.stats', JSON.stringify(all));
      localStorage.setItem('emtguesser.focused', JSON.stringify(CARDS_DEBUG.pool.slice(0, 200).map((q) => q.id)));
    }""")
    choose = "document.querySelector('input[name=which][value=%s]').click()"
    timed(page, "start screen: Vocab, then Coursework", choose % "vocab" + ";" + choose % "coursework", 10)
    timed(page, "start screen: Focused, then Coursework", choose % "focused" + ";" + choose % "coursework", 10)
    timed(page, "deck of 10 from Vocab", "CARDS_DEBUG.buildDeck(CARDS_DEBUG.pool.slice(0, 533), 10)", 10)
    page.evaluate(choose % "vocab")
    timed(page, "Browse Vocab", "document.getElementById('start-browse').click();"
          "document.getElementById('browse-back').click()", 5)
    page.evaluate("localStorage.clear()")
    page.close()


def viewer(page):
    print("viewer:")
    page.reload()
    t0 = page.evaluate("performance.now()")
    page.wait_for_function("window.ANATOMY_DEBUG", timeout=60000)
    load = page.evaluate("performance.now()")
    print(f"  {'load to a usable body':<44} {load:8.0f} ms (scripts {load - t0:.0f} after reload)")
    frames = page.evaluate("""() => new Promise((done) => {
      const D = window.ANATOMY_DEBUG, r = D.renderer, render = r.render.bind(r);
      let n = 0; r.render = (...a) => { n++; render(...a); };
      setTimeout(() => { r.render = render; done(n); }, 2000);
    })""")
    print(f"  {'renders in 2 s with nothing moving':<44} {frames:8d}")
    # ... but every change must still show: a camera moved by code, a part
    # highlighted, the camera put back with nothing else changing.
    shown = page.evaluate("""async () => {
      const D = window.ANATOMY_DEBUG, r = D.renderer, render = r.render.bind(r);
      let n = 0; r.render = (...a) => { n++; render(...a); };
      const frame = () => new Promise((done) => setTimeout(done, 400));
      const counts = [];
      for (const step of [() => D.showPart('liver'), () => D.showPart(null),
        () => { D.camera.position.x += 0.5; D.controls.update(); }, () => D.showPart(null)]) {
        n = 0; step(); await frame(); counts.push(n);
      }
      r.render = render;
      return counts;
    }""")
    print(f"  {'renders after each change (none may be 0)':<44} {shown}")


FROZEN = """(() => {
  let h = 12345;
  Math.random = () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
  performance.now = () => 1000;
  window.requestAnimationFrame = () => 0;
})()"""
STATES = {
    "start": "",
    "city": "EMT_SCENE.show('hospital')",
    "tower": "EMT_SCENE.show('tower')",
    "rescue": "for (let i = 0; i < 7; i++) { EMT_SCENE.drive(); EMT_SCENE.arrive(); } EMT_SCENE.rescueAt(2.5)",
    "react": "EMT_SCENE.react('right'); EMT_SCENE.reactAt(0.4)",
    "air": "EMT_SCENE.fly(); EMT_SCENE.drive()",
    "landed": "EMT_SCENE.arrive(); EMT_SCENE.rescueAt(3)",
    "far": "for (let i = 0; i < 60; i++) { EMT_SCENE.drive(); EMT_SCENE.arrive(); } EMT_SCENE.rescueAt(1)",
    # Seattle's light and weather (the clock pinned).
    "seattle day": "EMT_SCENE.setLevel('seattle'); EMT_SCENE.setHour(12); EMT_SCENE.setWeather('clear'); EMT_SCENE.show('hospital')",
    "seattle golden": "EMT_SCENE.setHour(19.6)",
    "seattle night": "EMT_SCENE.setHour(23)",
    "seattle rain night": "EMT_SCENE.setWeather('rainy')",
    "seattle cloudy": "EMT_SCENE.setHour(12); EMT_SCENE.setWeather('cloudy')",
    "seattle storm": "EMT_SCENE.setWeather('stormy'); EMT_SCENE.draw(); EMT_SCENE.draw()",
    "seattle storm air": "EMT_SCENE.fly(); EMT_SCENE.drive(); EMT_SCENE.draw()",
    # Alpine's, likewise.
    "alpine day": "EMT_SCENE.setLevel('alpine'); EMT_SCENE.setHour(12); EMT_SCENE.setWeather('clear'); EMT_SCENE.show('hospital')",
    "alpine golden": "EMT_SCENE.setHour(19.6)",
    "alpine night": "EMT_SCENE.setHour(23)",
    "alpine snow night": "EMT_SCENE.setWeather('snowy')",
    "alpine cloudy": "EMT_SCENE.setHour(12); EMT_SCENE.setWeather('cloudy')",
    "alpine blizzard": "EMT_SCENE.setWeather('blizzard'); EMT_SCENE.draw(); EMT_SCENE.draw()",
}


def pixels(browser, out):
    import hashlib
    import json
    from pathlib import Path
    got = {}
    for dpr in (1, 2):
        for size in ((1400, 900), (600, 800)):
            page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=dpr)
            page.add_init_script(FROZEN)
            page.goto(CARDS_HTML.as_uri())
            page.wait_for_function("window.EMT_SCENE")
            for name, js in STATES.items():
                url = page.evaluate("(js) => { new Function(js)(); EMT_SCENE.draw(); return [...document"
                                    ".querySelectorAll('canvas.scene')].filter((c) => c.style.display !== 'none')"
                                    ".map((c) => c.toDataURL()).join(); }", js)
                got[f"{name} {size[0]}x{size[1]}@{dpr}"] = hashlib.sha1(url.encode()).hexdigest()
            page.close()
    path = Path(out)
    if path.exists():
        was = json.loads(path.read_text())
        diff = [k for k in got if was.get(k) != got[k]]
        print(f"pixels: {len(got) - len(diff)} of {len(got)} states the same" + (": differ " + ", ".join(diff) if diff else ""))
        return 1 if diff else 0
    path.write_text(json.dumps(got, indent=1))
    print(f"pixels: {len(got)} states saved to {out}")
    return 0


def profile(browser, setup, n=300):
    """The draw()'s hot spots in a state (JS run before timing), by self time."""
    from collections import Counter
    page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
    page.goto(CARDS_HTML.as_uri())
    page.wait_for_function("window.EMT_SCENE")
    page.evaluate("(js) => new Function(js)()", setup)
    cdp = page.context.new_cdp_session(page)
    cdp.send("Profiler.enable")
    cdp.send("Profiler.setSamplingInterval", {"interval": 100})
    cdp.send("Profiler.start")
    timed(page, f"draw() in: {setup[:60]}", DRAW, n)
    prof = cdp.send("Profiler.stop")["profile"]
    nodes = {nd["id"]: nd for nd in prof["nodes"]}
    hits = Counter(prof["samples"])
    self_t = Counter()
    for nid, k in hits.items():
        cf = nodes[nid]["callFrame"]
        self_t[f"{cf['functionName'] or '(anon)'}:{cf['lineNumber'] + 1}"] += k
    total = sum(hits.values())
    for name, k in self_t.most_common(18):
        print(f"    {100 * k / total:5.1f}%  {name}")
    page.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for s in ("scene", "cards", "viewer"):
        ap.add_argument("--" + s, action="store_true")
    ap.add_argument("--pixels", metavar="FILE")
    ap.add_argument("--profile", metavar="JS", help="profile draw() at 2x after this setup JS")
    o = ap.parse_args()
    if o.profile:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--disable-gpu"])
            return profile(browser, o.profile)
    if o.pixels:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--disable-gpu"])
            return pixels(browser, o.pixels)
    every = not (o.scene or o.cards or o.viewer)
    # The scene and cards in a browser of their own, without the viewer
    # rendering beside them; the 2D canvas in software, so a draw's time
    # includes painting it.
    if every or o.scene or o.cards:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--disable-gpu"])
            if every or o.scene:
                scene(browser, 1)
                scene(browser, 2)
            if every or o.cards:
                cards(browser)
            browser.close()
    if every or o.viewer:
        with app(800, 600) as page:
            viewer(page)
            for e in page.errors:
                print(e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
