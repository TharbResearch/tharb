"""Counts the marks of machine-written Arabic, sentence by sentence, from the letters alone.

A sentence is a line, or a stretch between full stops, of three Arabic words or more. What stands
between « » is someone else's sentence and is not read.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

AR = "[ء-ي]"
LETTERS = "ء-ي"
VOWEL_MARKS = "\u064b-\u0652\u0670"
VOWELS = rf"[{VOWEL_MARKS}]"
KASRA, FATHA = "\u0650", "\u064e"
LONG = 20
WORD = re.compile(rf"{AR}(?:{VOWELS}*{AR})*")

MARKED = re.compile(rf"^[{LETTERS}]\u064f[{LETTERS}{VOWEL_MARKS}]*")

OPEN_QUOTE, CLOSE_QUOTE = "«", "»"

QUOTE = re.compile(r"«[^»]*»|﴿[^﴾]*﴾|“[^”]*”")

SENT = re.compile(r"(?<=[.!؟…:])\s+|\n")

HEADING = re.compile(r"^(?:#+\s*|={2,}.*={2,}$|-{3,}$)")

MIN_WORDS = 3

TAMMA = re.compile(rf"\b(?:س[يت]|[يتن])?تم(?:ّ)?\s+{AR}{{2,}}")


def plain(word: str) -> str:
    return re.sub(VOWELS, "", word)


def _words(text: str) -> set[str]:
    return {plain(word) for word in text.split()}


NOT_PASSIVE = _words(
    """
أخفيت أخفى أخفي أخفاه أخفيتها يخفي تخفي نخفي يظهر
تظهر نظهر أظهر ينهي تنهي يتيح تتيح نعد نرسل
نبقي أضفنا مكتمل مكتملة مرسل مرسلة مفعّل مفعلة ملغى
ملغاة مستلم مستلمة مسلّم مسلّمة معطّل معطلة معدّ معدّة
منشئ منشأة معيّن مجدول مدرّب مدرّبة معلّم مكلّف موظف
موظفة مباع مؤتمت بعد بعيد بعيدًا ثمّ قبالة عمان
عماني جدول موافق كتّاب بناة فعَلاء فرج نمير مغال
مقلق ملفِت صدفة كونوا فعلى صحبة
"""
)

EITHER = _words(
    """
يرسل ترسل يدخل تدخل ندخل أدخل يكمل تكمل أكمل
ينشئ تنشئ ينشئه تنشئها يقفل تقفل أقفل يضبط تضبط
يعرض تعرض نعرض أعرض يطلق تطلق نطلق أطلق يوقف
أوقف يعدّ تعد يبرز تبرز نبرز يسمح تسمح نسمح
يعرف تعرف نعرف يعلم تعلم نعلم يلغي تلغي نلغي
يمنح تمنح نمنح يحجز تحجز يسند تسند يتخذ تتخذ
يضعف تضعف يجرد تجرد يجرى تجرى يجرين يتحقق يعتبر
يعتد يحتفظ تحتفظ يستطيع تستطيع أستطيع نستطيع يقدر تقدر
أقدر نقدر ينبغي يملك تملك أملك نملك يفترض تفترض
أفترض نفترض يذكّر تذكّر
"""
)

ORDER_LIKE = _words(
    """
    استعمل استخدم اشترك اتخذ انتقل انتظر أوقف أكمل أرسل أصدر أطلق أعد أصلح اعتمد استمر اطلع احتفظ استرد
    استلم استبدل أكد ألغي أعلن أسس أضفنا أنشأ فعّل جرّب مكّن عبّر شبّه عرّف حدّد عدّل جهّز شغّل ثبّت
    نزّل صدّر استورد استخرج ولّد أظهر أعرض أحضر شارك طبّق نفّذ فحص
    """
)

APPEARING = _words(
    """
    تظهر تعمل تصل تبقى تختفي تنتهي تتغير تصبح تكون تضاف تعرض تفتح تسري تتسع تقل تقبل تتحول تنتمي
    تشمل تتضمن تتوفر تختلف تم تبيّن تغير ثبت
    """
)

PRESENT = re.compile(rf"^(?:سوف)?(?:س)?[يتنأ]{AR}{{2,}}")

JOIN_W = re.compile(rf"،\s*و({WORD.pattern})")

JOIN_NOT = re.compile(rf"،\s*ولا\s+({WORD.pattern})")

JOIN_F = re.compile(rf"،\s*ف({WORD.pattern})")

JOIN_AND = re.compile(rf"،\s*و\s?({WORD.pattern})")

YOU = re.compile(rf"^(?:ست{AR}{{2,}}|ت{AR}{{2,}}|يمكنكم?|تستطيع(?:ون|ن|ا|ي)?|يرجى|عليكم?|لكما?)$")

ORDERS = _words(
    """
