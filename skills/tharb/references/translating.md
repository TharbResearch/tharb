# Translating from English into Arabic

Read this before translating, localizing, or reviewing a translation. A translation into Arabic fails in one way
above all: it keeps the English sentence and dresses it in Arabic words. The result is grammatical and no Arab would
have written it. This page is the method, and a
way to find the rule fast.

## The method

1. **Read the English for what happened, not for its sentence.** Ask: who did what, to whom, when, with what. The
   answer is a list of facts, not a sentence.
2. **Write the Arabic from the facts**, with the verb first where the event is the point: «أطلقت الشركة تحديثًا». A
   sentence drafted in English keeps the English order and voice unless it is written afresh.
3. **Drop what English needed and Arabic does not.** The article. "Please". "In order to". "The fact that". "There
   is". "Was" between a thing and its quality. The subject repeated in every sentence.
4. **Use what Arabic has and English lacks.** The dual («ملفان»). The counted noun in its forms («5 ملفات»، «11
   ملفًا»). The causal adjective («مشاريع باهظة تكاليفها») where English needs a relative clause. The verb of a
   feeling («أقلق التأخيرُ التجار») where English says "was a source of". A single verb where English says "carry
   out", "perform" or "conduct" plus a noun.
5. **Read the Arabic alone.** Could this have been written in Arabic first? Where the answer is no, the English is
   still showing.
6. **Run the checker**, then read what it cannot find: `python3 scripts/tharb.py check <file>`, and for the text's
   kind `--scope ui` or `--scope editorial`.

A translation done this way:

| ✗ The English sentence, in Arabic words | ✓ The same facts, written in Arabic |
|---|---|
| تم إجراء تحديث للتطبيق من قبل فريق التطوير، ويرجى العلم أنه سيتم إضافة ميزات جديدة في المستقبل القريب | حدّث فريق التطوير التطبيق. نضيف ميزات جديدة في الأسابيع القادمة. |
| في حالة حدوث أي مشكلة، لا تتردد في التواصل معنا عبر البريد الإلكتروني الخاص بك | إذا واجهتك مشكلة فراسلنا على بريدنا. |
| يمكنك الوصول إلى الإعدادات من خلال النقر على الأيقونة التي تقع في الزاوية العلوية | افتح الإعدادات من أيقونة أعلى الشاشة. |

## The lookup

The middle column is what a translation tends to write. The right column is Arabic. Every row ends with the rules
that say so; print one with `python3 scripts/tharb.py rule <id>`.

### Verbs and voice

| English has | ✗ The translation writes | ✓ Write | Rules |
|---|---|---|---|
| was done, has been sent | ✗ تم إرسال الرسالة، يتم التحديث | ✓ أرسلنا الرسالة، أُرسلت الرسالة | SYN-001, STY-023 |
| by (the doer) | ✗ من قبل المشرف، بواسطة النظام | ✓ عدّله المشرف، فعلها النظام | SYN-004 |
| carry out, perform, conduct | ✗ قامت الشركة بإطلاق، أجرى دراسة | ✓ أطلقت الشركة، درس | SYN-002, SYN-003 |
| work on, is committed to improving | ✗ يعمل على تحسين الأداء | ✓ يحسّن الأداء | SYN-003 |
| make + adjective (make visible) | ✗ اجعل الملف مرئيًا | ✓ أظهر الملف | SYN-003 |
| is + adjective (the option is free) | ✗ الخيار يكون مجانيًا | ✓ الخيار مجاني | SYN-020 |
| was a source of, caused | ✗ كان التأخير مصدر قلق | ✓ أقلق التأخير التجار | STY-018 |
| used to | ✗ اعتاد أن يقول | ✓ كان يقول | SYN-021 |
| creates (jobs) | ✗ يخلق فرص عمل | ✓ يُتيح فرص عمل | LEX-005 |
| shares (tells you) | ✗ سنشاركك التفاصيل | ✓ سنرسل إليك التفاصيل | SEM-009 |
| is involved in | ✗ تورّط الموظف في التسريب | ✓ شارك الموظف في التسريب | SEM-005 |
| underwent | ✗ خضع لعملية جراحية | ✓ أُجريت له عملية جراحية | LEX-019 |
| ran out | ✗ نفذت الكمية | ✓ نفدت الكمية | SEM-004 |
| makes simpler | ✗ تبسيط الواجهة | ✓ تيسير الواجهة | SEM-003 |
| be careful | ✗ كن حذرًا عند المشاركة | ✓ احذر عند المشاركة | STY-014 |
| must not | ✗ لا يجب إغلاق النافذة | ✓ لا تُغلق النافذة | SEM-001 |
| has (a feature) | ✗ يتمتع بأمان عالٍ | ✓ أمانه عالٍ | LEX-046 |

