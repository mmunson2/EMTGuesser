/* The notecards' backdrop (cards.html): a side-scrolling 80s vaporwave
 * town on a full-window canvas behind the cards. A neon dusk that never
 * ends: a purple-to-sunset sky with stars and pink clouds, a big sliced
 * synthwave sun and neon-edged mountains, then the road (js/scenery.js,
 * made by tools/scenery.py) running through open country between low-rise
 * towns and high-rise cities (a night skyline rising behind each city),
 * and the sea along the shore below. The ambulance cruises between
 * quizzes; in a quiz each answered card (`drive`) sends it to its next
 * stop, where a rescue loops while the next card is read. The street is dealt from a
 * fixed seed as it goes, so it never runs out. After TimelineGuesser's
 * scenery.
 *
 * Every colour is in the art palette (tools/palette.py, 32 colours); the
 * sky's and sun's in-between shades are 4x4 Bayer dithers of two palette
 * colours. With prefers-reduced-motion the ambulance stays parked.
 *
 * window.EMT_SCENE: drive(), cruise(), setArt(name, canvas, w, h) for the pixel
 * editor, show(name) to bring a sprite into view, draw().
 */
(function () {
  'use strict';

  var SCENE = window.SCENERY || { palette: {}, sprites: {}, sky: {} };
  var canvas = document.getElementById('scene');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');

  // --------------------------------------------------------------- constants
  var SCALE_WIDE = 3;            // screen px per art px ...
  var SCALE_NARROW = 2;          // ... on screens under NARROW px wide
  var NARROW = 700;
  var AMB_AT = 0.16;             // the ambulance's left edge, as a share of the width ...
  var AMB_MIN = 12;              // ... but at least this many art px in
  // The ground band under the buildings' feet, top to bottom, in art px.
  var SIDEWALK = 6, CURB = 2, FAR_LANE = 11, NEAR_LANE = 13, SHORE = 22;
  var SAND = 3;                  // the shore under the road: art rows of beach, then the sea
  var SEA = ['#00a8c6', '#0b6e8a', '#12324f'];   // the water, deepening towards the bottom
  var GLINT_EVERY = 26;          // art px between glints along a row of water ...
  var GLINT_COLOURS = ['#b8fbff', '#ff77c8', '#ffd36e', '#6ff7ff'];
  var SEA_DEPTH = [1.1, 1.7];    // ... each row sliding this many times the road's pace, far to near
  var GROUND = SIDEWALK + CURB + FAR_LANE + 1 + NEAR_LANE + CURB + SHORE;
  var CRUISE = 24;               // art px a second, between quizzes
  var WHEEL_STEP = 4;            // art px of travel per wheel frame
  var FLASH_MS = 420;            // the beacons alternate this often
  var BUMP_EVERY = 30;           // the body dips a pixel over a bump every this many art px ...
  var BUMP = 0.12;               // ... for this share of it
  var BEAT = 64;                 // a street lamp every this many art px in towns and cities ...
  var PALM_CHANCE = 0.75;        // ... with a palm between this often in towns
  var BLOCK_GAP = [10, 28];      // art px of open sidewalk between some buildings ...
  var HOUSE_GAP = [1, 6];        // ... and otherwise between buildings
  var SKY = ['#1a0b2e', '#2d1b4e', '#4b2a7b', '#7a3fb0', '#b24bd6', '#ff4fd8', '#ff77c8', '#ff9a5a'];
  var SKY_BANDS = 28;
  var SUN = ['#fff3b0', '#ffd36e', '#ff9a5a', '#ff77c8', '#ff4fd8'];   // top to bottom
  var STARS = ['#ffffff', '#ffb3e1', '#b8fbff'];
  var FAR_PEAKS = ['#4b2a7b', '#00e5ff'];  // fill, neon ridge line
  var NEAR_PEAKS = ['#2d1b4e', '#ff4fd8'];
  var SKYLINE_REACH = 250;      // art px either side of a city its skyline reaches
  var SKYLINE = '#12324f', SKYLINE_LIGHTS = ['#ff4fd8', '#00e5ff', '#ffd36e'];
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

  /** A sprite as a 1x canvas. */
  function spriteCanvas(sp) {
    var c = document.createElement('canvas');
    c.width = sp.w; c.height = sp.h;
    var cx = c.getContext('2d');
    for (var i = 0; i < sp.px.length; i++) {
      var ch = sp.px.charAt(i);
      if (ch === '.') continue;
      cx.fillStyle = SCENE.palette[ch];
      cx.fillRect(i % sp.w, Math.floor(i / sp.w), 1, 1);
    }
    return c;
  }
  var art = {};                  // name -> canvas (street sprites and sky)
  var SKY_ART = SCENE.sky || {};
  [SCENE.sprites, SKY_ART].forEach(function (set) {
    Object.keys(set).forEach(function (name) { art[name] = spriteCanvas(set[name]); });
  });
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
  var CAR_GAP = [16, 120];       // art px between parked cars ...
  var DOOR_CLEAR = 24;           // ... none this near a door
  function kinds(role) {
    return Object.keys(SCENE.sprites).filter(function (n) {
      return SCENE.sprites[n].role === role && SCENE.sprites[n].weight > 0;
    });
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
    var careAt = 1 + Math.floor(rnd() * 3), n = 0, doors = [];     // every town has a clinic, every city a hospital
    while (true) {
      var name = n++ === careAt ? (kind === 'city' ? 'hospital' : 'clinic') : pick(kinds(kind), rnd, last);
      if (x + w(name) > want && x > from + 8) break;
      s.buildings.push({ name: name, x: x });
      if (SCENE.sprites[name].door != null) doors.push(x + SCENE.sprites[name].door);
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
    var to = x + 8;
    for (var bx = from + 4; bx < to; bx += BEAT) {
      if (bx + BEAT / 2 < to && rnd() < (kind === 'town' ? PALM_CHANCE : 0.3)) {
        s.props.push({ name: 'palm', x: bx + BEAT / 2 - Math.floor(w('palm') / 2) });
      }
      s.props.push({ name: 'lamp', x: bx });
    }
    for (var cx = from + between(rnd, CAR_GAP); ; cx += between(rnd, CAR_GAP)) {
      var car = pick(kinds('parked'), rnd);
      if (cx + w(car) > to) break;
      var cw = w(car);                                   // no parking in front of a door: the crew's way in
      if (doors.some(function (d) { return cx < d + DOOR_CLEAR && cx + cw > d - DOOR_CLEAR; })) continue;
      s.cars.push({ name: car, x: cx });
      cx += w(car);
    }
    return to;
  }
  function countryside(from, rnd) {
    var s = street, to = from + between(rnd, ZONE_LEN.country);
    for (var x = from + 20 + Math.floor(rnd() * 30); x < to - 30; x += 24 + Math.floor(rnd() * 70)) {
      var name = pick(kinds('country'), rnd);
      s.props.push({ name: name, x: x });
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
  function zoneAt(x) {
    dealTo(x + 1);
    for (var i = street.zones.length - 1; i >= 0; i--) if (street.zones[i].from <= x) return street.zones[i];
    return street.zones[0];
  }
  function inView(list, from, to) {
    return list.filter(function (p) { return p.x < to && p.x + w(p.name) > from; });
  }

  // ------------------------------------------------------------ the ambulance
  /* Three modes. `cruise` (no quiz running): it drives on at CRUISE.
   * `trip`: an answered card (drive) sends it to its next stop - a pickup
   * at a house door or a car wreck when it's empty, a drop-off at the next
   * hospital or clinic when it has a patient - speeding up to VMAX and
   * braking to stop with its rear doors there. `scene`: stopped, the
   * street still, while the rescue loops (drawRescue) until the next
   * answer sends it on. */
  var dist = 0;                  // art px driven (fractional) ...
  var pos = 0;                   // ... rounded: the street's offset
  var v = CRUISE;                // art px a second now
  var mode = 'cruise', trip = null, rescue = null, loaded = false;
  var last = 0, drawn = '';
  var ACCEL = 45, DECEL = 50, VMAX = 150;   // art px/s², art px/s
  var TRIP_MIN = 220;            // art px to the next stop at least ...
  var HOUSE_REACH = 700;         // ... a house pickup only this near, else a wreck
  var HOUSE_SHARE = 0.55;        // a pickup is at a house this often, when one is near
  var STOP_PAST = 14;            // art px the ambulance's rear stops past a door or wreck
  /** The next stop from here: { kind, to (where the rear stops), at: { x, lane } }. */
  function planStop() {
    dealTo(dist + 9000);
    var ahead = function (b) { return b.x + SCENE.sprites[b.name].door + STOP_PAST - dist >= TRIP_MIN; };
    if (loaded) {
      var care = street.buildings.filter(function (b) { return (b.name === 'hospital' || b.name === 'clinic') && ahead(b); })[0];
      if (care) {
        var door = care.x + SCENE.sprites[care.name].door;
        return { kind: 'dropoff', to: door + STOP_PAST, at: { x: door, lane: 'door' } };
      }
    }
    var houses = street.buildings.filter(function (b) {
      return /^house_/.test(b.name) && ahead(b) && b.x - dist < HOUSE_REACH;
    });
    if (!loaded && houses.length && Math.random() < HOUSE_SHARE) {
      var h = houses[Math.floor(Math.random() * houses.length)], hd = h.x + SCENE.sprites[h.name].door;
      return { kind: 'house', to: hd + STOP_PAST, at: { x: hd, lane: 'door' } };
    }
    // A wreck appears just past the right of the screen, never in view.
    var edge = dist - ambX() + Math.ceil(window.innerWidth / S) + 12;
    var wx = Math.round(Math.max(dist + TRIP_MIN, edge) + Math.random() * 120), ww = w('wreck');
    street.wrecks.push({ name: 'wreck', x: wx });
    return { kind: 'wreck', to: wx + ww + STOP_PAST, at: { x: wx + Math.round(ww / 2), lane: 'wreck' } };
  }
  /** Leaves a rescue: a pickup puts a patient on board, a drop-off takes them off. */
  function leave() {
    if (mode === 'scene' && rescue) loaded = rescue.kind !== 'dropoff';
    rescue = null;
  }
  function depart() {
    if (!MOTION || mode === 'trip') return;
    leave();
    trip = planStop();
    mode = 'trip';
  }
  function cruiseOn() { leave(); trip = null; mode = 'cruise'; }
  function arrive(now) {
    dist = trip.to; pos = Math.round(dist); v = 0;
    rescue = { kind: trip.kind, at: trip.at, rear: trip.to, t0: now };
    trip = null; mode = 'scene';
  }
  function tick(now) {
    var dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    last = now;
    if (mode === 'cruise') {
      v = v < CRUISE ? Math.min(CRUISE, v + ACCEL * dt) : Math.max(CRUISE, v - DECEL * dt);
      dist += v * dt;
    } else if (mode === 'trip') {
      var rem = trip.to - dist, top = Math.min(VMAX, Math.sqrt(2 * DECEL * Math.max(0, rem)));
      v = v < top ? Math.min(top, v + ACCEL * dt) : top;
      dist += Math.max(v, 3) * dt;
      if (dist >= trip.to - 0.25) arrive(now);
    }
    pos = Math.round(dist);
    // Redraw only when something on screen changed: the street moves in
    // device pixels, not whole art pixels, so it glides; a rescue animates.
    var key = Math.round(dist * S * (window.devicePixelRatio || 1)) + ':' + Math.floor(now / FLASH_MS) % 2 +
      (mode === 'scene' || fx ? ':' + Math.floor(now / 40) : '');
    if (key !== drawn) { drawn = key; draw(now); }
    requestAnimationFrame(tick);
  }

  // ----------------------------------------------------------------- drawing
  var vw = 0, vh = 0, S = 3;
  var skyBits = (function () {
    var rnd = seededRandom('sky'), names = Object.keys(SKY_ART), clouds = [], stars = [];
    for (var i = 0; i < 6; i++) clouds.push({ name: names[i % names.length], u: rnd(), v: 0.12 + rnd() * 0.4, depth: 0.08 + rnd() * 0.12 });
    for (var k = 0; k < 110; k++) stars.push({ u: rnd(), v: rnd() * 0.55, big: rnd() < 0.12, c: STARS[Math.floor(rnd() * STARS.length)] });
    return { clouds: clouds, stars: stars };
  })();
  /** A street sprite at art x (along the street) standing on art row foot. */
  var dpr = 1, ox = 0;           // device px per CSS px; where street x 0 is on screen, CSS px
  function snap(v) { return Math.round(v * dpr) / dpr; }
  function sxOf(x) { return snap(x * S + ox); }
  function put(name, x, foot, dy) {
    var sp = size(name), sx = sxOf(x);
    if (sx > vw || sx + sp.w * S < 0) return;
    ctx.drawImage(art[name], sx, (foot - sp.h + (dy || 0)) * S, sp.w * S, sp.h * S);
  }
  function ambX() { return Math.max(AMB_MIN, Math.round(vw / S * AMB_AT)); }
  /** Sharp peaks: a sum of triangle waves. */
  function peaks(u, seed) {
    function tri(x) { return Math.abs(((x % 2) + 2) % 2 - 1); }
    return 16 * tri(u / 61 + seed) + 9 * tri(u / 23 + seed * 1.7) + 4 * tri(u / 9 + seed * 2.3);
  }
  function hash(n) { return (Math.imul(n ^ 0x5bd1e995, 2654435761) >>> 0) / 4294967296; }

  function draw(now) {
    now = now || performance.now();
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
    var horizon = base * S;
    ox = (ambX() - dist) * S;
    var left = Math.floor(dist) - ambX() - 1, right = left + cols + 2;
    dealTo(right + 200);

    // Sky: night purple at the top through magenta to sunset at the horizon.
    var bandH = Math.max(S, Math.ceil(horizon / SKY_BANDS / S) * S);
    for (var bi = 0; bi * bandH < horizon; bi++) {
      c.fillStyle = ramp(c, SKY, Math.pow(bi * bandH / horizon, 1.3));
      c.fillRect(0, bi * bandH, vw, bandH);
    }
    var loop = vw + 400;
    skyBits.stars.forEach(function (st) {
      var x = ((st.u * loop - dist * S * 0.02) % loop + loop) % loop - 200;
      c.fillStyle = st.c;
      c.fillRect(snap(x), Math.round(st.v * horizon * 0.8 / S) * S, st.big ? 2 * S : S, st.big ? 2 * S : S);
    });

    // The sun: a big disc low over the mountains, yellow to magenta, its
    // lower half cut into slices that thicken towards the horizon.
    var r = Math.max(16, Math.min(42, Math.round(rows * 0.14)));
    var scx = Math.round(cols * 0.62), scy = base - Math.round(r * 1.1);
    for (var dy = -r; dy < r; dy++) {
      var k = (dy + r) / (2 * r);
      if (dy > -r * 0.5) {
        var depth = (dy + r * 0.5) / (r * 1.5);
        if ((dy % 5 + 5) % 5 < 1 + Math.round(depth * 3)) continue;
      }
      var half = Math.round(Math.sqrt(Math.max(0, r * r - (dy + 0.5) * (dy + 0.5))));
      c.fillStyle = ramp(c, SUN, k);
      c.fillRect((scx - half) * S, (scy + dy) * S, half * 2 * S, S);
    }
    skyBits.clouds.forEach(function (cl) {
      var a = art[cl.name], x = ((cl.u * loop - dist * S * cl.depth) % loop + loop) % loop - 200;
      c.drawImage(a, snap(x), Math.round(cl.v * (horizon - 60) / S) * S, a.width * S, a.height * S);
    });

    // Mountains: two ranges with neon ridge lines, then the skyline.
    // Each range's shape is fixed to its own columns and slides as a
    // whole (sub-pixel, in device px), so its edges never shimmer.
    function range(colours, seed, lift, depth) {
      var off = dist * depth, u0 = Math.floor(off), shift = snap(-(off - u0) * S);
      for (var x = 0; x <= cols + 1; x++) {
        var h = Math.round(peaks(u0 + x, seed) + lift), sx = x * S + shift;
        c.fillStyle = colours[0];
        c.fillRect(sx, (base - h) * S, S + 1, h * S);
        c.fillStyle = colours[1];
        c.fillRect(sx, (base - h) * S, S + 1, S);
      }
    }
    range(FAR_PEAKS, 0.3, 40, 0.06);
    range(NEAR_PEAKS, 1.1, 20, 0.15);
    (function skyline() {
      var depth = 0.3, off = dist * depth, rnd, x;
      for (var bx = Math.floor((off - 40) / 12) * 12; bx < off + cols + 40; bx += 12) {
        rnd = seededRandom('tower' + bx);
        var tw = 6 + Math.floor(rnd() * 10), th = 14 + Math.floor(rnd() * 34), sx = bx + Math.floor(rnd() * 6);
        var px0 = snap((sx - off) * S);                    // this tower's left edge on screen
        if (rnd() < 0.3) continue;
        var city = zoneAt(Math.round(bx / depth)), near = city.kind === 'city' ||
          zoneAt(Math.round(bx / depth) + SKYLINE_REACH).kind === 'city' || zoneAt(Math.max(0, Math.round(bx / depth) - SKYLINE_REACH)).kind === 'city';
        if (!near) continue;                              // the skyline stands only round a city
        c.fillStyle = SKYLINE;
        c.fillRect(px0, (base - th) * S, tw * S, th * S);
        var lit = SKYLINE_LIGHTS[Math.floor(rnd() * SKYLINE_LIGHTS.length)];
        c.fillStyle = lit;
        c.fillRect(px0, (base - th) * S, tw * S, S);       // a neon roofline
        for (var wy = base - th + 3; wy < base - 3; wy += 3) {
          for (x = 1; x < tw - 1; x += 2) if (rnd() < 0.3) c.fillRect(px0 + x * S, wy * S, S, S);
        }
      }
    })();

    // Buildings on the sidewalk's back edge.
    inView(street.buildings, left, right).forEach(function (p) { put(p.name, p.x, base); });

    // Sidewalk, curb, road (far lane, a dashed centre line, near lane),
    // curb, each edged in neon; then the shore.
    var y = base;
    function band(h, colour) { c.fillStyle = colour; c.fillRect(0, y * S, vw, h * S); y += h; }
    // The verge: dusty purple in the country, a sidewalk in towns and cities.
    band(SIDEWALK, '#4b2a7b');
    c.fillStyle = '#7a3fb0';
    for (var kq = Math.floor(left / 7); kq * 7 < right; kq++) {   // flecks of grit
      var h0 = hash(kq);
      if (h0 < 0.5) c.fillRect(sxOf(kq * 7), (base + 1 + Math.floor(h0 * 8)) * S, S, S);
    }
    street.zones.forEach(function (z) {
      if (z.kind === 'country' || z.to < left || z.from > right) return;
      var a = Math.max(0, sxOf(z.from)), b = Math.min(vw, sxOf(z.to));
      c.fillStyle = '#5d5478';
      c.fillRect(a, base * S, b - a, SIDEWALK * S);
      c.fillStyle = '#3b3552';                              // paving joints
      for (var j = Math.ceil(Math.max(z.from, left) / 12); j * 12 < Math.min(z.to, right); j++) {
        c.fillRect(sxOf(j * 12), base * S, S, SIDEWALK * S);
      }
      c.fillStyle = '#00e5ff';
      c.fillRect(a, (base + SIDEWALK - 1) * S, b - a, S);
    });
    band(CURB, '#2d1b4e');
    var road = y;
    band(FAR_LANE, '#3b3552');
    c.fillStyle = '#ffd36e';
    for (var dq = Math.floor(left / 16); dq * 16 < right; dq++) c.fillRect(sxOf(dq * 16), y * S, 8 * S, S);
    band(1, '#3b3552');
    band(NEAR_LANE, '#3b3552');
    band(CURB, '#2d1b4e');
    c.fillStyle = '#ff4fd8';
    c.fillRect(0, (y - CURB) * S, vw, S);
    // Below the road, the shore: a strip of sand, a line of surf, then the
    // sea, deepening downwards, with sunset glints on the water. Nearer
    // rows slide faster (SEA_DEPTH), so the water has depth; nothing
    // twinkles, so nothing flickers.
    band(SAND, '#ffcf9e');
    c.fillStyle = '#ff9a5a';
    for (var sq = Math.floor(left / 5); sq * 5 < right; sq++) {
      var hs = hash(sq + 7919);
      if (hs < 0.4) c.fillRect(sxOf(sq * 5), (y - SAND + Math.floor(hs * 2.5 * SAND) % SAND) * S, S, S);
    }
    var sea = y, seaRows = rows - y + 1;
    c.fillStyle = '#b8fbff';                                // surf
    c.fillRect(0, sea * S, vw, S);
    for (var sy = 1; sy < seaRows; sy++) {
      c.fillStyle = ramp(c, SEA, (sy - 1) / Math.max(1, seaRows - 2));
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
        c.fillStyle = GLINT_COLOURS[Math.floor(hash(gk * 3 + sy) * GLINT_COLOURS.length)];
        c.fillRect(snap((gx0 - off + ambX()) * S), (sea + sy) * S, len * S, S);
      }
    }

    // Things on the verge (lamps, palms, street things; in the country
    // cacti, signs and power poles, wires sagging between the poles), then
    // cars parked along the far lane.
    var front = base + SIDEWALK - 1;
    inView(street.props, left, right).forEach(function (p) { put(p.name, p.x, front); });
    c.fillStyle = '#1a0b2e';
    var poleTop = front - SCENE.sprites.power_pole.h + 2;   // the insulators' row
    for (var pi = 1; pi < street.poles.length; pi++) {
      var p0 = street.poles[pi - 1], p1 = street.poles[pi];
      if (p1 - p0 > POLE_EVERY || p1 < left || p0 > right) continue;
      for (var wx = p0; wx <= p1; wx++) {
        var u = (wx - p0) / (p1 - p0), sag = Math.round(5 * 4 * u * (1 - u));
        [-6, 6].forEach(function (off) {
          var sx1 = sxOf(wx + off);
          if (sx1 + S >= 0 && sx1 < vw) c.fillRect(sx1, (poleTop + sag) * S, S, S);
        });
      }
    }
    var wrecks = inView(street.wrecks, left, right);
    inView(street.cars, left, right).forEach(function (p) {
      if (wrecks.some(function (wk) { return p.x < wk.x + w('wreck') + 10 && p.x + w(p.name) > wk.x - 10; })) return;
      put(p.name, p.x, road + FAR_LANE - 1);              // parked cars keep clear of a wreck
    });
    wrecks.forEach(function (wk) { put('wreck', wk.x, road + FAR_LANE); smoke(wk, road + FAR_LANE, now); });

    // The ambulance in the near lane: wheels turning with the distance,
    // the body bobbing and the beacons flashing.
    var amb = SCENE.sprites.ambulance;
    var frame = !MOTION ? 'ambulance' : Math.floor(now / FLASH_MS) % 2 ? 'ambulance_flash2' : 'ambulance_flash1';
    var wheelR = 5, foot = road + FAR_LANE + 1 + NEAR_LANE - 2;
    var axle = foot - wheelR - 1, bob = MOTION && v > 0 && ((dist / BUMP_EVERY) % 1) < BUMP ? 1 : 0;
    var ax = ambX(), wheels = amb.wheels || [];
    var bodyTop = axle - (wheels.length ? wheels[0][1] : amb.h) + bob;
    c.drawImage(art[frame], ax * S, bodyTop * S, size(frame).w * S, size(frame).h * S);
    var wf = Math.floor(dist / WHEEL_STEP) % 2 ? 'wheel2' : 'wheel1', wsz = size(wf);
    wheels.forEach(function (wh) {
      c.drawImage(art[wf], (ax + wh[0] - Math.floor(wsz.w / 2)) * S, (axle - Math.floor(wsz.h / 2)) * S, wsz.w * S, wsz.h * S);
    });
    if (rescue) drawRescue(now, { foot: foot, top: bodyTop, base: base, road: road });
    if (fx) drawReaction(now, ax + Math.round(amb.w / 2), bodyTop, foot);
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
    if (!flipped[name] || flipped[name].src !== a) {
      var cv = document.createElement('canvas');
      cv.width = a.width; cv.height = a.height;
      var g = cv.getContext('2d');
      g.translate(a.width, 0); g.scale(-1, 1); g.drawImage(a, 0, 0);
      flipped[name] = { src: a, cv: cv };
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
      if (at < marks[i]) return { phase: names[i], k: at / marks[i] };
      at -= marks[i];
    }
    return { phase: 'rest', k: 1 };
  }
  function drawRescue(now, g) {
    var r = rescue, t = (now - r.t0) / 1000;
    // The rear door stands open (after a moment) the whole time it waits.
    if (t > 0.25) {
      var dw = size('rear_door').w;
      ctx.drawImage(art.rear_door, (ambX() - dw + 1) * S, (g.top + 4) * S, dw * S, size('rear_door').h * S);
    }
    var sw = size('stretcher').w, mw = size('medic1').w;
    var from = { x: r.rear - Math.round(sw / 2) - 6, foot: g.foot - 1 };
    var to = { x: r.at.x, foot: r.at.lane === 'door' ? g.base + 2 : g.road + FAR_LANE + 3 };
    var st = rescueState(r, t, from, to);
    if (st.phase === 'open' || st.phase === 'rest') return;
    var k = st.phase === 'out' ? st.k : st.phase === 'hold' ? 1 : 1 - st.k;
    var cx = from.x + (to.x - from.x) * k, foot = Math.round(from.foot + (to.foot - from.foot) * k);
    var goingLeft = st.phase !== 'back';
    // The patient: on board until handed over (drop-off), or lifted on at
    // the pickup halfway through the hold.
    var carried = r.kind === 'dropoff' ? st.phase === 'out' || st.phase === 'hold' && st.k < 0.5
      : st.phase === 'back' || st.phase === 'hold' && st.k >= 0.5;
    var walked = Math.abs(cx - from.x), step = st.phase === 'hold' ? 0 : Math.floor(walked / 3) % 2;
    var sx = Math.round(cx - sw / 2);
    // One medic leads, one pushes; they swap ends on the way back.
    var lead = goingLeft ? sx - mw + 1 : sx + sw - 1, push = goingLeft ? sx + sw - 1 : sx - mw + 1;
    figure(step ? 'medic2' : 'medic1', push, foot, goingLeft);
    figure(carried ? 'stretcher_patient' : 'stretcher', sx, foot, goingLeft);
    figure(step ? 'medic1' : 'medic2', lead, foot, goingLeft);
  }
  /** Smoke from a wreck's bonnet: three puffs rising slowly, fading. */
  function smoke(wk, foot, now) {
    var bx = wk.x + w('wreck') - 9, top = foot - size('wreck').h + 3;
    for (var i = 0; i < 3; i++) {
      var ph = ((now / 1000) * 0.3 + i / 3) % 1;
      var y = Math.round(top - ph * 16), x = bx + Math.round(Math.sin(ph * 6 + i) * 1.5), r = ph < 0.5 ? 2 : 3;
      ctx.fillStyle = ph < 0.6 ? '#b9aecf' : '#8a7fa8';
      if (ph < 0.9) ctx.fillRect(sxOf(x), y * S, r * S, r * S);
    }
  }

  window.addEventListener('resize', function () { drawn = ''; });
  if (MOTION) requestAnimationFrame(tick); else draw();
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
    /** For tests and screenshots: be at the stop now, and t s into its loop. */
    arrive: function () { if (trip) arrive(performance.now()); },
    rescueAt: function (t) { if (rescue) { rescue.t0 = performance.now() - t * 1000; drawn = ''; } },
    get speed() { return v; },
    get cruiseSpeed() { return MOTION ? CRUISE : 0; },
    get pos() { return pos; },
    /** The pixel editor's art in place of a sprite's (any size). */
    setArt: function (name, cv, wd, ht) {
      var sp = size(name);
      if (!sp) return;
      sp.w = wd; sp.h = ht;
      art[name] = cv;
      resetStreet();                                  // widths may have changed
      drawn = '';
      draw();
    },
    /** Jumps the street so the next place showing `name` is mid-screen. */
    show: function (name) {
      var sp = SCENE.sprites[name];
      if (!sp || /^(vehicle|wheel|rescue|fx)$/.test(sp.role)) return;
      var mid = Math.round(window.innerWidth / S / 2) - ambX(), at = null;
      for (var reach = 2000; at === null && reach < 60000; reach *= 2) {
        dealTo(pos + reach);
        var all = street.buildings.concat(street.props, street.cars).filter(function (p) { return p.name === name && p.x > pos; });
        if (all.length) at = all.sort(function (a, b) { return a.x - b.x; })[0];
      }
      if (at) { cruiseOn(); dist = at.x + Math.round(sp.w / 2) - mid; pos = Math.round(dist); drawn = ''; draw(); }
    },
    draw: function () { drawn = ''; draw(); }
  };
})();
