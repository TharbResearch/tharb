// Fast local spelling candidates. Keep the lexicon and the word cache off the UI thread.
const token = /(?<![\p{L}\p{N}_@#])[\u0621-\u063a\u0641-\u064a]{2,22}(?![\p{L}\p{N}_])/gu;
const article = /^(?:[وف]?(?:[بك]?ال|لل))(?=.{2})/u;
const alphabet = "ابتثجحخدذرزسشصضطظعغفقكلمنهويءأإآؤئةى";
const keyboard = ["ضصثقفغعهخحجد", "شسيبلاتنمكط", "ئءؤرلاىةوزظ"];
const neighbors = new Map();
for (const row of keyboard) {
  for (let i = 0; i < row.length; i++)
    neighbors.set(row[i], row.slice(Math.max(0, i - 1), i) + row.slice(i + 1, i + 2));
}

// Pronounceable forms can be dictionary words in their own right. Resolve them
// outside the word cache so a previous occurrence never decides a later one.
function relativePronoun(plain, word, index) {
  const match = /^([وف]?[بك]?)([أإآ])ل(ت[يى]|ذ[يى]|ذين|لذان|لذين|لتان|لتين|لاتي|لائي|لواتي)$/u.exec(word);
  if (!match) return;
  const [, prefix, initial, rest] = match;
  if (initial === "آ" && rest === "تي") {
    // «أصلحت آلتي» is valid. «المرة المقبلة آلتي ...» calls for a relative pronoun.
    const left = plain.slice(Math.max(0, index - 42), index);
    const right = plain.slice(index + word.length, index + word.length + 32);
    const definiteNoun = /(?:^|[^\p{L}])[وف]?(?:[بك]?[اأإآ]ل|لل)[ء-غف-ي]{2,}\s+$/u.test(left);
    const pronoun = /(?:^|[^\p{L}])(?:هي|أنت|هذه|تلك|من|ما)\s+$/u.test(left);
    if (!definiteNoun && !(pronoun && /^\s+(?:ت[ء-غف-ي]{3,}|كانت|لم|لا|قد)(?!\p{L})/u.test(right))) return;
  }
  return {
    id: "ORT-005",
    kind: "relative",
    target: prefix + "ال" + rest.replace(/ى$/u, "ي"),
    tentative: true,
  };
}

// Common spelling variants which a permissive dictionary can parse as other forms.
const common = new Map(
  Object.entries({
    وانا: "وأنا",
    وانت: "وأنت",
    انا: "أنا",
    انت: "أنت",
    انتم: "أنتم",
    انتي: "أنتِ",
    الان: "الآن",
    ايضا: "أيضا",
    او: "أو",
    هذة: "هذه",
    اللذي: "الذي",
    اللتي: "التي",
    الذى: "الذي",
    التى: "التي",
    فى: "في",
    حتي: "حتى",
    لاكنني: "لكنني",
    لاكنه: "لكنه",
    مسؤل: "مسؤول",
    مسوول: "مسؤول",
    القرائة: "القراءة",
    تاكيد: "تأكيد",
    تاكد: "تأكد",
    اللة: "الله",
  }),
);
const exceptions = new Set("ذرب إنتيليجنس المتضايفين بأل الجزآن لينكدإن".split(" "));

function createSpeller(data, engine) {
  // Positive bands passed Ayaspell. Other common words can suppress a false alarm.
  const frequency = new Map();
  for (const [band, group] of data.bands) for (const word of group.split(" ")) frequency.set(word, band);
  const ambiguous = new Set(data.ambiguous.split(" "));
  const cache = new Map();

  const score = (word) => frequency.get(word) || 0;
  function variants(word) {
    const forms = [word];
    if (/^[وف]/u.test(word)) forms.push(word.slice(1));
    const prefix = word.match(article)?.[0];
    if (prefix) {
      const stem = word.slice(prefix.length);
      forms.push("ال" + stem, stem);
    }
    return [...new Set(forms)];
  }

  // Ayaspell accepts أل as a prefix too. Require a known definite form,
  // and keep words with their own lexical reading (ألعب، ألوان، إلهام).
  function definite(word) {
    const m = /^([وف]?[بك]?)[أإآ]ل(.{2,})$/u.exec(word);
    if (!m || score(word) > 0 || score(word.slice(m[1].length)) > 0) return;
    const [, join, stem] = m;
    const noun = "ال" + stem;
    if (score(noun) > 0 || score(join + noun) > 0 || (score(stem) > 0 && engine?.testSpelling(noun)))
      return { id: "ORT-005", kind: "article", target: join + noun, tentative: true };
    const inner = ending(noun) || hamza(noun);
    if (inner) return { id: "SPELL", kind: "compound", target: join + inner.target, tentative: true };
    if (engine && !engine.testSpelling(word)) {
      const fix = typo(noun);
      if (fix?.target?.startsWith("ال"))
        return { id: "SPELL", kind: "compound", target: join + fix.target, tentative: true };
    }
  }

  function ending(word) {
    if (!word.endsWith("ه") || word.length < 4) return;
    const target = word.slice(0, -1) + "ة";
    const prefix = word.match(article)?.[0];
    if (score(word) > 0) {
      if (prefix && score(target) >= score(word) + 12) return { id: "ORT-004", target, tentative: true };
      return;
    }
    const forms = variants(target);
    for (const form of forms) {
      const rank = score(form);
      if (rank < 27) continue;
      const origin = form.slice(0, -1) + "ه";
      if (score(origin) > 0 || ambiguous.has(form)) continue;
      if (rank < Math.abs(score(origin)) + 5) continue;
      if (prefix || (rank >= 37 && rank >= Math.abs(score(origin)) + 10))
        return { id: "ORT-004", target, tentative: !prefix };
    }
  }

  function hamza(word) {
    // Propose only when a single form is strongly preferred.
    if (word.length < 3) return;
    const prefix = word.match(article)?.[0] || (/^[وف]/u.test(word) ? word[0] : "");
    const base = word.slice(prefix.length);
    if (base.length < 3) return;
    if (
      /^[أإ](?:ستخدام|ستعمال|شتراك|ختبار|ختيار|جتماع|تصال|نطلاق|نتظار|ست(?:بدال|ثناء|ثمار|عادة|قبال|علام)|قتراح|عتماد|سمك|سمه|سمها|سم)$/u.test(
        base,
      ) ||
      (/^إ(?:سم|بن|مرأ|ست|شت|خت|تص|نت|جت|حت|قت)/u.test(base) && score(prefix + "ا" + base.slice(1)) >= 35)
    ) {
      return { id: "ORT-005", target: prefix + "ا" + base.slice(1), tentative: true };
    }
    if (/^[أإ]/u.test(base)) {
      const target = prefix + (base[0] === "أ" ? "إ" : "أ") + base.slice(1);
      if (
        score(target) >= 35 &&
        (score(word) <= 0 || (score(word) < 30 && score(target) >= score(word) + 16))
      )
        return { id: "ORT-005", target, tentative: true };
    }
    if (!base.startsWith("ا") || variants(word).some((w) => score(w) > 0)) return;
    if (!word.startsWith("ال") && /^[وف]/u.test(word) && !word.match(article)) return;
    const candidates = [];
    for (const letter of "إأآ") {
      const target = prefix + letter + base.slice(1);
      const rank = Math.max(...variants(target).map(score));
      if (rank >= 29 && rank >= Math.abs(score(word)) + 4) candidates.push(target);
    }
    if (candidates.length === 1) return { id: "ORT-005", target: candidates[0], tentative: true };
  }

  // Search one edit away only for unfamiliar words. Prefer adjacent transpositions
  // and extra keystrokes over less specific letter insertions or substitutions.
  function typo(word) {
    if (variants(word).some((w) => score(w) !== 0)) return;
    const unknown = engine && !engine.testSpelling(word);
    if (!unknown && (word.length < 5 || word.length > 13)) return;
    if (unknown && word.length < 4) return;
    if (!unknown && /(?:ية|ين|ون|ات|ان)$/u.test(word) && score(word.slice(0, -2))) return;
    if (!unknown && /^([وف]?[بكل]|س)/u.test(word) && score(word.slice(1))) return;
    const root = word.replace(/(?:هما|هم|ها|نا|كم|كن|هن|ني|ك|ه|ي)$/u, "");
    if (
      root !== word &&
      (score(root) ||
        score(root.replace(/ت$/u, "ة")) ||
        (unknown && engine.testSpelling(root.replace(/ؤ$/u, "أ"))))
    )
      return;
    const candidates = new Map();
    function consider(candidate, kind, minimum, bonus) {
      let rank = score(candidate);
      // Reattach conjunctions and prepositions only if the full form is valid.
      if (unknown && rank === 0 && /^(?:[وف][بك]?ال|[وف]?لل|[بك]ال)/u.test(candidate)) {
        const base = candidate.replace(article, "ال");
        if (score(base) >= minimum + 4 && engine.testSpelling(candidate)) rank = score(base) - 4;
      }
      if (rank < minimum) return;
      if ((candidates.get(candidate)?.value || 0) < rank + bonus)
        candidates.set(candidate, { target: candidate, kind, value: rank + bonus });
    }
    for (let i = 0; i < word.length; i++) {
      const before = word.slice(0, i),
        after = word.slice(i + 1);
      if (i && word[i] === word[i - 1]) consider(before + after, "repeat", unknown ? 24 : 31, 19);
      if (i < word.length - 1 && word[i] !== word[i + 1])
        consider(before + word[i + 1] + word[i] + after.slice(1), "swap", unknown ? 26 : 36, 13);
      if (unknown) {
        if (word.length >= 5) consider(before + after, "extra", 30, 5);
        if ("ضظ".includes(word[i]))
          consider(before + (word[i] === "ض" ? "ظ" : "ض") + after, "replace", 32, 16);
        for (const ch of alphabet) {
          if (word.length >= 5) consider(before + ch + after, "replace", 37, -4);
          consider(before + ch + word.slice(i), "missing", word.length >= 5 ? 33 : 39, 0);
        }
        for (const ch of neighbors.get(word[i]) || "") consider(before + ch + after, "key", 32, 6);
        continue;
      }
      if (i === 0) continue;
      for (const ch of neighbors.get(word[i]) || "") consider(before + ch + after, "key", 41, 2);
      if (i < word.length - 1 && word.length >= 7) consider(before + after, "extra", 44, 0);
      for (const ch of alphabet)
        consider(before + ch + word.slice(i), "missing", word.length >= 6 ? 39 : 42, 0);
    }
    if (unknown) for (const ch of alphabet) consider(word + ch, "missing", 39, 0);
    const ranked = [...candidates.values()].sort((a, b) => b.value - a.value);
    const [best, second] = ranked;
    if (
      !best ||
      (second && second.value + 5 > best.value) ||
      (unknown &&
        ["replace", "missing", "key", "extra"].includes(best.kind) &&
        (best.value < 41 || (second && second.value + 10 > best.value)))
    ) {
      if (unknown)
        return {
          id: "SPELL",
          kind: "unknown",
          options: ranked.slice(0, 3).map((c) => c.target),
          tentative: true,
        };
      return;
    }
    return { ...best, id: "SPELL", tentative: true };
  }
  function lookup(word) {
    if (cache.has(word)) return cache.get(word);
    let result;
    if (common.has(word)) {
      result = { id: "SPELL", target: common.get(word), tentative: true, kind: "replace" };
    } else if (!exceptions.has(word) && !/^(?:الله|الكره|الموجه|المنبه)$/u.test(word)) {
      result = definite(word) || ending(word) || hamza(word);
      if (!result && word.endsWith("ه") && score(word.slice(0, -1) + "ة") <= 0 && score(word) <= 0) {
        const combined = hamza(word.slice(0, -1) + "ة");
        if (combined) result = { ...combined, id: "SPELL", kind: "both" };
      }
      if (!result && word.includes("و") && score(word) <= 0) {
        const target = word.replace("و", "ؤ");
        if (score(target) >= 40 && !variants(word).some((w) => score(w) > 0))
          result = { id: "SPELL", kind: "hamza", target, tentative: true };
      }
      if (!result) result = typo(word);
    }
    if (cache.size >= 4096) cache.clear();
    cache.set(word, result);
    return result;
  }
  return (plain) => {
    const results = [];
    let lastEnd = -1;
    for (const m of plain.matchAll(token)) {
      const word = m[0];
      if (word.length === 2 && !common.has(word)) continue;
      let suggestion = relativePronoun(plain, word, m.index) || lookup(word);
      if (!suggestion?.target && word.endsWith("ه") && !article.test(word) && word.length >= 4) {
        // A feminine demonstrative or an agreeing adjective can disambiguate e.g. هذه مشكله.
        const target = word.slice(0, -1) + "ة";
        const left = plain.slice(Math.max(0, m.index - 22), m.index);
        const right = plain.slice(m.index + word.length, m.index + word.length + 22);
        const context =
          (lastEnd >= 0 && /^\s+$/u.test(plain.slice(lastEnd, m.index))) ||
          /(?:^|\s)(?:هذه|تلك|ثمة|هناك|كل|أي|كانت|لدي|عندي|\S+ة)\s+$/u.test(left) ||
          /^\s+(?:جديد|صحيح|واحد|جميل|كبير|مهم|صغير|عربي|مفيد)[ةه](?!\p{L})/u.test(right);
        if (context && ambiguous.has(target) && score(target) >= score(word) + 9 && score(target) >= 37)
          suggestion = { id: "ORT-004", target, tentative: true };
      }
      if (suggestion) {
        results.push({ ...suggestion, index: m.index, word });
        if (suggestion.target?.endsWith("ة")) lastEnd = m.index + word.length;
      }
    }
    return results;
  };
}

if (typeof module !== "undefined") {
  module.exports = { createSpeller };
} else {
  // Load the full dictionary only once the visitor interacts with the editor.
  // Keep the compact checker running during download and if WASM is unavailable.
  const vocabulary = fetch("./spelling-ar.json").then((r) => r.json());
  let scan,
    engine,
    started = false;
  vocabulary
    .then((data) => {
      scan = createSpeller(data);
      self.postMessage({ ready: true });
    })
    .catch(() => self.postMessage({ ready: false }));
  async function load() {
    const [data, { createHunspellFromStrings }, aff, dic] = await Promise.all([
      vocabulary,
      import("./hunspell/dist/Hunspell.js"),
      fetch("./hunspell/ar.aff"),
      fetch("./hunspell/ar.dic.gz"),
    ]);
    if (!aff.ok || !dic.ok) throw new Error("Arabic dictionary unavailable");
    const stream = dic.body.pipeThrough(new DecompressionStream("gzip"));
    engine = await createHunspellFromStrings(await aff.text(), await new Response(stream).text());
    scan = createSpeller(data, engine);
    self.postMessage({ dictionary: "ready" });
  }
  // Only the selected unknown word needs Hunspell's slower suggestion search.
  const suggestions = new Map();
  self.onmessage = ({ data: { seq, plain, loadDictionary, suggest } }) => {
    if (loadDictionary) {
      if (!started) load().catch(() => self.postMessage({ dictionary: "limited" }));
      started = true;
    } else if (suggest && engine) {
      if (!suggestions.has(suggest)) {
        const choices = engine
          .getSpellingSuggestions(suggest)
          .filter((s) => /^[ء-غف-ي]+$/u.test(s) && !scan(s).length);
        if (suggestions.size >= 256) suggestions.clear();
        suggestions.set(suggest, choices.slice(0, 3));
      }
      self.postMessage({ seq, suggest, choices: suggestions.get(suggest) });
    } else if (scan && typeof plain === "string") self.postMessage({ seq, hits: scan(plain) });
  };
}
