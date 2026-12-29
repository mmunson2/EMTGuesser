/* The notecards' backdrop (cards.html): a side-scrolling 80s vaporwave
 * town on a full-window canvas behind the cards. A neon dusk that never
 * ends: a purple-to-sunset sky with stars and pink clouds, a big sliced
 * synthwave sun and neon-edged mountains, then the road (js/scenery.js,
 * made by tools/scenery.py) running through open country between low-rise
 * towns and high-rise cities, and the sea along the shore below. The ambulance cruises between
 * quizzes; in a quiz each answered card (`drive`) sends it to its next
 * stop, where a rescue loops while the next card is read. The street is dealt from a
 * fixed seed as it goes, so it never runs out. After TimelineGuesser's
 * scenery.
 *
 * Levels (SCENERY_LEVELS, one per art style: vaporwave, alpine, soviet,
 * medieval, murica, seattle) swap all
 * of it: each has its own palette, sprites (any size; anchors such as
 * wheels and doors come with them) and `look` - the sky, sun, mountain
 * ranges, road and shore that this file paints. The chosen one is
 * kept in localStorage (LEVEL_KEY) and set on <html data-level> for the
 * page's styling. Every colour is in the level's palette (tools/palette.py,
 * 32 colours); the sky's and sun's in-between shades are 4x4 Bayer dithers
 * of two palette colours. With prefers-reduced-motion the ambulance stays
 * parked.
 *
 * window.EMT_SCENE: drive(), cruise(), setLevel(name), setArt(name, canvas,
 * w, h) for the pixel editor, show(name) to bring a sprite into view,
 * draw(), demo() (console: the art demo; demo(false) ends it); arrive(), fly(), swap() (debug: change vehicles now), changeNext(), rescueAt(t), reactAt(t) for tests
 * and screenshots. A level change fires 'emt-level' on window.
 */
