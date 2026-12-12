/* The scenery level's theme on every page, before it paints: sets
 * <html data-level> (css/styles.css's tokens) from the choice js/scene.js
 * keeps, and follows a change made on another page (the notecards' body
 * viewer is one), firing 'emt-level' there too. Pages with the street
 * (js/scene.js) check the name against the levels there are. */
(function () {
  'use strict';
  var KEY = 'emtguesser.level';
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  // A theme not unlocked yet (js/progress.js) falls back to the default.
  function allowed(id) { return window.EMT_PROGRESS ? EMT_PROGRESS.allowed(id) : id || 'seattle'; }
  document.documentElement.dataset.level = allowed(stored());
  window.addEventListener('storage', function (e) {
    if (e.key !== KEY || window.EMT_SCENE) return;   // the street's own setLevel handles its page
    document.documentElement.dataset.level = allowed(e.newValue);
    window.dispatchEvent(new CustomEvent('emt-level', { detail: e.newValue }));
  });
})();