### Sentence parts

| English has | ✗ The translation writes | ✓ Write | Rules |
|---|---|---|---|
| there is, there are | ✗ هناك خطأ في الاتصال | ✓ حدث خطأ في الاتصال | SYN-006 |
| any, someone | ✗ أي مشكلة، أي شخص | ✓ مشكلة، مَن أراد | SYN-014 |
| those who | ✗ لأولئك الذين يستخدمون المنصة | ✓ لمن يستخدم المنصة | SYN-017 |
| whether | ✗ سألته إذا كان الطلب قد وصل | ✓ سألته هل وصل الطلب | SYN-019 |
| one of the best | ✗ واحدة من أشهر القنوات | ✓ من أشهر القنوات | SYN-026 |
| as for, regarding | ✗ بالنسبة للأسعار | ✓ أما الأسعار | SYN-036 |
| when it comes to | ✗ عندما يتعلق الأمر بالتسعير | ✓ وفي أمر التسعير | LEX-017 |
| through, via | ✗ من خلال الإعدادات، عبر التطبيق | ✓ في الإعدادات، من التطبيق | SYN-005 |
| as a (save as draft, log in as admin) | ✗ حفظ كمسودة، الدخول كمسؤول | ✓ حفظ في المسودات، الدخول بحساب المشرف | SYN-007 |
| for (a duration), within | ✗ صالح لمدة 7 أيام، خلال 5 دقائق | ✓ صالح 7 أيام، في 5 دقائق | SYN-012 |
| period, time slot | ✗ فترة العمل، الفترة التجريبية | ✓ أوقات العمل، مدة التجربة | SEM-002 |
| against (protection), toward, around (focus) | ✗ حماية ضد، سياسة تجاه، يركز حول | ✓ حماية من، سياسة مع، يركز على | SYN-015 |
| according to | ✗ وفقًا للتقرير | ✓ ذكر التقرير أن | LEX-026 |
| apart from (in addition to) | ✗ عدا عن السعر | ✓ فضلًا عن السعر | SEM-007 |
| in case of | ✗ في حالة حدوث خطأ | ✓ إذا حدث خطأ | LEX-007 |
| in terms of, on the level of | ✗ على صعيد آخر، على مستوى الفريق | ✓ في شأن آخر، في الفريق | LEX-011, LEX-044 |
| when (in the future) | ✗ عندما تنتهي اضغط حفظ | ✓ إذا انتهيت فاضغط حفظ | SYN-043 |
| whoever … will | ✗ كل من يشترك سوف يحصل | ✓ مَن اشترك حصل | SYN-044 |
| as if | ✗ كما لو كان | ✓ كأنّ | LEX-010 |
| or (that is) | ✗ الاستضافة السحابية أو الخوادم البعيدة | ✓ الاستضافة السحابية، أي الخوادم البعيدة | SYN-022 |
| and which | ✗ التحديث الجديد والذي يدعم التصدير | ✓ التحديث الجديد الذي يدعم التصدير | SYN-025 |
| your own, of yours | ✗ البريد الإلكتروني الخاص بك | ✓ بريدك الإلكتروني | LEX-001 |
| -ly | ✗ يتم التحديث بشكل تلقائي | ✓ يتحدّث تلقائيًا | LEX-002 |
| immediately | ✗ يصلك الإشعار فوريًا | ✓ يصلك الإشعار فورًا | LEX-013 |
| many | ✗ العديد من المستخدمين | ✓ مستخدمون كثيرون | LEX-012 |
| not only … but also | ✗ ليس فقط سريعًا بل أيضًا رخيصًا | ✓ يجمع السرعة والرخص | LEX-018 |
| A, B, and C | ✗ الملفات النصية، الجداول، الصور والفيديو | ✓ الملفات النصية والجداول والصور والفيديو | SYN-029 |
| viewing and editing X | ✗ عرض وتعديل البيانات | ✓ عرض البيانات وتعديلها | SYN-008 |
| each other | ✗ يتعاون الفريقان مع بعضهما البعض | ✓ يتعاون الفريقان | SYN-009 |
| the most + noun | ✗ الخيار الأكثر سرعة | ✓ الخيار الأسرع | SYN-011 |
| said that | ✗ قال المدير أنه سيراجع الطلب | ✓ قال المدير إنه سيراجع الطلب | SYN-030 |
| "…", said the manager | ✗ «سنفتتح فرعًا»، قال المدير. | ✓ قال المدير: «سنفتتح فرعًا». | SYN-042 |
| in a speech yesterday, X said | ✗ في تصريح لها أمس، أكدت الوزارة الموعد | ✓ أكدت الوزارة الموعد في تصريحها أمس | SYN-037 |

