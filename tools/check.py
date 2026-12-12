"""Check the questions, the names and the model against each other, in the
real page (headless Chrome).

    make check                # errors and warnings; exits 1 on any error
    make check ARGS=--gaps    # also list parts without aliases

Errors: page or console errors on any page; a question whose answer, `also`, `show` or
`focus` names no part or system; a text question whose own answer fails
its keys, or whose `tests` don't pass or fail as listed; or whose `source` or `topic` doesn't exist;
duplicate question ids; a target part with no `part.<id>` name; an i18n key
the page uses but en.js lacks; two parts sharing a typed name or alias (the
typed answer would be ambiguous); for every scenery level (EMT_SCENE.levels):
off-palette pixels (the street and the rain canvas), a lamp, tree or parked
car in front of a `grand` building, a missing `level.<id>` name, and more.
Warnings: i18n part/alias keys for parts that don't exist.
"""

import re
import sys

from browser import PHONE, app
from paths import INDEX_HTML, ROOT

# Overlay names js/viewer.js knows (its `overlays`).
OVERLAYS = ["quadrants"]

CHECKS = r"""(OVERLAYS) => {
  const D = window.ANATOMY_DEBUG, errors = [], warnings = [], info = [];
  const parts = BODY_DATA.parts;
  const targets = [...new Set(parts.filter((p) => p.kind === 'target').map((p) => p.id))];
  const systems = new Set(parts.map((p) => p.system));
  const bodiesOf = (id) => [...new Set(parts.filter((p) => p.id === id).map((p) => p.sex ?? 'both'))];
  // Groups (BODY_DATA.groups) answer questions like parts, and have names.
  const groups = Object.keys(BODY_DATA.groups);
  const exists = (id) => targets.includes(id) || groups.includes(id);
  const named = [...targets, ...groups];

  // Text questions: keys well formed, the model answer passes its own
  // grader, and the optional `tests` pass or fail as they say.
  function checkText(q, where) {
    if (typeof q.answer !== 'string') errors.push(`${where}: text answer must be the model answer`);
    if (!Array.isArray(q.keys) || !q.keys.length || q.keys.some((k) => !Array.isArray(k) || !k.length
        || k.some((w) => typeof w !== 'string' || !D.GRADE.tokens(w).length)))
      { errors.push(`${where}: keys must be non-empty lists of words`); return; }
    if (q.need && q.need > q.keys.length) errors.push(`${where}: need ${q.need} > ${q.keys.length} keys`);
    if (q.show && !exists(q.show)) errors.push(`${where}: no target part "${q.show}" to show`);
    if (typeof q.answer === 'string' && !D.GRADE.grade(q, q.answer).right)
      errors.push(`${where}: its own answer doesn't pass: ${JSON.stringify(D.GRADE.grade(q, q.answer))}`);
    for (const text of q.tests?.pass ?? [])
      if (!D.GRADE.grade(q, text).right) errors.push(`${where}: test should pass: "${text}"`);
    for (const text of q.tests?.fail ?? [])
      if (D.GRADE.grade(q, text).right) errors.push(`${where}: test should fail: "${text}"`);
  }

  // The grader's closed compounds: a key word heads one ("heartbeat"), but
  // not a mere suffix ("pulseless"), a word part ("hypothermia"), a short
  // tail ("artery") or a forbidden word.
  [[['heart'], 'heartbeat', true], [['back'], 'backbone', true], [['art'], 'artery', false],
   [['child'], 'children', false], [['hypo'], 'hypothermia', false], [['pulse'], 'pulseless', false]]
    .forEach(([key, text, want]) => {
      if (D.GRADE.grade({ keys: [key] }, text).right !== want) errors.push(`grade: "${key}" in "${text}" should be ${want}`);
    });
  if (D.GRADE.grade({ keys: [['absent']], forbid: ['pulse'] }, 'absent, pulseless').forbidden.length)
    errors.push('grade: forbidding "pulse" also forbids "pulseless"');

  // Questions.
  const seen = new Map();
  for (const cat of CATEGORIES) {
    for (const q of cat.questions) {
      const where = `${cat.id}/${q.id}`;
      if (seen.has(q.id)) errors.push(`${where}: id also used in ${seen.get(q.id)}`);
      seen.set(q.id, cat.id);
      if (q.type === 'text') {
        checkText(q, where);
      } else {
        const answers = q.answers ?? [q.answer];
        for (const id of [...answers, ...(q.also ?? [])])
          if (!exists(id)) errors.push(`${where}: no target part "${id}"`);
      }
      if (q.answer && q.answers) errors.push(`${where}: has both answer and answers`);
      for (const s of [].concat(q.focus ?? []))
        if (!systems.has(s)) errors.push(`${where}: focus "${s}" is not a system`);
      if (q.overlay && !OVERLAYS.includes(q.overlay)) errors.push(`${where}: unknown overlay "${q.overlay}"`);
      if (q.impact && !D.IMPACTS[q.impact]) errors.push(`${where}: unknown impact site "${q.impact}"`);
      if (!SOURCES[q.source]) errors.push(`${where}: unknown source "${q.source}"`);
      if (['coursework', 'vocab'].includes(cat.id) !== (q.source === 'aaos'))
        errors.push(`${where}: Coursework and Vocab questions, and only they, cite the course textbook (aaos)`);
      if (!I18N['quiz.topic.' + q.topic]) errors.push(`${where}: no quiz.topic.${q.topic} in en.js`);
      if (!q.prompt || (!q.explain && q.type !== 'text')) errors.push(`${where}: missing prompt or explain`);
      if (q.type && !['text', 'name'].includes(q.type)) errors.push(`${where}: unknown type "${q.type}"`);
      if (q.url && !/^https:\/\//.test(q.url)) warnings.push(`${where}: url isn't https: ${q.url}`);
    }
  }

  // Names and aliases.
  for (const id of named) if (!I18N['part.' + id]) errors.push(`part "${id}" has no part.${id} in en.js`);
  for (const key of Object.keys(I18N)) {
    const m = key.match(/^(part|alias)\.(.+)$/);
    if (m && !exists(m[2]) && !parts.some((p) => p.id === m[2])) warnings.push(`en.js: ${key} names no part`);
  }
  const owner = new Map();
  for (const id of named) {
    const names = [I18N['part.' + id] ?? id, ...(I18N['alias.' + id]?.split('|') ?? [])];
    for (const name of names) {
      const key = D.nameKey(name);
      if (owner.has(key) && owner.get(key).id !== id)
        errors.push(`"${name}" (${id}) and "${owner.get(key).name}" (${owner.get(key).id}) type the same`);
      owner.set(key, { id, name });
    }
  }

  // Keys the page builds from data.
  const need = [
    ...[...systems].filter((s) => s !== 'integumentary').map((s) => 'system.' + s),
    ...CATEGORIES.flatMap((c) => ['category.' + c.id, 'category.' + c.id + '.tip']),
    ...named.map(D.namePromptKey),
  ];
  for (const key of new Set(need)) if (!(key in I18N)) errors.push(`no ${key} in en.js`);
  for (const id of D.MANY) if (!exists(id)) warnings.push(`MANY in viewer.js names no part "${id}"`);

  // Coverage, for --gaps.
  const noAlias = named.filter((id) => !I18N['alias.' + id]);
  info.push(`${noAlias.length} parts without aliases: ${noAlias.join(', ')}`);
  const oneBody = targets.filter((id) => !bodiesOf(id).includes('both') && bodiesOf(id).length === 1);
  info.push(`one body only: ${oneBody.map((id) => id + ' (' + bodiesOf(id)[0] + ')').join(', ')}`);
  const counts = CATEGORIES.map((c) => `${c.id} ${c.questions.length}`).join(', ');
  const summary = `${targets.length} target parts, ${parts.length} meshes; clues: ${counts}`;
  return { errors, warnings, info, summary };
}"""


