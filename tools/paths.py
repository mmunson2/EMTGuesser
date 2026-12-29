"""Where things are, for the tools. The Makefile has the same DATA."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("ANATOMY_DATA", Path.home() / "Projects" / "datasets"))
# Source pages fetched by tools/page.py, as text.
PAGES = DATA / "pages"
INDEX_HTML = ROOT / "index.html"
CARDS_HTML = ROOT / "cards.html"
