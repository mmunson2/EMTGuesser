/* Progress: XP for finished quizzes (the notecards' and the practice
 * tests'), player levels, and the scenery themes they unlock. In every
 * page's head before js/level.js, which asks it whether the stored theme
 * is unlocked. A finished game pays GAME_XP; the first of the day adds DAILY, raised by the streak (days in a
 * row with a game) by STREAK_STEP a day up to STREAK_MAX times.
 * Kept in localStorage (KEY): { xp, streak, last (local YYYY-MM-DD), games }.
 * No DOM here: js/reward.js draws the results panel and the bar. */
window.EMT_PROGRESS = (function () {
  'use strict';
  var KEY = 'emtguesser.progress';
  // Themes in unlock order, with the player level that unlocks each.
  var THEMES = [
    { id: 'seattle', level: 1 },
    { id: 'alpine', level: 2 },
    { id: 'soviet', level: 3 },
    { id: 'medieval', level: 4 },
    { id: 'murica', level: 5 },
    { id: 'vaporwave', level: 999, special: true }
  ];
  var LEVEL_XP = [0, 100, 250, 450, 700, 1000];   // total XP to reach level 1, 2, ...
  var LATER = 400;                                // XP a level after those
  var GAME_XP = 10;                               // a finished game, whatever its score
  var DAILY = 30;                                 // the day's first game
  var STREAK_STEP = 0.2, STREAK_MAX = 2;          // the daily bonus x1.2 on day 2 ... x2 from day 6

  function dayOf(d) {
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function yesterday(d) { return dayOf(new Date(d.getFullYear(), d.getMonth(), d.getDate() - 1)); }
  function load() {
    var s = null;
    try { s = JSON.parse(localStorage.getItem(KEY)); } catch (e) { /* none, or no storage */ }
    if (!s || typeof s !== 'object') s = {};
    return { xp: Math.max(0, +s.xp || 0), streak: Math.max(0, +s.streak || 0),
      last: typeof s.last === 'string' ? s.last : null, games: +s.games || 0 };
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* this visit only */ } }

  /** Total XP to reach level l. */
  function need(l) {
    return l <= LEVEL_XP.length ? LEVEL_XP[l - 1] : LEVEL_XP[LEVEL_XP.length - 1] + (l - LEVEL_XP.length) * LATER;
  }
  function levelOf(xp) { var l = 1; while (xp >= need(l + 1)) l++; return l; }
  function multiplier(streak) { return Math.min(STREAK_MAX, 1 + STREAK_STEP * Math.max(0, streak - 1)); }
  /** The streak as it stands today: 0 once a day was missed. */
  function streakNow(s, now) {
    return s.last === dayOf(now) || s.last === yesterday(now) ? s.streak : 0;
  }
  function themeLevel(id) {
    for (var i = 0; i < THEMES.length; i++) if (THEMES[i].id === id) return THEMES[i].level;
    return Infinity;
  }
  /** Where `xp` stands: its level, and the XP that level began and the
   * next one begins at. */
  function standing(xp) {
    var level = levelOf(xp);
    return { xp: xp, level: level, from: need(level), to: need(level + 1) };
  }

  // A change made from the console or a test: the page redraws its badge
  // and Scenery screen and leaves a theme that's now locked (js/cards.js).
  function changed() { window.dispatchEvent(new CustomEvent('emt-progress')); }

  return {
    KEY: KEY, THEMES: THEMES, DEFAULT: THEMES[0].id,
    /** The player now: standing(xp) plus streak, its multiplier and
     * whether today's bonus is still to be had. */
    status: function (now) {
      now = now || new Date();
      var s = load(), st = standing(s.xp), streak = streakNow(s, now);
      st.streak = streak;
      st.games = s.games;
      st.dailyDone = s.last === dayOf(now);
      st.multiplier = multiplier(st.dailyDone ? streak : streak + 1);   // what today's bonus is (or was) worth
      return st;
    },
    standing: standing,
    themeLevel: themeLevel,
    unlocked: function (id) {
      for (var i = 0; i < THEMES.length; i++) if (THEMES[i].id === id && THEMES[i].special) return false;
      return levelOf(load().xp) >= themeLevel(id);
    },
    /** `id` if it's unlocked, else the default theme. */
    allowed: function (id) { return id && levelOf(load().xp) >= themeLevel(id) ? id : THEMES[0].id; },
    /** A game finished (`share`, 0..1 of its points, isn't paid on): pays out and
     * returns the breakdown, the XP before and after, and the themes it
     * unlocked. */
    award: function (share, now, gameXp) {
      now = now || new Date();
      var s = load(), today = dayOf(now);
      var r = { game: gameXp != null ? gameXp : GAME_XP, daily: 0, streakBonus: 0, streak: streakNow(s, now) };
      if (s.last !== today) {
        r.streak = s.last === yesterday(now) ? s.streak + 1 : 1;
        r.daily = DAILY;
        r.streakBonus = Math.round(DAILY * (multiplier(r.streak) - 1));
      }
      r.multiplier = multiplier(r.streak);
      r.total = r.game + r.daily + r.streakBonus;
      r.before = standing(s.xp);
      r.after = standing(s.xp + r.total);
      r.unlocked = THEMES.filter(function (th) { return !th.special && th.level > r.before.level && th.level <= r.after.level; })
        .map(function (th) { return th.id; });
      save({ xp: s.xp + r.total, streak: r.streak, last: today, games: s.games + 1 });
      return r;
    },
    /** For tests and debugging: add XP (or set the whole state; null resets). */
    grant: function (xp) { var s = load(); s.xp += xp; save(s); changed(); return standing(s.xp); },
    set: function (state) {
      if (state === null) { try { localStorage.removeItem(KEY); } catch (e) { /* none */ } }
      else save(Object.assign(load(), state));
      changed();
    },
    /** Console: be at the start of level n (its XP; streak kept). */
    setLevel: function (n) {
      n = Math.max(1, Math.floor(+n) || 1);
      var s = load(); s.xp = need(n); save(s); changed();
      return 'Level ' + n + ' (' + s.xp + ' XP)';
    },
    /** Console: back to nothing - level 1, no XP, no streak, today's daily
     * bonus not yet had. */
    reset: function () { this.set(null); return 'Progress reset: level 1, 0 XP, no streak, daily bonus available'; },
    /** Console: 1 XP short of the next level, so the next finished game
     * levels up (streak and daily bonus kept). */
    almost: function () {
      var s = load(), st = standing(s.xp);
      s.xp = st.to - 1; save(s); changed();
      return 'Level ' + st.level + ', ' + s.xp + ' XP: 1 short of level ' + (st.level + 1);
    }
  };
})();