def static_keys():
    """i18n keys named literally in the pages and their scripts."""
    html = "".join((ROOT / name).read_text() for name in ("index.html", "cards.html", "test.html"))
    js = "".join((ROOT / "js" / name).read_text() for name in ("viewer.js", "cards.js", "test.js", "devart.js", "reward.js"))
    keys = set(re.findall(r'data-t(?:-[a-z-]+)?="([^"]+)"', html))
    keys |= set(re.findall(r"\bt\('([^'{}+]+)'[,)]", js))
    return keys


def watch(page, tag, problems):
    """Page errors and console errors (a script or file that failed to
    load, too) on `page` go into problems, labelled with tag."""
    page.on("pageerror", lambda e: problems.append(f"{tag}: page error: {e}"))
    page.on("console", lambda m: m.type == "error" and problems.append(f"{tag}: console: {m.text}"))


def choose(page, name, value):
    page.click(f'input[name={name}][value="{value}"] + span')


def play(page):
    """Smoke test through the UI: a few quiz questions in every category
    and body. Page errors land in page.errors; returns problems the UI
    shows."""
    problems = []
    # Stop drawing: Playwright waits for animation frames before each click,
    # and every frame is a slow software render.
    page.evaluate("ANATOMY_DEBUG.renderer.setAnimationLoop(null)")
    cats = page.evaluate("CATEGORIES.map((c) => c.id)")
    for body in ("male", "female"):
        for cat in cats:
            choose(page, "body", body)
            choose(page, "category", cat)
            page.click("#start-go")
            for _ in range(2 if cat != "entrance" else 6):
                prompt = page.inner_text("#quiz-prompt")
                page.click("#quiz-reveal")
                if not prompt or not page.inner_text("#quiz-verdict"):
                    problems.append(f"{body}/{cat}: empty prompt or verdict")
                page.click("#quiz-next")
            page.click("#quiz-quit")
            page.click("#new-quiz")
    problems += play_focused(page)
    problems += play_text(page)
    return problems


def play_focused(page):
    """Focus one question, then the Focused category must ask just it;
    a list saved under AnatomyGuesser's old key must still be read."""
    problems = []
    page.evaluate("localStorage.removeItem('emtguesser.focused');"
                  "localStorage.setItem('anatomyguesser.focused', '[\"old\"]')")
    if not page.evaluate("FOCUS.has('old')"):
        problems.append("focus: the old anatomyguesser.focused list isn't read")
    page.evaluate("localStorage.removeItem('anatomyguesser.focused')")
    choose(page, "category", "entrance")
    page.click("#start-go")
    prompt = page.inner_text("#quiz-prompt")
    page.click("#quiz-focus")
    if page.get_attribute("#quiz-focus", "aria-pressed") != "true":
        problems.append("focus: button didn't toggle on")
    page.click("#quiz-quit")
    page.click("#new-quiz")
    choose(page, "category", "focused")
    page.click("#start-go")
    if page.inner_text("#quiz-prompt") != prompt or page.text_content("#quiz-progress") != "Question 1 of 1":
        problems.append(f"focus: Focused asked {page.inner_text('#quiz-prompt')!r}, not {prompt!r}")
    page.click("#quiz-focus")
    page.click("#quiz-quit")
    page.click("#new-quiz")
    if not page.is_disabled("#start-go"):
        problems.append("focus: Focused can start with nothing focused")
    choose(page, "category", "entrance")
    return problems


def play_text(page):
    """An Entrance Exam text question answered with its own model answer
    (right), then with nonsense (wrong, then overruled), then a click or
    name question, which must not show the text question's keywords."""
    problems = []
    choose(page, "category", "entrance")
    choose(page, "count", 0)
    page.click("#start-go")
    tried, after_text = 0, False
    while tried < 2 or not after_text:
        kind = page.evaluate("ANATOMY_DEBUG.question().type")
        if kind == "text":
            answer = page.evaluate("ANATOMY_DEBUG.question().answer") if tried == 0 else "zzz"
            page.fill("#quiz-guess", answer)
            page.press("#quiz-guess", "Enter")
            verdict = page.inner_text("#quiz-verdict")
            if tried == 0 and "Correct" not in verdict:
                problems.append(f"entrance: model answer graded {verdict!r}")
            if tried == 1:
                page.click("#quiz-override")
                if "right" not in page.inner_text("#quiz-verdict"):
                    problems.append("entrance: I was right didn't change the verdict")
            tried += 1
        else:
            page.click("#quiz-reveal")
            if tried and (page.is_visible("#quiz-keys") or page.is_visible("#quiz-answer")):
                problems.append(f"entrance: a {kind or 'click'} question shows a text question's keywords")
            after_text = after_text or tried > 0
        if page.is_hidden("#quiz-next"):
            problems.append("entrance: no Next button")
            break
        if page.inner_text("#quiz-next") == "Finish":
            break
        page.click("#quiz-next")
    page.click("#quiz-quit")
    page.click("#new-quiz")
    return problems


