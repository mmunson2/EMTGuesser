// Grading typed short answers by keyword, for `type: 'text'` questions
// (i18n/questions.en.js). A question's `keys` is a list of ideas, each a
// list of synonyms; the answer must contain every idea (or `need` of them),
// in order if `ordered`, and none of `forbid`. Words match whole: case,
// accents, punctuation, "the"/"of"/"and"/"or" and plurals don't matter,
// number words count as digits, and longer words forgive a typo. A word
// also starts a closed compound of it and another key word ("heart" is in
// "heartbeat", "blood" in "bloodstream"). Loaded
// before js/viewer.js, which shares `distance`.
window.GRADE = (function () {
  const STOP = new Set(['the', 'a', 'an', 'of', 'and', 'or', 'to', 'is', 'are']);
  const NUMBERS = Object.fromEntries(['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven',
    'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen',
    'seventeen', 'eighteen', 'nineteen', 'twenty'].map((w, i) => [w, String(i)]));

  function stem(w) {
    if (NUMBERS[w]) return NUMBERS[w];
    if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
    if (w.length > 3 && w.endsWith('s') && !w.endsWith('ss')) return w.slice(0, -1);
    return w;
  }
  function tokens(text) {
    return text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
      .split(/[^a-z0-9]+/).filter((w) => w && !STOP.has(w)).map(stem);
  }

  function distance(a, b) {
    let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const row = [i];
      for (let j = 1; j <= b.length; j++) {
        row[j] = Math.min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
      prev = row;
    }
    return prev[b.length];
  }
  // Terms a typo apart that mean opposites: "abduction" is never a typo of
  // "adduction".
  const OPPOSITES = ['abduct', 'adduct'];
  const family = (w) => OPPOSITES.find((o) => w.startsWith(o));
  // One typo from 6 letters, two from 12; short words and numbers exactly.
  // (So "voluntary" is not "involuntary", nor "ileum" "ilium".)
  function same(word, key) {
    if (word === key) return true;
    if (/\d/.test(key)) return false;
    if (family(word) && family(key) && family(word) !== family(key)) return false;
    const allowed = key.length >= 12 ? 2 : key.length >= 6 ? 1 : 0;
    return allowed > 0 && distance(word, key) <= allowed;
  }
  // Closed compounds: a key word of 4+ letters counts at the start of an
  // answer word when the rest is itself a word of 4+ letters that some
  // question's keys use ("heart" + "beat"), so "heart" is in "heartbeat"
  // but "art" is not in "artery", nor "child" in "children". Suffixes
  // aren't words here ("pulse" is not in "pulseless"), word parts in the
  // textbook's tables (window.VOCAB: "hypo", "intra", "cardio") never head
  // a compound, so naming the part means naming it, and `forbid` only
  // matches whole words.
  const MIN_HEAD = 4, MIN_TAIL = 4;
  const SUFFIXES = new Set(['less', 'ness', 'ment', 'ship', 'fully', 'able', 'ible', 'like', 'oral', 'ward', 'wards']);
  let known = null, parts = null;
  function knownWords() {
    if (known) return known;
    known = new Set();
    parts = new Set();
    Object.values(window.VOCAB ?? {}).forEach((rows) => rows.forEach(([term]) =>
      term.toLowerCase().split(/[^a-z/]+/).forEach((t) => {
        const [root, vowel] = t.split('/');
        if (root) { parts.add(root); if (vowel) parts.add(root + vowel); }
      })));
    (window.CATEGORIES ?? []).forEach((c) => (c.questions ?? []).forEach((q) =>
      (q.keys ?? []).flat().forEach((k) => tokens(k).forEach((w) => known.add(w)))));
    return known;
  }
  function heads(word, key) {
    if (key.length < MIN_HEAD || word.length < key.length + MIN_TAIL || !word.startsWith(key)) return false;
    knownWords();
    if (parts.has(key)) return false;
    const tail = word.slice(key.length);
    return !SUFFIXES.has(tail) && (knownWords().has(tail) || knownWords().has(stem(tail)));
  }
  // Where a key (one synonym, possibly several words) first occurs at or
  // after `from`: the index just past it, or -1.
  function find(words, key, from = 0, compound = true) {
    const want = tokens(key);
    if (!want.length) return -1;
    for (let i = from; i + want.length <= words.length; i++) {
      if (want.every((k, j) => same(words[i + j], k))) return i + want.length;
      if (compound && want.length === 1 && heads(words[i], want[0])) return i + 1;
    }
    return -1;
  }

  // → { right, credit, hit: [idea indexes found], missed: [idea indexes], forbidden: [words] }
  // credit is the share of the needed ideas found (half a point for one of
  // two prefixes), 1 when right and 0 when a forbidden word appears.
  function grade(q, text) {
    const words = tokens(text);
    const hit = [], missed = [];
    let at = 0;
    q.keys.forEach((idea, i) => {
      const ends = idea.map((k) => find(words, k, q.ordered ? at : 0)).filter((e) => e >= 0);
      if (ends.length) { hit.push(i); if (q.ordered) at = Math.min(...ends); } else missed.push(i);
    });
    const forbidden = (q.forbid ?? []).filter((k) => find(words, k, 0, false) >= 0);
    const need = q.need ?? q.keys.length;
    const right = hit.length >= need && !forbidden.length;
    const credit = forbidden.length ? 0 : Math.min(1, hit.length / need);
    return { right, credit, hit, missed, forbidden };
  }

  // A quiz's history entries each carry `score` (0 to 1): the total, and a
  // number to show (7.5, 2.33).
  const total = (list) => list.reduce((sum, h) => sum + h.score, 0);
  const points = (n) => String(Math.round(n * 100) / 100);

  return { grade, tokens, distance, total, points };
})();
