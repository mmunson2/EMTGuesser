/* Dev art (cards.html): a page listing every sprite of one scenery level -
 * its pixel titles, button icons (js/icons.js) and street scenery and sky
 * (js/scenery.js), with tabs to switch level - with its size and the file name a replacement should
 * use (<id>.png), and a pixel editor for each. Edits are kept in
 * localStorage (ART_KEY) and put into the running page at once (the
 * scene through EMT_SCENE.setArt, icons and titles as SVG symbols);
 * Download gives the PNG to hand back. Ported from TimelineGuesser's
 * dev art page. Also injects the icon symbols every page tile uses. */
(function () {
  'use strict';

  // Everything shown is the current scenery level's (js/scene.js): its
  // sprites, sky, buttons and titles, each level in its own palette. Ids
  // are logo, icon-<name>, scene-<name>, sky-<name> in vaporwave and
  // <level>-logo, <level>-icon-<name>... in the others, so a downloaded PNG
  // says which level it's for.
  var NO_ICONS = { svg: '', info: { family: {}, logo: { w: 0, h: 0 }, px: {}, tiles: {}, titles: [], colours: [] } };
  function sceneData() {
    return (window.EMT_SCENE && window.EMT_SCENE.data) || window.SCENERY_LEVELS?.vaporwave || { palette: {}, colours: [], sprites: {}, sky: {}, look: {} };
  }
  function sceneLevel() {
    return (window.EMT_SCENE && window.EMT_SCENE.level) || document.documentElement.dataset.level || 'vaporwave';
  }
  function iconData() { var L = window.ICON_LEVELS || {}; return L[LEVEL] || L.vaporwave || NO_ICONS; }
  /** A copy: edits resize the titles in it. */
  function iconInfo() { return JSON.parse(JSON.stringify(iconData().info)); }
  var LEVEL = sceneLevel(), SCENE = sceneData(), SKY_ART = SCENE.sky || {}, ICON_INFO = iconInfo();
  /** This level's id for `base` (logo, icon-x, scene-x, sky-x), and back. */
  function levelId(base) { return (LEVEL === 'vaporwave' ? '' : LEVEL + '-') + base; }
  function baseOf(id) { return LEVEL !== 'vaporwave' && id.indexOf(LEVEL + '-') === 0 ? id.slice(LEVEL.length + 1) : id; }
  function sceneId(kind, name) { return levelId(kind + '-' + name); }
  /** [_, kind, name] of a scene or sky id of this level. */
  function sceneOf(id) { return /^(scene|sky)-(.+)$/.exec(baseOf(id)); }
  var SCENE_SCALE = 3;           // the street's screen px per art px (js/scene.js, wide screens)

  // The icon symbols, once, for every <use href="#ico-..."> on the page.
  var sprites = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  sprites.setAttribute('aria-hidden', 'true');
  sprites.style.position = 'absolute';
  sprites.style.width = sprites.style.height = '0';
  sprites.innerHTML = iconData().svg;
  document.body.insertBefore(sprites, document.body.firstChild);
  function sizeLogo() {
    var svg = document.querySelector('.bar .logo-art');
    if (svg) { svg.setAttribute('viewBox', '0 0 ' + ICON_INFO.logo.w + ' ' + ICON_INFO.logo.h);
      svg.setAttribute('width', ICON_INFO.logo.w * 2); svg.setAttribute('height', ICON_INFO.logo.h * 2); }
  }
  sizeLogo();

  function $(id) { return document.getElementById(id); }
  function clamp(x, lo, hi) { return Math.max(lo, Math.min(hi, x)); }
  function t(key, vars) {
    return (window.I18N[key] ?? key).replace(/\{(\w+)\}/g, function (_, k) { return vars && vars[k] != null ? vars[k] : ''; });
  }
  var dev = $('dev');

  /* ---- Art as data: { w, h, px } with px an Int8Array of palette indices
   * (tools/palette.py, 32 colours; -1 clear). Every sprite has an original
   * (from the generated files) and may have an override drawn in the
   * editor, kept in localStorage and applied over the page's art. */
  var CODES = '0123456789abcdefghijklmnopqrstuv';
  var ICON_COLOURS = ICON_INFO.colours;
  var INK = 0;                    // every palette's first colour, the outline
  var ART_KEY = 'emtguesser.art';

  /** pal: the palette its indices are into. */
  function blankArt(w, h, pal) { var px = new Int8Array(w * h); px.fill(-1); return { w: w, h: h, px: px, pal: pal }; }
  function artFromCodes(w, h, codes, pal) {
    var a = blankArt(w, h, pal || ICON_COLOURS);
    for (var i = 0; i < a.px.length; i++) a.px[i] = codes.charAt(i) === '.' ? -1 : CODES.indexOf(codes.charAt(i));
    return a;
  }
  function artToCodes(a) {
    var s = '';
    for (var i = 0; i < a.px.length; i++) s += a.px[i] < 0 ? '.' : CODES.charAt(a.px[i]);
    return s;
  }
  /** A scenery/sky sprite's own art (keys into SCENE.palette), at its own
   * size: js/scene.js keeps that in w0/h0 once an edit has resized it. */
  function artFromSprite(sp) {
    var a = blankArt(sp.w0 ?? sp.w, sp.h0 ?? sp.h, SCENE.colours);
    for (var i = 0; i < sp.px.length; i++) {
      var ch = sp.px.charAt(i);
      a.px[i] = ch === '.' ? -1 : SCENE.colours.indexOf(SCENE.palette[ch]);
    }
    return a;
  }
  function copyArt(a) { return { w: a.w, h: a.h, px: new Int8Array(a.px), pal: a.pal }; }
  function artCanvas(a, scale) {
    var c = document.createElement('canvas'), g;
    scale = scale || 1;
    c.width = a.w * scale; c.height = a.h * scale;
    g = c.getContext('2d');
    for (var i = 0; i < a.px.length; i++) {
      if (a.px[i] < 0) continue;
      g.fillStyle = a.pal[a.px[i]];
      g.fillRect((i % a.w) * scale, Math.floor(i / a.w) * scale, scale, scale);
    }
    return c;
  }
  /** SVG paths for the art, one per colour, as runs along each row. */
  function artPaths(a, ox, oy) {
    var by = {};
    for (var y = 0; y < a.h; y++) {
      for (var x = 0; x < a.w; ) {
        var c = a.px[y * a.w + x];
        if (c < 0) { x++; continue; }
        var s = x;
        while (x < a.w && a.px[y * a.w + x] === c) x++;
        (by[c] = by[c] || []).push('M' + (s + ox) + ' ' + (y + oy) + 'h' + (x - s) + 'v1h-' + (x - s) + 'z');
      }
    }
    return Object.keys(by).map(function (c) { return '<path fill="' + a.pal[c] + '" d="' + by[c].join('') + '"/>'; }).join('');
  }
  function iconMarkup(a, family) {   // as tools/icons.py's symbol(): bevelled tile, art inset 1px
    var tile = ICON_INFO.tiles[family] || ICON_INFO.tiles.other;
    return '<rect width="18" height="18" fill="' + tile[2] + '"/><rect width="17" height="17" fill="' + tile[1] + '"/>' +
      '<rect x="1" y="1" width="16" height="16" fill="' + tile[0] + '"/>' + artPaths(a, 1, 1);
  }

  /** Every editable sprite of this level: id (the file name) -> its original art. */
  var ART_ORIGINAL = {};
  var TITLE_IDS = [];               // the pixel titles' base ids (TITLES in tools/icons.py)
  function isTitle(id) { return TITLE_IDS.indexOf(baseOf(id)) >= 0; }
  function isIcon(id) { return baseOf(id).indexOf('icon-') === 0; }
  function originals() {
    Object.keys(ART_ORIGINAL).forEach(function (id) { delete ART_ORIGINAL[id]; });
    TITLE_IDS = ICON_INFO.titles || [];
    TITLE_IDS.forEach(function (k) {
      var ti = ICON_INFO[k];
      if (ti && ti.px) ART_ORIGINAL[levelId(k)] = artFromCodes(ti.w, ti.h, ti.px, ICON_COLOURS);
    });
    Object.keys(ICON_INFO.px).forEach(function (k) { ART_ORIGINAL[levelId('icon-' + k)] = artFromCodes(16, 16, ICON_INFO.px[k], ICON_COLOURS); });
    Object.keys(SCENE.sprites).forEach(function (k) { ART_ORIGINAL[sceneId('scene', k)] = artFromSprite(SCENE.sprites[k]); });
    Object.keys(SKY_ART).forEach(function (k) { ART_ORIGINAL[sceneId('sky', k)] = artFromSprite(SKY_ART[k]); });
  }
  originals();

  function loadArt() {
    try { return JSON.parse(localStorage.getItem(ART_KEY)) || {}; } catch (e) { return {}; }
  }
  function storeArt(id, a) {
    var all = loadArt();
    if (a) all[id] = { w: a.w, h: a.h, px: artToCodes(a) }; else delete all[id];
    try { localStorage.setItem(ART_KEY, JSON.stringify(all)); } catch (e) { /* kept for this visit only */ }
    artOverrides[id] = a ? copyArt(a) : undefined;
  }
  var artOverrides = {};
  function currentArt(id) { return copyArt(artOverrides[id] || ART_ORIGINAL[id]); }
  function sameArt(a, b) { return a.w === b.w && a.h === b.h && artToCodes(a) === artToCodes(b); }
  function isOriginal(id, a) { return sameArt(a, ART_ORIGINAL[id]); }

  /** Puts art into the running page: the scene's sprite or cloud, or the
   * icon / title SVG symbol. A scene sprite's original art clears the
   * override instead, so the scene draws its own (recoloured by phase and
   * weather, at its own size). */
  function applyArt(id, a) {
    if (!ART_ORIGINAL[id]) return;                   // another level's
    var base = baseOf(id), dash = base.indexOf('-'), group = dash < 0 ? base : base.slice(0, dash), name = base.slice(dash + 1);
    var sm = sceneOf(id);
    if (sm) {
      if (window.EMT_SCENE) {
        if (isOriginal(id, a)) window.EMT_SCENE.setArt(sm[2], null);
        else window.EMT_SCENE.setArt(sm[2], artCanvas(a), a.w, a.h);
      }
    } else if (group === 'icon') {
      var sym = document.getElementById('ico-' + name);
      if (sym) sym.innerHTML = iconMarkup(a, ICON_INFO.family[name]);
    } else if (TITLE_IDS.indexOf(group) >= 0) {
      var title = document.getElementById('ico-' + group);
      if (title) { title.setAttribute('viewBox', '0 0 ' + a.w + ' ' + a.h); title.innerHTML = artPaths(a, 0, 0); }
      ICON_INFO[group].w = a.w; ICON_INFO[group].h = a.h;
      if (group === 'logo') sizeLogo();
    }
  }
  /** Overrides saved on earlier visits (for this level only). */
  function applySaved() {
    var saved = loadArt();
    Object.keys(artOverrides).forEach(function (id) { delete artOverrides[id]; });
    Object.keys(saved).forEach(function (id) {
      var s = saved[id];
      if (!ART_ORIGINAL[id] || !s || typeof s.px !== 'string' || s.px.length !== s.w * s.h) return;
      artOverrides[id] = artFromCodes(s.w, s.h, s.px, ART_ORIGINAL[id].pal);
      applyArt(id, artOverrides[id]);
    });
  }
  applySaved();
  // Another level: its sprites, buttons, titles, palette and saved edits.
  // (Work in the editor is the old level's; it's left unsaved.)
  window.addEventListener('emt-level', function () {
    if (ed) { ed.saved = artToCodes(ed.art) + ed.art.w; leaveEditor(); }
    LEVEL = sceneLevel(); SCENE = sceneData(); SKY_ART = SCENE.sky || {};
    ICON_INFO = iconInfo(); ICON_COLOURS = ICON_INFO.colours;
    sprites.innerHTML = iconData().svg;
    sizeLogo();
    originals();
    applySaved();
    if (!dev.hidden) buildDev();
  });

  /* ---- The list */
  function devRow(title, preview, size, note) {
    var li = document.createElement('li');
    var art = document.createElement('div');
    art.className = 'dev-art';
    art.appendChild(preview);
    var text = document.createElement('div');
    text.innerHTML = '<code></code> <span class="dev-size"></span><p></p>';
    text.firstChild.textContent = title;
    text.children[1].textContent = size;
    text.lastChild.textContent = note;
    li.appendChild(art);
    li.appendChild(text);
    if (ART_ORIGINAL[title]) {                        // click to edit
      li.tabIndex = 0;
      li.setAttribute('role', 'button');
      li.setAttribute('aria-label', t('dev.edit', { name: title }));
      li.classList.add('dev-editable');
      if (artOverrides[title]) {
        li.classList.add('dev-edited');
        var tag = document.createElement('span');
        tag.className = 'dev-tag';
        tag.textContent = t('dev.edited');
        text.appendChild(tag);
      }
      li.addEventListener('click', function () { openEditor(title); });
      li.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openEditor(title); }
      });
    }
    return li;
  }

  function devSprite(id, scale) { return artCanvas(currentArt(id), scale); }

  function devUse(id, w, h) {
    var NS = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('width', w); svg.setAttribute('height', h);
    var use = document.createElementNS(NS, 'use');
    use.setAttribute('href', '#ico-' + id);
    svg.appendChild(use);
    return svg;
  }

  function devGroup(list, key, rows) {
    var h = document.createElement('h3');
    h.textContent = t('fmt.count', { name: t('dev.groups.' + key), n: rows.length });
    var ul = document.createElement('ul');
    ul.className = 'dev-list';
    rows.forEach(function (r) { ul.appendChild(r); });
    list.appendChild(h);
    list.appendChild(ul);
  }

  /** A theme the player has unlocked (js/progress.js): only those can be
   * edited; a special one (vaporwave) has no tab until unlocked. */
  function unlocked(name) { return !window.EMT_PROGRESS || EMT_PROGRESS.unlocked(name); }
  function hiddenTheme(name) {
    return !!window.EMT_PROGRESS && EMT_PROGRESS.THEMES.some(function (th) { return th.id === name && (th.hidden || th.special); }) && !unlocked(name);
  }
  /** One tab per scenery level; picking one switches the whole game to it
   * (js/scene.js), and the list to its art. Locked levels' tabs are
   * disabled, naming the level that unlocks them. */
  function buildLevelTabs() {
    var box = $('dev-levels'), all = (window.EMT_SCENE ? window.EMT_SCENE.levels : [LEVEL]).filter(function (n) { return !hiddenTheme(n); });
    var open = all.filter(unlocked);
    box.textContent = '';
    box.hidden = all.length < 2;
    all.forEach(function (name) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('role', 'tab');
      b.id = 'dev-tab-' + name;
      b.setAttribute('aria-controls', 'dev-list');
      b.setAttribute('aria-selected', String(name === LEVEL));
      b.tabIndex = name === LEVEL ? 0 : -1;
      b.dataset.level = name;
      b.textContent = unlocked(name) ? t('level.' + name) : '???';
      if (!unlocked(name)) {
        b.disabled = true;
        b.title = t('themes.lockedTip', { n: EMT_PROGRESS.themeLevel(name) });
      }
      b.addEventListener('click', function () {
        if (name === LEVEL || !window.EMT_SCENE || !unlocked(name)) return;
        window.EMT_SCENE.setLevel(name);
        var now = $('dev-levels').querySelector('[data-level="' + name + '"]');
        if (now) now.focus();
      });
      b.addEventListener('keydown', function (e) {   // arrows move between tabs
        var step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!step) return;
        e.preventDefault();
        var name2 = open[(open.indexOf(name) + step + open.length) % open.length];   // unlocked tabs only
        var next = box.querySelector('[data-level="' + name2 + '"]');
        next.click(); next = box.querySelector('[data-level="' + name2 + '"]'); if (next) next.focus();
      });
      box.appendChild(b);
    });
    $('dev-list').setAttribute('aria-labelledby', 'dev-tab-' + LEVEL);
  }

  /** (Re)builds the list, so edits show. */
  function buildDev() {
    var list = $('dev-list');
    list.textContent = '';
    buildLevelTabs();
    if (!unlocked(LEVEL)) {
      var p = document.createElement('p');
      p.className = 'sheet-line';
      p.textContent = t('dev.locked', { n: window.EMT_PROGRESS.themeLevel(LEVEL) });
      list.appendChild(p);
      return;
    }
    var info = ICON_INFO;
    devGroup(list, 'logo', TITLE_IDS.map(function (k) {
      var row = devRow(levelId(k), devUse(k, info[k].w * 2, info[k].h * 2), t('dev.size', info[k]), t('dev.' + k));
      row.classList.add('dev-wide');
      return row;
    }));
    devGroup(list, 'icons', Object.keys(info.family).map(function (k) {
      return devRow(levelId('icon-' + k), devUse(k, 36, 36), t('dev.size', { w: 16, h: 16 }), t('dev.ui.' + k));
    }));
    ['vehicle', 'rescue', 'fx', 'city', 'town', 'street', 'country', 'far', 'parked'].forEach(function (role) {
      devGroup(list, role, Object.keys(SCENE.sprites).filter(function (k) {
        var r = SCENE.sprites[k].role;
        return r === role || role === 'vehicle' && (r === 'wheel' || r === 'rotor');
      }).map(function (k) {
        var sp = SCENE.sprites[k];
        var note = sp.frame ? t('dev.frame.' + sp.frame, { wheels: (sp.wheels || []).map(function (p) { return p.join(','); }).join(' · '),
          mast: String(sp.mast), tail: String(sp.tail), skid: sp.skid, door: sp.door })
          : t('dev.roles.' + sp.role);
        return devRow(sceneId('scene', k), devSprite(sceneId('scene', k), SCENE_SCALE), t('dev.size', sp), note);
      }));
    });
    devGroup(list, 'sky', Object.keys(SKY_ART).map(function (k) {
      return devRow(sceneId('sky', k), devSprite(sceneId('sky', k), SCENE_SCALE), t('dev.size', SKY_ART[k]), t('dev.sky'));
    }));
  }

  function openDev() {
    buildDev();
    dev.hidden = false;
    $('dev-close').focus();
  }
  function closeDev() {
    if (!pe.hidden && !leaveEditor()) return;
    dev.hidden = true;
    $('dev-open').focus();
  }
  // While the sheet is open the page behind it is inert, so Tab stays in it.
  new MutationObserver(function () {
    document.querySelectorAll('body > header, body > main').forEach(function (el) { el.inert = !dev.hidden; });
  }).observe(dev, { attributes: true, attributeFilter: ['hidden'] });
  $('dev-open').addEventListener('click', openDev);
  $('dev-close').addEventListener('click', closeDev);
  dev.addEventListener('click', function (e) { if (e.target === dev) closeDev(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !dev.hidden) {
      e.stopImmediatePropagation();
      if (!pe.hidden) { if (shape) cancelShape(); else if (pencilAt) endStroke(); else leaveEditor(); } else closeDev();
    }
  }, true);

  /* ---- The pixel editor. One sprite at a time; tools pencil, line,
   * rectangle, circle (outline or filled) and flood fill, all in the
   * palette; right-click picks a colour. Use in the game saves it over the
   * game's art (localStorage); Download gives <id>.png at 1x. */
  var pe = $('pe'), peCanvas = $('pe-canvas'), peCtx = peCanvas.getContext('2d');
  var ed = null;                  // { id, art, saved (codes), undo: [], redo: [] }
  var peTool = 'pencil', peColour = INK, peZoom = 8, shape = null, peHover = null;
  var PE_STAGE = [560, 440];      // the room the drawing is fitted to on opening, px
  var PE_ZOOMS = [1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48];   // screen px per art pixel
  var PE_CANVAS_MAX = 8192;      // device px on the editor canvas's longer side (browsers' limit is about 16k)

  /** The swatches: the palette of the art being edited. */
  var shownPal = null;
  function buildPalette(pal) {
    if (pal === shownPal) return;
    shownPal = pal;
    var box = $('pe-palette');
    box.textContent = '';
    [-1].concat(pal.map(function (c, i) { return i; })).forEach(function (i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'pe-swatch' + (i < 0 ? ' pe-clear' : '');
      b.setAttribute('role', 'radio');
      b.dataset.colour = i;
      b.title = i < 0 ? t('pe.clear') : pal[i];
      if (i >= 0) b.style.background = pal[i];
      b.addEventListener('click', function () { pickColour(i); });
      box.appendChild(b);
    });
  }
  buildPalette(ICON_COLOURS);
  function pickColour(i) {
    peColour = i;
    Array.prototype.forEach.call($('pe-palette').children, function (b) {
      b.setAttribute('aria-checked', String(+b.dataset.colour === i));
    });
  }
  function pickTool(name) {
    peTool = name;
    Array.prototype.forEach.call($('pe-tools').children, function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.tool === name));
    });
  }
  Array.prototype.forEach.call($('pe-tools').children, function (b) {
    b.addEventListener('click', function () { pickTool(b.dataset.tool); });
  });
  pickTool('pencil');
  pickColour(INK);

  function openEditor(id) {
    if (!unlocked(LEVEL)) return;                  // a locked theme's art can't be changed
    var a = currentArt(id);
    ed = { id: id, art: a, saved: artToCodes(a) + a.w, undo: [], redo: [], zoom: 0 };
    if (a.pal !== shownPal) { buildPalette(a.pal); pickColour(INK); }
    // Only the logo of the titles shows outside a finished run.
    $('pe-play').hidden = isTitle(id) && baseOf(id) !== 'logo';
    $('dev-index').hidden = true;
    pe.hidden = false;
    $('pe-name').textContent = id + '.png';
    var fixed = isIcon(id);                           // icons are always 16x16
    $('pe-w').disabled = $('pe-h').disabled = fixed;
    peRefresh();
    $('pe-back').focus();
  }
  function dirty() { return ed && artToCodes(ed.art) + ed.art.w !== ed.saved; }
  /** Back to the list; false if the user keeps unsaved work. */
  function leaveEditor() {
    if (dirty() && !window.confirm(t('pe.discard', { name: ed.id + '.png' }))) return false;
    shape = null;
    pe.hidden = true;
    $('dev-index').hidden = false;
    var id = ed && ed.id;
    ed = null;
    buildDev();
    var row = id && Array.prototype.find.call(document.querySelectorAll('#dev-list li'), function (li) {
      return li.querySelector('code').textContent === id;
    });
    if (row) row.focus(); else $('dev-close').focus();
    return true;
  }
  $('pe-back').addEventListener('click', leaveEditor);

  function snapshot(before) {
    ed.undo.push(before || copyArt(ed.art));
    if (ed.undo.length > 200) ed.undo.shift();
    ed.redo.length = 0;
  }
  function undo(back) {
    var from = back ? ed.undo : ed.redo, to = back ? ed.redo : ed.undo;
    if (!from.length || strokeFrom) return;          // not mid-stroke: its pointerup commits it
    to.push(copyArt(ed.art));
    ed.art = from.pop();
    peRefresh();
  }
  $('pe-undo').addEventListener('click', function () { undo(true); });
  $('pe-redo').addEventListener('click', function () { undo(false); });

  /** The biggest zoom whose canvas stays inside what browsers will draw. */
  function peMaxZoom(a) {
    var side = Math.max(a.w, a.h) * (window.devicePixelRatio || 1);
    return PE_ZOOMS.filter(function (z, i) { return i === 0 || z * side <= PE_CANVAS_MAX; }).pop();
  }
  /** The canvas size: a whole number of screen px per art pixel - fitted
   * to the stage until the user zooms (ed.zoom), then theirs. Then the
   * buttons, the drawing and the preview. */
  function peRefresh() {
    var a = ed.art;
    if (ed.zoom) peZoom = ed.zoom;
    else {
      var room = Math.min(PE_STAGE[0], ($('pe-stage').clientWidth || PE_STAGE[0]) - 24);
      var fit = Math.floor(Math.min(room / a.w, PE_STAGE[1] / a.h));
      peZoom = PE_ZOOMS.filter(function (z) { return z <= Math.max(2, fit); }).pop();
    }
    peZoom = Math.min(peZoom, peMaxZoom(a));
    $('pe-zoom').textContent = t('fmt.zoom', { n: peZoom });
    $('pe-zoom-in').disabled = peZoom >= peMaxZoom(a);
    $('pe-zoom-out').disabled = peZoom <= PE_ZOOMS[0];
    var dpr = window.devicePixelRatio || 1;
    peCanvas.width = a.w * peZoom * dpr; peCanvas.height = a.h * peZoom * dpr;
    peCanvas.style.width = a.w * peZoom + 'px'; peCanvas.style.height = a.h * peZoom + 'px';
    $('pe-w').value = a.w; $('pe-h').value = a.h;
    $('pe-undo').disabled = !ed.undo.length;
    $('pe-redo').disabled = !ed.redo.length;
    $('pe-edited').hidden = !artOverrides[ed.id];
    $('pe-revert').disabled = !artOverrides[ed.id] && isOriginal(ed.id, a);
    var saveKey = dirty() || !artOverrides[ed.id] ? 'pe.key.save' : 'pe.key.saved';
    $('pe-save').title = t(saveKey);
    $('pe-save').setAttribute('aria-label', t(saveKey));
    $('pe-save').disabled = !dirty() && !!artOverrides[ed.id];
    peDraw();
    pePreview();
  }

  /** The editor's own colours, from the theme's tokens (css/styles.css). */
  var PE_COL = {};
  function readColours() {
    var css = getComputedStyle(document.documentElement);
    ['checker-a', 'checker-b', 'pe-grid', 'pe-grid-strong', 'pe-hover', 'scene-page', 'control'].forEach(function (k) {
      PE_COL[k] = css.getPropertyValue('--' + k).trim();
    });
  }
  function peDraw() {
    var a = ed.art, z = peZoom, dpr = window.devicePixelRatio || 1, g = peCtx;
    readColours();
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    var preview = shape ? shapePixels(shape) : null;
    for (var y = 0; y < a.h; y++) {
      for (var x = 0; x < a.w; x++) {
        var c = a.px[y * a.w + x];
        paintCell(x, y, preview && preview[y * a.w + x] ? peColour : c);
      }
    }
    if (gridOn() && z >= 4) {
      g.fillStyle = PE_COL['pe-grid'];
      for (var gx = 1; gx < a.w; gx++) g.fillRect(gx * z, 0, 1 / dpr, a.h * z);
      for (var gy = 1; gy < a.h; gy++) g.fillRect(0, gy * z, a.w * z, 1 / dpr);
      if (z >= 8) {                                    // every 8th line stronger
        g.fillStyle = PE_COL['pe-grid-strong'];
        for (gx = 8; gx < a.w; gx += 8) g.fillRect(gx * z, 0, 1 / dpr, a.h * z);
        for (gy = a.h - 8; gy > 0; gy -= 8) g.fillRect(0, gy * z, a.w * z, 1 / dpr);
      }
    }
    drawHover();
  }
  /** One art pixel's square in colour c (-1 clear: a checkerboard). */
  function paintCell(x, y, c) {
    var z = peZoom;
    peCtx.fillStyle = c < 0 ? PE_COL[(x + y) % 2 ? 'checker-a' : 'checker-b'] : ed.art.pal[c];
    peCtx.fillRect(x * z, y * z, z, z);
  }
  /** Repaints one cell as peDraw would (its square and the grid lines on
   * its left and top edges, which lie inside it), so moving the hover
   * cursor costs two cells, not the whole canvas. */
  function redrawCell(p) {
    var a = ed.art, z = peZoom, dpr = window.devicePixelRatio || 1, g = peCtx, x = p[0], y = p[1];
    if (x < 0 || y < 0 || x >= a.w || y >= a.h) return;
    paintCell(x, y, a.px[y * a.w + x]);
    if (!gridOn() || z < 4) return;
    g.fillStyle = PE_COL['pe-grid'];
    if (x > 0) g.fillRect(x * z, y * z, 1 / dpr, z);
    if (y > 0) g.fillRect(x * z, y * z, z, 1 / dpr);
    if (z < 8) return;
    g.fillStyle = PE_COL['pe-grid-strong'];
    if (x > 0 && x % 8 === 0) g.fillRect(x * z, y * z, 1 / dpr, z);
    if (y > 0 && (a.h - y) % 8 === 0) g.fillRect(x * z, y * z, z, 1 / dpr);
  }
  function drawHover() {
    if (!peHover || shape) return;
    var z = peZoom;
    peCtx.strokeStyle = PE_COL['pe-hover'];
    peCtx.lineWidth = 1;
    peCtx.strokeRect(peHover[0] * z + 0.5, peHover[1] * z + 0.5, z - 1, z - 1);
  }
  /** The hover cursor moved (to null: off the canvas). */
  function moveHover(p) {
    var was = peHover;
    if (was && p && was[0] === p[0] && was[1] === p[1]) return;
    peHover = p;
    if (was) redrawCell(was);
    drawHover();
  }
  function gridOn() { return $('pe-grid').getAttribute('aria-pressed') === 'true'; }
  function toggleGrid() {
    $('pe-grid').setAttribute('aria-pressed', String(!gridOn()));
    if (ed) peDraw();
  }
  $('pe-grid').addEventListener('click', toggleGrid);

  /** Zooms a step in (dir 1) or out (-1), keeping the art pixel under the
   * pointer (or the stage's centre) where it is. */
  function peZoomBy(dir, clientX, clientY) {
    var i = PE_ZOOMS.indexOf(peZoom), next = Math.min(PE_ZOOMS[clamp(i + dir, 0, PE_ZOOMS.length - 1)], peMaxZoom(ed.art));
    if (next === peZoom) return;
    var stage = $('pe-stage'), sr = stage.getBoundingClientRect(), cr = peCanvas.getBoundingClientRect();
    if (clientX === undefined) { clientX = sr.left + sr.width / 2; clientY = sr.top + sr.height / 2; }
    var ax = (clientX - cr.left) / peZoom, ay = (clientY - cr.top) / peZoom;   // art px under the point
    ed.zoom = next;
    peRefresh();
    cr = peCanvas.getBoundingClientRect();
    stage.scrollLeft += cr.left + ax * next - clientX;
    stage.scrollTop += cr.top + ay * next - clientY;
  }
  $('pe-zoom-in').addEventListener('click', function () { peZoomBy(1); });
  $('pe-zoom-out').addEventListener('click', function () { peZoomBy(-1); });
  $('pe-stage').addEventListener('wheel', function (e) {
    if (!ed || !(e.ctrlKey || e.metaKey)) return;         // a plain wheel scrolls the stage
    e.preventDefault();
    peZoomBy(e.deltaY < 0 ? 1 : -1, e.clientX, e.clientY);
  }, { passive: false });

  /* ---- Tools */
  function linePixels(x0, y0, x1, y1, put) {        // Bresenham
    var dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx + dy;
    for (;;) {
      put(x0, y0);
      if (x0 === x1 && y0 === y1) return;
      var e2 = 2 * err;
      if (e2 >= dy) { err += dy; x0 += sx; }
      if (e2 <= dx) { err += dx; y0 += sy; }
    }
  }
  /** The pixels a shape in progress covers, as a mask over the art. */
  function shapePixels(s) {
    var a = ed.art, mask = new Uint8Array(a.w * a.h);
    function put(x, y) { if (x >= 0 && y >= 0 && x < a.w && y < a.h) mask[y * a.w + x] = 1; }
    var x0 = s.x0, y0 = s.y0, x1 = s.x1, y1 = s.y1;
    if (s.tool === 'line') { linePixels(x0, y0, x1, y1, put); return mask; }
    if (s.square) {                                  // Shift: as wide as tall
      var side = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
      x1 = x0 + (x1 < x0 ? -side : side); y1 = y0 + (y1 < y0 ? -side : side);
    }
    var lx = Math.min(x0, x1), hx = Math.max(x0, x1), ly = Math.min(y0, y1), hy = Math.max(y0, y1);
    var filled = s.tool === 'rectfill' || s.tool === 'circlefill', x, y;
    if (s.tool === 'rect' || s.tool === 'rectfill') {
      for (y = ly; y <= hy; y++) for (x = lx; x <= hx; x++) {
        if (filled || x === lx || x === hx || y === ly || y === hy) put(x, y);
      }
      return mask;
    }
    // An ellipse filling the box: a pixel is in if its centre is inside;
    // the outline is the inside pixels with a 4-neighbour outside.
    var cx = (lx + hx + 1) / 2, cy = (ly + hy + 1) / 2, rx = (hx - lx + 1) / 2, ry = (hy - ly + 1) / 2;
    function inside(px, py) {
      if (px < lx || px > hx || py < ly || py > hy) return false;
      var u = (px + 0.5 - cx) / rx, v = (py + 0.5 - cy) / ry;
      return u * u + v * v <= 1.0001 + 0.5 / Math.max(rx, ry);
    }
    for (y = ly; y <= hy; y++) for (x = lx; x <= hx; x++) {
      if (!inside(x, y)) continue;
      if (filled || !inside(x + 1, y) || !inside(x - 1, y) || !inside(x, y + 1) || !inside(x, y - 1)) put(x, y);
    }
    return mask;
  }
  function floodFill(x, y, c) {
    var a = ed.art, from = a.px[y * a.w + x];
    if (from === c) return;
    var stack = [x, y];
    while (stack.length) {
      var py = stack.pop(), px = stack.pop();
      if (px < 0 || py < 0 || px >= a.w || py >= a.h || a.px[py * a.w + px] !== from) continue;
      a.px[py * a.w + px] = c;
      stack.push(px + 1, py, px - 1, py, px, py + 1, px, py - 1);
    }
  }
  function cellAt(e) {
    var r = peCanvas.getBoundingClientRect();
    return [Math.floor((e.clientX - r.left) / r.width * ed.art.w), Math.floor((e.clientY - r.top) / r.height * ed.art.h)];
  }
  function setPx(x, y) {
    var a = ed.art;
    if (x >= 0 && y >= 0 && x < a.w && y < a.h) a.px[y * a.w + x] = peColour;
  }
  var pencilAt = null, strokeFrom = null;   // the art before this stroke
  function cancelShape() { shape = null; strokeFrom = null; peDraw(); }
  /** After a stroke: an undo step only if it changed a pixel, so a click
   * that changes nothing keeps the redo stack. */
  function commitStroke() {
    var b = strokeFrom;
    strokeFrom = null;
    if (!b || b.w === ed.art.w && b.h === ed.art.h && b.px.every(function (v, i) { return v === ed.art.px[i]; })) return;
    snapshot(b);
  }

  peCanvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  peCanvas.addEventListener('pointerdown', function (e) {
    if (!ed) return;
    var p = cellAt(e);
    if (e.button === 2) {                            // eyedropper
      var a = ed.art;
      if (p[0] >= 0 && p[1] >= 0 && p[0] < a.w && p[1] < a.h) pickColour(a.px[p[1] * a.w + p[0]]);
      return;
    }
    if (e.button !== 0) return;
    e.preventDefault();
    peCanvas.setPointerCapture(e.pointerId);
    strokeFrom = copyArt(ed.art);
    if (peTool === 'pencil') {
      setPx(p[0], p[1]);
      pencilAt = p;
      peRefresh();
    } else if (peTool === 'fill') {
      if (p[0] >= 0 && p[1] >= 0 && p[0] < ed.art.w && p[1] < ed.art.h) floodFill(p[0], p[1], peColour);
      commitStroke();
      peRefresh();
    } else {
      shape = { tool: peTool, x0: p[0], y0: p[1], x1: p[0], y1: p[1], square: e.shiftKey };
      peDraw();
    }
  });
  peCanvas.addEventListener('pointermove', function (e) {
    if (!ed) return;
    var p = cellAt(e);
    if (pencilAt) {
      peHover = p;
      linePixels(pencilAt[0], pencilAt[1], p[0], p[1], setPx);
      pencilAt = p;
      peDraw();
    } else if (shape) {
      peHover = p;
      shape.x1 = p[0]; shape.y1 = p[1]; shape.square = e.shiftKey;
      peDraw();
    } else moveHover(p);
  });
  peCanvas.addEventListener('pointerleave', function () { if (ed && !shape) moveHover(null); else peHover = null; });
  function endStroke() {
    if (!ed) return;
    if (pencilAt) pencilAt = null;
    else if (shape) {
      var mask = shapePixels(shape);
      for (var i = 0; i < mask.length; i++) if (mask[i]) ed.art.px[i] = peColour;
      shape = null;
    }
    commitStroke();
    peRefresh();
  }
  peCanvas.addEventListener('pointerup', endStroke);
  peCanvas.addEventListener('pointercancel', function () {
    if (!ed) return;
    pencilAt = shape = null;
    commitStroke();
    peRefresh();
  });

  document.addEventListener('keydown', function (e) {
    if (!ed || pe.hidden || /^(INPUT|TEXTAREA)$/.test(e.target.tagName) && e.target.type === 'number') return;
    var k = e.key.toLowerCase(), mod = e.ctrlKey || e.metaKey;
    if (mod && k === 'z') { e.preventDefault(); undo(!e.shiftKey); return; }
    if (mod && k === 'y') { e.preventDefault(); undo(false); return; }
    if (mod || e.altKey) return;
    var tools = { p: 'pencil', b: 'pencil', l: 'line', r: e.shiftKey ? 'rectfill' : 'rect', c: e.shiftKey ? 'circlefill' : 'circle', f: 'fill' };
    if (tools[k]) { pickTool(tools[k]); e.preventDefault(); }
    else if (k === 'g') { toggleGrid(); e.preventDefault(); }
    else if (k === '+' || k === '=') { peZoomBy(1); e.preventDefault(); }
    else if (k === '-' || k === '_') { peZoomBy(-1); e.preventDefault(); }
  });

  /** Resize, keeping the bottom-left: scenery stands on its bottom row. */
  function resizeArt() {
    var w = clamp(Math.round(+$('pe-w').value) || ed.art.w, 1, 256), h = clamp(Math.round(+$('pe-h').value) || ed.art.h, 1, 256);
    if (w === ed.art.w && h === ed.art.h) { peRefresh(); return; }
    snapshot();
    var a = ed.art, b = blankArt(w, h, a.pal);
    for (var y = 0; y < h; y++) {
      var sy = a.h - h + y;
      if (sy < 0 || sy >= a.h) continue;
      for (var x = 0; x < Math.min(w, a.w); x++) b.px[y * w + x] = a.px[sy * a.w + x];
    }
    ed.art = b;
    peRefresh();
  }
  $('pe-w').addEventListener('change', resizeArt);
  $('pe-h').addEventListener('change', resizeArt);

  /** How it looks on the page: on a strip of sky and sidewalk at the
   * street's scale, on its tile, or in the header. */
  function pePreview() {
    var box = $('pe-preview'), a = ed.art, id = ed.id;
    box.textContent = '';
    function add(c) {
      var f = document.createElement('figure');
      f.appendChild(c);
      box.appendChild(f);
    }
    if (isIcon(id)) {
      [2, 1].forEach(function (s) {
        var c = document.createElement('canvas'), g = c.getContext('2d');
        var tile = ICON_INFO.tiles[ICON_INFO.family[baseOf(id).slice(5)]] || ICON_INFO.tiles.ui;
        c.width = c.height = 18 * s;
        g.fillStyle = tile[2]; g.fillRect(0, 0, 18 * s, 18 * s);
        g.fillStyle = tile[1]; g.fillRect(0, 0, 17 * s, 17 * s);
        g.fillStyle = tile[0]; g.fillRect(s, s, 16 * s, 16 * s);
        g.drawImage(artCanvas(a, s), s, s);
        add(c);
      });
      return;
    }
    var sm = sceneOf(id), title = isTitle(id), s = title ? 2 : SCENE_SCALE;
    var c = document.createElement('canvas'), g = c.getContext('2d');
    var ground = title || (sm && sm[1] === 'sky') ? 0 : 6;
    c.width = a.w * s + 16; c.height = (a.h + ground) * s + 8;
    // (A level without a sky ramp or sidewalk: the theme's colours.)
    var look = SCENE.look || {}, sky = look.sky || [PE_COL['scene-page']];
    g.fillStyle = title ? ICON_COLOURS[0] : sky[Math.floor(sky.length * 0.6)];
    g.fillRect(0, 0, c.width, c.height);
    if (ground) { g.fillStyle = look.sidewalk || PE_COL.control; g.fillRect(0, (a.h - 1) * s + 8, c.width, c.height); }
    g.drawImage(artCanvas(a, s), 8, 8);
    // The ambulance with its wheels on (the first wheel frame, as used).
    var sp = sm && sm[1] === 'scene' && SCENE.sprites[sm[2]], wheel = SCENE.sprites.wheel1;
    if (sp && sp.wheels && wheel) {
      var wc = artCanvas(currentArt(sceneId('scene', 'wheel1')), s);
      sp.wheels.forEach(function (p) {
        g.drawImage(wc, 8 + (p[0] - Math.floor(wheel.w / 2)) * s, 8 + (p[1] - Math.floor(wheel.h / 2)) * s);
      });
    }
    add(c);
  }

  /* ---- Save, revert, download, see it in the game */
  function saveEdit() {
    if (!unlocked(LEVEL)) return;
    storeArt(ed.id, isOriginal(ed.id, ed.art) ? null : ed.art);
    applyArt(ed.id, ed.art);
    ed.saved = artToCodes(ed.art) + ed.art.w;
    peRefresh();
  }
  $('pe-save').addEventListener('click', saveEdit);
  $('pe-revert').addEventListener('click', function () {
    snapshot();
    ed.art = copyArt(ART_ORIGINAL[ed.id]);
    storeArt(ed.id, null);
    applyArt(ed.id, ed.art);
    ed.saved = artToCodes(ed.art) + ed.art.w;
    peRefresh();
  });
  $('pe-download').addEventListener('click', function () {
    var name = ed.id + '.png';
    artCanvas(ed.art, 1).toBlob(function (blob) {
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    }, 'image/png');
  });
  /** Saves, closes the page and shows the sprite: the street drives to
   * the nearest one; the ambulance drives a stretch. */
  $('pe-play').addEventListener('click', function () {
    if (dirty()) saveEdit();
    var id = ed.id;
    pe.hidden = true; $('dev-index').hidden = false; ed = null;
    dev.hidden = true;
    var sm = sceneOf(id);
    if (window.EMT_SCENE && sm) window.EMT_SCENE.show(sm[2]);
  });

  // For tools/check.py.
  window.DEVART_DEBUG = { original: ART_ORIGINAL, overrides: artOverrides, open: openDev, edit: function (id) { openEditor(id); },
    get ed() { return ed; }, save: function () { saveEdit(); }, KEY: ART_KEY };
})();