### Openers, connectors, padding

| English has | ✗ The translation writes | ✓ Write | Rules |
|---|---|---|---|
| it is worth noting, please note | ✗ من الجدير بالذكر أن، يرجى العلم بأن | ✓ التقنية تتطور سريعًا | LEX-003 |
| the fact that | ✗ بسبب حقيقة أن الخدمة متوقفة | ✓ لأن الخدمة متوقفة | LEX-007 |
| the above-mentioned | ✗ العناصر المذكورة أعلاه | ✓ العناصر السابقة | LEX-007 |
| at the current moment | ✗ في هذه اللحظة الحالية | ✓ الآن | LEX-007 |
| on the other hand | ✗ من ناحية أخرى | ✓ وفي المقابل | LEX-008 |
| in this context | ✗ في هذا الإطار | ✓ وفي هذا الشأن | LEX-008 |
| as a result | ✗ نتيجة لذلك، ارتفعت المبيعات | ✓ فارتفعت المبيعات | LEX-008 |
| although … however | ✗ بالرغم من انتهاء التجربة إلا أنه | ✓ ومع انتهاء التجربة | LEX-008 |
| in order to | ✗ اضغط هنا من أجل مشاهدة السجلات | ✓ عرض السجلات | STY-001 |
| you can (padded) | ✗ يمكنك العثور على الفاتورة | ✓ تجد الفاتورة | STY-020 |
| once again | ✗ أعد المحاولة مرة أخرى | ✓ أعد المحاولة | STY-006 |

### Metaphors and words in an English sense

| English has | ✗ The translation writes | ✓ Write | Rules |
|---|---|---|---|
| highlights | ✗ يسلط التقرير الضوء على | ✓ يُبيّن التقرير | LEX-004 |
| 24/7 | ✗ دعم على مدار الساعة | ✓ دعم ليل نهار | LEX-004 |
| common ground | ✗ أرضية مشتركة | ✓ قدر مشترك | LEX-004 |
| self-esteem | ✗ احترام الذات | ✓ كرامة النفس | LEX-004 |
| think outside the box | ✗ فكّر خارج الصندوق | ✓ فكّر تفكيرًا غير مألوف | LEX-004 |
| back to square one | ✗ عدنا إلى المربع الأول | ✓ عدنا من حيث بدأنا | LEX-004 |
| green light | ✗ أعطت الإدارة الضوء الأخضر | ✓ أذنت الإدارة في المشروع | LEX-004 |
| take into consideration | ✗ نأخذ ملاحظاتكم بعين الاعتبار | ✓ نراعي ملاحظاتكم | LEX-004 |
| don't hesitate to | ✗ لا تتردد في الاتصال بنا | ✓ راسلنا متى شئت | LEX-055 |
| as soon as possible | ✗ بأسرع وقت ممكن | ✓ في أقرب وقت | LEX-004 |
| last but not least | ✗ أخيرًا وليس آخرًا | ✓ وختامًا | LEX-004 |
| challenges | ✗ مواجهة التحديات التقنية | ✓ تذليل العقبات التقنية | LEX-005 |
| positives and negatives | ✗ الإيجابيات والسلبيات | ✓ المزايا والعيوب | LEX-005 |
| simple (easy) | ✗ واجهة بسيطة | ✓ واجهة سهلة | LEX-005 |
| healthy (environment) | ✗ بيئة عمل صحية | ✓ بيئة عمل سليمة | LEX-005 |
| modest (income) | ✗ دخل متواضع | ✓ دخل يسير | LEX-005 |
| core values | ✗ القيم الجوهرية للمنصة | ✓ مبادئ المنصة | LEX-005 |
| covers (includes) | ✗ يغطي الدليل كل الإعدادات | ✓ يستوعب الدليل الإعدادات كلها | LEX-005 |
| reflects | ✗ تعكس النتائج تحسن المبيعات | ✓ تدل النتائج على تحسن المبيعات | LEX-005 |
| exceptional (remarkable) | ✗ كان رجلًا استثنائيًا | ✓ كان رجلًا فذًّا | LEX-005 |
| feedback | ✗ نرحب بتغذيتكم الراجعة | ✓ نرحب بآرائكم | LEX-005 |
| personal interview | ✗ مقابلة شخصية | ✓ مقابلة | SEM-010 |
| convinced | ✗ لدينا قناعة تامة بأن | ✓ نحن على يقين أن | SEM-011 |
| best regards, thanks in advance | ✗ تقبل خالص شكري وامتناني | ✓ شكرًا لك | LEX-006 |
| instructions (steps to follow) | ✗ اتبع التعليمات التالية | ✓ اتبع الإرشادات التالية | TER-002 |