اضغط اختر افتح اقرأ اكتب ادخل اعثر اسأل اربط
أنشئ انشئ احذف ابحث اشتر اتبع انسخ اطلب املأ
اجعل ابدأ أضف اضف ارفع انقر اسحب أزل ازرع
ادفع اذهب اعمل احذر احرص انقل انظر احصل احجز
امنح احفظ اطبع أكتف ألغ أدخل أدر أدع قل
خذ كن تعال
"""
)

READER_ORDERS = {
    plain(word) for word in ("تأكد", "تذكر", "تنبه", "توقف", "تفقّد", "راجع", "تابع", "تواصل", "تحقق", "احرص", "اشترك")
}

ORDER_ENDINGS = ("", "ي", "ا", "وا", "ن", "ه", "ها", "ك", "كم", "كن", "هم", "هن", "ني", "هما", "كما")

PASTS = {
    "كان",
    "كانت",
    "صار",
    "أصبح",
    "أمكن",
    "ظهر",
    "تم",
    "تمّ",
    "ثبت",
    "حصل",
    "بقي",
    "استمر",
    "بدأ",
    "عمل",
    "قال",
    "أضاف",
    "أسس",
    "أطلق",
    "أعلن",
    "أصدر",
    "أنشأ",
    "تبيّن",
    "تغيّر",
    "تغير",
}

PAST_ENDINGS = ("", "ت", "ا", "وا", "تم", "تن", "نا", "نت", "ها", "ني", "هما", "تما", "ك", "كم", "هم", "هن")

ORDER_FORMS = frozenset(order + ending for order in ORDERS for ending in ORDER_ENDINGS)

PAST_FORMS = frozenset(past + ending for past in PASTS for ending in PAST_ENDINGS)

NOUNS = _words(
    """
