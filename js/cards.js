// Notecards (cards.html), where index.html sends everyone: the Coursework,
// Vocab and Entrance Exam typed questions, graded by js/grade.js.
(function () {
  const t = (key, vars = {}) => (I18N[key] ?? key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? '');
  document.querySelectorAll('[data-t]').forEach((el) => { el.textContent = t(el.dataset.t); });
  document.querySelectorAll('[data-t-title]').forEach((el) => { el.title = t(el.dataset.tTitle); });
  document.querySelectorAll('[data-t-placeholder]').forEach((el) => { el.placeholder = t(el.dataset.tPlaceholder); });
  document.querySelectorAll('[data-t-aria-label]').forEach((el) => { el.setAttribute('aria-label', t(el.dataset.tAriaLabel)); });

  const $ = (id) => document.getElementById(id);
  const q$ = (id) => $('quiz-' + id);

  // The scenery level (js/scene.js): every sprite, colour and the cards'
  // styling. Themes unlock with the player's level (js/progress.js); the
  // Scenery screen shows each as a tile (js/reward.js).
  const scene = window.EMT_SCENE;
  const themes = () => EMT_PROGRESS.THEMES.filter((th) => scene?.levels.includes(th.id));
  let newUnlocks = [];
  function renderBadge() { $('themes-badge').textContent = t('progress.badge', { n: EMT_PROGRESS.status().level }); }
  function useTheme(id) { if (EMT_PROGRESS.unlocked(id)) scene.setLevel(id); }
  function renderThemes() {
    const st = EMT_PROGRESS.status();
    const justUnlocked = newUnlocks.slice();
    newUnlocks = [];
    $('themes-status').replaceChildren(REWARD.bar(st));
    $('themes-grid').replaceChildren(...themes().map((th) => {
      const open = !th.special && st.level >= th.level, current = th.id === scene.level;
      const tile = document.createElement('button');
      tile.type = 'button';
      tile.className = 'theme-tile' + (open ? '' : ' locked');
      if (justUnlocked.includes(th.id)) tile.classList.add('new-unlock');
      tile.dataset.level = th.id;
      tile.disabled = !open;
      tile.setAttribute('aria-pressed', current);
      tile.title = open ? t('level.' + th.id) : th.special ? t('themes.specialTip') : t('themes.lockedTip', { n: th.level });
      tile.append(REWARD.themeArt(th.id, !open), Object.assign(document.createElement('span'),
        { className: 'theme-name', textContent: open ? t('level.' + th.id) : t('themes.unknown') }),
        Object.assign(document.createElement('span'), { className: 'theme-state',
          textContent: !open ? '' : current ? t('themes.current') : t('themes.pick') }));
      tile.addEventListener('click', () => { useTheme(th.id); show('start'); });
      return tile;
    }));
  }
  if (scene && scene.levels.length > 1) {
    renderBadge();
    $('themes-open').addEventListener('click', () => show($('themes').hidden ? 'themes' : 'start'));
    $('themes-back').addEventListener('click', () => show('start'));
    // EMT_PROGRESS.setLevel(n) / reset() in the console (js/progress.js).
    window.addEventListener('emt-progress', () => {
      if (!EMT_PROGRESS.unlocked(scene.level) && !scene.demoing) scene.setLevel(EMT_PROGRESS.DEFAULT);
      renderBadge();
      if (!$('themes').hidden) renderThemes();
    });
  } else $('themes-open').hidden = true;
  const ALL = CATEGORIES.flatMap((c) => c.questions);
  const POOL = ALL.filter((q) => q.type === 'text');
  const QUIZ_LEN = 10;           // every quiz is 10 cards (fewer if the set is smaller)
  const startForm = $('start-form'), quizEl = $('quiz'), doneEl = $('done'), browseEl = $('browse');
  const guessInput = q$('guess'), submitBtn = q$('submit');
  let deck = [], history = [], question = null, asked = 0, answered = false;
  let survival = false, lives = 0, survived = 0;

  function shuffled(list) {
    const a = list.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  // A quiz of n from `list`, from your saved results (js/stats.js): questions
  // you haven't answered yet first, with those you last missed (or got only
  // partly) mixed in as MISSED_SHARE of it, or more when the unseen run out;
  // then the ones you got right, those you've got right least often first.
  // Asked in random order.
  const MISSED_SHARE = 0.3;
  function buildDeck(list, n) {
    const last = (q) => STATS.of(q.id).at(-1);
    const rights = (q) => STATS.of(q.id).filter((s) => s === 1).length;
    const unseen = shuffled(list.filter((q) => last(q) === undefined));
    const missed = shuffled(list.filter((q) => last(q) < 1));
    const known = shuffled(list.filter((q) => last(q) === 1)).sort((a, b) => rights(a) - rights(b));
    const nMissed = Math.min(missed.length, Math.max(n - unseen.length, Math.round(n * MISSED_SHARE)));
    const picked = [...missed.slice(0, nMissed), ...unseen.slice(0, n - nMissed)];
    picked.push(...[...missed.slice(nMissed), ...known].slice(0, n - picked.length));
    return shuffled(picked);
  }

  // Which questions: Coursework's, Vocab's, the Entrance Exam's, or those
  // added with the focus button (js/focus.js), which is off while none of
  // the pool is focused. (No "all": Coursework has its own All chapters.)
  const WHICH = {
    coursework: () => POOL.filter((q) => window.COURSE_QUESTIONS.includes(q)),
    vocab: () => POOL.filter((q) => window.VOCAB_QUESTIONS.includes(q)),
    entrance: () => POOL.filter((q) => window.ENTRANCE_QUESTIONS.includes(q)),
    focused: () => POOL.filter((q) => FOCUS.has(q.id)),
  };
  const choice = (name, value, text, checked, disabled = false, tip = '') => {
    const label = document.createElement('label');
    label.className = 'choice';
    label.title = tip;
    const input = Object.assign(document.createElement('input'), { type: 'radio', name, value, checked, disabled });
    const span = document.createElement('span');
    span.textContent = text;
    label.append(input, span);
    return label;
  };
  // Coursework narrows to one chapter (COURSE_CHAPTERS), or all of them; the
  // Entrance Exam is practised here or as a multiple-choice practice test
  // (test.html), which Start then opens.
  let which = 'coursework', chapter = 'all', mode = 'cards';
  const CHAPTERS = Object.entries(COURSE_CHAPTERS).sort((a, b) => a[1] - b[1]).map(([topic]) => topic);
  const pool = () => WHICH[which]().filter((q) => which !== 'coursework' || chapter === 'all' || q.topic === chapter);
  const toTests = () => which === 'entrance' && mode === 'test';
  const isSurvival = () => which === 'vocab';
  function renderSub() {
    if (which === 'vocab') mode = 'survival';
    const sub = { coursework: 'chapter', entrance: 'mode' }[which];
    $('start-sub-set').hidden = !sub;
    if (!sub) return;
    $('start-sub-legend').textContent = t('cards.' + sub);
    $('start-sub').classList.toggle('stack', sub === 'chapter');  // one chapter a line
    if (sub === 'chapter') {
      const course = WHICH.coursework();
      $('start-sub').replaceChildren(...['all', ...CHAPTERS].map((id) => {
        const of = id === 'all' ? course : course.filter((q) => q.topic === id);
        const label = choice('chapter', id, id === 'all' ? t('cards.chapter.all', { n: of.length })
          : t('cards.chapter.one', { ch: COURSE_CHAPTERS[id], topic: t('quiz.topic.' + id), n: of.length }),
          id === chapter);
        label.querySelector('span').append(masteryBadge(of));
        return label;
      }));
    } else {
      const modes = ['cards', 'test'];
      if (!modes.includes(mode)) mode = 'cards';
      $('start-sub').replaceChildren(...modes.map((id) => choice('mode', id,
        t('cards.mode.' + id, { n: WHICH[which]().length }), id === mode)));
    }
  }
  // Mastery of a set of cards: the mean of each card's last score (js/stats.js),
  // with cards not tried yet as 0, so it only reaches 100% once every card
  // was last answered right. Red under 50%, amber under 80%, else green;
  // grey before any card is tried.
  function masteryBadge(list) {
    const lasts = list.map((q) => STATS.of(q.id).at(-1));
    const tried = lasts.filter((s) => s !== undefined).length;
    const pct = Math.round((100 * lasts.reduce((a, s) => a + (s ?? 0), 0)) / list.length);
    const level = !tried ? 'none' : pct >= 80 ? 'high' : pct >= 50 ? 'mid' : 'low';
    const badge = Object.assign(document.createElement('b'), { className: 'mastery ' + level,
      textContent: tried ? t('cards.mastery', { pct }) : t('cards.masteryNone') });
    badge.title = t('cards.masteryTip', { tried, n: list.length });
    return badge;
  }
  function renderStart() {
    if (!WHICH[which]().length && which !== 'focused') which = 'coursework';
    renderSub();
    const focusedEmpty = which === 'focused' && !WHICH.focused().length;
    $('start-empty').hidden = !focusedEmpty;
    $('start-browse').hidden = toTests() || focusedEmpty;
    $('start-go').hidden = focusedEmpty;
    $('start-go').textContent = t(toTests() ? 'cards.toTests' : 'start.go');
    $('start-go').disabled = !toTests() && !pool().length;
    $('start-which').replaceChildren(...Object.entries(WHICH).map(([id, of]) => choice('which', id,
      t('cards.which.' + id, { n: of().length }), id === which, !of().length && id !== 'focused',
      t('cards.which.' + id + '.tip'))));
  }
  renderStart();
  startForm.addEventListener('change', (e) => {
    const set = { which: (v) => { which = v; }, chapter: (v) => { chapter = v; }, mode: (v) => { mode = v; } };
    if (set[e.target.name]) { set[e.target.name](e.target.value); renderStart(); }
  });

  // Pixel-art hearts for survival mode, rendered from the scene's sprites.
  function heartCanvas(name) {
    const data = scene?.data;
    const sp = data?.sprites?.[name];
    if (!sp) { const c = document.createElement('canvas'); c.width = 17; c.height = 14; return c; }
    const c = document.createElement('canvas');
    c.width = sp.w; c.height = sp.h;
    const img = new ImageData(sp.w, sp.h);
    const d = img.data;
    for (let i = 0; i < sp.px.length; i++) {
      const ch = sp.px.charAt(i);
      if (ch === '.') continue;
      const hex = data.palette[ch];
      if (!hex) continue;
      d[4 * i] = parseInt(hex.substr(1, 2), 16);
      d[4 * i + 1] = parseInt(hex.substr(3, 2), 16);
      d[4 * i + 2] = parseInt(hex.substr(5, 2), 16);
      d[4 * i + 3] = 255;
    }
    c.getContext('2d').putImageData(img, 0, 0);
    return c;
  }
  function renderHearts() {
    const el = q$('hearts');
    el.replaceChildren();
    for (let i = 0; i < 3; i++) {
      const c = heartCanvas('fx_heart');
      c.className = 'heart';
      el.append(c);
    }
  }
  function loseHeart() {
    const heart = q$('hearts').children[lives];
    if (!heart) return;
    const broken = heartCanvas('fx_heart_broken');
    broken.className = 'heart breaking';
    heart.replaceWith(broken);
    broken.addEventListener('animationend', () => { broken.className = 'heart lost'; });
  }
  function pulseHearts() {
    for (const h of q$('hearts').children) {
      if (h.classList.contains('lost')) continue;
      h.classList.remove('pulse');
      void h.offsetWidth;
      h.classList.add('pulse');
    }
  }

  // Profile screen: stats computed from STATS, FOCUS, progress and test scores.
  const profileEl = $('profile');
  function bankMastery(list) {
    const lasts = list.map((q) => STATS.of(q.id).at(-1));
    const tried = lasts.filter((s) => s !== undefined).length;
    const pct = list.length ? Math.round((100 * lasts.reduce((a, s) => a + (s ?? 0), 0)) / list.length) : 0;
    return { tried, total: list.length, pct };
  }
  function masteryLevel(pct, tried) { return !tried ? 'none' : pct >= 80 ? 'high' : pct >= 50 ? 'mid' : 'low'; }
  function renderProfile() {
    syncPanel.hidden = true;
    syncMsg.hidden = true;
    const st = EMT_PROGRESS.status();
    $('profile-xp').replaceChildren(REWARD.bar(st));
    const stats = $('profile-stats');
    const stat = (value, label) => {
      const box = el('div', 'profile-stat');
      box.append(el('div', 'profile-stat-value', String(value)), el('div', 'profile-stat-label', t(label)));
      return box;
    };
    const totalTried = POOL.filter((q) => STATS.of(q.id).length).length;
    stats.replaceChildren(
      stat(st.games, 'profile.games'),
      stat(st.streak, 'profile.streak'),
      stat(totalTried, 'profile.tried'),
      stat(FOCUS.ids().filter((id) => POOL.some((q) => q.id === id)).length, 'profile.focused'));
    const banks = $('profile-banks');
    const BANKS = [
      { key: 'coursework', list: () => POOL.filter((q) => window.COURSE_QUESTIONS.includes(q)) },
      { key: 'vocab', list: () => POOL.filter((q) => window.VOCAB_QUESTIONS.includes(q)) },
    ];
    banks.replaceChildren(...BANKS.map(({ key, list }) => {
      const m = bankMastery(list());
      const level = masteryLevel(m.pct, m.tried);
      const box = el('div', 'profile-bank');
      const head = el('div', 'profile-bank-head');
      head.append(el('span', 'profile-bank-name', t('cards.which.' + key, { n: m.total })),
        el('span', 'profile-bank-pct ' + level, m.tried ? t('profile.bankMastery', { pct: m.pct }) : t('profile.bankNone')));
      const detail = el('div', 'profile-bank-detail', t('profile.bankTried', { tried: m.tried, total: m.total }));
      const bar = el('div', 'profile-bank-bar');
      const fill = el('div', 'profile-bank-fill ' + level);
      fill.style.width = (m.tried ? m.pct : 0) + '%';
      bar.append(fill);
      box.append(head, detail, bar);
      return box;
    }));
  }
  $('profile-open').addEventListener('click', () => show(profileEl.hidden ? 'profile' : 'start'));
  $('profile-back').addEventListener('click', () => show('start'));

  // Sync: export/import all progress as a compressed code.
  const SYNC_KEYS = ['emtguesser.progress', 'emtguesser.stats', 'emtguesser.focused',
    'emtguesser.level', 'emtguesser.tests'];
  const SYNC_PREFIX = 'EMT1:';
  async function deflate(bytes) {
    const cs = new CompressionStream('deflate-raw');
    const writer = cs.writable.getWriter();
    writer.write(bytes);
    writer.close();
    const chunks = [];
    const reader = cs.readable.getReader();
    for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); }
    const out = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
    let off = 0;
    for (const c of chunks) { out.set(c, off); off += c.length; }
    return out;
  }
  async function inflate(bytes) {
    const ds = new DecompressionStream('deflate-raw');
    const writer = ds.writable.getWriter();
    writer.write(bytes);
    writer.close();
    const chunks = [];
    const reader = ds.readable.getReader();
    for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); }
    const out = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
    let off = 0;
    for (const c of chunks) { out.set(c, off); off += c.length; }
    return out;
  }
  async function exportCode() {
    const data = {};
    for (const k of SYNC_KEYS) {
      const v = localStorage.getItem(k);
      if (v != null) data[k] = v;
    }
    if (!Object.keys(data).length) return null;
    const json = new TextEncoder().encode(JSON.stringify(data));
    const compressed = await deflate(json);
    let b64 = '';
    for (let i = 0; i < compressed.length; i += 2048)
      b64 += String.fromCharCode(...compressed.subarray(i, i + 2048));
    return SYNC_PREFIX + btoa(b64);
  }
  async function importCode(code) {
    code = code.trim();
    if (!code.startsWith(SYNC_PREFIX)) throw new Error('bad prefix');
    const b64 = code.slice(SYNC_PREFIX.length);
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const json = new TextDecoder().decode(await inflate(bytes));
    const data = JSON.parse(json);
    if (!data || typeof data !== 'object') throw new Error('bad data');
    for (const k of SYNC_KEYS) {
      if (k in data) localStorage.setItem(k, data[k]);
    }
    return data;
  }
  const syncPanel = $('sync-panel'), syncCode = $('sync-code'), syncMsg = $('sync-msg');
  const syncCopy = $('sync-copy'), syncApply = $('sync-apply');
  let syncMode = null;
  function showMsg(text, ok) {
    syncMsg.textContent = text;
    syncMsg.className = 'profile-sync-msg ' + (ok ? 'ok' : 'err');
    syncMsg.hidden = false;
  }
  $('sync-export').addEventListener('click', async () => {
    syncMsg.hidden = true;
    syncMode = 'export';
    try {
      const code = await exportCode();
      if (!code) { showMsg(t('sync.empty'), false); syncPanel.hidden = true; return; }
      syncCode.value = code;
      syncCode.readOnly = true;
      syncCopy.hidden = false;
      syncApply.hidden = true;
      syncPanel.hidden = false;
      syncCode.select();
    } catch { showMsg(t('sync.badCode'), false); }
  });
  $('sync-import').addEventListener('click', () => {
    syncMsg.hidden = true;
    syncMode = 'import';
    syncCode.value = '';
    syncCode.readOnly = false;
    syncCopy.hidden = true;
    syncApply.hidden = false;
    syncPanel.hidden = false;
    syncCode.focus();
  });
  syncCopy.addEventListener('click', () => {
    navigator.clipboard?.writeText(syncCode.value).then(() => showMsg(t('sync.copied'), true));
  });
  syncApply.addEventListener('click', async () => {
    syncMsg.hidden = true;
    try {
      const data = await importCode(syncCode.value);
      const prog = JSON.parse(data['emtguesser.progress'] || '{}');
      const stats = JSON.parse(data['emtguesser.stats'] || '{}');
      const tried = Object.keys(stats).filter((k) => Array.isArray(stats[k]) && stats[k].length).length;
      showMsg(t('sync.applied', { games: prog.games || 0, tried, level: EMT_PROGRESS.status().level }), true);
      window.dispatchEvent(new CustomEvent('emt-progress'));
      if (data['emtguesser.level']) {
        document.documentElement.dataset.level = EMT_PROGRESS.allowed(data['emtguesser.level']);
        window.EMT_SCENE?.setLevel(EMT_PROGRESS.allowed(data['emtguesser.level']));
      }
      renderProfile();
    } catch { showMsg(t('sync.badCode'), false); }
  });

  function show(screen) {
    if (screen !== 'quiz') { window.EMT_SCENE?.cruise(); survival = false; }
    if (screen === 'start') renderStart();
    if (screen === 'browse') renderBrowse();
    if (screen === 'themes') renderThemes();
    if (screen === 'profile') renderProfile();
    if (scene) renderBadge();
    $('themes').hidden = screen !== 'themes';
    profileEl.hidden = screen !== 'profile';
    browseEl.hidden = screen !== 'browse';
    startForm.hidden = screen !== 'start';
    quizEl.hidden = screen !== 'quiz';
    doneEl.hidden = screen !== 'done';
  }
  startForm.addEventListener('submit', (e) => {
    e.preventDefault();
    if (toTests()) { location.href = 'test.html'; return; }
    if (isSurvival()) {
      deck = shuffled(WHICH.vocab());
      survival = true;
      lives = 3;
      survived = 0;
    } else {
      deck = buildDeck(pool(), Math.min(QUIZ_LEN, pool().length));
      survival = false;
    }
    history = [];
    asked = 0;
    show('quiz');
    if (survival) { renderHearts(); q$('hearts').hidden = false; }
    else q$('hearts').hidden = true;
    window.EMT_SCENE?.round(deck.length);   // the helicopter comes once a round (js/scene.js)
    window.EMT_SCENE?.drive();   // off to the first stop while the first card is read
    nextQuestion();
  });

  function nextQuestion() {
    question = deck.pop();
    asked++;
    answered = false;
    q$('progress').textContent = survival
      ? t('survival.progress', { n: survived })
      : t('quiz.progress', { n: asked, total: asked + deck.length });
    q$('topic').textContent = t('quiz.topic.' + question.topic);
    q$('prompt').textContent = question.prompt;
    showFocus();
    q$('result').hidden = q$('override').hidden = true;
    q$('reveal').textContent = t(survival ? 'survival.reveal' : 'quiz.reveal');
    guessInput.value = '';
    guessInput.disabled = false;
    submitBtn.disabled = true;
    submitBtn.hidden = q$('reveal').hidden = false;
    q$('next').hidden = true;
    guessInput.focus();
  }

  // guess: the typed text, or null when they gave up. Each idea in `keys`
  // shows as found or missing, then the model answer; "I was right"
  // overrules a wrong verdict.
  function finish(guess) {
    answered = true;
    const result = guess === null ? null : GRADE.grade(question, guess);
    const right = !!result?.right;
    // Part of a list earns part of a point: one of two prefixes is half.
    const score = right ? 1 : result?.credit ?? 0;
    history.push({ question, right, score, given: guess && guess.trim(), answer: question.answer });
    STATS.record(question.id, score);
    if (survival) {
      if (score >= 1) { survived++; pulseHearts(); }
      else { lives--; loseHeart(); }
    }
    window.EMT_SCENE?.react(right ? 'right' : score ? 'partial' : 'wrong');   // round the ambulance (js/scene.js)
    window.EMT_SCENE?.drive();   // the ambulance leaves for its next stop
    const verdict = q$('verdict');
    verdict.className = 'quiz-verdict ' + (right ? 'right' : score ? 'partial' : 'wrong');
    verdict.textContent = !result ? t('quiz.textRevealed')
      : right ? t('quiz.textCorrect')
      : result.forbidden.length ? t('quiz.textForbidden', { words: result.forbidden.join(', ') })
      : score ? t('quiz.textPartial', { n: result.missed.length, points: GRADE.points(score) })
      : t('quiz.textMissing', { n: result.missed.length });
    q$('keys').replaceChildren(...(result ? question.keys.map((idea, i) => {
      const li = document.createElement('li');
      li.className = result.hit.includes(i) ? 'right' : 'wrong';
      li.textContent = t(result.hit.includes(i) ? 'quiz.keyFound' : 'quiz.keyMissing', { idea: idea[0] });
      return li;
    }) : []));
    q$('keys').hidden = !result;
    q$('answer').textContent = t('quiz.textAnswer', { answer: question.answer });
    q$('explain').textContent = question.explain ?? '';
    q$('explain').hidden = !question.explain;
    const src = SOURCES[question.source];
    q$('source').textContent = t('quiz.source', { title: src.title });
    // A printed source (the notecards' textbook) has no link.
    const href = question.url ?? src.url;
    if (href) q$('source').href = href; else q$('source').removeAttribute('href');
    q$('override').hidden = survival || !result || right;
    q$('result').hidden = false;
    q$('reveal').hidden = submitBtn.hidden = true;
    guessInput.disabled = true;
    q$('next').textContent = t(!deck.length || (survival && lives <= 0) ? 'quiz.finish' : 'quiz.next');
    q$('next').hidden = false;
    q$('next').focus();
  }

  function submit() {
    if (!answered && guessInput.value.trim()) finish(guessInput.value);
  }
  submitBtn.addEventListener('click', submit);
  q$('guess-form').addEventListener('submit', (e) => { e.preventDefault(); submit(); });
  guessInput.addEventListener('input', () => { submitBtn.disabled = !guessInput.value.trim(); });
  q$('reveal').addEventListener('click', () => { if (!answered) finish(null); });
  q$('override').addEventListener('click', () => {
    Object.assign(history[history.length - 1], { right: true, score: 1, overruled: true });
    STATS.overrule(question.id);
    window.EMT_SCENE?.react('right');
    q$('verdict').className = 'quiz-verdict right';
    q$('verdict').textContent = t('quiz.textOverruled');
    q$('override').hidden = true;
    q$('next').focus();
  });
  function showFocus() {
    const on = FOCUS.has(question.id);
    q$('focus').textContent = t(on ? 'quiz.unfocus' : 'quiz.focus');
    q$('focus').title = t(on ? 'quiz.unfocusTip' : 'quiz.focusTip');
    q$('focus').setAttribute('aria-pressed', on);
  }
  q$('focus').addEventListener('click', () => { FOCUS.toggle(question.id); showFocus(); });
  q$('next').addEventListener('click', () => {
    if (survival && lives <= 0) finishQuiz();
    else if (deck.length) nextQuestion();
    else finishQuiz();
  });
  q$('quit').addEventListener('click', () => show('start'));
  $('done-again').addEventListener('click', () => show('start'));

  function finishQuiz() {
    const wasSurvival = survival, svCount = survived;
    const right = GRADE.total(history), total = history.length;
    if (wasSurvival) {
      const cleared = !deck.length && lives > 0;
      $('done').querySelector('h2').textContent = t(cleared ? 'survival.cleared' : 'survival.gameover');
      $('done-score').textContent = t(cleared ? 'survival.victory' : 'survival.score', { n: svCount, total });
    } else {
      $('done').querySelector('h2').textContent = t('done.title');
      $('done-score').textContent = t('done.score', { right: GRADE.points(right), total, pct: Math.round((100 * right) / total) });
    }
    const topics = [...new Set(history.map((h) => h.question.topic))];
    $('done-topics').replaceChildren(...topics.map((topic) => {
      const of = history.filter((h) => h.question.topic === topic);
      const li = document.createElement('li');
      li.textContent = t('done.topic', {
        topic: t('quiz.topic.' + topic), right: GRADE.points(GRADE.total(of)), total: of.length });
      return li;
    }));
    $('done-list').replaceChildren(...history.map((h, i) => {
      const li = document.createElement('li');
      li.className = h.right ? 'right' : h.score ? 'partial' : 'wrong';
      const prompt = document.createElement('p');
      prompt.className = 'done-prompt';
      prompt.textContent = t('done.number', { n: i + 1 }) + ' ' + h.question.prompt;
      const detail = document.createElement('p');
      detail.className = 'done-detail';
      detail.textContent = t(h.overruled ? 'done.overruled' : h.right ? 'done.rightText'
        : h.score ? 'done.partial' : h.given ? 'done.wrong' : 'done.revealed',
        { given: h.given, answer: h.answer, points: GRADE.points(h.score) });
      li.append(prompt, detail);
      return li;
    }));
    const award = EMT_PROGRESS.award(right / total, null, wasSurvival ? svCount : undefined);
    if (award.unlocked.length) newUnlocks = award.unlocked.slice();
    if (wasSurvival) award.gameLabel = 'reward.survived';
    $('done-reward').replaceChildren(REWARD.panel(award, scene && useTheme));
    q$('hearts').hidden = true;
    survival = false;
    show('done');
    $('done-again').focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }

  // Browse: every question of the chosen set with its answer, in bank
  // order, narrowed by a filter on the words of the question, answer and
  // topic, each with a focus toggle.
  const browseList = $('browse-list'), browseFilter = $('browse-filter');
  const focusLabel = (btn, id) => {
    const on = FOCUS.has(id);
    btn.textContent = t(on ? 'quiz.unfocus' : 'quiz.focus');
    btn.title = t(on ? 'quiz.unfocusTip' : 'quiz.focusTip');
    btn.setAttribute('aria-pressed', on);
  };
  const el = (tag, className, text) => Object.assign(document.createElement(tag), { className, textContent: text ?? '' });
  function renderBrowse() {
    $('browse-title').textContent = which === 'coursework' && chapter !== 'all'
      ? t('cards.chapter.one', { ch: COURSE_CHAPTERS[chapter], topic: t('quiz.topic.' + chapter), n: pool().length })
      : t('cards.which.' + which, { n: pool().length });
    browseList.replaceChildren(...pool().map((q) => {
      const li = el('li', 'browse-item');
      li.dataset.id = q.id;
      li.dataset.text = GRADE.tokens([q.prompt, q.answer, t('quiz.topic.' + q.topic)].join(' ')).join(' ');
      const head = el('div', 'quiz-head');
      head.append(el('span', 'quiz-topic', t('quiz.topic.' + q.topic)), historyOf(q));
      const tools = el('span', 'browse-tools');
      const star = el('button', 'quiz-focus');
      star.type = 'button';
      focusLabel(star, q.id);
      star.addEventListener('click', () => { FOCUS.toggle(q.id); focusLabel(star, q.id); });
      tools.append(star);
      head.append(tools);
      li.append(head, el('p', 'browse-prompt', q.prompt), el('p', 'browse-answer', q.answer));
      if (q.explain) li.append(el('p', 'quiz-explain', q.explain));
      const src = SOURCES[q.source], link = el('a', 'quiz-source', t('quiz.source', { title: src.title }));
      const href = q.url ?? src.url;
      if (href) Object.assign(link, { href, target: '_blank', rel: 'noopener' });
      li.append(link);
      return li;
    }));
    filterBrowse();
  }
  // Your past results on a card, oldest first: a dot each (green right,
  // amber partly, red missed) and the points out of the tries.
  function historyOf(q) {
    const past = STATS.of(q.id);
    const box = el('span', 'browse-history');
    if (!past.length) { box.textContent = t('browse.never'); return box; }
    box.append(...past.map((s) => el('span', 'dot ' + (s === 1 ? 'right' : s ? 'partial' : 'wrong'))),
      el('span', 'browse-tally', t('browse.tally', { right: GRADE.points(past.reduce((a, b) => a + b, 0)), n: past.length })));
    box.title = t('browse.historyTip');
    return box;
  }

  // Every filter word must start a word of the card.
  function filterBrowse() {
    const want = GRADE.tokens(browseFilter.value);
    let shown = 0;
    for (const li of browseList.children) {
      const words = ' ' + li.dataset.text;
      li.hidden = !want.every((w) => words.includes(' ' + w));
      shown += !li.hidden;
    }
    $('browse-count').textContent = t('browse.count', { n: shown, total: browseList.children.length });
  }
  browseFilter.addEventListener('input', filterBrowse);
  $('start-browse').addEventListener('click', () => {
    browseFilter.value = '';
    show('browse');
    browseFilter.focus();
  });
  $('browse-back').addEventListener('click', () => show('start'));

  // The art demo (EMT_SCENE.demo() in the console, js/scene.js): the street
  // alone, every animation in turn, then back to whatever was showing.
  // Arrow keys change the scenery; Esc leaves. (A click doesn't: it takes
  // one to move the keys from the console to the page.)
  let demoFrom = null;
  function demoKey(e) {
    if (e.key === 'Escape') scene.demo(false);
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      const ids = scene.levels, i = ids.indexOf(scene.level);
      scene.setLevel(ids[(i + (e.key === 'ArrowRight' ? 1 : ids.length - 1)) % ids.length]);
    } else return;
    e.preventDefault();
    e.stopPropagation();   // the dev art page may be open underneath
  }
  window.addEventListener('emt-demo', () => {
    const on = scene.demoing;
    if (on === document.body.classList.contains('demo')) return;   // called again: only the tour restarts
    document.body.classList.toggle('demo', on);
    if (on) {
      demoFrom = scene.level;
      addEventListener('keydown', demoKey, true);
      return;
    }
    removeEventListener('keydown', demoKey, true);
    // The demo previews every theme; a locked one isn't kept.
    if (!EMT_PROGRESS.unlocked(scene.level)) scene.setLevel(EMT_PROGRESS.allowed(demoFrom));
    if (!$('themes').hidden) renderThemes();
  });

  // For tools/check.py. Not used by the page itself.
  window.CARDS_DEBUG = { renderThemes, pool: POOL, chosen: pool, question: () => question, deck: () => deck, buildDeck, survival: () => survival };
})();