def play_cards(browser):
    """index.html on a phone: it must go to the notecards (cards.html)
    without fetching the 3D body, which offer only typed questions that
    need no highlighted part, and play through a short quiz."""
    problems = []
    context = browser.new_context(**PHONE)
    page = context.new_page()
    fetched = []
    page.on("request", lambda r: fetched.append(r.url))
    watch(page, "cards", problems)
    page.goto(INDEX_HTML.as_uri())
    page.wait_for_url("**/cards.html")
    page.wait_for_function("window.CARDS_DEBUG")
    heavy = [u for u in fetched if u.endswith(("bodydata.js", "three.min.js", "viewer.js"))]
    if heavy:
        problems.append(f"cards: a phone still fetched {heavy}")
    bad = page.evaluate("CARDS_DEBUG.pool.filter((q) => q.type !== 'text' || q.show).map((q) => q.id)")
    if bad or not page.evaluate("CARDS_DEBUG.pool.length"):
        problems.append(f"cards: pool empty or holds questions that need the body: {bad}")
    page.click("#start-go")
    # Second question: one of two prefixes, for half a point.
    # (The deck may hold it already: swap that copy for a card not in the deck.)
    page.evaluate("""() => {
      const deck = CARDS_DEBUG.deck(), pool = CARDS_DEBUG.pool, card = pool.find((q) => q.id === 'cw-pos-around');
      deck.forEach((q, i) => { if (q === card) deck[i] = pool.find((p) => p !== card && !deck.includes(p)); });
      deck.splice(-1, 1, card);
    }""")
    for i in range(10):
        if i == 0:
            page.fill("#quiz-guess", page.evaluate("CARDS_DEBUG.question().answer"))
            page.press("#quiz-guess", "Enter")
            if "Correct" not in page.inner_text("#quiz-verdict"):
                problems.append(f"cards: model answer graded {page.inner_text('#quiz-verdict')!r}")
        elif i == 1:
            page.fill("#quiz-guess", "circum")
            page.press("#quiz-guess", "Enter")
            if "0.5 point" not in page.inner_text("#quiz-verdict"):
                problems.append(f"cards: one of two prefixes graded {page.inner_text('#quiz-verdict')!r}")
        else:
            page.click("#quiz-reveal")
            if page.is_visible("#quiz-keys"):
                problems.append("cards: a revealed answer still shows the last answer's keywords")
        if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
            problems.append("cards: the page scrolls sideways on a phone")
        page.click("#quiz-next")
    if "1.5 of 10" not in page.inner_text("#done-score"):
        problems.append(f"cards: done screen says {page.inner_text('#done-score')!r}")
    if "Quiz finished" not in page.inner_text("#done-reward") or not page.is_visible("#done-reward .xp-track"):
        problems.append("cards: the done screen has no rewards panel and XP bar")
    # Coursework: only its own questions; Focused is off with nothing focused.
    page.click("#done-again")
    page.evaluate("document.querySelector('input[name=which][value=focused]').click()")
    if not page.is_visible("#start-empty") or page.is_visible("#start-go"):
        problems.append("cards: Focused with nothing focused should show the empty hint and hide Start")
    page.evaluate("document.querySelector('input[name=which][value=coursework]').click()")
    # Browse: the whole chosen set, a filter, and a star that adds to Focused.
    page.click("#start-browse")
    shown = page.locator(".browse-item").count()
    if shown != page.evaluate("CARDS_DEBUG.chosen().length"):
        problems.append(f"cards: Browse lists {shown} cards, not the whole chosen set")
    page.fill("#browse-filter", "prefixes around")
    hits = page.evaluate("[...document.querySelectorAll('.browse-item:not([hidden])')].map((li) => li.dataset.id)")
    if "cw-pos-around" not in hits or len(hits) > 5:
        problems.append(f"cards: Browse filter 'prefixes around' shows {hits}")
    page.click('.browse-item[data-id="cw-pos-around"] .quiz-focus')
    if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
        problems.append("cards: Browse scrolls sideways on a phone")
    # The quiz above answered cw-pos-around for half a point.
    tally = page.inner_text('.browse-item[data-id="cw-pos-around"] .browse-history')
    if "0.5 of 1" not in tally or page.locator('.browse-item[data-id="cw-pos-around"] .dot.partial').count() != 1:
        problems.append(f"cards: Browse history for cw-pos-around says {tally!r}")
    page.click("#browse-back")
    if "(1)" not in page.inner_text('input[name=which][value="focused"] + span'):
        problems.append("cards: a card starred in Browse isn't in Focused")
    page.evaluate("localStorage.clear()")
    # Deck order: unseen first, with missed ones mixed in.
    order = page.evaluate("""() => {
      const pool = CARDS_DEBUG.pool.slice(0, 40);
      pool.slice(0, 20).forEach((q) => STATS.record(q.id, 1));
      pool.slice(20, 30).forEach((q) => STATS.record(q.id, 0));
      const deck = CARDS_DEBUG.buildDeck(pool, 10);
      const kind = (q) => pool.indexOf(q) < 20 ? 'right' : pool.indexOf(q) < 30 ? 'missed' : 'unseen';
      const n = (k) => deck.filter((q) => kind(q) === k).length;
      const all = CARDS_DEBUG.buildDeck(pool.slice(0, 30), 15);
      localStorage.clear();
      return [n('unseen'), n('missed'), n('right'), all.filter((q) => kind(q) === 'missed').length];
    }""")
    if order != [7, 3, 0, 10]:
        problems.append(f"cards: deck of 10 drew unseen/missed/right {order[:3]}, not [7, 3, 0]; "
                        f"with no unseen it took {order[3]} of 10 missed")
    page.click('input[name=which][value="coursework"] + span')
    missing = page.evaluate("[...new Set(COURSE_QUESTIONS.map((q) => q.topic))].filter((c) => !COURSE_CHAPTERS[c])")
    if missing:
        problems.append(f"cards: Coursework topics without a chapter in COURSE_CHAPTERS: {missing}")
    # Mastery: cw-pos-around (terminology) was answered for half a point earlier
    # but localStorage was cleared since; record a result and re-render.
    badge = page.evaluate("""() => {
      const qs = COURSE_QUESTIONS.filter((q) => q.topic === 'ems');
      qs.forEach((q) => STATS.record(q.id, 1));
      STATS.record(qs[0].id, 0);
      document.querySelector('input[name=which][value=coursework]').dispatchEvent(new Event('change', { bubbles: true }));
      const b = document.querySelector('input[name=chapter][value=ems] + span .mastery');
      return [b.className, b.textContent, qs.length];
    }""")
    want = f"{round(100 * (badge[2] - 1) / badge[2])}%"
    if badge[1] != want or "high" not in badge[0]:
        problems.append(f"cards: Ch. 1 mastery badge {badge[:2]}, not {want} green")
    page.evaluate("localStorage.clear()")
    page.click('input[name=chapter][value="wellness"] + span')
    page.click("#start-go")
    q = page.evaluate("CARDS_DEBUG.question()")
    if not page.evaluate("COURSE_QUESTIONS.includes(CARDS_DEBUG.question())") or q["topic"] != "wellness":
        problems.append(f"cards: Coursework chapter 2 asked {q['id']}")
    # Entrance Exam as a practice test: Start opens test.html.
    page.click("#quiz-quit")
    page.click('input[name=which][value="entrance"] + span')
    page.click('input[name=mode][value="test"] + span')
    if page.is_visible("#start-browse"):
        problems.append("cards: practice test mode still offers Browse")
    page.click("#start-go")
    page.wait_for_url("**/test.html")
    context.close()
    return problems


TEST_CHECKS = r"""() => {
  const errors = [], seen = new Map();
  for (const test of PRACTICE_TESTS) {
    test.items.forEach((item, i) => {
      const where = `tests/${test.id} #${i + 1}`;
      if (!TEST_DEBUG.bank[item.from]) errors.push(`${where}: no Entrance Exam question "${item.from}"`);
      if (seen.has(item.from)) errors.push(`${where}: "${item.from}" is also tested in ${seen.get(item.from)}`);
      seen.set(item.from, where);
      const close = item.close ?? [], wrong = item.wrong ?? [];
      const choices = [item.correct, ...close, ...wrong];
      if (!item.prompt || choices.some((c) => typeof c !== 'string' || !c.trim()))
        errors.push(`${where}: needs a prompt and non-empty choices`);
      if (close.length < 1 || close.length > 2 || wrong.length < 1 || wrong.length > 2 || choices.length !== 4)
        errors.push(`${where}: needs 1 correct, 1-2 close and 1-2 wrong choices, 4 in all`);
      if (new Set(choices).size !== choices.length) errors.push(`${where}: repeated choice`);
    });
  }
  return errors;
}"""


