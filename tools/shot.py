r"""Screenshot the notecards page (cards.html) in headless Chrome.

    make shot ARGS="out.png"                                  # the start screen
    make shot ARGS="out.png --js 'document.querySelector(\"#start-go\").click()'"
    make shot ARGS="out.png --js 'EMT_SCENE.fly(); EMT_SCENE.drive()' --size 2560x1440"
    make shot ARGS="out.png --phone"

It opens as on a computer (--size); --phone opens index.html as a phone,
which goes on to the same page. --js runs before the shot, with
D = window.CARDS_DEBUG: use it to start a quiz, or to look at the street
(js/scene.js), e.g. --js 'EMT_SCENE.fly(); EMT_SCENE.arrive()'. Page errors
are printed; the exit code is 1 if there were any.
Write screenshots to the session scratchpad, not the repo.
"""

import argparse
import sys

from playwright.sync_api import sync_playwright

from browser import PHONE
from paths import CARDS_HTML, INDEX_HTML


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--js", help="JavaScript to run before the shot (D = window.CARDS_DEBUG)")
    ap.add_argument("--size", default="1400x900")
    ap.add_argument("--wait", type=int, default=600, help="ms to wait before the shot")
    ap.add_argument("--phone", action="store_true", help="as a phone (its own size)")
    ap.add_argument("--cards", action="store_true", help="on a computer (the default)")
    o = ap.parse_args()
    w, h = map(int, o.size.split("x"))
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(**(PHONE if o.phone else {"viewport": {"width": w, "height": h}}))
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(f"page error: {e}"))
        page.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
        page.goto(INDEX_HTML.as_uri() if o.phone else CARDS_HTML.as_uri())
        page.wait_for_function("window.CARDS_DEBUG && window.EMT_SCENE")
        if o.js:
            page.evaluate("(js) => new Function('D', js)(window.CARDS_DEBUG)", o.js)
        page.wait_for_timeout(o.wait)
        page.screenshot(path=o.out)
        browser.close()
    for e in errors:
        print(e)
    print(f"-> {o.out}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
