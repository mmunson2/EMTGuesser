# Every dev command. `make help` lists them. The source pages `make page`
# fetches are kept outside the repo, in $(DATA)/pages (see tools/paths.py);
# override with `make page DATA=/elsewhere`.

DATA ?= $(HOME)/Projects/datasets
PY := .venv/bin/python
export ANATOMY_DATA := $(DATA)

.PHONY: help setup check perf shot thumbs icons scenery page clean-venv

help:  ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-16s %s\n", $$1, $$2}'

setup: .venv/.ok  ## Python venv for the tools
.venv/.ok: tools/requirements.txt
	test -x $(PY) || python3 -m venv .venv
	$(PY) -m pip install -q --upgrade pip
	$(PY) -m pip install -q -r tools/requirements.txt
	touch $@

icons: setup  ## Pixel-art buttons and logo -> js/icons.js (art in tools/icons.py)
	$(PY) tools/icons.py

scenery: setup  ## Pixel-art street and ambulance -> js/scenery.js (art in tools/scenery.py)
	$(PY) tools/scenery.py

check: setup  ## Validate the questions and the app in headless Chrome
	$(PY) tools/check.py $(ARGS)

perf: setup  ## Time the scene and notecards hot paths: make perf ARGS=--scene
	$(PY) tools/perf.py $(ARGS)

thumbs: setup  ## The Scenery screen's tiles -> img/scenery/<level>.png (make thumbs ARGS=seattle)
	$(PY) tools/thumbs.py $(ARGS)

shot: setup  ## Screenshot the notecards: make shot ARGS="out.png --phone" (see tools/shot.py)
	$(PY) tools/shot.py $(ARGS)

page: setup  ## A cited page as text, grepped: make page ARGS="-q <question id> <regex>"
	$(PY) tools/page.py $(ARGS)

clean-venv:  ## Delete .venv
	rm -rf .venv