def play_desktop_cards(browser):
    """cards.html on a computer: it asks the `show` questions too, opens the
    body beside a card about a highlighted part, highlights that part in the
    embedded viewer, and closes the body again on the next plain question."""
    problems = []
    page = browser.new_page(viewport={"width": 1200, "height": 800})
    watch(page, "desktop cards", problems)
    page.goto((ROOT / "cards.html").as_uri())
    page.wait_for_function("window.CARDS_DEBUG")
    if not page.evaluate("CARDS_DEBUG.pool.some((q) => q.show)"):
        problems.append("desktop cards: no questions about a highlighted part")
    if page.is_visible("#cards-body"):
        problems.append("desktop cards: the body shows before it's needed")
    page.click("#start-go")
    # Put a `show` question next, then a plain one after it.
    page.evaluate("""() => {
      const pool = CARDS_DEBUG.pool;
      CARDS_DEBUG.deck().push(pool.find((q) => !q.show), pool.find((q) => q.show));
    }""")
    page.click("#quiz-reveal")
    page.click("#quiz-next")
    show = page.evaluate("CARDS_DEBUG.question().show")
    if not page.is_visible("#cards-body"):
        problems.append("desktop cards: the body didn't open for a highlighted part")
    else:
        page.wait_for_selector("#cards-body iframe")
        page.wait_for_function("document.querySelector('#cards-body .cards-body-loading').hidden", timeout=60000)
        frame = next(f for f in page.frames if "embed" in f.url)
        page.wait_for_timeout(300)
        marked = frame.evaluate("""(show) => ANATOMY_DEBUG.meshesOf(show)
          .every((m) => m.material.color.getHex() === parseInt(getComputedStyle(document.documentElement)
            .getPropertyValue('--mark-pick').trim().slice(1), 16))""", show)
        if not marked:
            problems.append(f"desktop cards: the embedded body didn't highlight {show}")
        if frame.is_visible("#start"):
            problems.append("desktop cards: the embedded body shows its start screen")
    page.click("#quiz-reveal")
    page.click("#quiz-next")
    if page.is_visible("#cards-body"):
        problems.append("desktop cards: the body stayed open after the highlighted part's question")
    page.click("#quiz-body")
    if not page.is_visible("#cards-body"):
        problems.append("desktop cards: Show body didn't open the body")
    page.close()
    return problems


PALETTE_CHECK = """() => {
  const ok = new Set(EMT_SCENE.data.colours);   // the current level's palette
  const c = document.getElementById('scene'), g = c.getContext('2d');
  const d = g.getImageData(0, 0, c.width, c.height).data, bad = new Set();
  const hex = (i) => '#' + [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
  for (let i = 0; i < d.length; i += 4 * 7) if (!ok.has(hex(i))) bad.add(hex(i));
  // the rain (or snow, or dust) canvas over it, while it shows: every drop pixel
  const r = document.getElementById('scene-rain');
  if (r && r.style.display !== 'none') {
    const e = r.getContext('2d').getImageData(0, 0, r.width, r.height).data;
    for (let i = 0; i < e.length; i += 4) if (e[i + 3]) {
      const h = '#' + [e[i], e[i + 1], e[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
      if (e[i + 3] !== 255 || !ok.has(h)) bad.add('rain ' + h + (e[i + 3] !== 255 ? '/' + e[i + 3] : ''));
    }
  }
  return [...bad].slice(0, 8);
}"""


PROGRESS_CHECK = """() => {
  const P = EMT_PROGRESS, bad = [];
  const at = (d) => new Date(2026, 11, d, 12);
  P.set(null);
  const a = P.award(1, at(1));
  if ([a.game, a.daily, a.streakBonus, a.streak, a.total] + '' !== '10,30,0,1,40') bad.push('first game of a day: ' + JSON.stringify(a));
  P.set({ xp: 90 });
  const b = P.award(0.5, at(1));
  if ([b.game, b.daily, b.total, b.after.level, b.unlocked] + '' !== '10,0,10,2,alpine') bad.push('second game, to level 2: ' + JSON.stringify(b));
  const c = P.award(0, at(2));
  if ([c.daily, c.streak, c.streakBonus, c.total] + '' !== '30,2,6,46') bad.push('next day, a streak of 2: ' + JSON.stringify(c));
  const d = P.award(0, at(4));
  if ([d.streak, d.streakBonus] + '' !== '1,0') bad.push('a missed day resets the streak: ' + JSON.stringify(d));
  if (P.status(at(6)).streak !== 0) bad.push('the streak still shows after a missed day');
  P.set({ streak: 9, last: '2026-12-09' });
  if (P.award(0, at(10)).multiplier !== 2) bad.push('the streak multiplier is not capped at 2');
  P.set(null); P.grant(100);
  if (!P.unlocked('alpine') || P.unlocked('soviet') || P.allowed('murica') !== 'seattle') bad.push('unlocks by level');
  P.setLevel(4);
  if (P.status().level !== 4 || !P.unlocked('medieval') || P.unlocked('murica')) bad.push('setLevel(4)');
  P.almost();
  if (P.status().level !== 4 || P.status().to - P.status().xp !== 1) bad.push('almost() is 1 XP short of the next level');
  EMT_SCENE.setLevel('medieval'); P.reset();
  if (P.status().level !== 1 || P.status().xp !== 0 || EMT_SCENE.level !== 'seattle') bad.push('reset() leaves level 1 on Seattle');
  P.set(null);
  return bad;
}"""