## Words that stay

A product, a brand, a unit or a line of code stays as it is: «Excel»، «Android»، «GB». A term with a settled Arabic
equivalent is written in Arabic, and the English may follow once in parentheses: «واجهة برمجية (API)» (TER-001). A
term with no settled equivalent stays in Latin script inside the Arabic sentence, wrapped so that it does not break
the line's direction (see [rtl-engineering.md](rtl-engineering.md)). Never a half-translated coinage: «الـ logs»،
«عمل deploy».

Product and brand names have their own rule (TER-004), in three cases.

**A product or tool name stays in its official Latin form**: «Google Merchant Center»، «Meta Business Suite»،
«Hotjar»، «Klaviyo». Never spelled in Arabic letters: «ميرشانت سنتر». An Arabic hint once where it helps: «أداة
Google Tag Manager».

**A company name readers say in Arabic takes the Arabic first**, with the official name once in
parentheses at its first mention: «قوقل (Google)»، «ميتا (Meta)»، «أبل (Apple)». After that, one form. Its
products keep their official names: «Apple Pay»، «Google Merchant Center».

**A brand that itself writes an Arabic name keeps it**: «مدى»، «فيزا».

| ✗ Don't write | ✓ Write |
|---|---|
| ميرشانت سنتر | Google Merchant Center |
| سيرش كونسول | Google Search Console |
| هوت جار | Hotjar |
| آبل باي | Apple Pay |

The reason is not taste. Models and search engines know a product by its official name; the Arabic spellings vary
(«آبل»، «ابل»، «أبل»); and a reader who searches for what was written in Arabic finds nothing.

## Terms of software

Where a product has a glossary, follow it and keep one word for one thing everywhere. Where it has none, these are
settled:

| English | Arabic | English | Arabic |
|---|---|---|---|
| account | حساب | settings | الإعدادات |
| password | كلمة المرور | notifications | الإشعارات |
| sign in | تسجيل الدخول | subscription | الاشتراك |
| sign out | تسجيل الخروج | invoice | فاتورة |
| sign up | إنشاء حساب | payment | الدفع |
| username | اسم المستخدم | refund | استرداد المبلغ |
| email address | البريد الإلكتروني | shipping | الشحن |
| upload | رفع | order | طلب |
| download | تنزيل | cart | السلة |
| file | ملف | store | المتجر |
| folder | مجلد | backup | نسخة احتياطية |
| link | رابط | restore | استعادة |
| server | خادم | export | تصدير |
| search | بحث | import | استيراد |
| filter | تصفية | sync | مزامنة |
| sort | فرز | support | الدعم |
| update | تحديث | privacy | الخصوصية |
| upgrade | ترقية | terms of service | شروط الخدمة |
| renew | تجديد | dashboard | لوحة التحكم |
| cancel | إلغاء | verification code | رمز التحقق |
| delete | حذف | two-step verification | التحقق بخطوتين |
| archive | أرشفة | storage | التخزين |

## Reviewing a translation

**Decide first which language holds the facts.** When a text exists in two languages, one of them may have been
translated from an older version of the other and drifted from it. Pick the source of the facts before you write.

1. Read the Arabic to the end once, without the English. Mark every sentence you would not have written.
2. Read the English beside it. Mark every fact the Arabic added, dropped or softened. A translation that reads well
   and says more than the original is wrong in the other direction.
3. Check the numbers and the counted nouns (NUM-001 to NUM-006), the gender of agreement (AGR-001, AGR-011), and the
   form of address, which must be one (REG-002).
4. Run `python3 scripts/tharb.py check <file>`, with the scope of the text. A verse or a saying quoted from the
   Qur'an is left as the mushaf has it.
5. Check nothing was "corrected" that Arabic has attested. The list is in [acceptable-arabic.md](acceptable-arabic.md).