(function () {
  'use strict';

  var LEVELS = window.SCENERY_LEVELS || {};
  var LEVEL_KEY = 'emtguesser.level';
  var canvas = document.getElementById('scene');
  if (!canvas) return;
  var level = (function () { try { return localStorage.getItem(LEVEL_KEY); } catch (e) { return null; } })();
  if (window.EMT_PROGRESS) level = EMT_PROGRESS.allowed(level);   // locked themes (js/progress.js) fall back
  if (!LEVELS[level]) level = LEVELS.seattle ? 'seattle' : Object.keys(LEVELS)[0];
  var SCENE, LOOK, MAP;           // the level's data, its look and the scene's palette map (set by useLevel)
  var ctx = canvas.getContext('2d', { alpha: false });   // the street covers it all: opaque, so nothing is blended under it

  // --------------------------------------------------------------- constants
  var SCALE_WIDE = 3;            // screen px per art px ...
  var SCALE_NARROW = 2;          // ... on screens under NARROW px wide
  var NARROW = 700;
  var AMB_AT = 0.16;             // the ambulance's left edge, as a share of the width ...
  var AMB_MIN = 12;              // ... but at least this many art px in
  // The ground band under the buildings' feet, top to bottom, in art px.
  var SIDEWALK = 6, CURB = 2, FAR_LANE = 11, NEAR_LANE = 13, SHORE = 22;
  var SAND = 3;                  // the shore under the road: art rows of beach, then the water
  var GLINT_EVERY = 26;          // art px between glints along a row of water ...
  var SEA_DEPTH = [1.1, 1.7];    // ... each row sliding this many times the road's pace, far to near
  var GROUND = SIDEWALK + CURB + FAR_LANE + 1 + NEAR_LANE + CURB + SHORE;
  var CRUISE = 24;               // art px a second, between quizzes
  var WHEEL_STEP = 4;            // art px of travel per wheel frame
  var FLASH_MS = 420;            // the beacons alternate this often
  var BUMP_EVERY = 30;           // the body dips a pixel over a bump every this many art px ...
  var BUMP = 0.12;               // ... for this share of it
  var BEAT = 64;                 // a street lamp every this many art px in towns and cities,
                                 // the level's tree between (look.tree_share of the time)
  var BLOCK_GAP = [10, 28];      // art px of open sidewalk between some buildings ...
  var HOUSE_GAP = [1, 6];        // ... and otherwise between buildings
  var SKY_BANDS = 28;
  // A mountain range (look.ranges, far to near) drops by this share of the
  // camera's rise: more the nearer (faster) it is.
  function rangeLift(rg) { return rg.lift != null ? rg.lift : rg.depth * 3 + 0.2; }   // a range may set its own `lift`
  var MOTION = !matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------------------------------------------------------------- helpers
  function clamp(x, lo, hi) { return Math.max(lo, Math.min(hi, x)); }
  function seededRandom(text) {
    var h = 2166136261;
    for (var i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); }
    return function () {
      h += 0x6D2B79F5;
      var t = h;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function between(rnd, r) { return r[0] + Math.floor(rnd() * (r[1] - r[0] + 1)); }

  /** A sprite as a 1x canvas (written as pixels: a fillRect each was most
   * of the page's start-up). */
  var rgba = {};                 // hex -> [r, g, b]
  /** `map` (a phase's {hex: hex}) recolours it; `lit` ([[index, key], ...])
   * keeps those pixels in their own colours (windows lit at night). */
  function spriteCanvas(sp, map, lit) {
    var c = document.createElement('canvas');
    c.width = sp.w; c.height = sp.h;
    var img = new ImageData(sp.w, sp.h), d = img.data;
    function put(i, hex) {
      var px = rgba[hex] || (rgba[hex] = [1, 3, 5].map(function (k) { return parseInt(hex.substr(k, 2), 16); }));
      d[4 * i] = px[0]; d[4 * i + 1] = px[1]; d[4 * i + 2] = px[2]; d[4 * i + 3] = 255;
    }
    for (var i = 0; i < sp.px.length; i++) {
      var ch = sp.px.charAt(i);
      if (ch === '.') continue;
      var hex = SCENE.palette[ch];
      put(i, map && map[hex] || hex);
    }
    if (map && lit) lit.forEach(function (p) { if (sp.px.charAt(p[0]) !== '.') put(p[0], SCENE.palette[p[1]]); });
    c.getContext('2d').putImageData(img, 0, 0);
    return c;
  }
  var art = {};                  // name -> canvas (street sprites and sky)
  var SKY_ART = {};
  /** Makes `name` the level: its look, its sprites as canvases. */
  var edited = {};               // name -> the pixel editor's canvas (setArt), drawn as is
  /** Puts back the sizes setArt changed (its w0/h0: the level's own). */
  function restoreSizes(list) {
    Object.keys(list).forEach(function (n) {
      var sp = list[n];
      if (sp.w0 != null) { sp.w = sp.w0; sp.h = sp.h0; }
    });
  }
  function useLevel(name) {
    level = name;
    SCENE = LEVELS[name] || { palette: {}, sprites: {}, sky: {}, look: {} };
    [SCENE.sprites, SCENE.sky || {}].forEach(restoreSizes);   // the pixel editor's sizes went with its art
    rainSnap = true;
    SKY_ART = SCENE.sky || {};
    edited = {}; phase = null; kindsOf = {}; scenes = {}; rangeShapes = {}; fade = null;
    var ph0 = SCENE.phases ? clockPhase().name : 'day';
    usePhase(ph0, weatherAt(ph0));
    document.documentElement.dataset.level = name;
  }

  /* ---- Day and night (a level with `phases`: every level but vaporwave). The light follows
   * the player's clock: sunrise and sunset for Seattle (47.6N) on today's
   * date, solar noon about SUN_NOON (an hour later in summer time). By how
   * long the sun has left above the horizon (hours since sunrise or to
   * sunset; < 0 while down) it is day or a phase whose `up` it is within
   * (Seattle: `late` afternoon, a warming sky; `golden` sunset, pink and
   * orange, alpenglow; `dusk`, an afterglow, lights on; `night`). Each phase
   * is a whole recoloured scene built by the level's tools/<level>.py (a palette map
   * and its own look), so every pixel stays in the palette; the sun and
   * moon arc across the sky with the hours. EMT_SCENE.setHour(h) pins it. */
  var SUN_NOON = 12.15;
  var clockHour = null, phase = null;
  var phaseMemo = {};            // the clock's phase, worked out once a second
  function clockPhase(ms) {
    var memo = level + ':' + Math.floor((ms || Date.now()) / 1000) + ':' + clockHour;
    if (phaseMemo.key !== memo) phaseMemo = { key: memo, at: clockPhaseAt(ms) };
    return phaseMemo.at;
  }
  function clockPhaseAt(ms) {
    var now = ms ? new Date(ms) : new Date();
    var h = clockHour != null ? clockHour : now.getHours() + now.getMinutes() / 60 + now.getSeconds() / 3600;
    var doy = (now - new Date(now.getFullYear(), 0, 0)) / 864e5;
    var dayLen = 12.2 + 3.78 * Math.cos(2 * Math.PI * (doy - 172) / 365);
    var y = now.getFullYear();
    var std = Math.max(new Date(y, 0, 1).getTimezoneOffset(), new Date(y, 6, 1).getTimezoneOffset());
    var noon = SUN_NOON + (now.getTimezoneOffset() < std ? 1 : 0);
    var rise = noon - dayLen / 2, set = noon + dayLen / 2;
    var up = Math.min(h - rise, set - h);              // hours the sun has been up, or will be (< 0: down)
    return {
      name: phaseAt(up),
      sun: (h - rise) / dayLen,                        // 0..1 across the sky while it's up
      moon: (((h - set) % 24) + 24) % 24 / (24 - dayLen)
    };
  }
  /** The phase for `up` hours of sun (< 0: since sunset or to sunrise):
   * the one with the smallest `up` it is still within, else day. */
  function phaseAt(up) {
    var name = 'day', at = Infinity, ps = SCENE.phases || {};
    Object.keys(ps).forEach(function (n) { if (up <= ps[n].up && ps[n].up < at) { name = n; at = ps[n].up; } });
    return name;
  }
  /* ---- Weather (a level with `weather`: every level but vaporwave): clear,
   * cloudy, rainy or stormy (Alpine: snowy or a blizzard; Soviet: snowy;
   * Murica: dusty), changing every `every` minutes of the real clock on a slow
   * noise, picked by `odds` (listed mildest first). It moves one step of
   * that list a block at most - clear, cloudy, rainy, stormy and back -
   * however far the noise wants it, and rain builds up slowly (drawRain:
   * pinned, it's there at once). A weather has
   * a scene for some phases (`kinds[w][phase]`: day and night); in any
   * other phase (late afternoon, sunset, dusk) it is clear, unless pinned:
   * EMT_SCENE.setWeather(w) pins it, there too (returns what shows). */
  var weather = 'clear', weatherPin = null, rainState = null;   // rainState: the drops (drawRain())
  function weatherAt(ph, ms) {
    var wx = SCENE.weather;
    if (!wx) return 'clear';
    var w = weatherPin;
    if (w == null) {
      var block = Math.floor((ms || Date.now()) / (wx.every * 60000));
      var lv = wantedAt(wx, block - WEATHER_SETTLE);   // a step a block toward what the noise wants
      for (var b = block - WEATHER_SETTLE + 1; b <= block; b++) { var t = wantedAt(wx, b); lv += t > lv ? 1 : t < lv ? -1 : 0; }
      w = wx.odds[lv][0];
    }
    return wx.kinds[w] && (wx.kinds[w][ph] || weatherPin != null) ? w : 'clear';
  }
  var WEATHER_SETTLE = 6;        // blocks walked back (more than the odds' steps)
  /** The weather the noise wants in block `block`: its index in `odds`. */
  function wantedAt(wx, block) {
    var v = clamp((noise1(block * 0.7, 4242) - 0.12) / 0.76, 0, 0.999);
    for (var i = 0, acc = 0; i < wx.odds.length; i++) { acc += wx.odds[i][1]; if (v < acc) return i; }
    return wx.odds.length - 1;
  }
  /** Weather `w`'s scene for phase `ph`: its own, or (only when pinned,
   * in the pretty hours that are otherwise always clear) its day's, or at
   * dusk its night's. */
  function weatherScene(w, ph) {
    var k = SCENE.weather && SCENE.weather.kinds[w];
    if (!k) return null;
    return k[ph] || (weatherPin != null ? k[ph === 'dusk' ? 'night' : 'day'] : null);
  }
  /** The scene in phase `name`'s light and weather `w`: its look, every
   * sprite recoloured (`map`; the sky's by `sky_map`). */
  function usePhase(name, w) {
    var sc = sceneOf(name, w), e = sc.e;
    phase = sc.phase; weather = sc.weather;
    LOOK = e ? e.look : SCENE.look;
    MAP = e && e.map || null;
    var got = buildScene(sc);
    art = got.art; rangeTiles = got.tiles;
  }
  /** Phase `name` in weather `w`: { phase, weather (what shows), e (its
   * phase or weather scene, or null for the level's own) }. */
  function sceneOf(name, w) {
    var wx = w && w !== 'clear' && weatherScene(w, name);
    return { phase: name, weather: wx ? w : 'clear', e: wx || SCENE.phases && SCENE.phases[name] || null };
  }
  /** A scene's sprites recoloured (`map`; the sky's by `sky_map`), and a
   * place for its ranges' tiles. Kept for the next time it comes round
   * (the newest SCENES_KEPT): building them stalled a frame or two, so
   * the one the clock brings next is built ahead, when the page is idle
   * (`prepare`). */
  function buildScene(sc) {
    var key = sc.phase + ':' + sc.weather, got = scenes[key];
    if (got) { delete scenes[key]; return (scenes[key] = got); }   // the newest again
    var e = sc.e, map = e && e.map, skyMap = e && (e.sky_map || e.map), lights = e && e.lights, a = {};
    Object.keys(SCENE.sprites).forEach(function (n) { a[n] = edited[n] || spriteCanvas(SCENE.sprites[n], map, lights && SCENE.sprites[n].lit); });
    // `sky_map` is the clouds'; birds, planes and the blimp take the scene's `map`.
    Object.keys(SKY_ART).forEach(function (n) { a[n] = edited[n] || spriteCanvas(SKY_ART[n], /^cloud/.test(n) ? skyMap : map); });
    got = scenes[key] = { art: a, tiles: {} };
    var keys = Object.keys(scenes);
    if (keys.length > SCENES_KEPT) delete scenes[keys[0]];
    return got;
  }
  var PREPARE_MS = 30000, preparing = false;
  function prepare() {
    if (preparing) return;
    var at = Date.now() + PREPARE_MS, name = clockPhase(at).name, sc = sceneOf(name, weatherAt(name, at));
    if (scenes[sc.phase + ':' + sc.weather]) return;
    preparing = true;
    var lv = SCENE;
    (window.requestIdleCallback || setTimeout)(function () {
      preparing = false;
      if (SCENE === lv && !scenes[sc.phase + ':' + sc.weather]) {
        var keep = scenes[phase + ':' + weather];
        buildScene(sc);
        if (keep) buildScene({ phase: phase, weather: weather });   // the one showing stays the newest
      }
    });
  }
  var scenes = {}, SCENES_KEPT = 6;   // 'phase:weather' -> { art, tiles }
  /** Moves to the clock's phase and weather if either changed (true if so). */
  function followClock() {
    if (!SCENE.phases) return false;
    var name = clockPhase().name, w = weatherAt(name);
    if (name === phase && w === weather) return false;
    var was = phase && sceneVars();
    usePhase(name, w);
    fade = was && !rainSnap && MOTION && was.weather !== weather ? { from: was, t0: performance.now(), p: 0 } : null;
    dealSky(fade && was.LOOK);
    return true;
  }
  /* ---- A shooting star (a night look's `meteor`: head, trail and tail
   * colours), on a clear night only. In some hours of the real clock
   * (METEOR_ODDS) one streaks across the sky once, at a moment and on a
   * path hashed from the hour, so never more than one an hour.
   * EMT_SCENE.meteor() sends one now. */
  var METEOR_ODDS = 0.25, METEOR_MS = 1200, METEOR_RUN = 64, METEOR_TRAIL = 20, meteorSent = null;
  function meteorOn(ms) {
    if (!MOTION || !LOOK.meteor || weather !== 'clear') return null;
    if (meteorSent && ms - meteorSent.t0 >= 0 && ms - meteorSent.t0 < METEOR_MS) return meteorSent;
    var hr = Math.floor(ms / 3600000);
    if (hash(hr * 977 + 13) >= METEOR_ODDS) return null;
    var t0 = hr * 3600000 + hash(hr * 977 + 14) * (3600000 - METEOR_MS);
    return ms >= t0 && ms - t0 < METEOR_MS ? { t0: t0, seed: hr } : null;
  }
  /** Draws meteor `m` at `ms` (art px from the sky's top-left, base: the
   * art row the street stands on): a staircase line falling out to the
   * left or right from either side of the middle, its trail dotted at the end, shrinking away at the last. */
  function drawMeteor(c, m, ms, cols, base) {
    var p = (ms - m.t0) / METEOR_MS, mc = LOOK.meteor, h = function (k) { return hash(m.seed * 977 + k); };
    var dir = h(15) < 0.5 ? -1 : 1, slope = 0.3 + h(16) * 0.3;    // out to a side, clear of the card in the middle
    var x0 = cols * (0.5 + dir * (0.24 + h(17) * 0.06)), y0 = base * (0.05 + h(18) * 0.2);
    var d = METEOR_RUN * p, len = Math.min(METEOR_TRAIL, d) * (p > 0.6 ? (1 - p) / 0.4 : 1);
    for (var i = 0; i <= len; i++) {
      var far = i / METEOR_TRAIL;
      if (far > 0.6 && i % 2) continue;
      c.fillStyle = i === 0 ? mc[0] : far < 0.35 ? mc[1] : mc[2];
      c.fillRect(Math.round(x0 + dir * (d - i)) * S, Math.round(y0 + slope * (d - i)) * S, S, S);
    }
  }
  /** Where the sun (or at night the moon) is: look.sun with its x and top
   * set by the clock, or null while it's down. */
  function clockSun() {
    var sun = LOOK.sun, k = clockPhase(), u = sun.moon ? k.moon : k.sun;
    if (sun.hidden || u < -0.04 || u > 1.04) return null;
    u = clamp(u, 0, 1);
    return Object.assign({}, sun, { x: 0.06 + 0.88 * u, top: 0.86 - 0.74 * Math.pow(Math.sin(Math.PI * u), 0.5), y: null });   // high most of the day, dropping at the ends
  }
  useLevel(level);
  function size(name) { return SCENE.sprites[name] || SKY_ART[name]; }

  var BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  var ditherCache = {};
  /** A fill t of the way from palette colour a to b, as a Bayer dither in
   * 2px cells drawn at device pixels (a stretched pattern smears). */
  function dither(c, a, b, t) {
    var lv = clamp(Math.round(t * 16), 0, 16);
    if (lv === 0) return a;
    if (lv === 16) return b;
    var d = Math.max(1, Math.round(window.devicePixelRatio || 1));
    var key = a + b + lv + '@' + d;
    if (!ditherCache[key]) {
      var tile = document.createElement('canvas');
      tile.width = tile.height = 8 * d;
      var tx = tile.getContext('2d');
      tx.fillStyle = a; tx.fillRect(0, 0, 8 * d, 8 * d);
      tx.fillStyle = b;
      for (var i = 0; i < 16; i++) if (BAYER[i] < lv) tx.fillRect((i % 4) * 2 * d, (i >> 2) * 2 * d, 2 * d, 2 * d);
      var pat = c.createPattern(tile, 'repeat');
      if (d > 1 && pat.setTransform) pat.setTransform(new DOMMatrix().scale(1 / d));
      ditherCache[key] = pat;
    }
    return ditherCache[key];
  }
  function ramp(c, stops, t) {
    var at = clamp(t, 0, 1) * (stops.length - 1);
    var lo = Math.min(stops.length - 2, Math.floor(at));
    return dither(c, stops[lo], stops[lo + 1], at - lo);
  }
  // ---------------------------------------------------------------- the street
  /* Dealt from one seed as far as the view needs, as zones along the road:
   * open country, then a town or a city, then country again. Towns are
   * low-rise only (role `town`), cities high-rise only (`city`); both have
   * a sidewalk with lamps on a beat, palms between (fewer in cities),
   * hydrants, benches and bus stops in the gaps and cars parked along the
   * far lane. The country has no sidewalk and no parked cars: cacti, rocks,
   * shrubs, billboards and signs (`country`), and power poles with wires.
   * Each zone is { kind, from, to }; each place { name, x } in art px
   * along the street (x: the sprite's left edge). */
  var ZONE_LEN = { town: [350, 800], city: [450, 950], country: [350, 900] };
  var CITY_SHARE = 0.4;          // a settlement is a city this often, else a town
  var POLE_EVERY = 90;           // power poles in the country
  var COUNTRY_GAP = [6, 50];     // art px between things in the country ...
  var WIDE = 30, WIDE_ROOM = 14; // ... and this much more round those this wide
  var CAR_GAP = [16, 120];       // art px between parked cars ...
  var DOOR_CLEAR = 24;           // ... none this near a door
  var PAD_HELI_SHARE = 0.35;     // a hospital's helipad has a helicopter parked on it this often
  var kindsOf = {};               // role -> its names, for this level (useLevel clears it)
  function kinds(role) {
    return kindsOf[role] || (kindsOf[role] = Object.keys(SCENE.sprites).filter(function (n) {
      return SCENE.sprites[n].role === role && SCENE.sprites[n].weight > 0;
    }));
  }
  function pick(names, rnd, avoid) {
    var pool = names.filter(function (n) { return n !== avoid; });
    if (!pool.length) pool = names;
    var total = pool.reduce(function (t, n) { return t + SCENE.sprites[n].weight; }, 0), roll = rnd() * total;
    for (var i = 0; i < pool.length; i++) { roll -= SCENE.sprites[pool[i]].weight; if (roll <= 0) return pool[i]; }
    return pool[pool.length - 1];
  }
  var street;
  function resetStreet() {
    street = { rnd: seededRandom('street'), to: -300, zones: [], buildings: [], props: [], cars: [], poles: [], wrecks: [] };
  }
  resetStreet();
  function w(name) { return SCENE.sprites[name].w; }
  function settle(kind, from, rnd) {
    var s = street, want = from + between(rnd, ZONE_LEN[kind]), x = from + 8, last = '';
    var careAt = 1 + Math.floor(rnd() * 3), n = 0, doors = [], bays = [], grand = [], once = {};   // every town has a clinic, every city a hospital
    while (true) {
      var name = n++ === careAt ? (kind === 'city' ? 'hospital' : 'clinic') : pick(kinds(kind), rnd, last);
      // A sprite with `once` stands once a zone; after that a pick of it is
      // its stand-in (`once` naming one) or something else (`once: true`).
      var one = SCENE.sprites[name].once;
      if (one && once[name]) name = SCENE.sprites[one] ? one : pick(kinds(kind).filter(function (k) { return !once[k]; }), rnd, last);
      if (SCENE.sprites[name].once) once[name] = true;   // (a re-pick may be another once sprite)
      if (x + w(name) > want && x > from + 8) break;
      var b = { name: name, x: x };
      if (name === 'hospital') {             // a helicopter on the roof, an ambulance in the bay
        b.heli = hash(x * 7 + 3) < PAD_HELI_SHARE; b.bay = true;   // some pads stand empty
        bays.push(x + BAY_AT);
      }
      s.buildings.push(b);
      if (SCENE.sprites[name].door != null) doors.push(x + SCENE.sprites[name].door);
      if (SCENE.sprites[name].grand) grand.push([x, x + w(name)]);   // nothing stands in front of it
      last = name;
      x += w(name);
      var gap = rnd() < 0.25 ? between(rnd, BLOCK_GAP) : between(rnd, HOUSE_GAP);
      var things = kinds('street').filter(function (n) { return w(n) <= gap - 2; });
      if (things.length && rnd() < 0.7) {
        var th = pick(things, rnd);
        s.props.push({ name: th, x: x + Math.floor((gap - w(th)) / 2) });
      }
      x += gap;
    }
    var to = x + 8, tree = LOOK.tree;
    function clear(a, b) { return !grand.some(function (g) { return a < g[1] && b > g[0]; }); }
    for (var bx = from + 4; bx < to; bx += BEAT) {
      var tx = bx + BEAT / 2 - Math.floor(w(tree) / 2);
      if (bx + BEAT / 2 < to && rnd() < LOOK.tree_share[kind] && clear(tx, tx + w(tree))) {
        s.props.push({ name: tree, x: tx });
      }
      if (clear(bx, bx + w('lamp'))) s.props.push({ name: 'lamp', x: bx });
    }
    // Street things (a hydrant, a bench) never stand in a lamp or a tree.
    var beat = s.props.filter(function (p) { return p.x >= from && (p.name === 'lamp' || p.name === tree); });
    s.props = s.props.filter(function (p) {
      if (p.x < from || p.name === 'lamp' || p.name === tree) return true;
      return !beat.some(function (q) { return p.x < q.x + w(q.name) + 1 && p.x + w(p.name) + 1 > q.x; });
    });
    for (var cx = from + between(rnd, CAR_GAP); ; cx += between(rnd, CAR_GAP)) {
      var car = pick(kinds('parked'), rnd);
      if (cx + w(car) > to) break;
      var cw = w(car);                                   // no parking in front of a door: the crew's way in
      if (doors.some(function (d) { return cx < d + DOOR_CLEAR && cx + cw > d - DOOR_CLEAR; })) continue;
      if (bays.some(function (bx) { return cx < bx + w('ambulance') + 8 && cx + cw > bx - 8; })) continue;
      if (!clear(cx, cx + cw)) continue;              // nor in front of a grand building
      s.cars.push({ name: car, x: cx });
      cx += w(car);
    }
    return to;
  }
  function countryside(from, rnd) {
    var s = street, to = from + between(rnd, ZONE_LEN.country), pw = w('power_pole');
    // One after another, never overlapping: small things COUNTRY_GAP apart,
    // big ones (a barn, a billboard: WIDE art px or more) with WIDE_ROOM
    // more either side and never behind a power pole.
    function poleAt(a, b) {                          // the first pole overlapping [a, b), or null
      var k = Math.max(0, Math.floor((a - pw - from - 30) / POLE_EVERY));
      for (var px = from + 30 + k * POLE_EVERY; px < b; px += POLE_EVERY) if (px + pw > a) return px;
      return null;
    }
    for (var x = from + 20 + Math.floor(rnd() * 30); ; ) {
      var name = pick(kinds('country'), rnd), nw = w(name), wide = nw >= WIDE;
      if (wide) {
        x += WIDE_ROOM;
        var hit = poleAt(x - 4, x + nw + 4);
        if (hit !== null) x = hit + pw + 4;
      }
      if (x + nw > to - 30) break;
      s.props.push({ name: name, x: x });
      x += nw + between(rnd, COUNTRY_GAP) + (wide ? WIDE_ROOM : 0);
    }
    // A level's `forest` ({trees, step, share}) fills the country between
    // them with stands of trees, clearings between (on a slow noise), never
    // over a sign, a stand or a rock. Drawn first, so behind the rest.
    var fo = LOOK.forest;
    if (fo) {
      var mine = s.props.filter(function (p) { return p.x >= from; }), stand = [];
      for (var fx = from + 4; fx < to - 12; fx += between(rnd, fo.step)) {
        var tn = pick(fo.trees, rnd), tw = w(tn), dense = noise1(fx / 110, 17);
        if (dense < 0.32 || rnd() > fo.share * Math.min(1, (dense - 0.32) * 3)) continue;
        if (mine.some(function (p) { return fo.trees.indexOf(p.name) < 0 && fx < p.x + w(p.name) + 3 && fx + tw + 3 > p.x; })) continue;
        stand.push({ name: tn, x: fx });
      }
      var at0 = s.props.length - mine.length;
      s.props.splice.apply(s.props, [at0, 0].concat(stand));
    }
    for (var px = from + 30; px < to - 20; px += POLE_EVERY) {
      s.props.push({ name: 'power_pole', x: px });
      s.poles.push(px + Math.floor(w('power_pole') / 2));
    }
    return to;
  }
  function dealTo(x) {
    var s = street, rnd = s.rnd;
    while (s.to < x) {
      var prev = s.zones.length ? s.zones[s.zones.length - 1].kind : 'country';
      var kind = prev !== 'country' ? 'country' : !s.zones.length ? 'town' : rnd() < CITY_SHARE ? 'city' : 'town';
      var from = s.to, to = kind === 'country' ? countryside(from, rnd) : settle(kind, from, rnd);
      s.zones.push({ kind: kind, from: from, to: to });
      s.to = to;
    }
  }
  /** Forgets what's well behind the camera, so a long session's street
   * (it only ever drives on) doesn't make every frame search more. */
  var PRUNE_BEHIND = 3000;       // art px
  function prune() {
    var s = street, cut = dist - PRUNE_BEHIND;
    if (s.cut !== undefined && cut - s.cut < PRUNE_BEHIND) return;
    s.cut = cut;
    function keep(p) { return p.x + w(p.name) > cut; }
    s.buildings = s.buildings.filter(keep);
    s.props = s.props.filter(keep);
    s.cars = s.cars.filter(keep);
    s.wrecks = s.wrecks.filter(keep);
    s.poles = s.poles.filter(function (x) { return x > cut; });
    s.zones = s.zones.filter(function (z) { return z.to > cut; });
  }
  function zoneAt(x) {
    dealTo(x + 1);
    for (var i = street.zones.length - 1; i >= 0; i--) if (street.zones[i].from <= x) return street.zones[i];
    return street.zones[0];
  }
  function inView(list, from, to) {
    return list.filter(function (p) { return p.x < to && p.x + w(p.name) > from; });
  }

  // ------------------------------------------------------------ the vehicles
  /* Two vehicles, one at a time (`veh`): the ambulance on the road or the
   * helicopter in the air. Three modes. `cruise` (no quiz running): on at
   * CRUISE (the helicopter climbs first). `trip`: an answered card (drive)
   * sends it to its next stop - the ambulance to a pickup at a house door
   * or a car wreck when it's empty, a drop-off at the next hospital or
   * clinic when it has a patient; the helicopter to a wreck out in the
   * country, then the helipad on the next hospital's roof - speeding up to
   * VMAX and braking to stop with its rear doors (side door) there. The
   * helicopter lifts, climbs to ALT, flies, and settles straight down; the
   * camera rises with it (CAM_K), so the street drops away below and more
   * of the mountains and the sunset show. `scene`: stopped, the street
   * still, while the rescue loops (drawRescue) until the next answer sends
   * it on.
   *
   * Once in every round of the quiz (round(n), from js/cards.js), the
   * ambulance calls in the helicopter: leaving its CALL_AT-th pickup with
   * a patient, it stays parked on the road while the helicopter flies in
   * from behind, overhead, the camera panning and rising to follow it
   * without its landing (`switch` with an `airlift`, AIRLIFT_MS), and the
   * patient is flown to
   * a hospital's roof. After HELI_RUNS drop-offs on a roof, the helicopter
   * is left on its pad and the camera comes down to the ambulance in that
   * hospital's bay, which pulls out (`switch`, PAN_MS). Some hospitals
   * have a helicopter of their own parked on the roof, for show; the one
   * ours flies to has its own out (an empty pad), so there's room to land. */
  var dist = 0;                  // art px along the street of the camera, = the vehicle's left edge ...
  var pos = 0;                   // ... rounded: the street's offset
  var v = CRUISE;                // art px a second now
  var mode = 'cruise', trip = null, rescue = null, loaded = false;
  var veh = 'amb';               // 'amb', 'heli', or 'none' while switching
  var alt = 0;                   // the helicopter's skids, art px above the near lane
  var lift0 = 0;                 // its altitude at take-off
  var spin = 0, rotorPhase = 0;  // the rotor's speed (0..1), and how far round
  var ROTOR_FPS = 24;            // rotor frames a second at full speed (a level's helicopter may set rotor_fps)
  var pull = null;               // the ambulance pulling out of the bay: { x0 }
  var roofB = null;              // the hospital whose roof the helicopter is on, or settling onto / lifting off
  var sw = null;                 // a vehicle change under way
  var runs = 0, need = 1;        // the helicopter's drop-offs made; how many before it's left at a hospital
  var callAt = 0, pickups = 0;   // this round: the pickup after which to call the helicopter (0: done)
  var CALL_AT = [1, 2];          // ... picked from these
  var AIRLIFT_MS = 2600;         // the camera's move up to the helicopter flying in
  var AIRLIFT_IN = [150, 90];    // it comes in from this far behind the ambulance and this high, art px ...
  var AIRLIFT_V = 90;            // ... at this speed, art px/s
  var last = 0, drawn = '', clockTick = -1, sunKey = '';
  var ACCEL = 45, DECEL = 50, VMAX = 150;   // art px/s², art px/s
  var TRIP_MIN = 220;            // art px to the next stop at least ...
  var HOUSE_REACH = 700;         // ... a house pickup only this near, else a wreck
  var HOUSE_SHARE = 0.55;        // a pickup is at a house this often, when one is near
  var STOP_PAST = 14;            // art px the ambulance's rear stops past a door or wreck
  var BAY_AT = 2;                // a hospital's bay ambulance, art px from its left edge (far lane)
  var HELI_RUNS = [1, 2];        // the helicopter's drop-offs before it's left at a hospital
  var PAN_MS = 1600;             // the camera's move from one vehicle to the other
  var ALT = 150;                 // the helicopter's cruising height, clear of the towers
  var CAM_K = 0.75;              // the camera rises this much per art px it climbs
  var CLIMB = 60, DESCEND = 60;  // art px/s up and down
  var HVMAX = 230, HACCEL = 60;  // the helicopter's top speed and acceleration
  var LIFT_CLEAR = 24;           // it climbs this high before moving off
  var HELI_MIN = 420;            // art px to a helicopter's wreck at least
  var SPIN_UP = 0.8, IDLE = 0.45;   // rotor speed per s spinning up; on the ground with the crew out
  var PULL_LEN = 60;             // art px the bay's ambulance takes to reach the near lane
  var HELI;                      // this level's helicopter sprite (its anchors)
  function heliOf() { HELI = SCENE.sprites.helicopter || { w: 56, h: 22, skid: 36, door: 30 }; }
  heliOf();
  function nearFoot(base) { return base + SIDEWALK + CURB + FAR_LANE + 1 + NEAR_LANE - 2; }
  /** Altitude of a hospital's helipad above the near lane. */
  function padAlt(b) {
    var sp = SCENE.sprites[b.name];
    return SIDEWALK + CURB + FAR_LANE + 1 + NEAR_LANE - 2 + sp.h - sp.pad_top;
  }
  function viewEdge() { return dist - ambX() + Math.ceil(window.innerWidth / S) + 12; }
  function between2(r) { return r[0] + Math.floor(Math.random() * (r[1] - r[0] + 1)); }
  /** The next stop from here: { kind, to (where the rear stops), at: { x, lane }, b?, land? }. */
  function planStop() {
    dealTo(dist + 9000);
    if (veh === 'heli') return planFlight();
    var ahead = function (b) { return b.x + SCENE.sprites[b.name].door + STOP_PAST - dist >= TRIP_MIN; };
    if (loaded) {
      var care = street.buildings.filter(function (b) { return (b.name === 'hospital' || b.name === 'clinic') && ahead(b); })[0];
      if (care) {
        var door = care.x + SCENE.sprites[care.name].door;
        return { kind: 'dropoff', to: door + STOP_PAST, at: { x: door, lane: 'door' }, b: care };
      }
    }
    var houses = street.buildings.filter(function (b) {
      return /^house_/.test(b.name) && ahead(b) && b.x - dist < HOUSE_REACH;
    });
    if (demo && demo.want === 'house') {             // the art demo: the next house
      houses = street.buildings.filter(function (b) { return /^house_/.test(b.name) && ahead(b); }).slice(0, 1);
    }
    var want = demo ? demo.want : null;
    if (demo) demo.want = null;
    if (!loaded && houses.length && (want === 'house' || want !== 'wreck' && Math.random() < HOUSE_SHARE)) {
      var h = houses[Math.floor(Math.random() * houses.length)], hd = h.x + SCENE.sprites[h.name].door;
      return { kind: 'house', to: hd + STOP_PAST, at: { x: hd, lane: 'door' } };
    }
    // A wreck appears just past the right of the screen, never in view.
    var wn = wreckName(), wx = Math.round(Math.max(dist + TRIP_MIN, viewEdge()) + Math.random() * 120), ww = w(wn);
    street.wrecks.push({ name: wn, x: wx });
    return { kind: 'wreck', to: wx + ww + STOP_PAST, at: { x: wx + Math.round(ww / 2), lane: 'wreck' } };
  }
  /** A crash for the next wreck stop: the level's `wreck` or one of its
   * `wreck_*` (its own cars crashed, tools/scenery.py crashed()), never the
   * last one twice running. */
  var lastWreck = null;
  function wreckName() {
    var all = Object.keys(SCENE.sprites).filter(function (n) { return /^wreck(_|$)/.test(n); });
    var pool = all.filter(function (n) { return n !== lastWreck; });
    lastWreck = (pool.length ? pool : all)[Math.floor(Math.random() * (pool.length || all.length))];
    return lastWreck;
  }
  /** The helicopter's next stop: with a patient, the helipad of the next
   * hospital out of sight (its own helicopter is out); else a wreck out in
   * the open country. */
  function planFlight() {
    var from = Math.max(dist + TRIP_MIN, viewEdge() + HELI.w);
    if (loaded) {
      for (var reach = 9000; reach < 80000; reach *= 2) {
        dealTo(dist + reach);
        var b = street.buildings.filter(function (h) {
          return h.name === 'hospital' && h.x + SCENE.sprites.hospital.pad - HELI.skid >= from;
        })[0];
        if (b) {
          var hs = SCENE.sprites.hospital;
          b.heli = false;
          return { kind: 'dropoff', to: b.x + hs.pad - HELI.skid, land: padAlt(b), b: b,
            at: { x: b.x + hs.roof_door, lane: 'roof', foot: hs.h - hs.roof } };
        }
      }
    }
    var wn = wreckName(), x0 = Math.max(dist + HELI_MIN, viewEdge() + 30), ww = w(wn), wx = null;
    for (var i = 0; wx === null; i++) {
      dealTo(x0 + 2000 * (i + 1));
      street.zones.forEach(function (z) {
        if (wx !== null || z.kind !== 'country' || z.to - 180 < Math.max(x0, z.from + 60)) return;
        var lo = Math.max(x0, z.from + 60), room = z.to - 180 - lo;   // well out of town, landing included
        wx = Math.round(lo + Math.random() * Math.min(240, room));
      });
    }
    street.wrecks.push({ name: wn, x: wx });
    return { kind: 'wreck', to: wx + ww + 18 - HELI.door, land: 0,
      at: { x: wx + Math.round(ww / 2), lane: 'wreck' } };
  }
  /** Leaves a rescue: a pickup puts a patient on board, a drop-off takes them off. */
  function leave() {
    if (mode === 'scene' && rescue) {
      loaded = rescue.kind !== 'dropoff';
      if (!loaded) runs++;
      else pickups++;
    }
    rescue = null;
  }
  function depart() {
    if (mode === 'switch') { sw.then = null; return; }   // a quiz again: on to a stop after the change
    if (!MOTION || mode === 'trip') return;
    var b = mode === 'scene' && rescue && rescue.kind === 'dropoff' && rescue.b;
    leave();
    if (veh === 'amb' && loaded && callAt && pickups >= callAt) { callAt = 0; airlift(); return; }
    if (veh === 'heli' && b && b.name === 'hospital' && runs >= need && b.bay) { startSwitch(b); return; }
    lift0 = alt;
    trip = planStop();
    mode = 'trip';
  }
  function cruiseOn() {
    if (mode === 'switch') { sw.then = 'cruise'; return; }
    leave(); trip = null; mode = 'cruise'; lift0 = alt;
  }
  function arrive(now) {
    dist = trip.to; pos = Math.round(dist); v = 0;
    if (veh === 'heli') alt = trip.land;
    rescue = { kind: trip.kind, at: trip.at, rear: trip.to, b: trip.b, t0: now };
    trip = null; mode = 'scene';
  }
  /** At a hospital: leave the helicopter on its pad and take the
   * ambulance in its bay. (Into the helicopter is the airlift, below.) */
  function startSwitch(b) {
    b.heli = true;                                    // ours stays on the pad
    sw = { b: b, t0: performance.now(), from: dist, cam0: camAlt(), x: b.x + BAY_AT, cam1: 0 };
    sw.cam = sw.cam0;
    veh = 'none'; mode = 'switch'; trip = null;
  }
  /** The helicopter called in: ours parks on the road, it flies in
   * overhead and the camera goes up to it. */
  function airlift() {
    street.parked = dist;                             // ours, left on the road
    sw = { airlift: true, t0: performance.now(), from: dist, x: dist - AIRLIFT_IN[0], cam0: 0, cam1: AIRLIFT_IN[1], cam: 0 };
    veh = 'none'; mode = 'switch'; trip = null; v = 0; spin = 1;
  }
  /** Where the helicopter is on its way in: { x, alt } at time k (0..1). */
  function airliftAt(k) {
    return { x: sw.x + AIRLIFT_V * AIRLIFT_MS / 1000 * clamp(k, 0, 1), alt: AIRLIFT_IN[1] };
  }
  function endSwitch() {
    var b = sw.b;
    dist = sw.airlift ? airliftAt(1).x : sw.x; pos = Math.round(dist); v = sw.airlift ? AIRLIFT_V : 0;
    roofB = null;
    if (sw.airlift) { veh = 'heli'; alt = AIRLIFT_IN[1]; spin = 1; need = between2(HELI_RUNS); }   // on in the air
    else { b.bay = false; veh = 'amb'; alt = 0; pull = { x0: dist }; street.parked = null; }   // (the one left for the airlift is long gone)
    runs = 0; lift0 = sw.airlift ? alt - LIFT_CLEAR : alt;   // already clear: no hover before moving off
    var then = sw.then;
    sw = null;
    if (then === 'cruise') { mode = 'cruise'; return; }
    trip = planStop(); mode = 'trip';
  }
  /** How high the camera is (art px, like alt). */
  function camAlt() { return mode === 'switch' ? sw.cam : veh === 'heli' ? alt : 0; }
  function ease2(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
  function driveStep(dt, now) {
    if (mode === 'cruise') {
      v = v < CRUISE ? Math.min(CRUISE, v + ACCEL * dt) : Math.max(CRUISE, v - DECEL * dt);
      dist += v * dt;
    } else if (mode === 'trip') {
      var rem = trip.to - dist, top = Math.min(VMAX, Math.sqrt(2 * DECEL * Math.max(0, rem)));
      v = v < top ? Math.min(top, v + ACCEL * dt) : top;
      dist += Math.max(v, 3) * dt;
      if (dist >= trip.to - 0.25) arrive(now);
    }
    if (pull && dist - pull.x0 > PULL_LEN) pull = null;
  }
  function flyStep(dt, now) {
    if (mode === 'scene') { spin += (IDLE - spin) * Math.min(1, dt * 2); return; }
    spin = Math.min(1, spin + SPIN_UP * dt);
    var rem = trip ? trip.to - dist : Infinity;
    if (trip && rem <= 0.25) {                        // over the spot: settle straight down
      dist = trip.to; v = 0;
      if (trip.at.lane === 'roof') roofB = trip.b;
      var gap = alt - trip.land;
      alt -= Math.max(6, Math.min(DESCEND, gap * 1.5)) * dt;
      if (alt <= trip.land + 0.2) arrive(now);
      return;
    }
    if (spin < 0.7) return;                           // the rotor gets up to speed first
    alt = Math.min(ALT, alt + CLIMB * dt);
    if (alt < Math.min(ALT, lift0 + LIFT_CLEAR)) return;
    roofB = null;                                     // off over the street
    if (trip) {
      var top = Math.min(HVMAX, Math.sqrt(2 * DECEL * Math.max(0, rem)));
      v = v < top ? Math.min(top, v + HACCEL * dt) : top;
      dist = Math.min(trip.to, dist + Math.max(v, 3) * dt);
    } else {
      v = v < CRUISE ? Math.min(CRUISE, v + HACCEL * dt) : Math.max(CRUISE, v - DECEL * dt);
      dist += v * dt;
    }
  }
  /* ---- The art demo (EMT_SCENE.demo() in the console; js/cards.js clears
   * the cards away): every animation once, round and round, for judging a
   * level's art with nothing in front of it. A tour: the ambulance picks
   * up at a house (a heart), drops off at a hospital or clinic (a half
   * heart), picks up at a wreck (a broken heart) and calls in the
   * helicopter, which flies the patient to a roof, then picks up at a
   * country wreck and flies them to another roof, where it's left on the
   * pad and the bay ambulance pulls out to start again. Each rescue plays
   * its loop once (`period`, from rescueState), then it leaves. */
  var demo = null;               // { want: 'house' | 'wreck' | null, heliDrops }
  function demoStart() {
    if (mode === 'switch') endSwitch();
    rescue = null; trip = null; fx = null; pull = null; loaded = false; roofB = null;
    veh = 'amb'; alt = 0; spin = 0; lift0 = 0; runs = 0; need = 99; callAt = 0; pickups = 0;
    mode = 'cruise';
    demo = { want: 'house', heliDrops: 0 };
    depart();
    drawn = '';
  }
  function demoStep(now) {
    if (mode !== 'scene' || !rescue || !rescue.period || now - rescue.t0 < rescue.period * 1000) return;
    var k = rescue.kind;
    if (veh === 'amb') {
      if (k === 'dropoff') { fx = { kind: 'partial', t0: now }; demo.want = 'wreck'; }
      else if (k === 'house') fx = { kind: 'right', t0: now };
      else { fx = { kind: 'wrong', t0: now }; callAt = pickups + 1; }   // leaving: the helicopter's called
    } else if (k === 'dropoff') {
      demo.heliDrops++;
      if (demo.heliDrops % 2) need = 99;                   // on to a country wreck
      else { need = 0; demo.want = 'house'; }               // left on this pad: back to the ambulance
    }
    depart();
  }
  function tick(now) {
    if (demo) demoStep(now);
    var dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    last = now;
    if (mode === 'switch') {
      var raw = (now - sw.t0) / (sw.airlift ? AIRLIFT_MS : PAN_MS), k = ease2(raw);
      var to = sw.airlift ? airliftAt(raw).x : sw.x;           // the helicopter flying in: a moving mark
      dist = sw.from + (to - sw.from) * Math.min(1, k);
      sw.cam = sw.cam0 + (sw.cam1 - sw.cam0) * Math.min(1, k);
      if (raw >= 1) endSwitch();
    } else if (veh === 'heli') flyStep(dt, now);
    else driveStep(dt, now);
    if (veh !== 'heli' && !(sw && sw.airlift)) spin = Math.max(0, spin - dt * 0.5);
    rotorPhase += dt * ROTOR_FPS * spin;
    pos = Math.round(dist);
    // Redraw only when something on screen changed: the street moves in
    // device pixels, not whole art pixels, so it glides; a rescue, the
    // rotor and a vehicle change animate.
    if (SCENE.phases && Math.floor(now / 1000) !== clockTick) {   // the light, once a second
      clockTick = Math.floor(now / 1000);
      if (followClock()) drawn = '';
      prepare();
      var cs = clockSun();
      sunKey = cs ? Math.round(cs.x * 2000) + ',' + Math.round(cs.top * 2000) : '';
    }
    var key = sunKey + ':' + Math.round(dist * S * (window.devicePixelRatio || 1)) + ':' + Math.floor(now / FLASH_MS) % 2 +
      (framedMs ? ':' + Math.floor(now / framedMs) : '') +
      (mode === 'scene' || mode === 'switch' || fx || fade || veh === 'heli' ? ':' + Math.floor(now / 40) : '') +
      (meteorOn(Date.now()) ? ':m' + Math.floor(now / 25) : '');
    if (key !== drawn) { drawn = key; drawStreet(now); }
    drawRain(now);                                     // every frame while it rains: smooth
    requestAnimationFrame(tick);
  }

  // ----------------------------------------------------------------- drawing
  var vw = 0, vh = 0, S = 3;
  var skyBits;
  // A sky sprite with frames (name_f1 wings up, name_f2 down) is a bird:
  // it glides, flaps a few beats (FLAP at FLAP_FPS), glides again, and
  // flies right at FLY_SPEED art px a second on top of its parallax.
  var FLAP = ['', '', '', '', '', '', '', '', '', '', '', '', '_f1', '', '_f2', '', '_f1', '', '_f2', ''];
  var FLAP_FPS = 6, FLY_SPEED = 5;
  /* A change of weather the clock brings (or setWeather(w, true)) fades
   * in over FADE_MS (`fade`: the scene it left, `from`): the old frame is
   * drawn, the new one over it ever less transparent (mid-fade pixels fall
   * between palette colours), so the clouds it adds (`overcast`) fade in
   * and those it drops fade out. */
  var fade = null, FADE_MS = 40000, fadeCanvas = null, fadeCtx = null;
  /** `from`: the look faded from, whose overcast clouds are dealt too. */
  function dealSky(from) {
    var rnd = seededRandom('sky'), clouds = [], stars = [], cs = LOOK.stars || [];
    var swapIns = {};                                    // stand-ins a phase swaps in (sky_swap) aren't dealt
    Object.keys(SCENE.phases || {}).forEach(function (p) {
      var sw = SCENE.phases[p].look.sky_swap || {};
      Object.keys(sw).forEach(function (k) { swapIns[sw[k]] = true; });
    });
    var names = Object.keys(SKY_ART).filter(function (n) { return !/_f\d+$/.test(n) && !swapIns[n]; });   // name_f1, _f2: frames of name
    for (var i = 0; i < (LOOK.clouds || 0) && names.length; i++) clouds.push({ name: names[i % names.length], u: rnd(), v: 0.12 + rnd() * 0.4, depth: 0.08 + rnd() * 0.12 });
    for (var k = 0; k < (cs.length ? LOOK.star_count : 0); k++) stars.push({ u: rnd(), v: rnd() * 0.55, big: rnd() < 0.12, c: cs[Math.floor(rnd() * cs.length)] });
    var puffs = names.filter(function (n) { return /^cloud/.test(n); });   // weather: `overcast` more clouds, lower too
    var ocTo = LOOK.overcast || 0, ocFrom = from ? from.overcast || 0 : ocTo, orn = seededRandom('overcast');   // own seed: the same clouds whatever the count
    for (var oc = 0; oc < Math.max(ocFrom, ocTo) && puffs.length; oc++) clouds.push({ name: puffs[oc % puffs.length], u: orn(), v: orn() * 0.6, depth: 0.06 + orn() * 0.14, oc: oc });
    skyBits = { clouds: clouds, stars: stars };
  }
  dealSky();
  /** A street sprite at art x (along the street) standing on art row foot. */
  var dpr = 1, ox = 0;           // device px per CSS px; where street x 0 is on screen, CSS px
  function snap(v) { return Math.round(v * dpr) / dpr; }
  function sxOf(x) { return snap(x * S + ox); }
  /** How far each range (far to near) has slid at street position d, in
   * whole device px. A range steps only when the one in front of it does,
   * and the nearest only when the street does: rounded each on its own, a
   * far range's steps fell between the nearer one's, and against it the
   * range shook back and forth. The steps come evenly if its `depth` is a
   * simple share of the nearer one's (1/2, 1/3). */
  function slides(d) {
    var out = [], px = Math.round(d * S * dpr), depth = 1;
    for (var i = LOOK.ranges.length - 1; i >= 0; i--) {
      px = out[i] = Math.floor(px * (LOOK.ranges[i].depth / depth) + 1e-6);   // (+: 3 * 1/3 is 1, not a hair under)
      depth = LOOK.ranges[i].depth;
    }
    return out;
  }
  // A sprite with `frames` (and `frame_ms`) turns on its own: name_f1..
  // are its other frames, shown in turn by the clock (the Great Wheel).
  var framedMs = 0, paintNow = 0;   // the quickest framed sprite last drawn (tick redraws at its rate); paint's time
  function put(name, x, foot, dy) {
    var sp = size(name), sx = sxOf(x);
    if (sx > vw || sx + sp.w * S < 0) return;
    if (sp.frames && MOTION) {
      var f = Math.floor(paintNow / sp.frame_ms) % sp.frames;
      if (f) name += '_f' + f;
      framedMs = framedMs ? Math.min(framedMs, sp.frame_ms) : sp.frame_ms;
    }
    ctx.drawImage(art[name], sx, (foot - sp.h + (dy || 0)) * S, sp.w * S, sp.h * S);
  }
  function ambX() { return Math.max(AMB_MIN, Math.round(vw / S * AMB_AT)); }
  /** Sharp peaks: a sum of triangle waves, `amp` times as high and
   * `stretch` times as wide as the usual. */
  function tri(x) { return Math.abs(((x % 2) + 2) % 2 - 1); }
  function peaks(u, rg, broad) {
    var seed = rg.seed, st = rg.stretch || 1;
    return (16 * tri(u / (61 * st) + seed) + 9 * tri(u / (23 * st) + seed * 1.7) +
      (broad ? 0 : 4 * tri(u / (9 * st) + seed * 2.3))) * (rg.amp || 1);
  }
  function hash(n) { return (Math.imul(n ^ 0x5bd1e995, 2654435761) >>> 0) / 4294967296; }

  /* ---- Painted ranges: a range with a `style` ('massif': rock faces,
   * snowfields and gullies, or with `volcano` {slope, round, share, big}
   * one broad round-topped cone per `spread` slot (the big ones
   * with a `shoulder` [dx, drop] summit); 'forest': a wooded hill
   * (snowy, or `ground`/`ground_shade` and `tip`/`tip_shade` for bare
   * ground and fir tips), now and then
   * crowned by a distant building, the sprites of role 'far') is drawn a
   * pixel at a time into 1x tiles, RANGE_TILE art px wide, cached until the
   * level or its art changes, then scaled up and slid like the plain ones.
   * Heights are art rows above the street's base. */
  var RANGE_TILE = 256, rangeTiles;   // (set by usePhase, above: no initialiser here, or it would orphan the first scene's)
  function bayer(x, y) { return (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16; }
  function noise1(x, seed) {                 // smooth value noise, 0..1
    var i = Math.floor(x), f = x - i;
    f = f * f * (3 - 2 * f);
    var a = hash(i * 7 + seed * 1013), b = hash((i + 1) * 7 + seed * 1013);
    return a + (b - a) * f;
  }
  function noise2(x, y, seed) {
    var j = Math.floor(y), f = y - j;
    f = f * f * (3 - 2 * f);
    var a = noise1(x, seed + j * 31), b = noise1(x, seed + (j + 1) * 31);
    return a + (b - a) * f;
  }
  function ridged(x, seed) { return 1 - Math.abs(2 * noise1(x, seed) - 1); }
  function rangeSeed(rg) { return Math.round(rg.seed * 1000); }
  /** A massif's peaks: in each slot of `spread` art px, one or two
   * pyramids - a summit, a slope each side, an arete running down from the
   * summit between its sunlit and shaded faces, and a depth (front ones
   * hide the lower parts of those behind). Big ones cluster: their height
   * follows a slow wave. */
  function massifPeaks(k, rg) {
    var sd = rangeSeed(rg), spread = rg.spread || 46, out = [];
    var vo = rg.volcano;
    if (vo) {                                   // a lone volcano per slot: broad, gentle, round-topped
      var hv = hash(k * 97 + sd);
      if (hv >= (vo.share == null ? 1 : vo.share)) return out;
      var hs = hash(k * 61 + sd + 3);
      out.push({
        x: k * spread + Math.floor(spread * (0.25 + 0.5 * hash(k * 31 + sd))),
        top: rg.rise + rg.height * (hs < (vo.big || 0.5) ? 0.9 + 0.1 * hv : 0.5 + 0.25 * hv),
        kl: vo.slope * (0.9 + hash(k * 41 + sd) * 0.25), kr: vo.slope * (0.9 + hash(k * 43 + sd) * 0.25),
        lean: (hash(k * 47 + sd) - 0.5) * 0.3, round: vo.round || 0,
        z: hash(k * 53 + sd), id: k * 2
      });
      var m = out[0], sh = vo.shoulder;
      if (sh && m.top - rg.rise > rg.height * 0.8) out.push({   // a lesser summit on the big ones' flank, behind
        x: m.x + sh[0], top: m.top - sh[1], kl: m.kl * 1.4, kr: m.kr * 1.2, lean: 0.2, round: 4,
        z: m.z - 1, id: k * 2 + 1
      });
      return out;
    }
    for (var j = 0; j < 2; j++) {
      var h0 = hash(k * 97 + j * 13 + sd);
      if (j && h0 < 0.45) continue;
      var big = noise1(k / 5, sd + 1);
      out.push({
        x: k * spread + Math.floor(hash(k * 31 + j * 7 + sd) * spread),
        top: rg.rise + rg.height * (0.25 + 0.75 * Math.pow(big, 1.2)) * (j ? 0.55 + 0.3 * h0 : 0.8 + 0.2 * h0),
        kl: 0.55 + hash(k * 41 + j + sd) * 0.7, kr: 0.55 + hash(k * 43 + j + sd) * 0.7,
        lean: (hash(k * 47 + j + sd) - 0.5) * 0.7,
        z: hash(k * 53 + j + sd), id: k * 2 + j
      });
    }
    return out;
  }
  /** A peak's height at column u (its rough edge included). */
  function coneAt(p, u, sd) {
    var d = u - p.x;
    if (p.round) d = (d < 0 ? -1 : 1) * (Math.sqrt(d * d + p.round * p.round) - p.round);   // a rounded crown
    return p.top - (d < 0 ? -d * p.kl : d * p.kr) + (noise1(u / 2.5, sd + p.id) - 0.5) * 2.4;
  }
  var LANDMARK_EVERY = 230;
  /** The distant building on a forest range's slot k, or null: {name, x, w, foot}. */
  function landmark(k, rg) {
    var lm = rg.landmarks, sd = rangeSeed(rg);
    if (!lm || hash(k * 977 + sd) >= lm.share) return null;
    var names = lm.names ? kinds('far').filter(function (n) { return lm.names.indexOf(n) >= 0; }) : kinds('far');   // a range may name its own
    if (!names.length) return null;
    var total = names.reduce(function (t, n) { return t + SCENE.sprites[n].weight; }, 0), roll = hash(k * 31 + sd + 5) * total, name = names[0];
    for (var i = 0; i < names.length; i++) { roll -= SCENE.sprites[names[i]].weight; if (roll < 0) { name = names[i]; break; } }
    var sw = SCENE.sprites[name].w, x = k * LANDMARK_EVERY + 20 + Math.floor(hash(k * 13 + sd) * (LANDMARK_EVERY - 60));
    return { name: name, x: x, w: sw, foot: Math.round(forestGround(x + sw / 2, rg)) + 1 };
  }
  function forestGround(u, rg) {
    var sd = rangeSeed(rg), st = rg.stretch || 1;
    return rg.rise + rg.height * (0.6 * noise1(u / (70 * st), sd) + 0.3 * noise1(u / (23 * st), sd + 1) + 0.1 * noise1(u / 7, sd + 2));
  }
  function landmarkNear(u, rg) {
    var k = Math.floor(u / LANDMARK_EVERY);
    for (var j = k - 1; j <= k + 1; j++) {
      var lm = landmark(j, rg);
      if (lm && u >= lm.x - 6 && u < lm.x + lm.w + 6) return lm;
    }
    return null;
  }
  /** A forest range's ground at u, levelled under a building. */
  function forestAt(u, rg) {
    var lm = landmarkNear(u, rg), g = forestGround(u, rg);
    if (lm) {                                   // a levelled knoll, its sides blended in
      var edge = Math.min(u - (lm.x - 6), lm.x + lm.w + 6 - 1 - u), t = Math.min(1, edge / 6);
      return { ground: g + (lm.foot - 1 - g) * t, lm: lm };
    }
    return { ground: g, lm: null };
  }
  /** Whether a tree stands at u (not in a clearing, not by a building). */
  function wooded(u, rg, rowDown) {
    return noise2(u / 37, rowDown / 3, rangeSeed(rg) + 9) < (rg.clearings || 0.7) && !landmarkNear(u, rg);
  }
  function rangeMax(rg) {
    // A forest range's tile has room for its firs and its tallest building.
    var far = kinds('far').reduce(function (m, n) { return Math.max(m, SCENE.sprites[n].h); }, 0);
    if (!rg.style) return Math.ceil(rg.rise + 29 * (rg.amp || 1)) + (rg.rough || 0) + 2;   // peaks() tops out at 29 * amp
    return Math.ceil(rg.rise + rg.height + (rg.style === 'forest' || rg.style === 'fields' || rg.style === 'woods' ? Math.max(14, far + 2) : 4)) + 1;
  }
  function hexRgb(hex) { return [1, 3, 5].map(function (k) { return parseInt(hex.substr(k, 2), 16); }); }
  /* A tile is painted in two steps: its shape (`rangeShape`: which of the
   * range's colours, ROLES, each pixel takes, and the distant buildings
   * on it), the same in every phase and weather, so kept for the level;
   * then that scene's colours (rangeTile). */
  var ROLES = [null, 'snow', 'snow_shade', 'rock', 'rock_shade', 'rock_dark', 'foot', 'ground', 'ground_shade',
    'tree', 'tree_lit', 'tip', 'tip_shade', 'fill', 'shade', 'ridge'];
  var C_SNOW = 1, C_SNOW_SHADE = 2, C_ROCK = 3, C_ROCK_SHADE = 4, C_ROCK_DARK = 5, C_FOOT = 6, C_GROUND = 7, C_GROUND_SHADE = 8,
    C_TREE = 9, C_TREE_LIT = 10, C_TIP = 11, C_TIP_SHADE = 12, C_FILL = 13, C_SHADE = 14, C_RIDGE = 15;
  var FALLBACK = { ground: 'snow', ground_shade: 'snow_shade', tip: 'snow', tip_shade: 'snow_shade' };
  var rangeShapes = {};          // a range's shape (its settings bar colours) + ':' + tile -> { codes, top, lms }
  function shapeKey(rg) {
    if (!rg._shape) {
      rg._shape = JSON.stringify(Object.keys(rg).sort().map(function (k) {   // a colour by its name only (whether it has one)
        return typeof rg[k] === 'string' && rg[k].charAt(0) === '#' ? k : [k, rg[k]];
      }));
    }
    return rg._shape;
  }
  function rangeTile(rg, ri, t) {
    var key = ri + ':' + t;
    if (rangeTiles[key]) return rangeTiles[key];
    var sh = rangeShape(rg, t), T = RANGE_TILE, M = sh.M, codes = sh.codes;
    var cv = document.createElement('canvas');
    cv.width = T; cv.height = M;
    var g = cv.getContext('2d'), img = g.createImageData(T, M), d = img.data;
    var rgb = ROLES.map(function (r) {
      var hex = r && (rg[r] || rg[FALLBACK[r]]);
      return hex ? hexRgb(hex) : null;
    });
    for (var i = sh.top * T, n = codes.length; i < n; i++) {
      var k = codes[i];
      if (!k) continue;
      var c = rgb[k], j = 4 * i;
      if (!c) continue;                          // a colour this range's scene leaves out
      d[j] = c[0]; d[j + 1] = c[1]; d[j + 2] = c[2]; d[j + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    sh.lms.forEach(function (lm) {               // distant buildings, standing on their knolls
      var a = art[lm.name], sp = SCENE.sprites[lm.name];
      if (a && !(sp.frames && MOTION)) g.drawImage(a, lm.x - t * T, M - lm.foot - a.height + 1);   // turning ones: live (spinners)
    });
    cv.top = sh.top;
    var keys = Object.keys(rangeTiles);
    if (keys.length > 64) keys.slice(0, 32).forEach(function (k) { delete rangeTiles[k]; });
    return (rangeTiles[key] = cv);
  }
  function rangeShape(rg, t) {
    var key = shapeKey(rg) + ':' + t;
    if (rangeShapes[key]) return rangeShapes[key];
    var T = RANGE_TILE, M = rangeMax(rg), x0 = t * T;
    var codes = new Uint8Array(T * M);
    function set(x, r, code) { codes[r * T + x] = code; }
    var sd = rangeSeed(rg), lms = [];
    if (!rg.style) {                            // plain: a sum of triangle waves, ridge-lined
      for (var xp = 0; xp < T; xp++) {
        var up = x0 + xp, hp = Math.round(peaks(up, rg) + rg.rise) + (rg.rough ? Math.floor(hash(up * 3 + 11) * (rg.rough + 1)) : 0);
        // Slopes rising to the right face away from the sun (upper right):
        // judged on the broad shape, so small ridges don't stripe it.
        var away = rg.shade && peaks(up + 1, rg, true) > peaks(up - 1, rg, true);
        for (var ep = Math.min(hp, M - 1); ep >= 0; ep--) set(xp, M - 1 - ep, away ? C_SHADE : C_FILL);
        if (rg.snow) {
          var lp = rg.snowline + Math.round(3 * Math.sin(up / 9)) + Math.floor(hash(up * 13 + 5) * 3);
          for (ep = Math.min(hp, M - 1); ep > Math.max(lp, -1); ep--) set(xp, M - 1 - ep, away ? C_SNOW_SHADE : C_SNOW);
        }
        if (rg.ridge && hp < M) set(xp, M - 1 - hp, C_RIDGE);
      }
    } else if (rg.style === 'massif') {
      var spread = rg.spread || 46, reach = Math.ceil((rg.rise + rg.height) / (rg.volcano ? rg.volcano.slope * 0.9 : 0.55)) + (rg.volcano ? rg.volcano.round || 0 : 0);
      var pks = [];
      for (var k = Math.floor((x0 - reach) / spread) - 1; k <= Math.floor((x0 + T + reach) / spread) + 1; k++) pks = pks.concat(massifPeaks(k, rg));
      pks.sort(function (a, b) { return b.z - a.z; });      // front first
      for (var x = 0; x < T; x++) {
        var u = x0 + x, here = [], top = 0;
        pks.forEach(function (p) {
          var h = coneAt(p, u, sd);
          if (h >= 0) { here.push({ p: p, h: h }); top = Math.max(top, h); }
        });
        for (var e = Math.floor(top); e >= 0; e--) {
          var on = null;
          for (var q = 0; q < here.length; q++) if (here[q].h >= e) { on = here[q]; break; }   // the front-most covering it
          if (!on) continue;
          var p = on.p, dd = p.top - e;                 // depth below this summit
          // The arete, wobbling as it falls; right of it faces the sun.
          var ax = p.x + dd * p.lean + (noise1(e / 4, sd + p.id * 3) - 0.5) * dd * 0.18;
          var lit = u > ax || (u === Math.round(ax) && bayer(u, e) < 0.5);
          // Ribs of rock radiate from the summit; gullies between them hold snow.
          var fan = (u - ax) / Math.max(2, dd);
          var rib = noise1(fan * 9 + p.id * 1.7, sd + 6) > 0.62 && dd > 4;
          var crest = on.h - e < 1.5;                   // the face's own top edge
          var line = rg.snowline + (noise1(u / 11, sd + 5) - 0.5) * 12;
          var snow;
          if (e > line) snow = !rib || crest;
          else snow = !rib && noise2(fan * 7 + p.id, e / 5, sd + 7) > 0.5 + (line - e) / 26;
          var col;
          if (snow) col = lit ? C_SNOW : C_SNOW_SHADE;
          else {
            col = lit ? C_ROCK : C_ROCK_SHADE;
            if (!lit && noise2(u / 3, e / 1.5, sd + 8) > 0.7) col = C_ROCK_DARK;      // fissures in the shade
          }
          if (!crest && Math.abs(u - ax) < 0.8 && dd > 2 && !lit) col = snow ? C_SNOW : C_ROCK;   // the arete catches the light
          var mist = rg.mist && (rg.mist[1] - e) / (rg.mist[1] - rg.mist[0]);
          if (mist > 0 && bayer(u, e) < mist) col = C_FOOT;
          set(x, M - 1 - e, col);
        }
        if (top < rg.rise) for (e = 0; e < rg.rise; e++) set(x, M - 1 - e, C_FOOT);   // never below its rise
      }
    } else if (rg.style === 'fields') {
      fieldsShape(rg, x0, T, M, set, lms);
    } else if (rg.style === 'woods') {
      woodsShape(rg, x0, T, M, set, lms);
    } else if (rg.style === 'mesa') {
      mesaShape(rg, x0, T, M, set);
    } else {                                    // forest: snowy ground, then rows of firs
      var G = [];
      for (var xf = 0; xf < T; xf++) {
        var f = forestAt(x0 + xf, rg), gTop = Math.round(f.ground);
        G[xf] = f.ground;
        if (f.lm && lms.indexOf(f.lm) < 0) lms.push(f.lm);
        for (var ef = gTop; ef >= 0; ef--) {
          var uf = x0 + xf, cf = bayer(uf, ef) < 0.12 + (gTop - ef) / 90 ? C_GROUND_SHADE : C_GROUND;
          var mf = rg.mist && (rg.mist[1] - ef) / (rg.mist[1] - rg.mist[0]);
          if (mf > 0 && bayer(uf, ef) < mf) cf = C_FOOT;
          set(xf, M - 1 - ef, cf);
        }
      }
      // Firs on the slope, in rows going down it (the top row stands on the
      // crest), back to front: each a dark triangle, sunlit on the right,
      // snow on its tip and lying along its left-hand tiers.
      var ROWS = rg.tree_rows || 4, STEP = 6;
      for (var row = 0; row < ROWS; row++) {
        for (var tk = Math.floor((x0 - 8) / 3); tk * 3 < x0 + T + 8; tk++) {
          var tx = tk * 3 + Math.floor(hash(tk * 5 + row * 71 + sd) * 3);
          if (!wooded(tx, rg, row) || hash(tk * 13 + row * 29 + sd) < 0.18) continue;
          var gx = tx - x0, gnd = (gx >= 0 && gx < T ? G[gx] : forestAt(tx, rg).ground) - row * STEP - Math.floor(hash(tk * 3 + row) * 3);
          var th = 6 + Math.floor(hash(tk * 11 + row * 17 + sd) * 6), tip = Math.round(gnd + th);
          for (var ty = tip; ty >= Math.round(gnd); ty--) {
            if (ty < 0 || ty >= M) continue;
            var dn = tip - ty, half = Math.floor(dn * 0.42 + 0.3 - (dn % 3 === 0 && dn > 1 ? 1 : 0));
            for (var tx2 = tx - half; tx2 <= tx + half; tx2++) {
              var lx = tx2 - x0;
              if (lx < 0 || lx >= T) continue;
              var tc = tx2 > tx ? C_TREE_LIT : C_TREE;
              if (dn === 0 || (dn % 3 === 1 && tx2 <= tx - half + 1 && dn > 1) || (dn % 3 === 1 && tx2 === tx)) tc = C_TIP;
              set(lx, M - 1 - ty, tc);
            }
          }
        }
      }
    }
    var top = M;                                 // the first row with anything on it (drawn from there)
    for (var ti = 0; ti < codes.length; ti++) if (codes[ti]) { top = Math.floor(ti / T); break; }
    lms.forEach(function (lm) {
      var sp = SCENE.sprites[lm.name];
      if (sp) top = Math.max(0, Math.min(top, M - lm.foot - sp.h + 1));
    });
    var keys = Object.keys(rangeShapes);
    if (keys.length > 96) keys.slice(0, 48).forEach(function (k) { delete rangeShapes[k]; });
    return (rangeShapes[key] = { codes: codes, top: top, lms: lms, M: M });
  }

  /** A `fields` range (medieval): rolling hills (the forest range's
   * ground and knolls) under a patchwork of fields - pasture (`ground`),
   * hay meadow (`snow`), wheat (`tip`), plough (`rock`, flecked
   * `rock_dark`) - each its shaded variant, dithered in, on slopes facing
   * away from the sun. Seen across a valley: the fields bunch up and
   * shrink towards the crest (bands on a log scale down from it), their
   * edges blend (a dither into the neighbouring field), dotted hedges
   * (`tree`) run along the contours, and a haze (`fill`) thickens towards
   * the crest. Copses and lone trees, fuzzy-edged, smaller up the slope. */
  var FIELD_W = 26;
  function hazeAt(rg, down) {
    var hz = rg.haze || 0;
    return hz ? Math.max(0, Math.min(1, hz * (1 - down / (rg.haze_rows || 24)))) : 0;
  }
  function fieldsShape(rg, x0, T, M, set, lms) {
    var sd = rangeSeed(rg), G = [];
    for (var x = 0; x < T; x++) {
      var u = x0 + x, f = forestAt(u, rg), gTop = Math.round(f.ground);
      G[x] = f.ground;
      if (f.lm && lms.indexOf(f.lm) < 0) lms.push(f.lm);
      var rising = (forestGround(u + 6, rg) - forestGround(u - 6, rg)) / 3;   // > 0: facing away from the sun
      for (var e = gTop; e >= 0; e--) {
        var b4 = bayer(u, e), away = b4 < Math.max(0, Math.min(1, rising + 0.15));
        var down = f.ground - e, dw = Math.max(0, down + (noise1(u / 23, sd + 21) - 0.5) * 3);
        var pos = Math.log(1 + dw / 3) / 0.3, band = Math.floor(pos), inBand = pos - band;
        var scale = 0.4 + Math.min(1, down / 30) * 0.8;          // fields narrower far off, up the slope
        var lean = (hash(band * 17 + sd + 3) - 0.5) * 3;
        var cu = (u + (noise1(u / 41 + band, sd + 11) - 0.5) * 14) / scale + band * 9 + inBand * lean * 5;
        var cell = Math.floor(cu / FIELD_W), inCell = cu / FIELD_W - cell;
        var kb = band, kc = cell;                                // soft edges: dither into the neighbour
        if (inBand < 0.25 && bayer(u + 2, e + 1) < (0.25 - inBand) * 2) kb = band - 1;
        if (inCell < 0.1 && bayer(u + 1, e + 3) < (0.1 - inCell) * 5) kc = cell - 1;
        var kind = hash(kc * 37 + kb * 101 + sd), col;
        if (kind < 0.42) col = away ? C_GROUND_SHADE : C_GROUND;
        else if (kind < 0.6) col = away ? C_TIP_SHADE : C_TIP;
        else if (kind < 0.76) col = away ? C_SNOW_SHADE : C_SNOW;
        else col = away || hash(u * 3 + e * 7) < 0.15 ? C_ROCK_SHADE : C_ROCK;
        if (down > 3 && inBand < 0.12 && (u + e) % 2 === 0 && hash(kc * 7 + band * 13 + sd + 1) < 0.65) col = C_TREE;   // a dotted hedge
        if (f.lm && down < 3) col = away ? C_GROUND_SHADE : C_GROUND;          // the knoll's green
        if (b4 < hazeAt(rg, down)) col = C_FILL;
        set(x, M - 1 - e, col);
      }
    }
    // Copses and lone trees: round, lit on the upper right, fuzzy-edged.
    for (var tk = Math.floor((x0 - 10) / 7); tk * 7 < x0 + T + 10; tk++) {
      var h0 = hash(tk * 19 + sd + 4);
      if (h0 > (rg.copses || 0.35)) continue;
      var tx = tk * 7 + Math.floor(hash(tk * 5 + sd) * 7);
      if (landmarkNear(tx, rg)) continue;
      var gx = tx - x0, gnd = gx >= 0 && gx < T ? G[gx] : forestAt(tx, rg).ground;
      var depth = 2 + hash(tk * 23 + sd) * rg.height * 0.7, cy = gnd - depth;
      var sc = 0.5 + Math.min(1, depth / 30) * 0.7;
      var n = h0 < 0.12 ? 1 : 2 + Math.floor(hash(tk * 29 + sd) * 3);
      for (var b = 0; b < n; b++) {
        var bx = tx + (b - (n - 1) / 2) * 3 * sc, by = cy + (b % 2) * 1.5 * sc, r = (n === 1 ? 2 : 2.6) * sc;
        for (var yy = Math.floor(by - r); yy <= Math.ceil(by + r + 1); yy++) {
          for (var xx = Math.floor(bx - r); xx <= Math.ceil(bx + r); xx++) {
            var lx = xx - x0;
            if (lx < 0 || lx >= T || yy < 0 || yy >= M) continue;
            var dx = xx + 0.5 - bx, dy = yy + 0.5 - by, d2 = dx * dx + dy * dy, bb = bayer(xx, yy);
            if (d2 > r * r || (d2 > r * r * 0.6 && bb < 0.5)) continue;
            var lt = (dx * 0.55 + dy * 0.85) / r + (bb - 0.5) * 0.5, cc = lt > 0.1 ? C_TREE_LIT : C_TREE;
            if (bb < hazeAt(rg, depth)) cc = C_FILL;
            set(lx, M - 1 - yy, cc);
          }
        }
      }
    }
  }
  /** A `mesa` range (murica): red-rock mesas, buttes and spires on a
   * desert floor. Per `spread` slot one or two flat-topped blocks (front
   * ones, by z, hide those behind): a pale caprock (`snow`, `snow_shade` on
   * its shaded end) over a dark undercut line, sheer walls (a slight
   * batter, ragged edges) in horizontal strata - `rock` on the sunlit face,
   * `rock_shade` on the left end, pale bands `tip`/`tip_shade`, `rock_dark`
   * seams and desert-varnish streaks running down from the cap - standing on
   * a talus apron (`ground`, `ground_shade` on the left, boulders) that
   * spreads to the floor (`foot`), dotted with sage (`tree`, `tree_lit`). */
  function mesaBlocks(k, rg) {
    var sd = rangeSeed(rg), spread = rg.spread || 70, out = [];
    var big = 0.55 + 0.45 * noise1(k / 4, sd + 1);
    for (var j = 0; j < 2; j++) {
      var h0 = hash(k * 97 + j * 13 + sd);
      if (h0 > (j ? 0.55 : 0.92)) continue;
      var kind = hash(k * 59 + j * 5 + sd), w, hf, sc = rg.scale || 1;
      if (kind < 0.45) { w = 12 + hash(k * 37 + j + sd) * 24; hf = 0.45 + 0.3 * h0; }        // mesa
      else if (kind < 0.86) { w = 4 + hash(k * 37 + j + sd) * 6; hf = 0.6 + 0.4 * h0; }       // butte
      else { w = 1.5 + hash(k * 37 + j + sd) * 1.5; hf = 0.7 + 0.3 * h0; }                    // spire
      w *= sc;
      var top = rg.rise + rg.height * hf * big;
      out.push({
        x: k * spread + Math.floor(hash(k * 31 + j * 7 + sd) * spread), w: w, top: top,
        talus: rg.rise + (top - rg.rise) * (0.16 + 0.14 * hash(k * 43 + j + sd)) * (w < 4 ? 0.6 : 1),
        kt: 0.75 + hash(k * 41 + j + sd) * 0.45, z: hash(k * 53 + j + sd), id: k * 2 + j
      });
    }
    return out;
  }
  function mesaShape(rg, x0, T, M, set) {
    var sd = rangeSeed(rg), spread = rg.spread || 70, reach = 40 + rg.height * 1.6, bl = [];
    for (var k = Math.floor((x0 - reach) / spread) - 1; k <= Math.floor((x0 + T + reach) / spread) + 1; k++) bl = bl.concat(mesaBlocks(k, rg));
    bl.sort(function (a, b) { return b.z - a.z; });            // front first
    var strata = rg.strata || 3.4;
    for (var x = 0; x < T; x++) {
      var u = x0 + x, col_ = bl.filter(function (p) {   // the blocks reaching this column
        return Math.abs(u + 0.5 - p.x) <= p.w + 3 + Math.max(0, p.talus) / p.kt;
      });
      for (var e = M - 1; e >= 0; e--) {
        var on = null, cliff = false;
        for (var q = 0; q < col_.length; q++) {
          var p = col_[q], d = u + 0.5 - p.x, ad = Math.abs(d);
          var topHere = p.top + (noise1(u / 3, sd + p.id) - 0.5) * 1.2;
          var wall = p.w + Math.max(0, topHere - e) * 0.06 + (noise1(e / 2.2, sd + p.id * 7 + (d < 0 ? 3 : 0)) - 0.5) * 2.2;
          if (e <= topHere && ad <= wall && e > p.talus - 1) { on = p; cliff = true; break; }
          var ts = p.talus - Math.max(0, ad - p.w) * p.kt + (noise1(u / 4, sd + p.id * 5) - 0.5) * 1.6;
          if (e <= ts) { on = p; cliff = false; break; }
        }
        if (!on) {
          if (e < rg.rise) set(x, M - 1 - e, hash(u * 7 + e * 131 + sd) < 0.05 ? C_TREE : C_FOOT);
          continue;
        }
        var b4 = bayer(u, e), dd = u + 0.5 - on.x, col;
        var left = dd < -on.w + Math.max(1.2, on.w * 0.35) + (b4 - 0.5) * 2.5;     // the end away from the sun
        if (cliff) {
          var below = on.top - e;
          if (below < 2.2) col = left ? C_SNOW_SHADE : C_SNOW;                       // the caprock
          else if (below < 3.2 && b4 < 0.75) col = C_ROCK_DARK;                     // its undercut shadow
          else {
            var band = (e - rg.rise) / strata + (noise1(u / 9, sd + 4) - 0.5) * 0.8, bi = Math.floor(band), bf = band - bi;
            var pale = hash(bi * 29 + sd + 6) < 0.35;
            col = pale ? (left ? C_TIP_SHADE : C_TIP) : (left ? C_ROCK_SHADE : C_ROCK);
            if (bf < 0.18 && hash(bi * 11 + sd) < 0.6 && b4 < 0.7) col = left ? C_ROCK_DARK : C_ROCK_SHADE;   // a seam
            var streak = noise1(u / 1.6, sd + 8 + on.id);                          // desert varnish down from the cap
            if (streak > 0.68 && below < 4 + (streak - 0.68) * 90 && !left) col = (b4 < 0.5 ? C_ROCK_DARK : C_ROCK_SHADE);
            if (left && bayer(u + 1, e + 2) < 0.18) col = C_ROCK_DARK;              // fissures in the shade
          }
        } else {
          var shadeT = dd < 0 && (dd < -on.w || left);
          col = shadeT ? C_GROUND_SHADE : C_GROUND;
          var h1 = hash(u * 13 + e * 71 + sd);
          if (h1 < 0.07) col = C_ROCK_DARK;                                          // a boulder
          else if (h1 < 0.1) col = C_ROCK_SHADE;
          else if (e < on.talus * 0.6 + rg.rise * 0.4 && h1 > 0.95) col = h1 > 0.98 ? C_TREE_LIT : C_TREE;   // sage
        }
        var mist = rg.mist && (rg.mist[1] - e) / (rg.mist[1] - rg.mist[0]);   // haze over the feet of far ones
        if (mist > 0 && b4 < mist) col = C_FOOT;
        set(x, M - 1 - e, col);
      }
    }
  }
  /** A `woods` range (medieval): broadleaf woods as a soft canopy - rows
   * of round crowns down the slope from the crest, back to front, each lit
   * on its upper right (`tree_lit`, a `tip` highlight), shaded below
   * (`tree`, `tip_shade` in the hollows), their edges dithered so the
   * mass reads as foliage at a distance; `ground` shows in clearings; a
   * haze (`fill`, `haze`) over the far rows; distant buildings on knolls. */
  function woodsShape(rg, x0, T, M, set, lms) {
    var sd = rangeSeed(rg), G = [];
    for (var x = 0; x < T; x++) {
      var u = x0 + x, f = forestAt(u, rg), gTop = Math.round(f.ground);
      G[x] = f.ground;
      if (f.lm && lms.indexOf(f.lm) < 0) lms.push(f.lm);
      for (var e = gTop; e >= 0; e--) {
        var col = bayer(u, e) < 0.2 ? C_GROUND_SHADE : C_GROUND;
        if (!f.lm || f.ground - e > 3) col = C_TIP_SHADE;        // under the canopy
        if (bayer(u, e) < hazeAt(rg, f.ground - e)) col = C_FILL;
        set(x, M - 1 - e, col);
      }
    }
    var ROWS = rg.tree_rows || 6, GAP = rg.row_gap || 3.5, CR = rg.crown || 3.2;
    for (var row = 0; row < ROWS; row++) {
      for (var tk = Math.floor((x0 - 10) / 4); tk * 4 < x0 + T + 10; tk++) {
        var cx = tk * 4 + hash(tk * 5 + row * 71 + sd) * 4;
        if (landmarkNear(cx, rg)) continue;
        if (noise2(cx / 37, row / 3, sd + 9) > (rg.clearings || 0.8)) continue;
        var gx = Math.round(cx) - x0, gnd = gx >= 0 && gx < T ? G[gx] : forestAt(cx, rg).ground;
        var cy = gnd - row * GAP + (hash(tk * 3 + row * 11 + sd) - 0.5) * 1.6 - (row ? 0 : 1);
        var r = CR * (0.75 + hash(tk * 11 + row * 17 + sd) * 0.5);
        var hz = hazeAt(rg, row * GAP);
        for (var yy = Math.floor(cy - r); yy <= Math.ceil(cy + r); yy++) {
          for (var xx = Math.floor(cx - r); xx <= Math.ceil(cx + r); xx++) {
            var lx = xx - x0;
            if (lx < 0 || lx >= T || yy < 0 || yy >= M) continue;
            var dx = xx + 0.5 - cx, dy = yy + 0.5 - cy, d2 = dx * dx + dy * dy, bb = bayer(xx, yy);
            if (d2 > r * r || (d2 > r * r * 0.8 && bb < 0.35)) continue;   // a fuzzy edge
            var lt = (dx * 0.55 + dy * 0.85) / r + (bb - 0.5) * 0.25, c;
            if (lt > 0.6) c = C_TIP;
            else if (lt > 0.0) c = C_TREE_LIT;
            else if (lt > -0.65) c = C_TREE;
            else c = C_TIP_SHADE;
            if (bb < hz) c = C_FILL;
            set(lx, M - 1 - yy, c);
          }
        }
      }
    }
  }

  /** The whole scene: the street, then the rain over it. */
  function draw(now) {
    now = now || performance.now();
    drawStreet(now);
    drawRain(now);
  }
  /** The street; while the weather fades, the old scene's frame with the
   * new one's drawn over it at the fade's opacity. */
  function drawStreet(now) {
    var p = fade ? (now - fade.t0) / FADE_MS : 1;
    if (p >= 1) { fade = null; return paint(now); }
    fade.p = p = Math.max(0, p);   // (a frame's time can be a little before the fade began)
    var to = sceneVars(), main = ctx;
    fade.to = to;                  // (the sky sees off what the new look hides)
    sceneVars(fade.from); paint(now);
    sceneVars(to);
    if (!fadeCanvas) { fadeCanvas = document.createElement('canvas'); fadeCtx = fadeCanvas.getContext('2d', { alpha: false }); }
    if (fadeCanvas.width !== canvas.width || fadeCanvas.height !== canvas.height) { fadeCanvas.width = canvas.width; fadeCanvas.height = canvas.height; }
    ctx = fadeCtx;
    try { paint(now); } finally { ctx = main; }
    main.setTransform(1, 0, 0, 1, 0, 0);
    main.globalAlpha = ease2(p);
    main.drawImage(fadeCanvas, 0, 0);
    main.globalAlpha = 1;
  }
  /** The scene drawn with: read (no argument) or set. */
  function sceneVars(v) {
    if (!v) return { LOOK: LOOK, MAP: MAP, art: art, tiles: rangeTiles, phase: phase, weather: weather, stars: skyBits.stars };
    LOOK = v.LOOK; MAP = v.MAP; art = v.art; rangeTiles = v.tiles; phase = v.phase; weather = v.weather; skyBits.stars = v.stars;
  }
  var streetDrop = 0;            // CSS px the street layer was last drawn lowered by (the camera up)
  function paint(now) {
    paintNow = now; framedMs = 0;
    dpr = window.devicePixelRatio || 1;
    vw = window.innerWidth; vh = window.innerHeight;
    S = vw < NARROW ? SCALE_NARROW : SCALE_WIDE;
    if (canvas.width !== Math.round(vw * dpr) || canvas.height !== Math.round(vh * dpr)) {
      canvas.width = Math.round(vw * dpr);
      canvas.height = Math.round(vh * dpr);
    }
    var c = ctx;
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.imageSmoothingEnabled = false;
    var rows = Math.ceil(vh / S), cols = Math.ceil(vw / S);
    var base = rows - GROUND;                              // art row the buildings stand on
    // The camera's height: each layer drops by its share of it, the street
    // most, the sky least, so more of the mountains and the sun show.
    var cam = camAlt() * CAM_K;
    function drop(share) { return Math.round(cam * share * S * dpr) / dpr; }   // CSS px
    function lift(share) { c.setTransform(dpr, 0, 0, dpr, 0, drop(share) * dpr); }
    // Each layer is painted only down to where the next one's solid fill
    // starts (screen px), not to the bottom: the ranges' and towers' columns
    // painted past it were most of a frame's work. A range's ridges stand
    // at least its `rise` above the base.
    var streetTop = Math.min(vh, base * S + drop(1));
    streetDrop = drop(1);
    var ranges = LOOK.ranges, rangeTop = [], slid = slides(dist);
    for (var ri = ranges.length - 1, below = streetTop; ri >= 0; ri--) {
      below = rangeTop[ri] = Math.min(below, (base - ranges[ri].rise) * S + drop(rangeLift(ranges[ri])));
    }
    var farTop = ranges.length ? rangeTop[0] : streetTop;
    var horizon = (base + cam * 0.3) * S;
    ox = (ambX() - dist) * S;
    var left = Math.floor(dist) - ambX() - 1, right = left + cols + 2;
    prune();
    dealTo(right + 200);

    // Sky: night purple at the top through magenta to sunset at the horizon.
    var bandH = Math.max(S, Math.ceil(horizon / SKY_BANDS / S) * S);
    for (var bi = 0; bi * bandH < farTop + S; bi++) {
      c.fillStyle = ramp(c, LOOK.sky, Math.pow(bi * bandH / horizon, 1.3));
      c.fillRect(0, bi * bandH, vw, bandH);
    }
    horizon = base * S;
    lift(0.05);
    var loop = vw + 400;
    skyBits.stars.forEach(function (st) {
      var x = ((st.u * loop - dist * S * 0.02) % loop + loop) % loop - 200;
      c.fillStyle = st.c;
      c.fillRect(snap(x), Math.round(st.v * horizon * 0.8 / S) * S, st.big ? 2 * S : S, st.big ? 2 * S : S);
    });
    var met = meteorOn(Date.now());
    if (met) drawMeteor(c, met, Date.now(), cols, base);

    // The sun: a disc (look.sun: `share` of the rows across, at `x` of the
    // width, `y` radii over the base or `top` of the way down to it),
    // shaded top to bottom; vaporwave's big low one has its lower half cut
    // into slices that thicken towards the horizon, and a halo rings it.
    lift(0.25);
    var sun = SCENE.phases ? clockSun() : LOOK.sun;
    if (sun) drawSun();
    function drawSun() {
    var r = Math.max(sun.r[0], Math.min(sun.r[1], Math.round(rows * sun.share)));
    var scx = Math.round(cols * sun.x), scy = sun.top != null ? Math.round(base * sun.top) + r : base - Math.round(r * sun.y);
    function disc(rr, fill) {
      for (var dy = -rr; dy < rr; dy++) {
        var k = (dy + rr) / (2 * rr);
        if (sun.slices && dy > -rr * 0.5) {
          var depth = (dy + rr * 0.5) / (rr * 1.5);
          if ((dy % 5 + 5) % 5 < 1 + Math.round(depth * 3)) continue;
        }
        var half = Math.round(Math.sqrt(Math.max(0, rr * rr - (dy + 0.5) * (dy + 0.5))));
        c.fillStyle = fill || ramp(c, sun.colours, k);
        c.fillRect((scx - half) * S, (scy + dy) * S, half * 2 * S, S);
      }
    }
    if (sun.halo) disc(r + 2, sun.halo);
    disc(r);
    if (sun.moon) {                                       // a waxing moon: its dark limb on the left
      for (var my = -r; my < r; my++) {
        var mh = Math.round(Math.sqrt(Math.max(0, r * r - (my + 0.5) * (my + 0.5))));
        var cut = Math.round(mh * 0.35);
        c.fillStyle = ramp(c, LOOK.sky, Math.pow(Math.max(0, (scy + my) * S) / horizon, 1.3));
        if (cut > 0) c.fillRect((scx - mh) * S, (scy + my) * S, cut * S, S);
      }
    }
    }
    lift(0.1);
    // A phase's look can hide sky sprites (`sky_hide`: no floatplane after
    // dark) or swap one for another (`sky_swap`: the gull a crow).
    var hideSky = LOOK.sky_hide || [], swapSky = LOOK.sky_swap || {};
    // A weather fading in that hides one (the paraglider in snow) sees it
    // off: it flies up and away off the right edge in the fade's first
    // quarter, drawn in both looks' frames so it doesn't fade out instead.
    function skyHidden(lk, name) { return (lk.sky_hide || []).indexOf(name) >= 0; }
    skyBits.clouds.forEach(function (cl) {
      if (cl.oc >= (LOOK.overcast || 0)) return;        // overcast: this look's count (a fade draws each look's)
      var leave = 0;
      if (fade && fade.to && !skyHidden(fade.from.LOOK, cl.name) && skyHidden(fade.to.LOOK, cl.name)) leave = ease2(fade.p * 4);
      else if (hideSky.indexOf(cl.name) >= 0) return;
      if (leave >= 1) return;
      var nm = swapSky[cl.name] || cl.name, a = art[nm], fly = 0, bob = 0;
      if (art[nm + '_f1'] && MOTION) {                  // a bird: flies on by itself, flapping now and then
        var t = now / 1000, spd = (SKY_ART[nm] && SKY_ART[nm].fly_speed) || FLY_SPEED;
        fly = t * spd * S; bob = Math.round(Math.sin(t * 0.9) * 2);
        var f = Math.floor(t * FLAP_FPS) % FLAP.length;
        a = art[nm + FLAP[f]] || a;
      } else if (SKY_ART[nm] && SKY_ART[nm].glide && MOTION) {   // a glider (`glide` art px/s): flies right, rising and sinking slowly
        var tg = now / 1000;
        fly = tg * SKY_ART[nm].glide * S; bob = Math.round(Math.sin(tg * 0.35) * 4 + Math.sin(tg * 1.1) * 1);
      }
      var x = ((cl.u * loop - dist * S * cl.depth + fly) % loop + loop) % loop - 200 + leave * (vw + 300);
      c.drawImage(a, snap(x), (Math.round(cl.v * (horizon - 60) / S) + bob - Math.round(leave * 40)) * S, a.width * S, a.height * S);
    });

    // Mountains: the level's ranges, far to near (neon ridge lines, or
    // snow caps and shaded slopes). Each range's shape is
    // fixed to its own columns and slides as a whole (in whole device px,
    // in step with the range in front: slides()), so its edges never
    // shimmer. Each fills down past the bottom, for when the camera is up.
    function range(rg, bottom, ri) {
      var share = rangeLift(rg);
      lift(share);
      // CSS px it has slid, the art column at the left edge, and where that
      // starts. (A hair less at a zoom like 125%, where art columns would
      // start exactly mid-pixel, and flicker as that rounds either way.)
      var off = (slid[ri] - (S * dpr % 1 ? 0.005 : 0)) / dpr, u0 = Math.floor(off / S), shift = u0 * S - off;
      bottom = Math.min(vh, bottom + S) - drop(share);      // in the layer's own px
      // Cached tiles (rangeTile), only their rows from the first painted
      // one down to where the nearer range's solid fill starts (it hides
      // the rest); below the base, a painted range's foot colour, a plain
      // one's slopes carried on down (the tiles' last row, stretched).
      var M = rangeMax(rg), T = RANGE_TILE, y0 = (base + 1 - M) * S, foot = (base + 1) * S;
      var vis = clamp(Math.ceil((bottom - y0) / S), 0, M);
      for (var t = Math.floor(u0 / T); t * T < u0 + cols + 2; t++) {
        var tile = rangeTile(rg, ri, t), r0 = tile.top, tx = (t * T - u0) * S + shift;
        if (r0 < vis) c.drawImage(tile, 0, r0, T, vis - r0, tx, y0 + r0 * S, T * S, (vis - r0) * S);
        if (!rg.style && bottom > foot) c.drawImage(tile, 0, M - 1, T, 1, tx, foot, T * S, bottom - foot);
      }
      if (rg.style && bottom > foot) { c.fillStyle = rg.foot; c.fillRect(0, foot, vw, bottom - foot); }
      if (rg.landmarks) { spinners(rg, u0, shift); plumes(rg, u0, shift); }
    }
    /* Distant buildings with `frames` (windmills): left out of the range's
     * cached tile and drawn here each frame, at the frame of the time. */
    function spinners(rg, u0, shift) {
      if (!MOTION) return;
      for (var k = Math.floor((u0 - 80) / LANDMARK_EVERY); k <= Math.floor((u0 + cols + 40) / LANDMARK_EVERY); k++) {
        var lm = landmark(k, rg), sp = lm && SCENE.sprites[lm.name];
        if (!sp || !sp.frames) continue;
        var f = Math.floor(now / sp.frame_ms) % sp.frames, a = art[f ? lm.name + '_f' + f : lm.name];
        framedMs = framedMs ? Math.min(framedMs, sp.frame_ms) : sp.frame_ms;
        if (a) c.drawImage(a, (lm.x - u0) * S + shift, (base + 2 - lm.foot - sp.h) * S, sp.w * S, sp.h * S);
      }
    }
    /* Steam and smoke from the distant buildings' `plumes` (cooling towers,
     * stacks): puffs rise from each mouth `at` (sprite px), drifting right
     * with the wind, swelling from `r` and thinning out (a Bayer dither) by
     * `rise` art px up; colours `c` (body, shade) from the level's palette.
     * Drawn live over the range's cached tile, so nearer ranges hide them. */
    function plumes(rg, u0, shift) {
      var pal = SCENE.palette, t = MOTION ? now / 1000 : 2.3;
      for (var k = Math.floor((u0 - 80) / LANDMARK_EVERY); k <= Math.floor((u0 + cols + 40) / LANDMARK_EVERY); k++) {
        var lm = landmark(k, rg), sp = lm && SCENE.sprites[lm.name];
        if (!sp || !sp.plumes) continue;
        var top = base + 2 - lm.foot - sp.h;              // the sprite's top row, as the tile drew it
        sp.plumes.forEach(function (pl, pi) {
          var phs = [];
          for (var i = 0; i < PUFFS; i++) phs.push((t * 0.22 + i / PUFFS + hash(k * 5 + pi)) % 1);
          phs.sort(function (a, b) { return b - a; });     // the oldest (highest) first, the fresh ones over them
          phs.forEach(function (ph) {
            var rr = pl.r * (0.9 + ph * 1.0), up = ph * pl.rise, thin = clamp((ph - 0.5) / 0.5, 0, 1);
            var cx = lm.x + pl.at[0] + up * 0.55, cy = top + pl.at[1] - rr * 0.6 - up;
            for (var dy = -Math.ceil(rr); dy <= Math.ceil(rr); dy++) {
              for (var dx = -Math.ceil(rr); dx <= Math.ceil(rr); dx++) {
                if (dx * dx + dy * dy > rr * rr) continue;
                var px = Math.round(cx + dx), py = Math.round(cy + dy);
                if (bayer(px, py) < thin) continue;           // solid, then thinning away as it rises
                var hex = pal[pl.c[dx + dy > rr * 0.5 ? 1 : 0]];
                c.fillStyle = MAP && MAP[hex] || hex;           // in the scene's light and weather
                c.fillRect((px - u0) * S + shift, py * S, S, S);
              }
            }
          });
        });
      }
    }
    var PUFFS = 5;
    ranges.forEach(function (rg, i) { range(rg, i + 1 < ranges.length ? rangeTop[i + 1] : streetTop, i); });

    // Buildings on the sidewalk's back edge, helicopters on hospital roofs:
    // ours too while it's on a roof (or settling onto it, or lifting off),
    // with its crew, drawn with that building so its neighbours and
    // everything on the street stand in front.
    lift(1);
    var hospitals = [], roofHeli = veh === 'heli' && roofB;
    inView(street.buildings, left - 40, right + 40).forEach(function (p) {
      put(p.name, p.x, base);
      if (p.name === 'hospital') hospitals.push(p);
      if (roofHeli && p === roofB) {
        var hf = nearFoot(base) - Math.round(alt);
        var ht = drawHeli(dist, hf, now, false, rescue);
        if (rescue) drawRescue(now, { foot: hf, top: ht, base: base, road: base + SIDEWALK + CURB }, function (d, fn) { fn(); });
      }
    });
    var hs = SCENE.sprites.hospital;
    hospitals.forEach(function (p) {
      if (p.heli) drawHeli(p.x + hs.pad - HELI.skid, base - hs.h + hs.pad_top, now, true);
    });

    // Sidewalk, curb, road (far lane, a dashed centre line, near lane),
    // curb, each edged in neon; then the shore.
    var y = base;
    function band(h, colour) { c.fillStyle = colour; c.fillRect(0, y * S, vw, h * S); y += h; }
    // The verge: dusty purple in the country, a sidewalk in towns and cities.
    band(SIDEWALK, LOOK.verge);
    c.fillStyle = LOOK.grit;
    for (var kq = Math.floor(left / 7); kq * 7 < right; kq++) {   // flecks of grit
      var h0 = hash(kq);
      if (h0 < 0.5) c.fillRect(sxOf(kq * 7), (base + 1 + Math.floor(h0 * 8)) * S, S, S);
    }
    street.zones.forEach(function (z) {
      if (z.kind === 'country' || z.to < left || z.from > right) return;
      var a = Math.max(0, sxOf(z.from)), b = Math.min(vw, sxOf(z.to));
      c.fillStyle = LOOK.sidewalk;
      c.fillRect(a, base * S, b - a, SIDEWALK * S);
      c.fillStyle = LOOK.joint;                             // paving joints
      for (var j = Math.ceil(Math.max(z.from, left) / 12); j * 12 < Math.min(z.to, right); j++) {
        c.fillRect(sxOf(j * 12), base * S, S, SIDEWALK * S);
      }
      c.fillStyle = LOOK.walk_edge;
      c.fillRect(a, (base + SIDEWALK - 1) * S, b - a, S);
    });
    band(CURB, LOOK.curb);
    var road = y;
    band(FAR_LANE, LOOK.road);
    c.fillStyle = LOOK.centre;
    for (var dq = Math.floor(left / 16); dq * 16 < right; dq++) c.fillRect(sxOf(dq * 16), y * S, 8 * S, S);
    band(1, LOOK.road);
    band(NEAR_LANE, LOOK.road);
    var beam = veh === 'amb' && beamArt(now);
    if (beam) {                                           // headlamps after dark, on the road only
      var bLane = pull ? 1 - ease2((dist - pull.x0) / PULL_LEN) : 0;
      var bFoot = Math.round(nearFoot(base) - (nearFoot(base) - (road + FAR_LANE - 1)) * bLane);
      var bTop = Math.max(road, bFoot - BEAM_UP), bBot = Math.min(y - 1, bFoot + BEAM_DOWN);
      if (bBot >= bTop) {
        c.drawImage(beam, 0, bTop - (bFoot - BEAM_UP), beam.width, bBot - bTop + 1,
          sxOf(dist) + beam.lamp * S, bTop * S, beam.width * S, (bBot - bTop + 1) * S);
      }
    }
    band(CURB, LOOK.curb);
    c.fillStyle = LOOK.road_edge;
    c.fillRect(0, (y - CURB) * S, vw, S);
    // Below the road, the shore: a strip of sand (or meadow, with flowers),
    // a line of surf (pebbles), then the water, deepening downwards, with
    // glints. Nearer rows slide faster (SEA_DEPTH), so the water has depth;
    // nothing twinkles, so nothing flickers.
    band(SAND, LOOK.sand);
    var flecks = LOOK.flecks;
    for (var sq = Math.floor(left / 5); sq * 5 < right; sq++) {
      var hs = hash(sq + 7919);
      if (hs < 0.4) {
        c.fillStyle = flecks[Math.floor(hs * 997) % flecks.length];
        c.fillRect(sxOf(sq * 5), (y - SAND + Math.floor(hs * 2.5 * SAND) % SAND) * S, S, S);
      }
    }
    var sea = y, seaRows = rows - y + 1;
    c.fillStyle = LOOK.surf;
    c.fillRect(0, sea * S, vw, S);
    for (var sy = 1; sy < seaRows; sy++) {
      c.fillStyle = ramp(c, LOOK.sea, (sy - 1) / Math.max(1, seaRows - 2));
      c.fillRect(0, (sea + sy) * S, vw, S);
    }
    for (sy = 2; sy < seaRows; sy += 3) {
      var near = (sy - 2) / Math.max(1, seaRows - 3);
      var pace = SEA_DEPTH[0] + (SEA_DEPTH[1] - SEA_DEPTH[0]) * near;
      var off = dist * pace, k0 = Math.floor((off - ambX() - 10) / GLINT_EVERY);
      for (var gk = k0; gk * GLINT_EVERY < off - ambX() + cols + 10; gk++) {
        var hg = hash(gk * 131 + sy * 7);
        if (hg > 0.35) continue;
        var len = 2 + Math.floor(hg * 12) + Math.round(near * 4);
        var gx0 = gk * GLINT_EVERY + Math.floor(hash(gk + sy * 977) * GLINT_EVERY);
        c.fillStyle = LOOK.glints[Math.floor(hash(gk * 3 + sy) * LOOK.glints.length)];
        c.fillRect(snap((gx0 - off + ambX()) * S), (sea + sy) * S, len * S, S);
      }
    }
    // Holes in the ice (look.holes): dark water under a lip of snow, each
    // sliding with its row like the glints.
    var holes = LOOK.holes;
    if (holes) {
      for (sy = 3; sy < seaRows - 2; sy += 4) {
        var hn = (sy - 3) / Math.max(1, seaRows - 5);
        var hp = SEA_DEPTH[0] + (SEA_DEPTH[1] - SEA_DEPTH[0]) * hn, hoff = dist * hp;
        var hk0 = Math.floor((hoff - ambX() - 30) / holes.every);
        for (var hk = hk0; hk * holes.every < hoff - ambX() + cols + 30; hk++) {
          var hh = hash(hk * 389 + sy * 53);
          if (hh > holes.share) continue;
          var hw = 6 + Math.floor(hash(hk * 17 + sy) * 8) + Math.round(hn * 8), tall = 2 + Math.round(hn * 2);
          var hx = snap((hk * holes.every + Math.floor(hash(hk + sy * 571) * holes.every) - hoff + ambX()) * S), hy = sea + sy;
          c.fillStyle = holes.lip;                          // the far edge's snow lip
          c.fillRect(hx + S, (hy - 1) * S, (hw - 2) * S, S);
          for (var hr = 0; hr < tall; hr++) {
            var inset = hr === 0 || hr === tall - 1 ? 1 : 0;
            c.fillStyle = hr === 0 ? holes.water[1] : holes.water[0];
            c.fillRect(hx + inset * S, (hy + hr) * S, (hw - 2 * inset) * S, S);
          }
          c.fillStyle = holes.glint;                        // a glint on the open water
          c.fillRect(hx + Math.floor(hw / 2) * S, (hy + tall - 1) * S, S, S);
        }
      }
    }

    // Everything standing on the ground in front of the buildings is drawn
    // far to near (by its foot row, `depth`), so the medics walking up to a
    // door or a wreck pass behind lamps, trees and parked cars, and the
    // vehicles hide what's beyond them. Ties keep the order pushed.
    var layers = [];
    function at(d, fn) { layers.push({ d: d, i: layers.length, fn: fn }); }
    // Things on the verge (lamps, palms, street things; in the country
    // cacti, signs and power poles, wires sagging between the poles), then
    // cars parked along the far lane. The poles and wires stand just behind
    // the rest of the verge, so billboards and signs are in front of them.
    var front = base + SIDEWALK - 1, poleRow = front - 0.5;
    inView(street.props, left, right).forEach(function (p) {
      at(p.name === 'power_pole' ? poleRow : front, function () { put(p.name, p.x, front); });
    });
    at(poleRow, function () {
      var pole = SCENE.sprites.power_pole, poleTop = front - pole.h;   // its top row
      for (var pi = 1; pi < street.poles.length; pi++) {
        var p0 = street.poles[pi - 1], p1 = street.poles[pi];
        if (p1 - p0 > POLE_EVERY || p1 < left || p0 > right) continue;
        var sp = wireSpan(p1 - p0, pole.wires || []);
        if (sp) c.drawImage(sp, sxOf(p0 + sp.dx), (poleTop + sp.dy) * S, sp.width * S, sp.height * S);
      }
    });
    var wrecks = inView(street.wrecks, left, right), farFoot = road + FAR_LANE - 1;
    inView(street.cars, left, right).forEach(function (p) {
      if (wrecks.some(function (wk) { return p.x < wk.x + w(wk.name) + 10 && p.x + w(p.name) > wk.x - 10; })) return;
      at(farFoot, function () { put(p.name, p.x, farFoot); });   // parked cars keep clear of a wreck
    });
    wrecks.forEach(function (wk) {
      at(road + FAR_LANE, function () { put(wk.name, wk.x, road + FAR_LANE); smoke(wk, road + FAR_LANE, now); });
    });

    // Hospitals' ambulances: one waiting in each bay (far lane).
    var foot = nearFoot(base);
    hospitals.forEach(function (p) {
      if (p.bay) at(farFoot, function () { drawAmb(p.x + BAY_AT, farFoot, 'ambulance', 0, 0); });
    });
    // Ours where we left it for the helicopter we called, and the
    // helicopter on its way in (in front: it lands in the near lane).
    if (street.parked != null) at(foot, function () { drawAmb(street.parked, foot, 'ambulance', 0, 0); });
    if (sw && sw.airlift) {
      var hp = airliftAt((now - sw.t0) / AIRLIFT_MS);
      at(foot + 0.5, function () { drawHeli(hp.x, foot - Math.round(hp.alt), now, false, null); });
    }

    // Ours, at the camera's anchor: the ambulance in the near lane (wheels
    // turning with the distance, the body bobbing, beacons flashing) or
    // the helicopter at its height: in front of everything while flying,
    // just behind its crew when down on the road, with the hospital (behind
    // the street things) on a roof.
    var flash = Math.floor(now / FLASH_MS) % 2 ? 2 : 1, top = foot - 20, vfoot = foot, vw2 = 56;
    if (veh === 'amb') {
      var lane = pull ? 1 - ease2((dist - pull.x0) / PULL_LEN) : 0;
      vfoot = Math.round(foot - (foot - farFoot) * lane);
      var bob = MOTION && v > 0 && ((dist / BUMP_EVERY) % 1) < BUMP ? 1 : 0;
      // A level's `gait` vehicle (a horse) walks only while it moves.
      var still = SCENE.sprites.ambulance.gait && v <= 0;
      top = ambTop(vfoot, bob);
      at(vfoot, function () { drawAmb(dist, vfoot, MOTION && !still ? 'ambulance_flash' + flash : 'ambulance', dist, bob); });
      vw2 = SCENE.sprites.ambulance.w;
    } else if (veh === 'heli') {
      vfoot = foot - Math.round(alt);
      top = vfoot - HELI.h;
      // On the road it's in front, like the ambulance (its crew walks out
      // behind it); on a roof it was drawn with the building.
      if (!roofHeli) at(foot + 0.5, function () { drawHeli(dist, vfoot, now, false, rescue); });
      vw2 = HELI.w;
    }
    if (rescue && veh !== 'none' && !roofHeli) drawRescue(now, { foot: vfoot, top: top, base: base, road: road }, at);
    layers.sort(function (a, b) { return a.d - b.d || a.i - b.i; });
    layers.forEach(function (l) { l.fn(); });
    if (fx) drawReaction(now, ambX() + Math.round(vw2 / 2), top, vfoot);
  }
  /* ---- Rain (a weather's look.rain {drops, colours, len, speed, slant,
   * splashes}; with `flake` {sway, big} it is snow: dots, not streaks,
   * swaying `sway` art px as they fall, a share `big` of them 2px, and no
   * splashes): on a canvas of its own (#scene-rain) over the street's,
   * redrawn every animation frame while it rains, though the street only
   * when something on it moved - so it falls smoothly while the ambulance
   * waits, at no more than the drops' cost. Each drop falls at its own
   * speed (art px/s) and drifts left with a light wind (`slant` of its
   * fall) plus the camera's own speed, so driving faster or flying tilts
   * the rain towards the windscreen and standing still it falls nearly
   * straight; its streak (a staircase of art pixels, `len` rows, baked per
   * colour and slope into `streaks`) lies along that motion. Drops glide in
   * device pixels, like the street. Splashes pop on the pavement (a dot,
   * then two flying out), each at a spot on the road, so they ride with it.
   * When the clock brings rain it starts with a few drops and builds up
   * (rainN, the drops falling, grows faster the more there are: about a
   * minute to a storm), and when it stops dies away over half a minute,
   * in the look it had (rainLast); a new drop starts above the top and a
   * spare one falls out of sight before it goes, so none pop. A pinned
   * weather, a new level or the first frame (rainSnap) skips straight there. */
  var rainSnap = true, rainN = 0, rainLast = null, rainT = 0;
  var rainCanvas = null, rainCtx = null, streaks = {}, streakCount = 0;
  var RAIN_SLOPES = 8;           // a streak's slope is baked to the nearest 1/RAIN_SLOPES
  function streak(colour, q, len) {
    var key = colour + q + ':' + len;
    if (streaks[key]) return streaks[key];
    if (++streakCount > 400) { streaks = {}; streakCount = 1; }
    var slope = q / RAIN_SLOPES, n = Math.ceil(len * Math.max(1, Math.abs(slope) * 0.8)), cells = [];
    var x0 = 0, x1 = 0, y0 = 0;
    for (var j = 0; j < n; j++) {                      // the streak trails back up its path from the head (0, 0)
      var ky = j * len / n, cx = Math.round(-ky * slope), cy = -Math.round(ky);
      cells.push([cx, cy]);
      x0 = Math.min(x0, cx); x1 = Math.max(x1, cx); y0 = Math.min(y0, cy);
    }
    var cv = document.createElement('canvas');
    cv.width = x1 - x0 + 1; cv.height = 1 - y0;
    var g = cv.getContext('2d');
    g.fillStyle = colour;
    cells.forEach(function (p) { g.fillRect(p[0] - x0, p[1] - y0, 1, 1); });
    cv.dx = x0; cv.dy = y0;
    return (streaks[key] = cv);
  }
  function drawRain(now) {
    var R = LOOK.rain || null;
    if (!vw) return;                                   // the street not drawn yet
    var dtN = MOTION && rainT ? clamp((now - rainT) / 1000, 0, 0.1) : 0, target = R ? R.drops : 0;
    rainT = now;
    if (R) rainLast = R;
    if (rainSnap || !MOTION) {
      rainN = target; rainSnap = false;
      if (rainState) rainState.drops.forEach(function (d, i) { d.on = i < target; });
    }
    else if (rainN < target) rainN = Math.min(target, rainN + dtN * (1 + 0.04 * rainN));
    else if (rainN > target) rainN = Math.max(target, rainN - dtN * Math.max(3, 0.08 * rainN));
    var rs = rainState;
    if (!rainN && !(rs && rs.drops.some(function (d) { return d.on; }))) {
      if (rainCanvas && rs) {
        rainCtx.setTransform(1, 0, 0, 1, 0, 0);
        rainCtx.clearRect(0, 0, rainCanvas.width, rainCanvas.height);
        rainCanvas.style.display = 'none';
        rainState = null;
      }
      if (!R) rainLast = null;
      return;
    }
    R = rainLast;
    if (!rainCanvas) {
      rainCanvas = document.createElement('canvas');
      rainCanvas.id = 'scene-rain'; rainCanvas.className = 'scene';
      rainCanvas.setAttribute('aria-hidden', 'true');
      canvas.parentNode.insertBefore(rainCanvas, canvas.nextSibling);
      rainCtx = rainCanvas.getContext('2d');
    }
    var c = rainCtx;
    if (rainCanvas.width !== canvas.width || rainCanvas.height !== canvas.height) {
      rainCanvas.width = canvas.width; rainCanvas.height = canvas.height;
    } else {
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.clearRect(0, 0, rainCanvas.width, rainCanvas.height);
    }
    rainCanvas.style.display = '';
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.imageSmoothingEnabled = false;
    var rows = Math.ceil(vh / S), cols = Math.ceil(vw / S), base = rows - GROUND;
    var roadEnd = base + SIDEWALK + CURB + FAR_LANE + 1 + NEAR_LANE, tr = MOTION ? now / 1000 : 1.7;
    var M = 40, n = Math.floor(rainN);
    if (!rs || rs.cols !== cols || rs.rows !== rows || rs.drops.length < R.drops) {
      rs = rainState = { cols: cols, rows: rows, t: now, dist: dist, v: MOTION ? v : 0, drops: [], spl: [] };
      var rr = seededRandom('rain');                   // (hash() of neighbours lined the drops up in a lattice)
      for (var di = 0; di < Math.max(R.drops, 300); di++) {
        rs.drops.push({ x: rr() * (cols + 2 * M) - M, y: rr() * (rows + R.len) - R.len, f: 0.8 + 0.4 * rr(), on: di < n });
      }
    }
    var dtR = MOTION ? clamp((now - rs.t) / 1000, 0, 0.1) : 0, moved = dist - rs.dist;
    rs.t = now; rs.dist = dist;
    if (dtR > 0 && Math.abs(moved) < 60) rs.v += (moved / dtR - rs.v) * Math.min(1, dtR * 3);   // the camera's speed, smoothed (a jump is ignored)
    var vx = -(R.slant * R.speed / S + clamp(rs.v, -400, 400)), FL = R.flake || null;
    rs.drops.forEach(function (d, i) {
      if (!d.on) {
        if (i >= n) return;
        d.on = true; d.y = -R.len - Math.random() * rows * 0.6; d.x = Math.random() * (cols + 2 * M) - M;   // in from above
      }
      var sp = R.speed / S * d.f, col = R.colours[i % R.colours.length];
      d.y += sp * dtR; d.x += vx * dtR;
      if (d.y > rows) {
        if (i >= n) { d.on = false; return; }          // a spare drop: gone once it's fallen out
        d.y -= rows + R.len + 2; d.x = Math.random() * (cols + 2 * M) - M;
      }
      if (d.x < -M) d.x += cols + 2 * M; else if (d.x > cols + M) d.x -= cols + 2 * M;
      if (R.dust) {                                    // blown dust: a short dash streaming sideways, bobbing on the gusts
        var dy = d.y + R.dust.wave * Math.sin(tr * (1.3 + d.f) + i * 1.7), dl = 1 + Math.floor(hash(i * 13 + 3) * R.len);
        if (c.fillStyle !== col) c.fillStyle = col;
        c.fillRect(snap(d.x * S), snap(dy * S), dl * S, S);
        return;
      }
      if (FL) {                                        // a snowflake: a dot (or a 2px one) swaying as it falls
        var fx = d.x + FL.sway * Math.sin(tr * (0.9 + d.f) + i * 2.4), big = hash(i * 31 + 7) < FL.big ? 2 : 1;
        if (c.fillStyle !== col) c.fillStyle = col;
        c.fillRect(snap(fx * S), snap(d.y * S), big * S, big * S);
        return;
      }
      var q = Math.round(vx / sp * RAIN_SLOPES), key = col + q + ':' + R.len;
      var sk = d.key === key && d.sk || (d.key = key, d.sk = streak(col, q, R.len));
      c.drawImage(sk, snap((d.x + sk.dx) * S), snap((d.y + sk.dy) * S), sk.width * S, sk.height * S);
    });
    c.setTransform(dpr, 0, 0, dpr, 0, streetDrop * dpr);
    c.fillStyle = R.colours[R.colours.length - 1];
    var left = Math.floor(dist) - ambX();
    var splashes = Math.round(R.splashes * Math.min(1, rainN / R.drops));
    for (var si = 0; si < splashes; si++) {
      var sph = tr / 0.45 + hash(si * 7 + 5), cyc = Math.floor(sph), sa = sph - cyc, spl = rs.spl[si];
      if (!spl || spl.cyc !== cyc) spl = rs.spl[si] = { cyc: cyc, x: left + Math.floor(hash(si * 13 + cyc * 101) * cols) };
      var sx = sxOf(spl.x), spy = base + 2 + Math.floor(hash(si * 17 + cyc * 37) * (roadEnd - base - 3));
      if (sx < -3 * S || sx > vw + 2 * S) continue;
      if (sa < 0.3) c.fillRect(sx, (spy - 1) * S, S, S);
      else if (sa < 0.65) { c.fillRect(sx - S, (spy - 1) * S, S, S); c.fillRect(sx + S, (spy - 1) * S, S, S); }
      else if (sa < 0.85) { c.fillRect(sx - 2 * S, spy * S, S, S); c.fillRect(sx + 2 * S, spy * S, S, S); }
    }
  }
  /** The wires sagging between two poles `len` art px apart (`wires`:
   * [dx from a pole's middle, dy from its top] each), in look.wire, baked
   * once: { canvas, dx, dy } from the first pole's middle and top. */
  var wireSpans = {};
  function wireSpan(len, wires) {
    var key = LOOK.wire + len + JSON.stringify(wires);
    if (key in wireSpans) return wireSpans[key];
    if (!wires.length) return (wireSpans[key] = null);
    var x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, dots = [];
    for (var wx = 0; wx <= len; wx++) {
      var u = wx / len, sag = Math.round(5 * 4 * u * (1 - u));
      wires.forEach(function (wr) {
        var x = wx + wr[0], y = wr[1] + sag;
        dots.push([x, y]);
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      });
    }
    var cv = document.createElement('canvas');
    cv.width = x1 - x0 + 1; cv.height = y1 - y0 + 1;
    var g = cv.getContext('2d');
    g.fillStyle = LOOK.wire;
    dots.forEach(function (d) { g.fillRect(d[0] - x0, d[1] - y0, 1, 1); });
    cv.dx = x0; cv.dy = y0;
    return (wireSpans[key] = cv);
  }
  /** The body's top row of an ambulance with its wheels on row foot. */
  function ambTop(foot, bob) {
    var amb = SCENE.sprites.ambulance, wheels = amb.wheels || [], wh = size('wheel1').h;
    var axle = foot - 1 - (wh - 1 - Math.floor(wh / 2));
    return axle - (wheels.length ? wheels[0][1] : amb.h) + bob;
  }
  /** An ambulance at street x, wheels on row foot; returns its body's top row. */
  function drawAmb(x, foot, frame, rolled, bob) {
    var amb = SCENE.sprites.ambulance, wheels = amb.wheels || [], wh = size('wheel1').h;
    var axle = foot - 1 - (wh - 1 - Math.floor(wh / 2)), bodyTop = ambTop(foot, bob);
    var sx = sxOf(x);
    if (sx > vw || sx + amb.w * S < 0) return bodyTop;
    ctx.drawImage(art[frame], sx, bodyTop * S, size(frame).w * S, size(frame).h * S);
    var wf = Math.floor(rolled / WHEEL_STEP) % 2 ? 'wheel2' : 'wheel1', wsz = size(wf);
    wheels.forEach(function (wh) {
      ctx.drawImage(art[wf], sx + (wh[0] - Math.floor(wsz.w / 2)) * S, (axle - Math.floor(wsz.h / 2)) * S, wsz.w * S, wsz.h * S);
    });
    return bodyTop;
  }
  /** Our ambulance's headlamps after dark (a phase look with `light`, a
   * map of each palette colour to a brighter one): a pool of light on the
   * road ahead, the road's own colour lifted one to three steps up that
   * map, so it stays in the palette. It rises just past the bumper (the
   * sprite's `headlamp` anchor) and dies away ahead, brightest on the
   * near lane's middle; an ordered dither between the steps, fixed to the
   * ambulance so it rides along without crawling. Baked once per phase
   * into a 1x canvas (`beamArt`) and drawn over the road before the
   * centre line and anything on it: no pixels are read back, which stalled
   * every frame and slowed the page down over time. */
  var BEAM_L = 64, BEAM_UP = 11, BEAM_DOWN = 3;      // reach ahead; rows above and below the wheels' row
  // A sprite with a `torch` anchor (medieval: the driver holds one up)
  // throws a small round pool instead, centred under the flame, at most
  // two steps up; it flickers between two baked sizes while it moves.
  var TORCH_R = 32, TORCH_FLICKER_MS = 150;
  var beamCache = {};
  function beamArt(now) {
    var map = LOOK.light, amb = SCENE.sprites.ambulance, torch = amb.torch;
    if (!map) return null;
    var fl = torch && MOTION ? Math.floor(hash(Math.floor(now / TORCH_FLICKER_MS)) * 2) : 0;
    var key = level + ':' + phase + ':' + weather + ':' + fl;
    if (beamCache[key]) return beamCache[key];
    var lamp = amb.headlamp || [amb.w - 2, 0];
    var cv = document.createElement('canvas'), H = BEAM_UP + BEAM_DOWN + 1;
    var R = TORCH_R - fl * 2, W = torch ? 2 * R + 1 : BEAM_L;
    cv.width = W; cv.height = H;
    var g = cv.getContext('2d');
    for (var ry = 0; ry < H; ry++) {
      var dy = ry - BEAM_UP + 4;                       // rows from the pool's middle (4 above the wheels' row)
      var fy = 1 - Math.pow(dy / (dy < 0 ? 7 : 6), 2);
      for (var ax = 1; ax <= W; ax++) {
        var I, most = 3;
        if (torch) {
          var dx = (ax - 1 - R) / R, d2 = dx * dx + Math.pow(dy / (dy < 0 ? 8 : 5), 2);
          I = d2 < 1 ? 1.05 * (1 - d2) : 0; most = 2;
        } else {
          var along = ax < 12 ? Math.pow(ax / 12, 1.5) : Math.exp(-(ax - 12) / 22);
          I = fy > 0 ? 1.25 * along * fy : 0;
        }
        var steps = Math.min(most, Math.floor(I * most + bayer(ax + 64 - (torch ? R : 0), ry + 64)));
        if (steps <= 0) continue;
        var col = LOOK.road;
        for (var st = 0; st < steps; st++) col = map[col] || col;
        g.fillStyle = col;
        g.fillRect(ax - 1, ry, 1, 1);
      }
    }
    cv.lamp = torch ? torch[0] - R : lamp[0] + 1;
    return (beamCache[key] = cv);
  }
  /** A helicopter at street x, skids on row foot: parked (rotor still,
   * beacons off) or ours (rotor at `spin`, beacons flashing, the side
   * door open during a rescue). Returns its top row. */
  function drawHeli(x, foot, now, parked, open) {
    var sx = sxOf(x), top = foot - HELI.h;
    if (sx > vw || sx + (HELI.w + 8) * S < 0) return top;
    var frame = parked || !MOTION ? 'helicopter' : 'helicopter_flash' + (Math.floor(now / FLASH_MS) % 2 ? 2 : 1);
    function at(name, cx, cy) {             // a sprite centred on the helicopter's (cx, cy)
      var sp = size(name);
      ctx.drawImage(art[name], sx + Math.round(cx - sp.w / 2) * S, (top + Math.round(cy - sp.h / 2)) * S, sp.w * S, sp.h * S);
    }
    ctx.drawImage(art[frame], sx, top * S, HELI.w * S, HELI.h * S);
    if (open && (now - open.t0) > 250) {
      ctx.drawImage(art.heli_door, sx + HELI.door_at[0] * S, (top + HELI.door_at[1]) * S, size('heli_door').w * S, size('heli_door').h * S);
    }
    // A level's slower `rotor_fps` (a balloon's flame and pennant) slows the frames, not the spin-up.
    var turning = !parked && spin > 0.02, ph = Math.floor(rotorPhase * (HELI.rotor_fps || ROTOR_FPS) / ROTOR_FPS);
    at(turning ? ['rotor1', 'rotor2', 'rotor3', 'rotor2'][ph % 4] : 'rotor1', HELI.mast[0], HELI.mast[1] - 1);
    at(turning ? 'tail_rotor' + (ph % 2 + 1) : 'tail_rotor1', HELI.tail[0], HELI.tail[1]);
    return top;
  }

  /* ---- Reactions to an answer, round the ambulance (screen-fixed, so they
   * ride along as it pulls away), for FX_MS. Right: a heart rises off the
   * roof and sparkles burst outwards. Partly right: a half heart, fewer
   * sparkles. Wrong: a broken heart sinks and red crosses pop up round it.
   * Everything moves smoothly and nothing blinks. */
  var FX_MS = 1900;
  var fx = null;                 // { kind: 'right' | 'partial' | 'wrong', t0 }
  function ease(t) { return 1 - Math.pow(1 - t, 3); }
  function fxPut(name, cx, cy) {            // a sprite centred on art (cx, cy), screen-fixed
    var sp = size(name);
    ctx.drawImage(art[name], snap((cx - sp.w / 2) * S), snap((cy - sp.h / 2) * S), sp.w * S, sp.h * S);
  }
  function drawReaction(now, cx, top, foot) {
    var t = (now - fx.t0) / FX_MS;
    if (t >= 1) { fx = null; return; }
    var k = MOTION ? t : 0.5, mid = (top + foot) / 2;
    if (fx.kind === 'wrong') {
      fxPut('fx_heart_broken', cx, top - 10 + ease(k) * 6);
      [[-34, -6, 0], [34, -2, 0.12], [-20, 14, 0.24], [26, 16, 0.36]].forEach(function (p) {
        if (k >= p[2]) fxPut('fx_cross', cx + p[0], mid + p[1] - ease(clamp((k - p[2]) * 3, 0, 1)) * 4);
      });
      return;
    }
    var rise = ease(k);
    fxPut(fx.kind === 'right' ? 'fx_heart' : 'fx_heart_half', cx, top - 6 - rise * 16);
    var n = fx.kind === 'right' ? 8 : 4;
    for (var i = 0; i < n; i++) {
      var a = (i / n) * Math.PI * 2 + 0.4, reach = 14 + rise * 22;
      fxPut(k < 0.6 ? 'fx_sparkle' : 'fx_sparkle_small', cx + Math.cos(a) * reach * 1.6, mid + Math.sin(a) * reach * 0.8);
    }
  }

  /* ---- Rescues. A loop while the ambulance waits: the rear door opens,
   * two medics wheel the stretcher from the back of the ambulance to the
   * door or wreck, wait there while the patient is handed over (drop-off)
   * or lifted on (pickup), wheel it back, and after a rest go again. */
  var OPEN_S = 0.6, HOLD_S = 1.6, REST_S = 1.6, WALK = 16;   // s, s, s, art px/s
  var flipped = {};
  /** A sprite mirrored, for figures walking left. */
  function flip(name) {
    var a = art[name];
    if (!flipped[name] || flipped[name].src !== a) {   // (a fade draws two sets of art: keep each one's)
      if (a.flipCv) return a.flipCv;
      var cv = document.createElement('canvas');
      cv.width = a.width; cv.height = a.height;
      var g = cv.getContext('2d');
      g.translate(a.width, 0); g.scale(-1, 1); g.drawImage(a, 0, 0);
      flipped[name] = { src: a, cv: cv }; a.flipCv = cv;
    }
    return flipped[name].cv;
  }
  function figure(name, x, foot, left) {
    var sp = size(name), sx = sxOf(x);
    if (sx > vw || sx + sp.w * S < 0) return;
    ctx.drawImage(left ? flip(name) : art[name], sx, (foot - sp.h) * S, sp.w * S, sp.h * S);
  }
  /** Where the loop is at time t (s): { phase, k (0..1 along the way), period }. */
  function rescueState(r, t, from, to) {
    var walk = Math.hypot(to.x - from.x, (to.foot - from.foot) * 2) / WALK;
    var marks = [OPEN_S, walk, HOLD_S, walk, REST_S], period = marks.reduce(function (a, b) { return a + b; });
    var at = t % period, names = ['open', 'out', 'hold', 'back', 'rest'];
    for (var i = 0; i < marks.length; i++) {
      if (at < marks[i]) return { phase: names[i], k: at / marks[i], period: period };
      at -= marks[i];
    }
    return { phase: 'rest', k: 1, period: period };
  }
  /** The rescue's figures, into the depth-sorted layers (`at(depth, fn)`):
   * the rear door with the ambulance, the crew at the row they stand on
   * (on a roof, with the hospital). */
  function drawRescue(now, g, at) {
    var r = rescue, t = (now - r.t0) / 1000;
    var sw = size('stretcher').w, mw = size('medic1').w, from;
    if (veh === 'heli') {                    // out of the side door (drawn open by drawHeli)
      from = { x: r.rear + HELI.door, foot: g.foot };
    } else {
      // The rear door stands open (after a moment) the whole time it waits.
      if (t > 0.25) {
        var dw = size('rear_door').w, dh = size('rear_door').h, sill = (SCENE.sprites.ambulance.wheels || [[0, 23]])[0][1];
        at(g.foot, function () { ctx.drawImage(art.rear_door, sxOf(r.rear) - (dw - 1) * S, (g.top + sill - dh) * S, dw * S, dh * S); });
      }
      from = { x: r.rear - Math.round(sw / 2) - 6, foot: g.foot - 1 };
    }
    var to = { x: r.at.x, foot: r.at.lane === 'door' ? g.base + 2 : r.at.lane === 'roof' ? g.base - r.at.foot : g.road + FAR_LANE + 3 };
    var st = rescueState(r, t, from, to);
    r.period = st.period;
    if (st.phase === 'open' || st.phase === 'rest') return;
    var k = st.phase === 'out' ? st.k : st.phase === 'hold' ? 1 : 1 - st.k;
    var cx = from.x + (to.x - from.x) * k, foot = Math.round(from.foot + (to.foot - from.foot) * k);
    var goingLeft = (to.x < from.x) === (st.phase !== 'back');
    // The patient: on board until handed over (drop-off), or lifted on at
    // the pickup halfway through the hold.
    var carried = r.kind === 'dropoff' ? st.phase === 'out' || st.phase === 'hold' && st.k < 0.5
      : st.phase === 'back' || st.phase === 'hold' && st.k >= 0.5;
    var walked = Math.abs(cx - from.x), step = st.phase === 'hold' ? 0 : Math.floor(walked / 3) % 2;
    var sx = Math.round(cx - sw / 2);
    // One medic leads, one pushes; they swap ends on the way back.
    var lead = goingLeft ? sx - mw + 1 : sx + sw - 1, push = goingLeft ? sx + sw - 1 : sx - mw + 1;
    at(r.at.lane === 'roof' ? g.base + 0.6 : foot, function () {
      figure(step ? 'medic2' : 'medic1', push, foot, goingLeft);
      figure(carried ? 'stretcher_patient' : 'stretcher', sx, foot, goingLeft);
      figure(step ? 'medic1' : 'medic2', lead, foot, goingLeft);
    });
  }
  /** Smoke from a wreck's bonnet: three puffs rising slowly, fading. */
  function smoke(wk, foot, now) {
    var bx = wk.x + w(wk.name) - 9, top = foot - size(wk.name).h + 3;
    for (var i = 0; i < 3; i++) {
      var ph = ((now / 1000) * 0.3 + i / 3) % 1;
      var y = Math.round(top - ph * 16), x = bx + Math.round(Math.sin(ph * 6 + i) * 1.5), r = ph < 0.5 ? 2 : 3;
      ctx.fillStyle = LOOK.smoke[ph < 0.6 ? 0 : 1];
      if (ph < 0.9) ctx.fillRect(sxOf(x), y * S, r * S, r * S);
    }
  }

  window.addEventListener('resize', function () { drawn = ''; });
  draw();                        // now, before the first paint (the canvas is opaque: black till drawn)
  if (MOTION) requestAnimationFrame(tick);
  setInterval(function () { if (!MOTION && followClock()) draw(); }, 60000);
  window.addEventListener('resize', function () { if (!MOTION) draw(); });

  window.EMT_SCENE = {
    /** An answered card (or a quiz starting): on to the next stop. */
    drive: function () { depart(); },
    /** A card was graded: 'right', 'partial' or 'wrong'. */
    react: function (kind) {
      fx = { kind: kind, t0: performance.now() };
      drawn = '';
      if (!MOTION) { draw(); setTimeout(function () { fx = null; draw(); }, FX_MS); }
    },
    /** For tests and screenshots: t (0..1) through the reaction. */
    reactAt: function (t) { if (fx) { fx.t0 = performance.now() - t * FX_MS; drawn = ''; draw(); } },
    get reaction() { return fx && fx.kind; },
    /** No quiz running: drive on. */
    cruise: function () { cruiseOn(); },
    get mode() { return mode; },
    get stop() { return trip ? trip.kind : rescue ? rescue.kind : null; },
    get loaded() { return loaded; },
    /** 'amb', 'heli', or 'none' while changing; the helicopter's height. */
    get vehicle() { return veh; },
    get alt() { return alt; },
    /** For tests and screenshots: be at the stop now (done changing
     * vehicles, if it was), and t s into its loop. */
    arrive: function () {
      if (mode === 'switch') endSwitch();
      if (trip) arrive(performance.now());
      drawn = '';
    },
    /** For tests and screenshots: into the helicopter, in the air (at
     * art px height h; default its cruising ALT). */
    fly: function (h) {
      if (!MOTION) return;
      if (mode === 'switch') endSwitch();
      if (mode === 'scene') leave();
      veh = 'heli'; alt = h == null ? ALT : h; spin = 1; lift0 = alt; pull = null; roofB = null; runs = 0; need = between2(HELI_RUNS);
      if (mode !== 'cruise') { trip = planStop(); mode = 'trip'; }
      drawn = '';
    },
    /** A quiz round of n cards begins: the helicopter is called in once in
     * it (after the first or second pickup), unless we're flying already. */
    round: function (n) { pickups = 0; callAt = veh === 'heli' || n < 3 ? 0 : between2(CALL_AT); },
    /** Debug: change vehicles now. The ambulance calls in the helicopter
     * (the airlift, played out); the helicopter drops straight to the road. */
    swap: function () {
      if (!MOTION) return;
      if (mode === 'switch') endSwitch();
      if (mode === 'scene') leave();
      var cruising = mode === 'cruise';
      if (veh === 'amb') { airlift(); if (cruising) sw.then = 'cruise'; return veh; }
      veh = 'amb'; alt = 0; spin = 0; lift0 = 0; roofB = null; runs = 0; pull = { x0: dist };
      if (cruising) trip = null; else { trip = planStop(); mode = 'trip'; }
      drawn = '';
      return veh;
    },
    /** For tests: change vehicles at the next hospital drop-off. */
    changeNext: function () { need = 0; },
    /** For tests: the rescue loop's length in s (once it's been drawn). */
    get rescuePeriod() { return rescue && rescue.period; },
    rescueAt: function (t) { if (rescue) { rescue.t0 = performance.now() - t * 1000; drawn = ''; } },
    get speed() { return v; },
    get pos() { return pos; },
    /** The scenery level: its name, every level's name, this one's palette. */
    get level() { return level; },
    get levels() { return Object.keys(LEVELS); },
    get data() { return SCENE; },
    /** Swaps every sprite, colour and shape for level `name`'s, and keeps the
     * choice. The street is dealt again; a stop under way is planned again. */
    setLevel: function (name) {
      if (!LEVELS[name] || name === level) return;
      try { localStorage.setItem(LEVEL_KEY, name); } catch (e) { /* this visit only */ }
      if (mode === 'switch') endSwitch();
      var busy = mode === 'trip' || mode === 'scene';
      useLevel(name); heliOf(); dealSky();
      resetStreet(); flipped = {};
      rescue = null; trip = null; fx = null; pull = null; roofB = null; veh = 'amb'; alt = 0; spin = 0; lift0 = 0; runs = 0;
      if (demo && MOTION) demoStart();
      else if (busy && MOTION) { trip = planStop(); mode = 'trip'; } else mode = 'cruise';
      window.dispatchEvent(new CustomEvent('emt-level', { detail: name }));
      drawn = ''; draw();
    },
    /** The pixel editor's art in place of a sprite's (any size); a null
     * canvas takes it away again (the level's own art, size and colours). */
    setArt: function (name, cv, wd, ht) {
      var sp = size(name);
      if (!sp) return;
      if (sp.w0 == null) { sp.w0 = sp.w; sp.h0 = sp.h; }   // the level's own size (useLevel puts it back)
      if (!cv) { wd = sp.w0; ht = sp.h0; }
      // A street sprite's new width moves everything after it: deal the
      // street again (the sky's clouds and same-width art need nothing).
      var moved = SCENE.sprites[name] === sp && sp.w !== wd;
      sp.w = wd; sp.h = ht;
      scenes = {};                                        // the other scenes' copies are stale
      if (sp.role === 'far') rangeShapes = {};            // drawn into the ranges' tiles
      if (cv) { art[name] = edited[name] = cv; if (sp.role === 'far') rangeTiles = {}; }
      else { delete edited[name]; usePhase(phase, weather); }   // rebuilt in this light and weather
      if (moved) resetStreet();
      drawn = '';
      draw();
    },
    /** Jumps the street so the next place showing `name` is mid-screen (a
     * far sprite: the next one on a range). */
    show: function (name) {
      var sp = SCENE.sprites[name];
      if (!sp || /^(vehicle|wheel|rescue|fx|rotor)$/.test(sp.role)) return;
      if (sp.role === 'far') {                            // a distant building: the next one on a range, mid-screen
        var half = window.innerWidth / S / 2, best = null;
        LOOK.ranges.forEach(function (rg) {
          if (!rg.landmarks) return;
          for (var k = Math.floor((dist * rg.depth + half) / LANDMARK_EVERY) + 1, n = 0; n < 400; k++, n++) {
            var lm = landmark(k, rg);
            if (lm && lm.name === name) {
              var d = (lm.x + lm.w / 2 - half) / rg.depth;
              if (best === null || d < best) best = d;
              break;
            }
          }
        });
        if (best !== null) {
          if (mode === 'switch') endSwitch();
          cruiseOn(); veh = 'amb'; alt = 0; pull = null;
          dist = best; pos = Math.round(dist); drawn = ''; draw();
        }
        return;
      }
      var mid = Math.round(window.innerWidth / S / 2) - ambX(), at = null;
      for (var reach = 2000; at === null && reach < 60000; reach *= 2) {
        dealTo(pos + reach);
        var all = street.buildings.concat(street.props, street.cars).filter(function (p) { return p.name === name && p.x > pos; });
        if (all.length) at = all.sort(function (a, b) { return a.x - b.x; })[0];
      }
      if (at) {
        if (mode === 'switch') endSwitch();
        cruiseOn(); veh = 'amb'; alt = 0; pull = null;
        dist = at.x + Math.round(sp.w / 2) - mid; pos = Math.round(dist); drawn = ''; draw();
      }
    },
    /** Console: the art demo (see demoStart); demo(false) ends it. Fires
     * 'emt-demo' on window, for the page to clear the cards away and take
     * the keys (js/cards.js). */
    demo: function (on) {
      if (!MOTION) return 'No art demo: reduced motion is on';
      if (on !== false) demoStart();
      else if (demo) { demo = null; cruiseOn(); }
      window.dispatchEvent(new CustomEvent('emt-demo'));
      return demo ? 'Art demo: click the page, then \u2190/\u2192 change scenery and Esc leaves (or EMT_SCENE.demo(false))' : 'Art demo over';
    },
    get demoing() { return !!demo; },
    draw: function () { drawn = ''; draw(); },
    /** Day and night: pins the clock's hour (null: the real clock). */
    setHour: function (h) { clockHour = h; rainSnap = true; followClock(); clockTick = -1; drawn = ''; draw(); },
    /** Weather: pins it ('clear', 'cloudy', 'rainy', 'stormy'; null: the
     * clock's). `ease`: the rain builds up / dies away as the clock's would. */
    setWeather: function (w, ease) { weatherPin = w; rainSnap = !ease; if (!ease) phase = null; followClock(); clockTick = -1; drawn = ''; draw(); return weather; },
    get weather() { return weather; },
    /** A shooting star now (it shows on a clear night only). */
    meteor: function () { meteorSent = { t0: Date.now(), seed: Math.floor(Math.random() * 1e6) }; },
    get phase() { return phase; },
    /** For tests: the street dealt so far, and dealing it on to art x. */
    get street() { return street; },
    dealTo: function (x) { dealTo(x); },
    /** For tests: how far each range (far to near) has slid at street
     * position d, in device px. */
    slides: function (d) { return slides(d); },
    /** For tests: the rain alone, as each animation frame draws it (on
     * #scene-rain, over the street). */
    drawRain: function () { drawRain(performance.now()); }
  };
})();