def play_progress(browser):
    """js/progress.js: payouts, the daily bonus and streak, levels and
    unlocks; a locked stored theme falls back to Seattle; the Scenery
    screen shows a tile per theme, locked ones disabled, and a picked tile
    changes the level."""
    problems = []
    page = browser.new_page(viewport={"width": 1200, "height": 800})
    watch(page, "progress", problems)
    page.goto((ROOT / "cards.html").as_uri())
    page.wait_for_function("window.EMT_SCENE")
    problems += [f"progress: {b}" for b in page.evaluate(PROGRESS_CHECK)]
    page.evaluate("EMT_PROGRESS.set(null); localStorage.setItem('emtguesser.level', 'murica')")
    page.reload()
    page.wait_for_function("window.EMT_SCENE")
    if page.evaluate("EMT_SCENE.level + '|' + document.documentElement.dataset.level") != "seattle|seattle":
        problems.append("progress: a locked stored theme doesn't fall back to Seattle")
    page.click("#themes-open")
    tiles = page.evaluate("[...document.querySelectorAll('.theme-tile')].map((b) => b.dataset.level + (b.disabled ? '-' : '+'))")
    names = page.evaluate("[...document.querySelectorAll('.theme-name')].map((n) => n.textContent)")
    if names != ["Seattle", "???", "???", "???", "???", "???"] or page.locator(".theme-tile.locked img").count():
        problems.append(f"progress: locked tiles should be ??? with a padlock, not {names}")
    if tiles != ["seattle+", "alpine-", "soviet-", "medieval-", "murica-", "vaporwave-"]:
        problems.append(f"progress: Scenery tiles at level 1 are {tiles} (vaporwave shows as a mystery)")
    page.evaluate("EMT_PROGRESS.grant(1000); CARDS_DEBUG.renderThemes()")
    if page.evaluate("!!document.querySelector('.theme-tile[data-level=vaporwave]:not(:disabled)')"):
        problems.append("progress: vaporwave should stay locked (special unlock only)")
    page.click(".theme-tile[data-level=soviet]")
    if page.evaluate("EMT_SCENE.level + '|' + document.getElementById('start-form').hidden") != "soviet|false":
        problems.append("progress: picking an unlocked tile doesn't change the level and go back to the start screen")
    page.click("#themes-open")
    page.click(".theme-tile[data-level=soviet]")
    if page.evaluate("document.getElementById('start-form').hidden"):
        problems.append("progress: picking the theme in use doesn't go back to the start screen")
    # A game that levels up: the level-up popup with its unlock; Continue closes it.
    page.evaluate("EMT_PROGRESS.set(null); EMT_PROGRESS.set({ xp: 95 }); document.body.append(REWARD.panel(EMT_PROGRESS.award(1), () => {}))")
    try:
        page.wait_for_selector(".levelup-card", timeout=8000)
        text = page.inner_text(".levelup-card")
        has_pixel = page.evaluate("!!document.querySelector('.levelup-pixel svg')")
        if not has_pixel or "Alpine" not in text:
            problems.append(f"progress: the level-up popup says {text!r} (pixel title: {has_pixel})")
        page.click(".levelup-continue")
        if page.locator(".levelup").count():
            problems.append("progress: Continue doesn't close the level-up popup")
    except Exception:
        problems.append("progress: no level-up popup after a game that levels up")
    # The dev art page edits unlocked themes only; vaporwave (special) has no tab.
    page.evaluate("EMT_PROGRESS.set(null); EMT_SCENE.setLevel('seattle'); DEVART_DEBUG.open()")
    tabs = page.evaluate("[...document.querySelectorAll('#dev-levels button')].map((b) => b.dataset.level + (b.disabled ? '-' : '+'))")
    if tabs != ["alpine-", "soviet-", "medieval-", "murica-", "seattle+"]:
        problems.append(f"progress: dev art tabs at level 1 are {tabs}")
    page.evaluate("EMT_SCENE.setLevel('alpine'); DEVART_DEBUG.edit('alpine-scene-lamp')")
    if page.is_visible("#pe-canvas") or page.locator("#dev-list li").count():
        problems.append("progress: a locked theme's art can be edited")
    page.evaluate("EMT_PROGRESS.set(null); localStorage.removeItem('emtguesser.level')")
    page.close()
    return problems


def play_demo(browser):
    """The start screen's Art demo (js/scene.js demo()): the cards and header
    go, the ambulance sets off for a house, the arrow keys change scenery
    and restart the tour, and Esc brings the start screen back."""
    problems = []
    page = browser.new_page(viewport={"width": 1200, "height": 800})
    watch(page, "demo", problems)
    page.goto((ROOT / "cards.html").as_uri())
    page.wait_for_function("window.EMT_SCENE")
    page.evaluate("EMT_SCENE.setLevel('vaporwave')")
    page.click("#start-demo")
    shown = page.evaluate("[...document.body.children].filter(e => !e.matches('.scene, script') && e.getClientRects().length).length")
    if shown:
        problems.append(f"demo: {shown} things still show over the street")
    if page.evaluate("[EMT_SCENE.demoing, EMT_SCENE.mode, EMT_SCENE.stop] + ''") != "true,trip,house":
        problems.append("demo: doesn't set off for a house")
    page.keyboard.press("ArrowRight")
    if page.evaluate("[EMT_SCENE.level, EMT_SCENE.demoing, EMT_SCENE.stop] + ''") != "alpine,true,house":
        problems.append("demo: the arrow key doesn't change scenery and restart the tour")
    page.keyboard.press("Escape")
    if page.evaluate("[EMT_SCENE.demoing, EMT_SCENE.mode, document.getElementById('start-form').offsetParent !== null] + ''") != "false,cruise,true":
        problems.append("demo: Esc doesn't end it and bring the start screen back")
    page.evaluate("EMT_SCENE.setLevel('vaporwave')")
    page.close()
    return problems


