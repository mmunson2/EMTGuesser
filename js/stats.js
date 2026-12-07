// Each question's past results (score 0 to 1, newest last, the last
// KEEP of them), kept in localStorage and shared by the viewer and the
// notecards. A shown answer counts as 0; "I was right" turns the last into 1.
// The notecards draw unseen and missed questions first, and Browse shows them.
window.STATS = (() => {
  const KEY = 'emtguesser.stats', KEEP = 10;
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) ?? {}; } catch { return {}; }
  }
  function save(all) {
    try { localStorage.setItem(KEY, JSON.stringify(all)); } catch { /* private mode: not kept */ }
  }
  return {
    of: (id) => load()[id] ?? [],
    record(id, score) {
      const all = load();
      all[id] = [...(all[id] ?? []), Math.round(score * 100) / 100].slice(-KEEP);
      save(all);
    },
    overrule(id) {
      const all = load();
      if (all[id]?.length) { all[id][all[id].length - 1] = 1; save(all); }
    },
  };
})();
