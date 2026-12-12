// Focused questions: the ids of questions the player marked to review,
// kept in localStorage so the viewer and the notecards share one list.
// (Lists from before may hold `name-<part id>` ids of the old generated
// name-it questions; the pages ignore ids that match no question.)
window.FOCUS = (() => {
  // A list saved before the split from AnatomyGuesser is read from its key.
  const KEY = 'emtguesser.focused', OLD_KEY = 'anatomyguesser.focused';
  // Parsed once per change of the stored text: the notecards check every
  // card of a set when they count or list it.
  let raw, ids = new Set();
  function load() {
    let text = null;
    try { text = localStorage.getItem(KEY) ?? localStorage.getItem(OLD_KEY); } catch { return ids; }
    if (text !== raw) {
      raw = text;
      let list = null;
      try { list = JSON.parse(text); } catch { /* none */ }
      ids = new Set(Array.isArray(list) ? list : []);   // anything but a list counts as none
    }
    return ids;
  }
  return {
    has: (id) => load().has(id),
    ids: () => [...load()],
    // Adds or removes the id; returns whether it is now focused.
    toggle(id) {
      const next = new Set(load());
      if (!next.delete(id)) next.add(id);
      ids = next;
      try { raw = JSON.stringify([...next]); localStorage.setItem(KEY, raw); } catch { /* private mode: this visit only */ }
      return next.has(id);
    },
  };
})();