def play_scene(browser, level="vaporwave"):
    """cards.html's street (js/scene.js) and dev art page (js/devart.js), in
    one scenery level: every pixel of the scene, cruising and mid-burst, is
    in the level's palette;
    the ambulance cruises, and in a quiz drives to a stop, waits there
    through a rescue (street still), and leaves on the next answer; the dev page lists
    every sprite; an edit is kept and applied on the next visit."""
    problems = []
    page = browser.new_page(viewport={"width": 1200, "height": 800})
    tag = "scene" if level == "vaporwave" else f"scene ({level})"
    watch(page, tag, problems)
    page.goto((ROOT / "cards.html").as_uri())
    page.wait_for_function("window.EMT_SCENE && window.DEVART_DEBUG")
    page.evaluate("localStorage.removeItem(DEVART_DEBUG.KEY); EMT_PROGRESS.THEMES.forEach(function(th){delete th.special}); EMT_PROGRESS.grant(1e6)")
    if page.evaluate(f"EMT_SCENE.setLevel('{level}'), EMT_SCENE.level") != level:
        problems.append(f"{tag}: setLevel didn't change the level")
    if page.evaluate("document.documentElement.dataset.level") != level:
        problems.append(f"{tag}: the page's data-level doesn't follow the level")
    if page.evaluate(f"CARDS_DEBUG.renderThemes(), document.querySelector('.theme-tile[data-level={level}]').getAttribute('aria-pressed')") != "true":
        problems.append(f"{tag}: the Scenery screen's {level} tile isn't marked in use")
    bad = page.evaluate(PALETTE_CHECK)
    if bad:
        problems.append(f"{tag}: colours outside tools/palette.py: {bad}")
    if page.evaluate("!!EMT_SCENE.data.phases"):
        # Day and night by the clock: each phase's scene is in the palette
        # too (the moon, the lit windows); midday is pinned for what follows.
        for h, want in ((12, "day"), (6, "night"), (23, "night")):
            page.evaluate(f"EMT_SCENE.setHour({h})")
            if page.evaluate("EMT_SCENE.phase") != want:
                problems.append(f"{tag}: at {h}h the light is {page.evaluate('EMT_SCENE.phase')}, not {want}")
        for ph in page.evaluate("Object.keys(EMT_SCENE.data.phases)"):
            # an hour in that phase today: walk the evening a minute at a time
            hour = page.evaluate(f"""(() => {{ for (let h = 12; h < 24; h += 1 / 60) {{
              EMT_SCENE.setHour(h); if (EMT_SCENE.phase === '{ph}') return h; }} return null; }})()""")
            if hour is None:
                problems.append(f"{tag}: no hour of the evening is {ph}")
                continue
            page.evaluate(f"EMT_SCENE.setHour({hour})")
            bad = page.evaluate(PALETTE_CHECK)
            if bad:
                problems.append(f"{tag}: colours outside the palette at {ph}: {bad}")
        # Weather: each kind's scene (day and night) is in the palette, and
        # the pretty hours stay clear whatever the weather.
        page.evaluate("EMT_SCENE.setWeather(null)")
        sunset = page.evaluate("""(() => { for (let h = 12; h < 24; h += 1 / 60) {
          EMT_SCENE.setHour(h); if (EMT_SCENE.phase === 'golden') return h; } return null; })()""")
        for wname in page.evaluate("Object.keys((EMT_SCENE.data.weather || {}).kinds || {})"):
            for h, ph in ((12, "day"), (23, "night")):
                page.evaluate(f"EMT_SCENE.setHour({h}); EMT_SCENE.setWeather('{wname}')")
                if page.evaluate("EMT_SCENE.weather") != wname:
                    problems.append(f"{tag}: weather {wname} didn't take at {ph}")
                bad = page.evaluate(PALETTE_CHECK)
                if bad:
                    problems.append(f"{tag}: colours outside the palette, {wname} at {ph}: {bad}")
            if sunset is not None:
                # pinned, it shows even at sunset; left to the clock, sunset is always clear
                page.evaluate(f"EMT_SCENE.setHour({sunset})")
                if page.evaluate("EMT_SCENE.weather") != wname:
                    problems.append(f"{tag}: pinned {wname} doesn't show at sunset")
        if sunset is not None:
            page.evaluate("EMT_SCENE.setWeather(null)")
            if page.evaluate("""(() => { for (let m = 0; m < 600; m++) { Date.now = (() => { const t = 1765300000000 + m * 300000; return () => t; })();
                EMT_SCENE.setWeather(null); if (EMT_SCENE.weather !== 'clear') return true; } return false; })()"""):
                problems.append(f"{tag}: the clock's weather isn't always clear at sunset")
            page.evaluate("Date.now = () => performance.timeOrigin + performance.now()")
        # Rain falls on a canvas of its own over the street (#scene-rain,
        # redrawn every frame), the street's size, and goes when it stops.
        if page.evaluate("Object.values((EMT_SCENE.data.weather || {}).kinds || {})"
                         ".some((k) => Object.values(k).some((e) => e.look.rain))"):
            rain = page.evaluate("""async () => {
              const c = () => document.getElementById('scene-rain');
              const shown = () => !!c() && c().style.display !== 'none';
              const drops = () => { const d = c().getContext('2d').getImageData(0, 0, c().width, c().height).data;
                let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; };
              const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
              const wet = Object.keys(EMT_SCENE.data.weather.kinds).filter((w) => EMT_SCENE.data.weather.kinds[w].day.look.rain);
              const light = wet[0], heavy = wet[wet.length - 1];   // listed mildest first
              EMT_SCENE.setHour(12); EMT_SCENE.setWeather(heavy); await frame();
              const bad = [];
              if (!shown() || !drops()) bad.push('no rain (or snow) in ' + heavy);
              else if (c().width !== document.getElementById('scene').width) bad.push('the rain canvas is not the size of the street');
              EMT_SCENE.setWeather('clear'); await frame();
              if (shown()) bad.push('the rain stayed when it cleared');
              EMT_SCENE.setWeather(light); await frame();
              if (!shown()) bad.push('no rain (or snow) after clearing and ' + light);
              return bad; }""")
            for b in rain:
                problems.append(f"{tag}: {b}")
        # back on the real clock, and settled (a weather change repaints the
        # mountains over the next frames) before the driving test below
        page.evaluate("EMT_SCENE.setWeather(null); EMT_SCENE.setHour(12)")
        page.wait_for_timeout(300)
    # A sprite with `once` stands once a zone; later picks there are its stand-in.
    twice = page.evaluate("""() => {
      const sp = EMT_SCENE.data.sprites, onceNames = Object.keys(sp).filter((n) => sp[n].once);
      if (!onceNames.length) return null;
      EMT_SCENE.dealTo(EMT_SCENE.pos + 200000);   // far enough that a second pick of a once sprite lands in some zone
      const st = EMT_SCENE.street, bad = [];
      let standIns = 0;
      st.zones.forEach((z) => {
        const here = st.buildings.filter((b) => b.x >= z.from && b.x < z.to);
        onceNames.forEach((n) => {
          if (here.filter((b) => b.name === n).length > 1) bad.push(n + ' at ' + z.from);
          if (typeof sp[n].once === 'string') standIns += here.filter((b) => b.name === sp[n].once).length;
        });
      });
      return [bad, onceNames.some((n) => typeof sp[n].once === 'string') ? standIns : -1];
    }""")
    if twice:
        if twice[0]:
            problems.append(f"{tag}: a once-a-zone sprite stands twice: {twice[0][:4]}")
        if not twice[1]:
            problems.append(f"{tag}: no stand-in for a once-a-zone sprite was ever dealt")
    # No street thing (a hydrant, a bench) stands in a lamp or a street tree.
    stacked = page.evaluate("""() => {
      EMT_SCENE.dealTo(EMT_SCENE.pos + 40000);
      const st = EMT_SCENE.street, sp = EMT_SCENE.data.sprites, tree = EMT_SCENE.data.look.tree, bad = [];
      const beat = st.props.filter((p) => p.name === 'lamp' || p.name === tree);
      st.props.filter((p) => sp[p.name].role === 'street' && p.name !== 'lamp' && p.name !== tree).forEach((p) => {
        if (beat.some((q) => p.x < q.x + sp[q.name].w && p.x + sp[p.name].w > q.x)) bad.push(p.name + ' at ' + p.x);
      });
      return bad;
    }""")
    if stacked:
        problems.append(f"{tag}: street things standing in a lamp or tree: {stacked[:4]}")
    # Nothing (a lamp, a street tree, a parked car) stands in front of a
    # `grand` building (settle() in js/scene.js), over a long street.
    grand = page.evaluate("""() => {
      EMT_SCENE.dealTo(EMT_SCENE.pos + 200000);
      const st = EMT_SCENE.street, sp = EMT_SCENE.data.sprites, tree = EMT_SCENE.data.look.tree, bad = [];
      const spans = st.buildings.filter((b) => sp[b.name].grand).map((b) => [b, b.x, b.x + sp[b.name].w]);
      st.props.filter((p) => p.name === 'lamp' || p.name === tree).concat(st.cars).forEach((p) => {
        const g = spans.find(([, a, b]) => p.x < b && p.x + sp[p.name].w > a);
        if (g) bad.push(p.name + ' at ' + p.x + ' before ' + g[0].name);
      });
      return bad;
    }""")
    if grand:
        problems.append(f"{tag}: in front of a grand building: {grand[:4]} ({len(grand)} in all)")
    # A range's own far buildings (`landmarks.names`) are far sprites of this level.
    unknown = page.evaluate("""() => {
      const sp = EMT_SCENE.data.sprites, bad = [];
      (EMT_SCENE.data.look.ranges || []).forEach((rg, i) => ((rg.landmarks || {}).names || []).forEach((n) => {
        if (!sp[n] || sp[n].role !== 'far') bad.push('range ' + i + ': ' + n);
      }));
      return bad;
    }""")
    if unknown:
        problems.append(f"{tag}: landmarks.names that are no far sprite: {unknown}")
    # (polled: right after load, software GL in headless Chrome can manage
    # only a frame or two a second while the body viewer starts up)
    start = page.evaluate("EMT_SCENE.pos")
    for _ in range(10):
        page.wait_for_timeout(500)
        if page.evaluate("EMT_SCENE.pos") > start:
            break
    if page.evaluate("EMT_SCENE.pos") <= start:
        problems.append(f"{tag}: the ambulance isn't driving " + str(page.evaluate("""(async () => {
          const a = [EMT_SCENE.pos, EMT_SCENE.speed, EMT_SCENE.mode, EMT_SCENE.weather, EMT_SCENE.phase, document.hidden];
          let n = 0; const t0 = performance.now(); await new Promise((r) => { (function f() { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else r(); })(); });
          const t1 = performance.now(); EMT_SCENE.draw(); const d = performance.now() - t1;
          return a.concat(['frames/s', n, 'draw ms', d.toFixed(1), 'pos after', EMT_SCENE.pos]); })()""")))
    page.click("#start-go")
    if page.evaluate("EMT_SCENE.mode") != "trip":
        problems.append(f"{tag}: starting a quiz didn't send the ambulance to a stop")
    page.evaluate("EMT_SCENE.arrive()")
    if page.evaluate("EMT_SCENE.mode") != "scene":
        problems.append(f"{tag}: the ambulance didn't stop for its rescue")
    stopped = page.evaluate("EMT_SCENE.pos")
    for t in (0.3, 1.5, 3.0):                  # door open, walking out, at the door or wreck
        page.evaluate(f"EMT_SCENE.rescueAt({t})")
        page.wait_for_timeout(80)
        bad = page.evaluate(PALETTE_CHECK)
        if bad:
            problems.append(f"{tag}: colours outside the palette {t}s into a rescue: {bad}")
    if page.evaluate("EMT_SCENE.pos") != stopped:
        problems.append(f"{tag}: the street moved during a rescue")
    was = page.evaluate("EMT_SCENE.stop")
    page.click("#quiz-reveal")
    if page.evaluate("EMT_SCENE.reaction") != "wrong":
        problems.append(f"{tag}: a shown answer didn't get the wrong-answer reaction")
    for t in (0.2, 0.7):
        page.evaluate(f"EMT_SCENE.reactAt({t})")
        bad = page.evaluate(PALETTE_CHECK)
        if bad:
            problems.append(f"{tag}: colours outside the palette in a reaction: {bad}")
    # (on, or calling in the round's helicopter after a pickup)
    if page.evaluate("EMT_SCENE.mode") not in ("trip", "switch") or page.evaluate("EMT_SCENE.loaded") != (was != "dropoff"):
        problems.append(f"{tag}: answering didn't send the ambulance on with the patient picked up or dropped off")
    page.evaluate("EMT_SCENE.arrive()")
    if page.evaluate("EMT_SCENE.loaded") and page.evaluate("EMT_SCENE.stop") != "dropoff":
        problems.append(f"{tag}: with a patient on board, the next stop isn't a hospital")
    # The helicopter: up in the air (camera raised), down at a wreck, up to
    # a hospital roof; then back into the ambulance at a hospital, and into
    # the helicopter again at the next hospital the ambulance stops at.
    page.evaluate("EMT_SCENE.fly()")
    if page.evaluate("EMT_SCENE.vehicle") != "heli" or page.evaluate("EMT_SCENE.alt") < 100:
        problems.append(f"{tag}: fly() didn't put the helicopter in the air")
    bad = page.evaluate(PALETTE_CHECK)
    if bad:
        problems.append(f"{tag}: colours outside the palette in flight: {bad}")
    stops = []
    for _ in range(3):
        page.evaluate("EMT_SCENE.arrive(); EMT_SCENE.rescueAt(2.0)")
        page.wait_for_timeout(60)
        stops.append((page.evaluate("EMT_SCENE.stop"), page.evaluate("EMT_SCENE.alt")))
        bad = page.evaluate(PALETTE_CHECK)
        if bad:
            problems.append(f"{tag}: colours outside the palette at a helicopter's {stops[-1][0]}: {bad}")
        if stops[-1][0] == "dropoff":
            break
        page.evaluate("EMT_SCENE.drive()")
    if ("wreck", 0) not in stops or not any(k == "dropoff" and a > 50 for k, a in stops):
        problems.append(f"{tag}: the helicopter didn't land at a wreck and then on a hospital roof: {stops}")
    page.evaluate("EMT_SCENE.changeNext(); EMT_SCENE.drive()")
    if page.evaluate("EMT_SCENE.mode") != "switch":
        problems.append(f"{tag}: the helicopter didn't hand over to the ambulance at the hospital")
    page.wait_for_timeout(500)
    bad = page.evaluate(PALETTE_CHECK)
    if bad:
        problems.append(f"{tag}: colours outside the palette changing vehicles: {bad}")
    page.evaluate("EMT_SCENE.arrive()")
    if page.evaluate("EMT_SCENE.vehicle") != "amb" or page.evaluate("EMT_SCENE.alt") != 0:
        problems.append(f"{tag}: changing at the hospital didn't put us back in the ambulance")
    # A round: the helicopter is called in once, early on, lands beside
    # the parked ambulance and flies the patient on.
    took = page.evaluate("""() => {
      const S = EMT_SCENE;
      S.round(10);
      for (let i = 0; i < 6; i++) {
        S.drive();
        if (S.mode === 'switch') { S.arrive(); return S.vehicle + ':' + S.loaded + ':' + S.stop; }
        S.arrive();
      }
      return S.vehicle;
    }""")
    if took != "heli:true:dropoff":
        problems.append(f"{tag}: the helicopter wasn't called in early in a round ({took})")
    # The dev art page: one row per sprite, icon and title.
    page.click("#dev-open")
    rows = page.locator("#dev-list li").count()
    want = page.evaluate("Object.keys(DEVART_DEBUG.original).length")
    if rows != want:
        problems.append(f"{tag}: dev art page lists {rows} sprites, not {want}")
    # Edit the lamp (every level has one): a pixel in the top-left, used on the page.
    lamp = ("" if level == "vaporwave" else level + "-") + "scene-lamp"
    page.locator("#dev-list li", has_text=lamp).click()
    if not page.is_visible("#pe-canvas"):
        problems.append(f"{tag}: the pixel editor didn't open")
    page.evaluate("DEVART_DEBUG.ed.art.px[0] = 0")
    page.click("#pe-save")
    page.reload()
    page.wait_for_function("window.DEVART_DEBUG")
    page.evaluate("EMT_PROGRESS.THEMES.forEach(function(th){delete th.special}); EMT_PROGRESS.grant(1e6)")
    page.evaluate(f"EMT_SCENE.setLevel('{level}')")
    if not page.evaluate(f"!!DEVART_DEBUG.overrides['{lamp}'] && DEVART_DEBUG.overrides['{lamp}'].px[0] === 0"):
        problems.append(f"{tag}: an edit wasn't kept for the next visit")
    # The buttons and logo are this level's, in its palette, and the page's
    # colours its theme's.
    bad = page.evaluate("""() => {
      const ok = new Set(EMT_SCENE.data.colours), bad = new Set();
      document.querySelectorAll('symbol[id^=ico-] [fill]').forEach((e) => { if (!ok.has(e.getAttribute('fill'))) bad.add(e.getAttribute('fill')); });
      return [...bad].slice(0, 8);
    }""")
    if bad:
        problems.append(f"{tag}: buttons or logo in colours outside the level's palette: {bad}")
    # The dev page's level tabs: one per level, this one picked; another
    # switches the game, the theme, the buttons and logo, and lists only
    # that level's art.
    page.click("#dev-open")
    levels = page.evaluate("EMT_SCENE.levels")
    tabs = page.evaluate("[...document.querySelectorAll('#dev-levels [role=tab]')].map((b) => b.dataset.level + (b.getAttribute('aria-selected') === 'true' ? '*' : ''))")
    if sorted(tabs) != sorted(l + ("*" if l == level else "") for l in levels):
        problems.append(f"{tag}: the dev page's level tabs are {tabs}")
    other = next(l for l in levels if l != level)
    look = "() => [document.getElementById('ico-logo').innerHTML, document.getElementById('ico-pencil').innerHTML, getComputedStyle(document.documentElement).getPropertyValue('--accent')]"
    before = page.evaluate(look)
    page.click(f"#dev-levels [data-level='{other}']")
    if page.evaluate("EMT_SCENE.level") != other:
        problems.append(f"{tag}: the dev page's {other} tab didn't switch the level")
    after = page.evaluate(look)
    for name, b, a in zip(("logo", "pencil button", "theme accent"), before, after):
        if a == b:
            problems.append(f"{tag}: the {name} didn't change with the level")
    ids = page.evaluate("[...document.querySelectorAll('#dev-list li code')].map((c) => c.textContent)")
    mine = (lambda i: not any(i.startswith(l + "-") for l in levels)) if other == "vaporwave" else (lambda i: i.startswith(other + "-"))
    stray = [i for i in ids if not mine(i)]
    if stray or len(ids) != page.evaluate("Object.keys(DEVART_DEBUG.original).length"):
        problems.append(f"{tag}: after switching to {other} the dev page lists {stray[:4] or len(ids)}")
    page.evaluate("localStorage.removeItem(DEVART_DEBUG.KEY); localStorage.removeItem('emtguesser.level'); EMT_PROGRESS.set(null)")
    page.close()
    return problems


