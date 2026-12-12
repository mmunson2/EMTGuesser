// Each question's past results (score 0 to 1, newest last, the last
// KEEP of them), kept in localStorage and shared by the viewer and the
// notecards. A shown answer counts as 0; "I was right" turns the last into 1.
// The notecards draw unseen and missed questions first, and Browse shows them.
window.STATS = (() => {
  const KEY = 'emtguesser.stats', KEEP = 10;
  // Parsed once per change of the stored text, not per call: the notecards
  // ask for every card's results when they build a deck or list (and the
  // embedded viewer may have written since, so the text is compared).
  let raw = null, all = {};
  function load() {
    let text = null;
    try { text = localStorage.getItem(KEY); } catch { /* no storage: this visit's results only */ }
    if (text !== null && text !== raw) {
      raw = text;
      try { all = JSON.parse(text); } catch { all = null; }
      // Anything but an object of lists counts as no results.
      if (!all || typeof all !== 'object' || Array.isArray(all)) all = {};
    } else if (text === null && raw !== null) { raw = null; all = {}; }
    return all;
  }
  function save() {
    try { raw = JSON.stringify(all); localStorage.setItem(KEY, raw); } catch { /* private mode: not kept */ }
  }
  return {
    of: (id) => (Array.isArray(load()[id]) ? all[id] : []),
    record(id, score) {
      load();
      all[id] = [...(Array.isArray(all[id]) ? all[id] : []), Math.round(score * 100) / 100].slice(-KEEP);
      save();
    },
    overrule(id) {
      const list = load()[id];
      if (Array.isArray(list) && list.length) { all[id] = [...list.slice(0, -1), 1]; save(); }
    },
  };
})();