نحن أنني أنك أنه أنها أننا أنا أنتم أنتما
أحد إلا إذا إنما أنما أما أمام أمس أولا
أول أثناء أيضًا أيضا أي أيام يوم يوما أيها
أكثر أكثرها أقل أقلها أفضل أعلى أدنى أكبر أصغر
أهم أخير أخرى آخر آخرها أهدأ أدفأ أسرع أبسط
أسهل أرقام أعضاء أشهر أشهرها أسابيع أسعار أعمال أوقات
أربع أربعة أربعين أهداف أسبوع أسبوعين أسبوعيا ألف آلاف
أحيانًا أحيانا أبدًا أبدًا أهلًا أهلا أجواء أدوات أفران
أنواع أطراف أجزاء أموال أشخاص أسماء أسئلة أفلام أمثلة
أكواد أفعال أخطاء أسواق أماكن أساسية أساسيات أسلوب أصدقاء
أولياء أولئك أولى أنماط أنشطة أحداث نفس نفسها نفسه
إليك إنه إنها إنني إنك تصميم تقدير تنبيه تنبيهك
تنبيهات تفعيل تصفية تعزيز تحديد نسخة توفير توسيع تطوير
تجهيز تجربة تنظيم نقاط تفاصيل تعديل نسبة تاريخ تحويل
تسريع تأمين تقرير تقارير توزيع تطبيق تحليل نتائج تأجيل
تسوية تمارين توليد توثيق تحديات تقليل تدريب تعدد تعليم
توقف تباطؤ تحكم تذكير تذكرة تسويق تسعير تسمية توصيل
تفاوض ترويج تثقيف تنمية تسهيل تلبية توظيف تعليقات تصنيفات
تعليمات تخصيص توصيات تقييمات تثبيت تنزيل تسجيلك تعديلاتك تغييرات
تعبئة تفضيلات تقنية تهدئة تحياتي تحية
يها فيه اسم تحت تفصيل تفاصيل نقاط تاريخ نصائح أداء نسخة أيقونة تبويب أنت تصنيف
أرقام نسبة نوع أمام نهاية بداية يومين يعني نبض تطبيقات تجار تحديثات تحديث نقل تقييد نافذة نوافذ
أعمدة أزرار أقسام تبويبات بطاقات نماذج نسخ أحرف أنظمة ألوان أوصاف
أداة ستة ستون ستين
"""
)

YOU_VERBS = _words(
    """
    تختار تعدل تنقل تنتقل تحتاج تحدد تضيف تدير تغير تجد تنشئ تبدأ ترى ترسل تعرف تصدر تطلب تدخل تدفع تقرأ تنشر
    تفعل تضبط تراجع تعيد تفحص تستورد تتبع تربط تحصل تختبر تجرّب تواصل تتصل تكتب تنسخ تضع تضغط ترفع تملأ تلغي
    تكرر تصفي تطّلع تطلع تشحن تسحب توثق ترتب تخفي تشارك توافق تنسق تعد تحاسب تطبق تنفذ توقف تصفح تشتري تسدد
    توصل تركز تدرج تثبت تركب تشغل تتأكد تتذكر تتخذ تريد تحب تفضل تقدر ترغب تلاحظ
    """
)

CLAUSE_HEADS = _words("لا لم لن قد هو هي هم هذا هذه ذلك تلك ليس ليست لكن إذا إن أما كل كذلك")

NOUNS_IN_TA = _words("بيت وقت صوت بنت أخت تحت موت قوت زيت صمت سبت إنترنت الإنترنت انترنت كبريت توقيت تثبيت سكوت")

PAST_SHAPE = re.compile(rf"^(?!ال){AR}{{2,5}}(?:ت|وا)$")

PRONOUNS = ("هما", "كما", "هم", "هن", "كم", "كن", "نا", "ني", "ها", "ك", "ه")

NOT_PURPOSE = "ديك|ديكم|دينا|دى|ما|و|سن|ست|سنا|قد|عل|ذا|ذلك|أن|إن|ن(?:ا|ه|ها|كم)"

PURPOSE = re.compile(rf"^(?:و)?ل(?!{NOT_PURPOSE})(?:ال)?{AR}{{3,}}")

TOPIC = re.compile(r"(?:^|(?<=[\s(«﴿]))أمّ?ا\s")

CONDITION = re.compile(
    rf"(?:^|[\s«(﴿])(?:[وف]?(?:إذا|إن|لو|حين|لمّا|لما|متى|عندما|حينما|كلما|طالما|بمجرد)|في\s+{AR}{{2,}}\s+حال(?:ة)?|في\s+حال(?:ة)?)\s"
)

OFFICIAL = {
    "قوقل ميرشانت سنتر": "Google Merchant Center",
    "جوجل ميرشانت سنتر": "Google Merchant Center",
    "ميرشانت سنتر": "Merchant Center",
    "قوقل سيرش كونسول": "Google Search Console",
    "جوجل سيرش كونسول": "Google Search Console",
    "سيرش كونسول": "Search Console",
    "قوقل تاغ مانجر": "Google Tag Manager",
    "قوقل تاج مانجر": "Google Tag Manager",
    "تاغ مانجر": "Tag Manager",
    "تاج مانجر": "Tag Manager",
    "قوقل أناليتكس": "Google Analytics",
    "جوجل أناليتكس": "Google Analytics",
    "أناليتكس": "Analytics",
    "ميتا بزنس سويت": "Meta Business Suite",
    "ميتا بيزنس سويت": "Meta Business Suite",
    "بزنس سويت": "Business Suite",
    "بيزنس سويت": "Business Suite",
    "مايكروسوفت كلاريتي": "Microsoft Clarity",
    "كلاريتي": "Clarity",
    "هوت جار": "Hotjar",
    "هوتجار": "Hotjar",
    "كلافيو": "Klaviyo",
    "ميل تشيمب": "Mailchimp",
    "ميلتشيمب": "Mailchimp",
    "ميل تشيمبي": "Mailchimp",
    "زوهو بوكينغز": "Zoho Bookings",
    "يونيفونك": "Unifonic",
    "زابير": "Zapier",
    "زابر": "Zapier",
    "شات جي بي تي": "ChatGPT",
    "شات جيبيتي": "ChatGPT",
    "شاتجيبيتي": "ChatGPT",
    "جي ميل": "Gmail",
    "جيميل": "Gmail",
}

SCREEN_NOUN = r"(?:صفحات|صفحة|شاشات|شاشة|تبويبات|تبويب|لوحات|لوحة|نوافذ|نافذة|قوائم|قائمة|إعدادات|بطاقات|بطاقة)"

TOUR_OPEN = re.compile(
    rf"^(?:و(?:في|على|من)|في|على|من)\s+(?:(?:هذه|هذا)\s+)?(?:ال)?{SCREEN_NOUN}(?![\wء-ي])"
    r"|^و?(?:تعرض|يعرض|تفتح|تجد|ستجد)\s+(?:هذه\s+|هذا\s+)?(?:الصفحة|الشاشة|النافذة|القائمة|التبويب)(?![\wء-ي])"
    r"|^هذه (?:الصفحة|الشاشة|النافذة|القائمة|التبويب)(?![\wء-ي])"
)

LABEL = re.compile(r"^(?:و?في (?:هذه|هذا) (?:الصفحة|المقال|الصفحات|المقالة)|في هذه الصفحة)[:.،]?$")

MIN_LETTERS = 3

HALF_WORDS = (2, 14, 12)

HALVES_LEAST, HALVES_SHARE = 3, 0.10

HALVES_WORDS = 4

RUN = 3


def _bare(word: str) -> str:
    return re.sub(r"^[وف]", "", plain(word))


def _noun(stem: str) -> bool:
    return stem in NOUNS or any(stem.endswith(p) and stem[: -len(p)] in NOUNS for p in PRONOUNS if len(stem) > len(p))


def is_reader(word: str) -> bool:
    stem = _bare(word)
    whole = ("يمكنك", "يمكنكم", "عليك", "عليكم", "لك", "لكما", "يرجى")
    if stem in whole or stem.startswith(("تستطيع", "يمكنك")):
        return True
    if stem.startswith("ست") and YOU.match(stem):
        return not stem.endswith(("ك", "كم", "كما", "كن"))
    if is_order(word) or stem in READER_ORDERS or stem in ORDER_LIKE or plain(word) in ORDER_LIKE:
        return True
    base = next((stem[: -len(p)] for p in PRONOUNS if stem.endswith(p) and stem[: -len(p)] in YOU_VERBS), stem)
    return base in YOU_VERBS and not stem.endswith(("ك", "كم", "كما", "كن"))


def subject_class(word: str) -> str:
    if is_reader(word):
        return "you"
    stem = _bare(word)
    if is_past(word):
        return "past"
    if PRESENT.match(stem):
        letter = stem[1] if stem[0] == "س" and len(stem) > 1 else stem[0]
        return "t" if letter == "ت" else "y"
    return ""


def _verb_like(word: str) -> bool:
    stem = plain(word)
    if stem in ORDER_LIKE or stem in READER_ORDERS:
        return True
    return is_order(word) or is_past(word) or (bool(PRESENT.match(stem)) and not _noun(stem))


def verb_before(sentence: str, place: int) -> str:
    for word in reversed(WORD.findall(sentence[:place])):
        if _verb_like(word):
            return plain(word)
    return ""


def addresses_reader(place: int, readers: list[int]) -> bool:
    return any(start < place for start in readers)


def _of_reader(word: str) -> bool:
    stem = _bare(word)
    if not stem.startswith("ت") or not _verb_like(stem):
        return False
    base = next((stem[: -len(p)] for p in PRONOUNS if stem.endswith(p) and stem[: -len(p)] in APPEARING), stem)
    return base not in APPEARING


def reader_verbs(sentence: str) -> list[int]:
    found = []
    for m in WORD.finditer(sentence):
        stem = _bare(m.group())
        if _verb_like(stem) and (is_reader(m.group()) or _of_reader(stem)):
            found.append(m.start())
    return found


def retort(sentence: str) -> int:
    topic = TOPIC.search(sentence)
    if not topic:
        return -1
    return next((j.place for j in joins(sentence) if j.kind == "fa" and j.place > topic.start()), -1)


def answers_condition(sentence: str, place: int) -> bool:
    return bool(CONDITION.search(plain(sentence[:place])))


def continues_list(sentence: str, join: Join, readers: list[int]) -> bool:
    if join.kind == "fa":
        return False
    after = subject_class(join.verb)
    if after == "you":
        return addresses_reader(join.place, readers)
    if after == "t" and _of_reader(join.verb):
        return bool(readers) and readers[0] < join.place
    before = subject_class(verb_before(sentence, join.place))
    return bool(before) and before == after


def is_order(word: str) -> bool:
    return _bare(word) in ORDER_FORMS


def is_past(word: str) -> bool:
    return _bare(word) in PAST_FORMS


def order_before(sentence: str, place: int, *, likely: bool = False) -> bool:
    for m in WORD.finditer(sentence):
        if m.start() >= place:
            return False
        if is_order(m.group()) or (likely and _bare(m.group()) in ORDER_LIKE):
            return True
    return False


@dataclass(frozen=True)
class Join:
    kind: str
    verb: str
    same: bool
    place: int
    marked: bool = False


def joins(sentence: str) -> list[Join]:
    out = []
    for kind, pattern in (("w", JOIN_W), ("la", JOIN_NOT), ("fa", JOIN_F)):
        for m in pattern.finditer(sentence):
            if not is_verb(m.group(1)):
                continue
            verb = plain(m.group(1))
            before = order_before(sentence, m.start(), likely=True)
            same = (kind == "la" and YOU.match(verb) and before) or (
                kind == "w" and (is_order(verb) or (verb in READER_ORDERS and before))
            )
            out.append(Join(kind, verb, same, m.start(), bool(MARKED.match(m.group(1)))))
    return out


def _opens_clause(word: str) -> bool:
    stem = plain(word)
    if stem in CLAUSE_HEADS or is_verb(word):
        return True
    return bool(PAST_SHAPE.match(stem)) and not stem.endswith("ات") and stem not in NOUNS_IN_TA


def two_halves(sentence: str) -> bool:
    sentence = QUOTE.sub("«»", sentence)
    found = JOIN_AND.search(sentence)
    if sentence.count("،") != 1 or not found or not _opens_clause(found.group(1)) or "ولا سيما" in sentence:
        return False
    if any(join.same for join in joins(sentence)):
        return False
    least, first, second = HALF_WORDS
    before, after = (len(WORD.findall(part)) for part in (sentence[: found.start()], sentence[found.start() :]))
    return least <= before <= first and least <= after <= second


def halves_over(text: str) -> list[str]:
    whole = [s for s in sentences(text) if len(WORD.findall(s)) >= HALVES_WORDS]
    found = [s for s in whole if two_halves(s)]
    return found if len(found) >= HALVES_LEAST and len(found) >= HALVES_SHARE * len(whole) else []


@dataclass(frozen=True)
class Named:
    actors: tuple[str, ...] = ()
    extra_terms: tuple[str, ...] = ()
    actor: re.Pattern | None = field(init=False)
    term: re.Pattern | None = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "actor", _actor_pattern(self.actors))
        object.__setattr__(self, "term", _term_pattern(self.extra_terms))


EDGE = r"(?<![\wء-ي])"

AFTER = r"(?![\wء-ي])"

ATTACHED = r"(?:[بلكوف])?"


def _actor_pattern(actors: tuple[str, ...]) -> re.Pattern | None:
    if not actors:
        return None
    names = "|".join(re.escape(name) for name in sorted(set(actors), key=len, reverse=True))
    verb = rf"(?P<verb>[وف]?[يتنأ]{AR}{{2,}})(?P<gap>\s+{WORD.pattern})?"
    return re.compile(EDGE + verb + rf"\s+(?P<actor>{names})" + AFTER)


def _term_pattern(extra_terms: tuple[str, ...]) -> re.Pattern | None:
    terms = sorted({*OFFICIAL, *extra_terms}, key=len, reverse=True)
    names = "|".join(_spaced(term) for term in terms)
    return re.compile(EDGE + ATTACHED + "(?:" + names + ")" + AFTER) if terms else None


def _spaced(phrase: str) -> str:
    return r"[\s\u0640]*".join(re.escape(word) for word in phrase.split())


def lead_actor(sentence: str, named: Named) -> str:
    found = named.actor.match(sentence) if named.actor else None
    return found["actor"] if found else ""


def actor_marks(found: list[str], named: Named) -> Counter:
    leads = [lead_actor(sentence, named) for sentence in found]
    out: Counter = Counter()
    out["same_actor"] = sum(bool(a) and a == b for a, b in zip(leads, leads[1:]))
    run = 0
    for lead in leads:
        run = run + 1 if lead else 0
        out["actor_run"] += run == RUN
    return out


def text_marks(text: str, named: Named) -> Counter:
    out = actor_marks(sentences(text), named)
    opening = [sentence for sentence in sentences(text)[:3] if not LABEL.match(sentence.strip())][:1]
    out["tour_open"] = any(TOUR_OPEN.match(sentence) for sentence in opening)
    return out


def _names_actor(sentence: str, named: Named) -> bool:
    return any(not m["gap"] and _verb_like(m["verb"]) for m in named.actor.finditer(sentence))


def is_verb(word: str) -> bool:
    present = bool(PRESENT.match(plain(word))) and not _noun(plain(word))
    return present or is_order(word) or is_past(word)


def sentences(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        if HEADING.search(line.strip()):
            continue
        open_quotes = 0
        for sentence in SENT.split(line):
            inside = open_quotes > 0
            open_quotes += sentence.count(OPEN_QUOTE) - sentence.count(CLOSE_QUOTE)
            if not inside and len(WORD.findall(sentence)) >= MIN_WORDS and WORD.search(QUOTE.sub("", sentence)):
                out.append(sentence.strip())
    return out


def is_passive(word: str) -> bool:
    stem, vowels = plain(word), word[2:]
    if not MARKED.match(word) or len(stem) < MIN_LETTERS or stem in NOT_PASSIVE:
        return False
    if word[0] in "يتن" and KASRA in vowels:
        return False
    return (word[0] in "يتنأ" and FATHA in vowels and KASRA not in vowels) or stem not in EITHER


def _join_marks(sentence: str) -> dict[str, bool]:
    clauses = [join for join in joins(sentence) if not join.same]
    readers = reader_verbs(sentence)
    new = [join for join in clauses if not continues_list(sentence, join, readers)]
    answer = retort(sentence)
    results = [join for join in clauses if join.kind == "fa" and join.place != answer]
    unconditional = any(not answers_condition(sentence, join.place) for join in results)
    return {
        "order_fa": any(order_before(sentence, join.place) for join in results),
        "fa_result": unconditional and not PURPOSE.match(sentence),
        "waw_clause": any(join.kind != "fa" for join in clauses),
        "chain": len(new) > 1,
        "turn": any(join.kind != "fa" and is_reader(join.verb) and not join.marked for join in new),
        "halves": two_halves(sentence),
    }


NOBODY = Named()


def marks(sentence: str, named: Named = NOBODY) -> Counter:
    sentence = QUOTE.sub(" ", sentence)
    words = WORD.findall(sentence)
    tamma = bool(TAMMA.search(sentence))
    found = {
        "damma": any(MARKED.match(word) and len(plain(word)) >= MIN_LETTERS for word in words),
        "passive": tamma or any(map(is_passive, words)),
        "tamma": tamma,
        "long": len(words) >= LONG,
        "translit": bool(named.term and named.term.search(plain(sentence))),
        "actor_doer": bool(named.actor and _names_actor(sentence, named)),
        **_join_marks(sentence),
    }
    return Counter({mark: int(met) for mark, met in found.items()})


def measure(text: str, named: Named = NOBODY) -> Counter:
    found = sentences(text)
    total = text_marks(text, named)
    for sentence in found:
        total.update(marks(sentence, named))
    total["sentences"] = len(found)
    total["words"] = sum(len(WORD.findall(sentence)) for sentence in found)
    return total