def play_tests(browser):
    """test.html on a phone: every item well formed and its `from` question
    real and tested once; a test answered right scores 100%, and a retake
    left blank scores 0 and says so."""
    problems = []
    context = browser.new_context(**PHONE)
    page = context.new_page()
    watch(page, "tests", problems)
    page.goto((ROOT / "test.html").as_uri())
    page.wait_for_function("window.TEST_DEBUG")
    problems += page.evaluate(TEST_CHECKS)
    page.evaluate("localStorage.removeItem('emtguesser.tests'); localStorage.removeItem('anatomyguesser.tests')")
    page.click("#start-go")
    picks = page.evaluate("TEST_DEBUG.sitting().map((s) => s.choices.indexOf(s.item.correct))")
    for i, j in enumerate(picks):
        page.click(f'input[name=q{i}][value="{j}"] + span')
    if page.inner_text("#test-submit") != "Submit test":
        problems.append(f"tests: submit button says {page.inner_text('#test-submit')!r} with all answered")
    page.click("#test-submit")
    if "(100%)" not in page.inner_text("#test-score"):
        problems.append(f"tests: all right scored {page.inner_text('#test-score')!r}")
    if page.locator(".test-option.correct").count() != len(picks) or page.locator(".test-option.picked").count():
        problems.append("tests: marking doesn't show each right answer")
    if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
        problems.append("tests: the page scrolls sideways on a phone")
    page.click("#test-retake")
    page.click("#test-submit")
    if "(0%)" not in page.inner_text("#test-score") or page.locator(".test-blank").count() != len(picks):
        problems.append(f"tests: blank retake scored {page.inner_text('#test-score')!r}")
    page.click("#test-quit")
    if "last score 0%" not in page.inner_text("#start-tests"):
        problems.append("tests: start screen doesn't show the last score")
    context.close()
    return problems


