/* The progress UI over js/progress.js, for the notecards (cards.html) and
 * the practice tests (test.html): a theme's tile art (its terrain from
 * img/scenery, or a padlock), the XP bar to the next level, the results
 * screen's rewards panel and the level-up popup with confetti. */
window.REWARD = (() => {
  const t = (key, vars = {}) => (I18N[key] ?? key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? '');
  const el = (tag, className, text) => Object.assign(document.createElement(tag), { className, textContent: text ?? '' });
  const P = window.EMT_PROGRESS;
  const MOTION = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const BAR_MS = 900;            // one fill of the bar (css .xp-fill transition)

  // A theme's tile: its terrain, shot from the real street by
  // tools/thumbs.py (`make thumbs` -> img/scenery/<id>.png, 1x art shown
  // pixelated), or for a locked theme a pixel padlock instead.
  function themeArt(id, locked = false) {
    if (locked) {
      const box = el('div', 'theme-art theme-lock');
      box.innerHTML = LOCK;
      return box;
    }
    return Object.assign(document.createElement('img'), { className: 'theme-art', src: `img/scenery/${id}.png`, alt: '' });
  }
  // A 12x14 pixel padlock: shackle, body, keyhole (in currentColor).
  const LOCK = '<svg viewBox="0 0 12 14" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="'
    + 'M3 0h6v1H3zM2 1h1v5H2zM9 1h1v5H9zM3 1h1v1H3zM8 1h1v1H8z'      // shackle
    + 'M0 6h12v8H0z"/>'                                              // body
    + '<path fill="var(--page)" d="M5 8h2v2H5zM5.5 10h1v2h-1z"/></svg>';            // keyhole

  // A compact pixel font (5 rows, variable width) for the level-up title.
  const PXF = {
    L: [4, 8, 8, 8, 8, 15], E: [4, 15, 8, 14, 8, 15], V: [5, 17, 17, 17, 10, 4],
    U: [5, 17, 17, 17, 17, 14], P: [4, 14, 9, 14, 8, 8], ' ': [3],
  };
  function pixelText(str) {
    let x = 0, d = '';
    for (const ch of str) {
      const f = PXF[ch];
      if (!f) { x += 3; continue; }
      const w = f[0];
      for (let y = 0; y < 5 && y + 1 < f.length; y++) {
        const row = f[y + 1];
        for (let bx = 0; bx < w; bx++) if (row & (1 << (w - 1 - bx))) d += `M${x + bx} ${y}h1v1h-1z`;
      }
      x += w + 1;
    }
    const svg = el('div', 'levelup-pixel');
    svg.innerHTML = `<svg viewBox="0 0 ${x - 1} 5" shape-rendering="crispEdges" role="img" aria-label="${str}"><path fill="currentColor" d="${d}"/></svg>`;
    return svg;
  }

  // The XP bar: "Level n", the fill to the next level and the XP.
  function bar(st) {
    const box = el('div', 'xp');
    const head = el('div', 'xp-head');
    const level = el('b', 'xp-level', t('progress.level', { n: st.level }));
    const nums = el('span', 'xp-nums');
    head.append(level, nums);
    const track = el('div', 'xp-track');
    track.setAttribute('role', 'progressbar');
    track.setAttribute('aria-valuemin', '0');
    track.setAttribute('aria-valuemax', '100');
    const fill = el('div', 'xp-fill');
    track.append(fill);
    box.append(head, track);
    box.show = (s, animate) => {
      const pct = Math.max(0, Math.min(100, (100 * (s.xp - s.from)) / (s.to - s.from)));
      level.textContent = t('progress.level', { n: s.level });
      nums.textContent = t('progress.xp', { xp: s.xp - s.from, to: s.to - s.from });
      fill.style.transition = animate ? '' : 'none';
      fill.style.width = pct + '%';
      track.setAttribute('aria-valuenow', String(Math.round(pct)));
      track.setAttribute('aria-label', t('progress.level', { n: s.level }) + ', ' + nums.textContent);
      if (!animate) void fill.offsetWidth;          // the jump lands before any transition after it
    };
    box.show(st, false);
    return box;
  }

  // The results screen's panel for one award (EMT_PROGRESS.award): each
  // line of the payout (the streak's only while there is one), the total, then the bar filling from before to
  // after (through each level gained), then any theme unlocked.
  function panel(r, onUse) {
    const box = el('section', 'reward');
    box.append(el('h3', 'reward-title', t('reward.title')));
    const rows = el('dl', 'reward-rows');
    const row = (label, amount, cls = '') => {
      const dt = el('dt', cls, label), dd = el('dd', cls, amount);
      rows.append(dt, dd);
    };
    row(t(r.gameLabel || 'reward.game'), t('reward.amount', { n: r.game }));
    if (r.daily) {
      row(t('reward.daily'), t('reward.amount', { n: r.daily }));
      if (r.streakBonus) row(t('reward.streak', { x: r.multiplier.toFixed(1), n: r.streak }), t('reward.amount', { n: r.streakBonus }), 'reward-streak');
    }
    row(t('reward.total'), t('reward.amount', { n: r.total }), 'reward-total');
    const xp = bar(r.before);
    const up = el('p', 'reward-levelup', t('reward.levelUp', { n: r.after.level }));
    up.hidden = true;
    const unlocks = el('ul', 'reward-unlocks');
    unlocks.hidden = true;
    unlocks.append(...r.unlocked.map((id) => {
      const li = el('li', 'reward-unlock');
      li.append(themeArt(id), el('span', '', t('reward.unlocked', { theme: t('level.' + id) })));
      if (onUse) {
        const use = el('button', 'reward-use', t('reward.use'));
        use.type = 'button';
        use.addEventListener('click', () => { onUse(id); use.disabled = true; use.textContent = t('reward.inUse'); });
        li.append(use);
      }
      return li;
    }));
    box.append(rows, xp, up, unlocks);
    // Fill: to the end of each level passed, jump to its start, on to after.
    const steps = [];
    for (let l = r.before.level; l < r.after.level; l++) {
      const end = P.standing(xpAt(l + 1) - 1);           // level l, full
      steps.push({ ...end, xp: end.to }, P.standing(end.to));
    }
    steps.push(r.after);
    const done = () => {
      up.hidden = r.after.level === r.before.level;
      unlocks.hidden = !r.unlocked.length;
      if (!up.hidden) setTimeout(() => levelUp(r, onUse), MOTION ? 150 : 300);   // (after the screen has its focus)
    };
    if (!MOTION) { xp.show(r.after, false); done(); return box; }
    let i = 0;
    const next = () => {
      if (i >= steps.length) { done(); return; }
      const s = steps[i++];
      const jump = i > 1 && steps[i - 2].xp === s.xp;      // a level's start: no fill back down
      xp.show(s, !jump);
      setTimeout(next, jump ? 30 : BAR_MS);
    };
    setTimeout(next, 400);       // after the card has shown
    return box;
  }
  // The level-up popup: a big card over a dimmed page, the new level, any
  // theme it unlocked (with Use it on the notecards), confetti in the
  // theme's colours (none with reduced motion). Continue, Esc or a click
  // outside closes it, and focus goes back where it was.
  function levelUp(r, onUse) {
    document.querySelector('.levelup')?.remove();
    const back = document.activeElement;
    const shade = el('div', 'levelup');
    const card = el('div', 'levelup-card');
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-modal', 'true');
    card.setAttribute('aria-labelledby', 'levelup-title');
    const title = pixelText(t('levelup.title'));
    title.id = 'levelup-title';
    card.append(title, el('p', 'levelup-level', String(r.after.level)));
    if (r.unlocked.length) {
      card.append(el('p', 'levelup-new', t('levelup.unlocked')));
      const list = el('div', 'levelup-themes');
      list.append(...r.unlocked.map((id) => {
        const item = el('div', 'levelup-theme');
        item.append(themeArt(id), el('span', 'levelup-name', t('level.' + id)));
        if (onUse) {
          const use = el('button', 'levelup-use', t('reward.use'));
          use.type = 'button';
          use.addEventListener('click', () => { onUse(id); close(); });
          item.append(use);
        }
        return item;
      }));
      card.append(list);
    }
    const go = el('button', 'levelup-continue', t('levelup.continue'));
    go.type = 'button';
    card.append(go);
    shade.append(card);
    let fx = null;
    function close() {
      fx?.stop();
      removeEventListener('keydown', key);
      shade.remove();
      back?.focus?.({ preventScroll: true });
    }
    const key = (e) => { if (e.key === 'Escape') { e.preventDefault(); close(); } };
    go.addEventListener('click', close);
    shade.addEventListener('click', (e) => { if (e.target === shade) close(); });
    addEventListener('keydown', key);
    document.body.append(shade);
    go.focus({ preventScroll: true });
    if (MOTION) fx = confetti(shade);
  }

  // Confetti: paper bits in the theme's colours bursting up from two low
  // points and fluttering down, on a canvas over the popup's shade.
  const CONFETTI_N = 180, CONFETTI_MS = 4200;
  function confetti(host) {
    const c = el('canvas', 'levelup-confetti'), g = c.getContext('2d');
    host.prepend(c);
    const css = getComputedStyle(document.documentElement);
    const colours = ['--accent', '--flag', '--right', '--wrong', '--partial', '--link']
      .map((v) => css.getPropertyValue(v).trim()).filter(Boolean);
    const dpr = window.devicePixelRatio || 1;
    const fit = () => { c.width = innerWidth * dpr; c.height = innerHeight * dpr; };
    fit();
    addEventListener('resize', fit);
    const bits = Array.from({ length: CONFETTI_N }, (_, i) => {
      const left = i % 2, a = (left ? -1 : 1) * (0.25 + Math.random() * 0.55) - Math.PI / 2 + (left ? 0.15 : -0.15);
      const v = 9 + Math.random() * 9;
      return { x: innerWidth * (left ? 0.18 : 0.82), y: innerHeight * 0.95, vx: Math.cos(a) * v, vy: Math.sin(a) * v,
        w: 5 + Math.random() * 6, h: 3 + Math.random() * 4, r: Math.random() * 6, vr: (Math.random() - 0.5) * 0.4,
        flip: Math.random() * 6, colour: colours[i % colours.length], delay: Math.random() * 250 };
    });
    const t0 = performance.now();
    let raf = 0, last = t0;
    function frame(now) {
      const dt = Math.min(2, (now - last) / 16.7);
      last = now;
      const age = now - t0;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.clearRect(0, 0, innerWidth, innerHeight);
      g.globalAlpha = Math.max(0, Math.min(1, (CONFETTI_MS - age) / 800));
      for (const b of bits) {
        if (age < b.delay) continue;
        b.vy += 0.32 * dt; b.vx *= 0.985 ** dt; b.vy = Math.min(b.vy, 4 + Math.sin(b.flip) * 1.5);
        b.x += b.vx * dt + Math.sin(b.flip) * 0.6; b.y += b.vy * dt; b.r += b.vr * dt; b.flip += 0.12 * dt;
        g.save();
        g.translate(b.x, b.y);
        g.rotate(b.r);
        g.scale(1, Math.cos(b.flip));                  // the paper turning over
        g.fillStyle = b.colour;
        g.fillRect(-b.w / 2, -b.h / 2, b.w, b.h);
        g.restore();
      }
      if (age < CONFETTI_MS) raf = requestAnimationFrame(frame); else stop();
    }
    function stop() { cancelAnimationFrame(raf); removeEventListener('resize', fit); c.remove(); }
    raf = requestAnimationFrame(frame);
    return { stop };
  }

  // Total XP that reaches level l.
  function xpAt(l) { let x = 0; while (P.standing(x).level < l) x = P.standing(x).to; return x; }

  return { themeArt, bar, panel, levelUp };
})();
