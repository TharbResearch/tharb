(() => {
  const scopeApplies = (rule, scope) => rule.scope.includes("all") || rule.scope.includes(scope);
  const letters = /[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06edـ]/gu;
  const protectedText =
    /```[^]*?(?:```|$)|~~~[^]*?(?:~~~|$)|`[^`\n]+`|«[^»]*»|﴿[^﴾]*﴾|<\/?[a-zA-Z][^>]*>|https?:\/\/\S+|\]\([^)\s]*\)/gu;

  // Preserve UTF-16 offsets for the textarea while matching unvocalised Arabic.
  function normalise(text) {
    let plain = "";
    const offsets = [];
    for (const match of text.matchAll(/.\p{M}*/gsu)) {
      const part = match[0].normalize("NFC").replace(letters, "");
      plain += part;
      for (let i = 0; i < part.length; i++) offsets.push(match.index);
    }
    offsets.push(text.length);
    return { plain: plain.replace(protectedText, (part) => part.replace(/[^\n]/g, "\ufffc")), offsets };
  }

  function prepare(rule) {
    // Python's inline multiline flag is a constructor flag in JS.
    rule.patterns = rule.patterns.map(
      (p) => new RegExp(p.replace(/^\(\?m\)/, ""), p.startsWith("(?m)") ? "gmu" : "gu"),
    );
    rule.pairs = rule.examples.map(([bad, good]) => [bad.normalize("NFC").replace(letters, ""), good]);
    return rule;
  }

  const passive = {
    حفظ: "حُفظ",
    حذف: "حُذف",
    تحديث: "حُدّث",
    قبول: "قُبل",
    رفض: "رُفض",
    إرسال: "أُرسل",
    تعديل: "عُدّل",
    إلغاء: "أُلغي",
    إنشاء: "أُنشئ",
    تفعيل: "فُعّل",
    نشر: "نُشر",
    تأكيد: "أُكّد",
    استلام: "استُلم",
    تغيير: "غُيّر",
    تحميل: "حُمّل",
    نسخ: "نُسخ",
    تسجيل: "سُجّل",
    رفع: "رُفع",
    إضافة: "أُضيف",
  };
  const feminine = new Set(
    "رسالة رسائل بيانات صورة صور كلمة خدمة ملفات معلومات صفحة مقالة خطة تغييرات نسخة تعديلات سيارة بطاقة فاتورة دفعة إعدادات مهمة عملية طلبات ميزة ميزات حجوزات شحنة تذكرة".split(
      " ",
    ),
  );
  const masculine = new Set(
    "مشروع رمز ملف طلب نص نموذج حساب منتج كتاب مقال منشور تقرير رابط عنوان رقم اشتراك موعد حجز تطبيق برنامج مبلغ عنصر مستند بريد مستخدم عميل خيار".split(
      " ",
    ),
  );
  const adverbs = {
    سريع: "بسرعة",
    دوري: "دوريًّا",
    مستمر: "باستمرار",
    تلقائي: "تلقائيًّا",
    يومي: "يوميًّا",
    فوري: "فورًا",
    مباشر: "مباشرةً",
    تدريجي: "تدريجيًّا",
    مجاني: "مجانًا",
  };
  const verbs = {
    إرسال: ["أرسل", "نرسل"],
    تحديث: ["حدّث", "نحدّث"],
    تعديل: ["عدّل", "نعدّل"],
    إنشاء: ["أنشأ", "ننشئ"],
    إعداد: ["أعدّ", "نعدّ"],
    إطلاق: ["أطلق", "نطلق"],
    تنزيل: ["نزّل", "ننزّل"],
    مراجعة: ["راجع", "نراجع"],
    حفظ: ["حفظ", "نحفظ"],
    إضافة: ["أضاف", "نضيف"],
    تغيير: ["غيّر", "نغيّر"],
    حذف: ["حذف", "نحذف"],
    تقديم: ["قدّم", "نقدّم"],
    شراء: ["اشترى", "نشتري"],
    كتابة: ["كتب", "نكتب"],
    استخدام: ["استخدم", "نستخدم"],
    زيارة: ["زار", "نزور"],
    نشر: ["نشر", "ننشر"],
  };

  // Only suggest a rewrite where the local context supplies the needed form.
  function suggestions(text, scope, add) {
    // Limit hamza edits to known forms. Keep any conjunction and vowel marks.
    for (const m of text.matchAll(
      /(?<![\p{L}\p{N}_])[وف]?(?:الى|اسلوب|الاسلوب|الاخطاء|إسمك|إستخدام)(?![\p{L}\p{N}_])/gu,
    )) {
      add("ORT-005", m, (original) => {
        if (m[0].endsWith("الى")) return original.replace("ا", "إ");
        if (m[0].includes("إ")) return original.replace("إ", "ا");
        return original.replace(/ا(?=\p{M}*[سخ])/u, "أ");
      });
    }
    // Basic offline fallback while the larger lexicon loads.
    for (const m of text.matchAll(
      /(?<![\p{L}\p{N}_])[وف]?ال(?:مقبله|مدرسه|جامعه|مكتبه|رساله|سياره|مشكله|طريقه|تجربه|مجموعه|صفحه|معلومه|خدمه|مقاله|شركه|منصه|تذكره|بطاقه|محاضره|محادثه|حكومه|مدينه|عربيه|جديده|صغيره|كبيره|سهله|جميله|رائعه|سريعه|مهمه)(?![\p{L}\p{N}_])/gu,
    )) {
      // A bare word can have a possessive suffix (مكتبه). Restrict these to definite nouns.
      add("ORT-004", m, (word) => word.replace(/ه(?=\p{M}*$)/u, "ة"));
    }
    for (const m of text.matchAll(
      /(?<![\p{L}\p{N}_])[وف]?(?:ال)?(?:ادارة|اجراءات|اجراء|اعدادات|ادخال|ارسال|اشعار|اشعارات|الكتروني|الكترونية|اضافة|اعادة|انشاء|امكانية|اجابة|اجابات)(?![\p{L}\p{N}_])/gu,
    )) {
      if (m[0].endsWith("انشاء") && /^\s+الله/u.test(text.slice(m.index + m[0].length))) continue;
      add("ORT-005", m, (word) => word.replace(/^([وف]?\p{M}*(?:ا\p{M}*ل\p{M}*)?)ا/u, "$1إ"));
    }
    for (const m of text.matchAll(
      /(?<![\p{L}\p{N}_])[وف]?(?:ال)?(?:إستعمال|إستخدام|إختبار|إختيار|إستعلام|إستقبال|إستمرار|إستعادة|إسترجاع|إستبدال|إستثناء|إستثمار|إنتظار|إشتراك|إتصال|إجتماع|إحتياج|إنتقال|إقتراح)(?![\p{L}\p{N}_])/gu,
    )) {
      add("ORT-005", m, (word) => word.replace("إ", "ا"));
    }
    for (const m of text.matchAll(/(?<![\p{L}\p{N}_])[وف]?(?:ان\s+شاء|انشاء)\s+الله(?![\p{L}\p{N}_])/gu)) {
      add("ORT-001", m, (word) => word.replace("انشاء", "إن شاء").replace(/^([وف]?)ان /u, "$1إن "));
    }
    // The phrase can name a time of day. Only the writer can decide.
    for (const m of text.matchAll(/(?<![\p{L}\p{N}_])[وف]?في[ \t]+نهاية[ \t]+اليوم(?![\p{L}\p{N}_])/gu)) {
      add("LEX-055", m, null, {
        alternative: (m[0].startsWith("في") ? "" : m[0][0]) + "في نهاية المطاف",
        ar: "إذا قصدت وقتًا من النهار فأبقِ العبارة. وإذا قصدت الخلاصة فقل «في نهاية المطاف».",
        en: "Keep the phrase for a time of day. If you mean “ultimately”, use «في نهاية المطاف».",
      });
    }
    for (const m of text.matchAll(/(?<!\p{L})([وف]?)(تم|تمت|سيتم) ([ء-ي]+) ([ء-ي]+)/gu)) {
      const [, join, when, action, noun] = m;
      const root = noun.replace(/^ال/, "");
      if (!passive[action] || (!feminine.has(root) && !masculine.has(root))) continue;
      if (/(?:لم|لن|ما|لا|إذا)\s+$/u.test(text.slice(0, m.index))) continue;
      let verb = passive[action] + (feminine.has(root) ? "ت" : "");
      if (when === "سيتم") {
        if (action !== "إرسال") continue;
        verb = feminine.has(root) ? "ستُرسل" : "سيُرسل";
      }
      add("SYN-001", m, join + verb + " " + noun);
    }
    for (const m of text.matchAll(
      /(?<!\p{L})([وف]?)(القيام ب|قام ب|قامت ب|نقوم ب|سنقوم ب|سوف نقوم ب)([ء-ي]+)/gu,
    )) {
      const [, join, prefix, noun] = m;
      if (!verbs[noun]) continue;
      const [past, present] = verbs[noun];
      const forms = {
        "القيام ب": noun,
        "قام ب": past,
        "قامت ب": past.replace(/ى$/, "") + "ت",
        "نقوم ب": present,
        "سنقوم ب": "س" + present,
        "سوف نقوم ب": "س" + present,
      };
      add("SYN-002", m, join + forms[prefix]);
    }
    for (const m of text.matchAll(/(?<!\p{L})بشكل ([ء-ي]+)/gu)) {
      if (adverbs[m[1]]) add("LEX-002", m, adverbs[m[1]]);
    }
    for (const m of text.matchAll(/(?<!\p{L})(يرجى إدخال |أدخل )?البريد الإلكتروني الخاص بك(?!\p{L})/gu)) {
      if (!m[1] || scope === "ui") add("LEX-001", m, (m[1] ? "أدخل " : "") + "بريدك الإلكتروني");
    }
    for (const m of text.matchAll(
      /(?<!\p{L})(?:من الجدير بالذكر أن|تجدر الإشارة إلى أن|يرجى العلم بأن|في الحقيقة والواقع أن) +/gu,
    ))
      add("LEX-003", m, "");
    for (const m of text.matchAll(/(?<!\p{L})خلال (ساعة|دقيقة|دقائق|يوم|أيام|أسبوع|شهر|\p{Nd}+)(?!\p{L})/gu))
      add("SYN-012", m, "في " + m[1]);
    for (const m of text.matchAll(/(?<!\p{L})في حالة حدوث /gu)) add("LEX-007", m, "إذا حدث ");
    for (const m of text.matchAll(/(?<!\p{L})فوريا(?!\p{L})/gu)) add("LEX-013", m, "فورًا");
    if (scope === "ui") {
      for (const m of text.matchAll(/ +بنجاح(?=\s*[.،؛!؟]|\s*$)/gu)) add("MIC-003", m, "");
    }
    for (const m of text.matchAll(/(?<=[ء-ي]) *([,;?])/gu))
      add("PUN-001", m, { ",": "،", ";": "؛", "?": "؟" }[m[1]]);
  }

  function spellingFix(id) {
    if (id === "ORT-001") return (original) => original.replace(/إنشاء/u, "إن شاء");
    if (id === "ORT-002")
      return (original) =>
        original.replace(/هاذا|هاذه|هاذان|هاذين|هاؤلاء|لاكن|ذالك|[أا]ولائك/u, (part) =>
          part.replace(/^ا/u, "أ").replace("ا", ""),
        );
    if (id === "ORT-003")
      return (original) =>
        original
          .replace("عامود", "عمود")
          .replace("آذان", "أذان")
          .replace("محاظر", "محاضر")
          .replace("الضهر", "الظهر")
          .replace("تصنت", "تنصت")
          .replace("مافي", "ما في");
    return null;
  }

  function check(text, scope, rules, spellingOnly = false, hits = []) {
    const { plain, offsets } = normalise(text);
    const candidates = [];
    const available = new Map(
      rules
        .filter((r) => scopeApplies(r, scope) && (!spellingOnly || r.id.startsWith("ORT-")))
        .map((r) => [r.id, r]),
    );
    function add(id, m, after = null, choice = null) {
      const rule = available.get(id);
      if (!rule || !m[0].length || m[0].includes("\ufffc")) return;
      const start = offsets[m.index],
        end = offsets[m.index + m[0].length];
      const before = text.slice(start, end);
      if (typeof after === "function") after = after(before.normalize("NFC"));
      if (before === after) return;
      candidates.push({ ...rule, start, end, before, after, choice });
    }
    for (const rule of available.values()) {
      for (const [phrase, good] of spellingOnly && rule.id === "ORT-001" ? [] : rule.pairs) {
        if (!phrase || !plain.includes(phrase)) continue;
        const escaped = phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        const pattern = new RegExp("(?<![\\p{L}\\p{N}_])" + escaped + "(?![\\p{L}\\p{N}_])", "gu");
        for (const m of plain.matchAll(pattern)) add(rule.id, m, good);
      }
      for (const pattern of rule.patterns) {
        for (const m of plain.matchAll(pattern)) add(rule.id, m, spellingFix(rule.id));
      }
    }
    suggestions(plain, scope, add);
    available.set("SPELL", { id: "SPELL" });
    for (const { id, word, index, target, tentative, kind, options } of hits) {
      if (plain.slice(index, index + word.length) !== word) continue;
      const original = text.slice(offsets[index], offsets[index + word.length]);
      let alternative = target;
      if (id === "ORT-004") {
        alternative = original.replace(/ه(?=\p{M}*$)/u, "ة");
      } else if (original !== word && target) {
        // Preserve marks on letter-for-letter changes, including decomposed hamzas.
        if (word.length !== target.length) continue;
        let pos = 0;
        alternative = original.normalize("NFC").replace(/[ء-غف-ي]/gu, () => target[pos++]);
      }
      const match = { 0: word, index };
      if (kind === "unknown") add(id, match, null, { word, options });
      else if (!tentative) add(id, match, alternative);
      else add(id, match, null, { alternative, spelling: true, kind });
    }
    // Let writers fix individual words before applying a style rewrite to that span.
    const priority = (item) => (item.id.startsWith("ORT-") ? 0 : item.id === "SPELL" ? 1 : 2);
    candidates.sort(
      (a, b) =>
        priority(a) - priority(b) ||
        Number(a.after === null) - Number(b.after === null) ||
        b.end - b.start - (a.end - a.start),
    );
    const taken = new Uint8Array(text.length);
    const accepted = [];
    for (const item of candidates) {
      if (taken.subarray(item.start, item.end).includes(1)) continue;
      taken.fill(1, item.start, item.end);
      accepted.push(item);
    }
    return { issues: accepted.sort((a, b) => a.start - b.start) };
  }

  function matchRule(edit, local, rules) {
    const exact = local.find((issue) => issue.before === edit.before && issue.after === edit.after);
    return exact || rules.find((rule) => rule.id === edit.rule);
  }

  if (typeof document === "undefined") {
    if (typeof module !== "undefined") {
      module.exports = { prepare, check, matchRule, normalise };
      return;
    }
    let rules;
    self.onmessage = ({ data }) => {
      if (data.rules) {
        rules = data.rules.map(prepare);
        return;
      }
      const { seq, text, scope, spelling, hits } = data;
      const { issues } = check(text, scope, rules, spelling, hits);
      // Rule descriptions stay in the page, even for repeated matches.
      const matches = issues.map(({ id, start, end, before, after, choice }) => ({
        id,
        start,
        end,
        before,
        after,
        choice,
      }));
      self.postMessage({ seq, matches });
    };
    return;
  }
  const root = document.getElementById("playground");
  const dataUrl = new URL(root.dataset.rules, document.baseURI);
  const ar = document.documentElement.lang === "ar";

  function mount(rules) {
    const $ = (id) => root.querySelector("#" + id);
    const input = $("source");
    const sheet = input.parentElement;
    const scroller = sheet.parentElement;
    const samples = [
      [$("sampleName").textContent, "ui", input.defaultValue],
      [
        ar ? "خبر تقني" : "Technology news",
        "editorial",
        `الشركة قامت بإطلاق تحديث جديد للمنصة يتيح للمستخدمين تسجيل الملاحظات الصوتية.