def scene_levels(browser):
    """Every scenery level (EMT_SCENE.levels), as cards.html has them."""
    page = browser.new_page(viewport={"width": 800, "height": 600})
    page.goto((ROOT / "cards.html").as_uri())
    page.wait_for_function("window.EMT_SCENE")
    levels = page.evaluate("EMT_SCENE.levels")
    page.close()
    return levels


def main(gaps):
    # Small, since headless Chrome renders every frame in software.
    with app(800, 600) as page:
        page.wait_for_timeout(500)
        result = page.evaluate(CHECKS, OVERLAYS)
        en = page.evaluate("Object.keys(I18N)")
        browser = page.context.browser
        levels = scene_levels(browser)
        problems = play(page) + play_cards(browser) + play_desktop_cards(browser)
        for level in levels:
            problems += play_scene(browser, level)
        problems += play_progress(browser) + play_demo(browser) + play_tests(browser)
        # Every level has its name for the Scenery picker.
        problems += [f"no level.{lv} in en.js (the Scenery picker's name)" for lv in levels if f"level.{lv}" not in en]
        problems += [f"no img/scenery/{lv}.png (the Scenery screen's tile): make thumbs" for lv in levels
                     if not (ROOT / "img" / "scenery" / f"{lv}.png").exists()]
        errors = page.errors + result["errors"] + problems
    errors += [f"no {key} in en.js (used in index/cards/test.html or viewer/cards/test/devart.js)"
               for key in sorted(static_keys() - set(en))]
    for label, rows in (("ERROR", errors), ("warning", result["warnings"])):
        for row in rows:
            print(f"{label}: {row}")
    if gaps:
        print("\n".join(result["info"]))
    print(f"{result['summary']}. {len(errors)} errors, {len(result['warnings'])} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main("--gaps" in sys.argv[1:]))