من الجدير بالذكر أن التطبيق يعمل بشكل مستمر في الخلفية حتى بعد إغلاق النافذة.`,
      ],
      [
        ar ? "نصوص واجهة" : "Interface text",
        "ui",
        `يرجى إدخال البريد الإلكتروني.

الرجاء اختيار الخطة.

تبدأ فترة الاشتراك من يوم الدفع.

تمت إضافة المنتج إلى السلة.`,
      ],
      [
        ar ? "مقالة رأي" : "Opinion piece",
        "editorial",
        `في الحقيقة والواقع أن ما نقرؤه اليوم يؤثّر في الطريقة التي نكتب بها غدًا.

خذ على سبيل المثال الجملة التالية: «تم حفظ التغييرات بنجاح». هل نحتاج إلى كل هذه الكلمات؟`,
      ],
      [
        ar ? "مركز المساعدة" : "Help centre",
        "technical",
        `فشل في الاتصال بالخادم. في حالة حدوث خطأ، أعد تشغيل التطبيق.

لم يتم العثور على الملف. تأكّد من اسمه، ثم أعد المحاولة.`,
      ],
      [ar ? "نصّ جديد" : "New text", "editorial", ""],
    ];
    const acceptLabel = $("applyAll").textContent;
    const numeral = (n) => n.toLocaleString(ar ? "ar-EG" : "en");
    const make = (tag, value, cls) => {
      const node = document.createElement(tag);
      if (value !== undefined) node.textContent = value;
      if (cls) node.className = cls;
      return node;
    };
    const icon = (id) => {
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      const use = document.createElementNS(svg.namespaceURI, "use");
      use.setAttribute("href", "#" + id);
      svg.append(use);
      svg.setAttribute("aria-hidden", "true");
      return svg;
    };
    let issues = [],
      ignored = [],
      index = 0,
      comparing = false;
    let debounce,
      toastTimer,
      lastText = "";
    let activeScope = "editorial";
    const historyStack = [];
    function notify(text) {
      $("toast").textContent = text;
      $("toast").hidden = false;
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => ($("toast").hidden = true), 2100);
    }
    function saveState() {
      historyStack.push({
        text: lastText,
        scope: activeScope,
        sample: $("samples").selectedIndex,
        ignored: [...ignored],
        index,
      });
      if (historyStack.length > 80) historyStack.shift();
      $("back").disabled = false;
    }
    function updateCounter() {
      const text = comparing ? $("preview").textContent : input.value;
      const words = text.trim().split(/\s+/).filter(Boolean).length;
      $("count").textContent = ar
        ? "الكلمات " + numeral(words) + "، الحروف " + numeral([...text].length)
        : numeral(words) + (words === 1 ? " word, " : " words, ") + numeral([...text].length) + " characters";
      $("clipboard").disabled = $("clear").disabled = !text.length;
    }
    function changeMode(show) {
      comparing = show;
      $("edit").setAttribute("aria-pressed", String(!show));
      $("compare").setAttribute("aria-pressed", String(show));
      sheet.hidden = show;
      $("preview").hidden = !show;
      $("clipboard").title = show
        ? ar
          ? "نسخ النص بعد التعديل"
          : "Copy edited text"
        : ar
          ? "نسخ النصّ"
          : "Copy text";
      updateCounter();
    }
    function sampleLabel() {
      const option = samples[$("samples").selectedIndex];
      if (!option || input.value !== option[2]) $("samples").selectedIndex = -1;
      $("sampleName").textContent = option && input.value === option[2] ? option[0] : ar ? "نصّي" : "My text";
    }
    function key(issue) {
      return [issue.id, issue.start, issue.before].join("/");
    }
    function drawText() {
      const marks = $("marks"),
        preview = $("preview");
      marks.replaceChildren();
      preview.replaceChildren();
      let pos = 0;
      for (const [i, issue] of issues.entries()) {
        const prefix = input.value.slice(pos, issue.start);
        const mark = make("mark", issue.before, i === index ? "selected" : "");
        if (issue.after === null) mark.classList.add("manual");
        marks.append(prefix, mark);
        preview.append(prefix, issue.after === null ? issue.before : make("ins", issue.after));
        pos = issue.end;
      }
      marks.append(input.value.slice(pos) + "\u200b");
      preview.append(input.value.slice(pos));
    }
    function locate() {
      const mark = $("marks").querySelector(".selected");
      if (!mark || comparing) return;
      const top = mark.offsetTop;
      if (top < scroller.scrollTop + 10 || top + mark.offsetHeight > scroller.scrollTop + scroller.clientHeight) {
        scroller.scrollTop = Math.max(0, top - scroller.clientHeight / 3);
      }
    }
    function details(issue) {
      const box = make("details", undefined, "proof");
      const heading = make("summary");
      heading.append(
        icon("book"),
        issue.evidence
          ? ar
            ? "القاعدة والشاهد"
            : "Rule and evidence"
          : ar
            ? "القاعدة والمثال"
            : "Rule and example",
        icon("down"),
      );
      box.append(heading, make("p", issue.statement));
      const quote = make("blockquote");
      quote.dir = "rtl";
      quote.lang = "ar";
      if (issue.evidence) {
        const { kind, text, source } = issue.evidence;
        const citation = make("small", source);
        if (kind === "quran" && !ar) {
          citation.lang = "en";
          citation.dir = "ltr";
        }
        quote.append(kind === "quran" ? make("span", text, "quran") : text, citation);
      } else {
        quote.append("«" + issue.examples[0][0] + "» ← «" + issue.examples[0][1] + "»");
      }
      const link = make("a", ar ? "اقرأ القاعدة في دليل ذرب" : "Open in the guide");
      link.href = ruleUrl(issue);
      link.target = "_blank";
      link.append(icon("external"));
      box.append(quote, link);
      return box;
    }
    function ruleUrl(issue) {
      return new URL(issue.link, dataUrl).href;
    }
    function ruleLink(issue) {
      const link = make("a", undefined, "rule-link");
      link.href = ruleUrl(issue);
      link.target = "_blank";
      const label = make("span", undefined, "rule-name");
      label.append(make("span", issue.name, "ref-name"), " ", issue.title);
      link.append(label, icon("external"));
      return link;
    }
    function explain(issue) {
      const choice = issue.choice;
      if (choice?.word)
        return ar
          ? "لم نجد هذه الكلمة في المعجم. إن كانت اسمًا أو مصطلحًا، فيمكنك إبقاؤها."
          : "This word is missing from the dictionary. Keep it if it’s a name or a technical term.";
      if (choice?.spelling) {
        const reasons = {
          relative: [
            "إن قصدت الاسم الموصول فاكتبه بألف وصل، مثل «التي» و«الذي».",
            "Arabic relative pronouns such as التي and الذي start with a plain alif.",
          ],
          article: [
            "نكتب «الـ» التعريف بألف وصل من غير همزة.",
            "The definite article ال starts with a plain alif.",
          ],
          compound: [
            "راجع ألف التعريف وكتابة الكلمة بعدها.",
            "Check the definite article and the word that follows.",
          ],
          replace: ["هل تقصد هذه الكلمة؟", "Did you mean this spelling?"],
          both: ["راجع همزة الكلمة والتاء المربوطة في آخرها.", "Check the initial hamza and the final ة."],
          hamza: ["لعلّ الهمزة سقطت من الواو.", "The waw may need a hamza."],
          swap: ["لعلّك كتبت حرفين بترتيب معكوس.", "Two adjacent letters may have been reversed."],
          repeat: ["لعلّك كرّرت حرفًا سهوًا.", "A letter may have been typed twice."],
          missing: ["لعلّ حرفًا سقط من الكلمة.", "A letter may be missing."],
          extra: ["لعلّك زدت حرفًا سهوًا.", "There may be an extra letter."],
          key: ["لعلّك ضغطت على حرف مجاور في لوحة المفاتيح.", "You may have pressed a nearby key."],
        };
        if (choice.kind) return reasons[choice.kind][ar ? 0 : 1];
        if (issue.id === "ORT-004")
          return ar
            ? "إن كنت تقصد الاسم المؤنث، فاكتبه بالتاء المربوطة."
            : "Use a final ة if you mean the feminine form.";
        return issue.statement;
      }
      if (choice) return choice[ar ? "ar" : "en"];
      return issue.after === null ? issue.statement : issue.reason || issue.statement;
    }
    function showChoices(issue, choices) {
      if (issues[index] !== issue) return;
      const alternatives = $("panel").querySelector(".alternatives");
      if (!alternatives) return;
      alternatives.replaceChildren();
      for (const text of choices) {
        const button = make("button", text);
        button.type = "button";
        button.onclick = () => apply([{ ...issue, after: text }]);
        alternatives.append(button);
      }
    }
    function drawPanel() {
      const panel = $("panel"),
        issue = issues[index];
      panel.replaceChildren();
      $("position").textContent = numeral(index + 1) + (ar ? " من " : " of ") + numeral(issues.length);
      root.querySelector(".paging").hidden = !issue;
      $("forward").disabled = $("prev").disabled = issues.length < 2;
      const proposals = issues.filter((i) => i.after !== null);
      $("compare").disabled = !proposals.length && !comparing;
      $("applyAll").disabled = !proposals.length;
      $("applyAll").textContent =
        acceptLabel + (proposals.length ? " (" + numeral(proposals.length) + ")" : "");
      root.querySelector(".all").hidden = !proposals.length;
      if (!issue) {
        const empty = make("div", undefined, "empty");
        empty.append(
          make(
            "strong",
            !input.value
              ? ar
                ? "ابدأ بنصّك"
                : "Start writing"
              : ignored.length
                ? ar
                  ? "انتهت المراجعة"
                  : "Review complete"
                : dictionary === "loading"
                  ? ar
                    ? "نراجع الإملاء…"
                    : "Checking spelling…"
                  : ar
                    ? "لم نجد ملاحظات آلية"
                    : "No matches found",
          ),
        );
        empty.append(
          make(
            "p",
            input.value
              ? ar
                ? "اقرأ النصّ مرّة أخيرة للتأكّد من المعنى والأسلوب."
                : "Read through for meaning and tone before you finish."
              : ar
                ? "تظهر هنا الاقتراحات وأسبابها أثناء الكتابة."
                : "Suggestions will appear here as you write.",
          ),
        );
        if (ignored.length) {
          const restore = make("button", ar ? "إعادة عرض الملاحظات المتجاوَزة" : "Show skipped suggestions");
          restore.onclick = () => {
            saveState();
            ignored = [];
            review();
          };
          empty.append(restore);
        }
        panel.append(empty);
        return;
      }
      const rule = make("div", undefined, "rule");
      const choice = issue.choice;
      if (choice?.word) rule.append(ar ? "كلمة غير معروفة" : "Unrecognized word");
      else if (issue.id === "SPELL") rule.append(ar ? "خطأ مطبعي محتمل" : "Possible typo");
      else rule.append(ruleLink(issue));
      const change = make("div", undefined, "change");
      change.dir = "rtl";
      change.lang = "ar";
      change.append(make(issue.after === null && !choice?.spelling ? "span" : "del", issue.before.trim()));
      const accept = make("button", undefined, "accept");
      const applyLabel = choice ? (ar ? "استبدال" : "Replace") : ar ? "تطبيق" : "Apply";
      accept.append(icon("check"), issue.after === null ? applyLabel : ar ? "قبول" : "Accept");
      let alternative;
      if (choice?.alternative) {
        change.append(make("strong", choice.alternative));
      } else if (issue.after === null) {
        alternative = make("input");
        alternative.placeholder = ar ? "اكتب بديلك هنا" : "Write your alternative";
        alternative.setAttribute("aria-label", ar ? "البديل المقترح" : "Your alternative");
        accept.disabled = true;
        alternative.oninput = () => (accept.disabled = !alternative.value.trim());
        change.append(alternative);
      } else change.append(make("strong", issue.after.trim() || (ar ? "حذف العبارة" : "Remove phrase")));
      const explanation = make("p", explain(issue), "explain");
      const actions = make("div", undefined, "decisions");
      accept.onclick = () =>
        apply([{ ...issue, after: alternative?.value ?? choice?.alternative ?? issue.after }]);
      const skipLabel = choice ? (ar ? "إبقاء" : "Keep") : ar ? "تجاوز" : "Skip";
      const skip = make("button", skipLabel, "skip");
      skip.onclick = () => {
        saveState();
        ignored.push(key(issue));
        issues.splice(index, 1);
        index = Math.min(index, Math.max(0, issues.length - 1));
        if (!issues.length) changeMode(false);
        draw();
        locate();
      };
      actions.append(accept, skip);
      panel.append(rule, change, explanation, actions);
      if (choice?.word) {
        change.insertBefore(make("div", undefined, "alternatives"), alternative);
        showChoices(issue, choice.options);
        if (choice.options.length < 3) worker?.postMessage({ seq: revision, suggest: choice.word });
      }
      if (issue.link) panel.append(details(issue));
    }
    function draw() {
      drawText();
      drawPanel();
      updateCounter();
    }
    function selectIssue(n) {
      if (!issues.length) return;
      index = (n + issues.length) % issues.length;
      changeMode(false);
      draw();
      locate();
    }
    function apply(list) {
      saveState();
      let text = input.value;
      for (const issue of [...list].reverse()) {
        text = text.slice(0, issue.start) + issue.after + text.slice(issue.end);
      }
      ignored = ignored.map((id) => {
        const [rule, offset, ...parts] = id.split("/");
        const shift = list
          .filter((i) => i.end <= Number(offset))
          .reduce((n, i) => n + i.after.length - i.before.length, 0);
        return [rule, Number(offset) + shift, ...parts].join("/");
      });
      setText(text);
    }
    function setText(text) {
      lastText = input.value = text;
      changeMode(false);
      sampleLabel();
      review();
    }
    let worker,
      ready = false,
      dictionary = "idle",
      revision = 0,
      finish,
      onSpelling;
    function requestDictionary() {
      if (!worker || dictionary !== "idle") return;
      dictionary = "loading";
      worker.postMessage({ loadDictionary: true });
    }
    input.addEventListener("focus", requestDictionary);
    function fallback() {
      dictionary = "limited";
      ready = false;
      worker?.terminate();
      worker = undefined;
      onSpelling?.([]);
    }
    try {
      worker = new Worker(new URL("spelling.js", dataUrl));
      worker.onerror = fallback;
      worker.onmessage = ({ data }) => {
        if (data.dictionary) {
          dictionary = data.dictionary;
          return review(0, false);
        }
        if (data.suggest) {
          const selected = issues[index];
          if (data.seq === revision && selected?.choice?.word === data.suggest) {
            const all = new Set([...selected.choice.options, ...data.choices]);
            showChoices(selected, [...all].slice(0, 3));
          }
          return;
        }
        if (data.ready === false) return fallback();
        if (data.ready) {
          ready = true;
          review(0, false);
        } else if (data.seq === revision) onSpelling?.(data.hits);
      };
    } catch {
      fallback();
    }
    // Compile the guide and match it off the main thread. Keep the same checker
    // available on browsers that block workers or cannot start one.
    const byId = new Map(rules.map((rule) => [rule.id, rule]));
    let checker, retry, prepared;
    function localCheck(text, scope, spelling, hits) {
      prepared ??= rules.map(prepare);
      return check(text, scope, prepared, spelling, hits).issues;
    }
    try {
      checker = new Worker(new URL("playground.js", dataUrl));
      checker.onmessage = ({ data }) => {
        if (data.seq !== revision) return;
        retry = undefined;
        finish?.(data.matches.map((m) => ({ ...byId.get(m.id), ...m })));
      };
      checker.onerror = () => {
        checker.terminate();
        checker = undefined;
        retry?.();
      };
      checker.postMessage({ rules });
    } catch {
      checker?.terminate();
      checker = undefined;
    }
    function review(delay = 0, changed = true) {
      if ($("spelling").checked || document.activeElement === input) requestDictionary();
      if (changed) resetAgent();
      const seq = ++revision;
      retry = undefined;
      finish = undefined;
      onSpelling = undefined;
      clearTimeout(debounce);
      updateCounter();
      issues = [];
      // Keep the sheet at full text height even during the asynchronous check.
      $("marks").textContent = input.value + "\u200b";
      $("preview").textContent = input.value;
      const sidebar = root.querySelector("aside");
      sidebar.inert = true;
      sidebar.setAttribute("aria-busy", "true");
      $("compare").disabled = true;
      const display = (matches) => {
        retry = undefined;
        finish = undefined;
        sidebar.inert = false;
        sidebar.removeAttribute("aria-busy");
        const visible = matches.filter((issue) => !ignored.includes(key(issue)));
        issues = visible.slice(0, 100);
        index = Math.min(index, Math.max(0, issues.length - 1));
        $("info").textContent = $("spelling").checked
          ? !worker || dictionary === "limited"
            ? ar
              ? "فحص محدود، تعذّر تحميل المعجم"
              : "Limited check, dictionary unavailable"
            : dictionary === "ready"
              ? ar
                ? "فحص إملائي محلي"
                : "Local spelling check"
              : ar
                ? "يُحمّل ذرب المعجم…"
                : "Loading dictionary…"
          : visible.length > 100
            ? ar
              ? "نعرض أول ١٠٠ ملاحظة."
              : "Showing the first 100 matches."
            : "";
        $("info").hidden = !$("info").textContent;
        draw();
        if (changed && !delay && document.activeElement !== input) locate();
      };
      const scan = (hits) => {
        onSpelling = undefined;
        const text = input.value;
        const scope = activeScope;
        const spelling = $("spelling").checked;
        if (!text) return display([]);
        retry = () => display(localCheck(text, scope, spelling, hits));
        if (!checker) return retry();
        finish = display;
        checker.postMessage({ seq, text, scope, spelling, hits });
      };
      const run = () => {
        if (!ready || !input.value) return scan([]);
        onSpelling = scan;
        worker.postMessage({ seq, plain: normalise(input.value).plain });
      };
      if (delay) debounce = setTimeout(run, delay);
      else run();
    }
    function loadSample() {
      const [, scope, text] = samples[$("samples").selectedIndex];
      activeScope = scope;
      scroller.scrollTop = 0;
      ignored = [];
      index = 0;
      setText(text);
      if (!text) input.focus();
    }
    samples.forEach(([name], i) => $("samples").add(new Option(name, i)));
    $("samples").onchange = () => {
      const previous = samples.findIndex((item) => item[2] === lastText);
      saveState();
      historyStack.at(-1).sample = previous < 0 ? samples.length - 1 : previous;
      loadSample();
    };
    $("spelling").onchange = () => {
      changeMode(false);
      index = 0;
      ignored = [];
      review();
    };
    $("back").onclick = () => {
      const previous = historyStack.pop();
      if (!previous) return;
      $("back").disabled = !historyStack.length;
      activeScope = previous.scope;
      $("samples").selectedIndex = previous.sample;
      ignored = previous.ignored;
      index = previous.index;
      setText(previous.text);
    };
    $("clear").onclick = () => {
      saveState();
      activeScope = "editorial";
      ignored = [];
      index = 0;
      setText("");
      input.focus();
    };
    $("applyAll").onclick = () => apply(issues.filter((i) => i.after !== null));
    $("prev").onclick = () => selectIssue(index - 1);
    $("forward").onclick = () => selectIssue(index + 1);
    $("compare").onclick = () => changeMode(true);
    $("edit").onclick = () => changeMode(false);
    $("clipboard").onclick = async () => {
      try {
        await navigator.clipboard.writeText(comparing ? $("preview").textContent : input.value);
        notify(ar ? "نُسخ النصّ" : "Text copied");
      } catch {
        notify(ar ? "تعذّر النسخ. حدّد النصّ وانسخه يدويًّا." : "Select the text and copy it manually.");
      }
    };
    input.oninput = (event) => {
      requestDictionary();
      saveState();
      if (!input.value.trim() || input.value === event.data) activeScope = "editorial";
      lastText = input.value;
      ignored = [];
      index = 0;
      sampleLabel();
      review(90);
    };
    input.onclick = () => {
      if (input.selectionStart !== input.selectionEnd) return;
      const hit = issues.findIndex((i) => i.start <= input.selectionStart && i.end >= input.selectionStart);
      if (hit >= 0) selectIssue(hit);
    };

    // Remote review is opt-in. Never send keystrokes or load Turnstile on page load.
    const remote = $("agentReview");
    const submit = $("reviewWithSkill");
    const status = $("agentStatus");
    let pending, widget, challengeScript;
    function resetAgent() {
      pending?.abort();
      pending = undefined;
      if (widget !== undefined) window.turnstile.remove(widget);
      widget = undefined;
      submit.disabled = false;
      status.textContent = "";
      $("agentEdits").replaceChildren();
    }
    function challenge(sitekey, signal) {
      challengeScript ??= new Promise((resolve, reject) => {
        const script = document.createElement("script");
        window.onTharbTurnstileLoad = () => {
          delete window.onTharbTurnstileLoad;
          resolve();
        };
        script.src =
          "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onTharbTurnstileLoad";
        script.onerror = () => {
          delete window.onTharbTurnstileLoad;
          script.remove();
          challengeScript = null;
          reject(new Error());
        };
        document.head.append(script);
      });
      return new Promise((resolve, reject) => {
        signal.addEventListener("abort", () => reject(new Error()), { once: true });
        challengeScript
          .then(() => {
            if (signal.aborted) return;
            widget = window.turnstile.render($("challenge"), {
              sitekey,
              action: "review",
              size: "flexible",
              appearance: "interaction-only",
              callback: resolve,
              "error-callback": () => {
                reject(new Error());
                return true;
              },
            });
          })
          .catch(reject);
      });
    }
    function showEdits(edits, text) {
      const results = $("agentEdits");
      const applySelected = make("button", ar ? "تطبيق ما اخترت" : "Apply selected edits");
      const choices = [];
      const update = () => {
        applySelected.disabled = !choices.some((c) => c.box.checked);
      };
      const local = issues;
      for (const edit of edits) {
        const { before, after, rule, reason } = edit;
        const source = matchRule(edit, local, rules);
        const start = text.indexOf(before);
        if ((!source && rule !== "SPELL") || start < 0 || text.lastIndexOf(before) !== start) continue;
        const row = make("div");
        const box = make("input");
        box.type = "checkbox";
        box.onchange = update;
        const label = make("label");
        label.dir = "rtl";
        label.lang = "ar";
        label.append(
          box,
          make("del", before),
          make("strong", after || (ar ? "حذف العبارة" : "Remove phrase")),
        );
        const readable = ar
          ? reason.replace(/\b[A-Z]{3}-\d{3}\b/g, (id) => rules.find((r) => r.id === id)?.name ?? id)
          : reason;
        row.append(label, make("p", readable));
        if (source?.link) row.append(ruleLink(source));
        results.append(row);
        choices.push({ box, before, after, start, end: start + before.length });
      }
      if (!choices.length) {
        status.textContent = ar ? "لم تقترح المهارة تعديلات." : "The skill suggested no edits.";
        return;
      }
      status.textContent = ar ? "اختر التعديلات التي تناسب نصّك." : "Select the edits that fit your text.";
      applySelected.onclick = () => {
        if (input.value !== text) return;
        apply(choices.filter((c) => c.box.checked).sort((a, b) => a.start - b.start));
        root.scrollIntoView({ block: "start" });
      };
      update();
      results.append(applySelected);
    }
    async function enableAgent() {
      if (!["tharb.ai", "www.tharb.ai"].includes(location.hostname) && location.port !== "8787") return;
      const config = await fetch("/api/review", { cache: "no-store" });
      if (!config.ok) return;
      const { sitekey, preview } = await config.json();
      const localToken = location.origin === "http://127.0.0.1:8787" ? preview : null;
      if (!sitekey && !localToken) return;
      remote.hidden = false;
      submit.onclick = async () => {
        resetAgent();
        const text = input.value,
          scope = activeScope;
        if (!/\p{Script=Arabic}/u.test(text) || text.length > 1200) {
          status.textContent = ar
            ? "أدخل نصًّا عربيًّا لا يتجاوز ١٢٠٠ حرف."
            : "Enter up to 1,200 characters of Arabic.";
          return;
        }
        changeMode(false);
        submit.disabled = true;
        const job = (pending = new AbortController());
        const timeout = setTimeout(() => job.abort(), 90000);
        try {
          status.textContent = ar ? "نتحقّق من الطلب…" : "Checking the request…";
          const token = localToken || (await challenge(sitekey, job.signal));
          if (pending !== job || job.signal.aborted) return;
          status.textContent = ar ? "تراجع المهارة نصّك…" : "Reviewing with Tharb…";
          const response = await fetch("/api/review", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            signal: job.signal,
            body: JSON.stringify({
              text,
              scope,
              token,
              spelling: $("spelling").checked,
              lang: ar ? "ar" : "en",
            }),
          });
          if (response.status === 429) {
            const minutes = numeral(Math.ceil(Number(response.headers.get("Retry-After") || 60) / 60));
            status.textContent = ar
              ? "بلغنا حدّ المراجعات. جرّب لاحقًا. وقت الانتظار بالدقائق " + minutes
              : "Review limit reached. Wait time in minutes: " + minutes;
            return;
          }
          if (!response.ok) throw new Error();
          const { edits } = await response.json();
          if (pending === job && input.value === text) showEdits(edits, text);
        } catch {
          if (pending === job)
            status.textContent = ar
              ? "تعذّرت مراجعة المهارة. ما زال الفحص المحلي متاحًا."
              : "Skill review unavailable. Local checks still work.";
        } finally {
          clearTimeout(timeout);
          if (pending === job) {
            if (widget !== undefined) window.turnstile.remove(widget);
            widget = undefined;
            pending = undefined;
            submit.disabled = false;
          }
        }
      };
    }
    enableAgent().catch(() => {}); // Static mirrors still provide the local checker.

    loadSample();
    root.removeAttribute("inert");
    if (location.hash === "#playground") root.scrollIntoView();
  }
  fetch(dataUrl)
    .then((response) => {
      if (!response.ok) throw new Error("Could not load the guide");
      return response.json();
    })
    .then(mount)
    .catch((error) => {
      root.remove();
      console.error("Tharb playground", error);
    });
})();
