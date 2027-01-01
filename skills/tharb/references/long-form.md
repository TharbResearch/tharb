# Long-form: documentation, articles, posts

Read this when the text is more than a screen: a help page, a guide, a report, an essay, a newsletter, a post. The
sentence has room to move here, and the kind of text decides how much. The voice behind all of it is in
[voice.md](voice.md); the rules named below are printed by `python3 scripts/tharb.py rule <id>`.

## Three hands

| Hand | For | The sentence | What the reader wants |
|---|---|---|---|
| Reference | documentation, help, guides, reports, rules | short, one idea, the doer named | to find a thing and be done |
| The author's | an essay, a blog post, a newsletter, a story | as long as the thought, then a short verdict | to be told something true, by someone |
| The brand's | a product page, an announcement, an advertisement | short, and every claim a fact | to know what this is and whether it is for them |

The same news in three hands:

| ✗ A draft with no hand |
|---|
| يسرّنا أن نعلنكم أنه تم إطلاق ميزة جديدة، حيث يمكن للمستخدمين الآن تصدير التقارير بصيغة PDF، والتي تُعد خطوة مهمة نحو تعزيز تجربة المستخدم. |

**Reference.**

> أضفنا تصدير التقارير بصيغة PDF. افتح التقرير ثم اختر «تصدير». يصلك الملف في بريدك في دقيقة.

**The author's hand.**

> كنا نسمع الشكوى نفسها كل أسبوع: التقرير جميل على الشاشة، ويعود عملًا جديدًا حين يريده أحدهم على الورق. أضفنا هذا الشهر تصدير التقارير بصيغة PDF. افتح التقرير واختر «تصدير». يصلك الملف في بريدك في دقيقة.

**The brand's.**

> صَدِّر تقريرك بصيغة PDF في دقيقة. افتح التقرير ثم اختر «تصدير».

## Reference prose

The reader of documentation is in the middle of a task. Write for the moment when they look up a word.

- **A heading names the thing or the task.** «إضافة عمود إلى جدول», «استعادة كلمة المرور», «الأسئلة الشائعة». A
  heading that jokes or teases (STY-003) costs the reader a search.
- **One section, one topic.** The first sentence says what the section does.
- **A step is one sentence, and the doer is named.** «اضغط حفظ. نحفظ التغييرات.» An order followed by its result inside
  one sentence is the mark of machine-written instructions (TELL-ORDER), and so is a step told as a chain of clauses
  (TELL-JOIN).
- **Two halves are not a sentence's default shape.** «نراجع الطلبات كل صباح، ونصحح العناوين.» once is Arabic. As
  the mould of a page it is the plainest mark of a model (TELL-HALVES). Name the relation and write it: «نراجع الطلبات
  كل صباح لتصحيح العناوين.» The table of relations is in [voice.md](voice.md), section 4. A table cell, a bullet and
  a line under a title count as sentences too: that is where proposals and slides fill with it.
- **A condition comes first, with «إذا» for the future** (SYN-043): «إذا نسيت كلمة المرور فاختر «استعادة»».
- **Teach by example.** To state a rule or a convention, give the wrong and the right side by side, then the reason,
  then when it does not apply. One pair carries more than a paragraph of explanation.
- **A term appears in Arabic, then the English once**, in parentheses: «واجهة برمجية (API)» (TER-001). Code, units
  and product names stay as they are.
- **One reader, one form of address**, to the end (REG-002). No «نحيطكم علمًا» and no «نفيدكم بأن» (REG-003).
- **The paragraphs hold their sentences.** A line per sentence is for lists and poems, not for prose (STY-011).

| ✗ Don't write | ✓ Write |
|---|---|
| في هذا القسم سيتم تزويدك بمعلومات حول كيفية القيام بعملية التصدير | يشرح هذا القسم كيف تصدّر تقريرًا |
| بمجرد قيامك بالنقر على الزر، سيتم إنشاء الملف وسيتم إرساله إليك | اضغط الزر. ينشأ الملف ويصلك في بريدك. |
| يُنصح بالتحقق من حالة الطلب بشكل دوري | تحقق من حالة الطلب كل يوم |
| للحصول على مزيد من المعلومات، يرجى التواصل معنا | لمزيد من المعلومات راسلنا على العنوان أدناه |

## Help pages

A help page answers one job, and the reader reads it from the top. Write the opening, then the sections, in the
order of that job, not in the order of the screen.

**The opening names the goal, then where to do it.** The shape is «لـ[الهدف] في متجرك، [افعل] من [المسار].» After
it, one or two sentences on what the reader can choose or get. An article of three or more sections closes the
opening with a line naming what it explains, in the order of its sections. Never open with the screen or with an
inventory of the menu; the menu's siblings go at the end of the article. `check` reports an opening on the screen as
`TELL-TOUR`.

| ✗ An opening on the screen | ✓ The goal, then where |
|---|---|
| في صفحة الإرجاع والاستبدال تدير كل ما يتعلق بطلبات الإرجاع. تفتحها من الإعدادات، وتجد بجانبها صفحة الفواتير وصفحة رسوم الدفع وإعدادات الاشتراك. في الصفحة أربعة تبويبات: طلبات مؤهلة، ومدة الاستقبال، ورسوم الإرجاع، والرسائل المرسلة. | لتفعيل الإرجاع في متجرك، فعّل سياسة الإرجاع من **الإعدادات** > **الإرجاع والاستبدال**. يمكنك تحديد المدة التي تقبل فيها طلبات الإرجاع. يرى العميل زر «طلب إرجاع» في صفحة طلبه طوال تلك المدة. يشرح هذا المقال كيف تفعّل السياسة، وكيف تحدد المدة، وكيف يستلم المتجر المنتج المرتجع. |

**Sections follow the reader's job.** Decide, prepare, set up, check, then reference. A walkthrough of every card of
the page goes last: it is lookup, not reading.

**Answer the heading's question first.** A heading that asks which of two ways to take is answered in the first
sentence under it: the recommendation comes before any table, not under it.

**A prerequisite is a note before the steps**, not step 1. Step 1 is the first thing the reader does.

**Quote a screen message where the reader meets it**, as a condition with what to do: «إذا ظهرت **رسالة كذا** فافعل
كذا». Do not list every empty state up front; the reader who never meets it never needs it.

**One phrase per idea, not one phrase per item.** A sentence that begins «تضبطها في…» on every line of a list is a
template, and the reader feels it. Merge the items that share the phrase, and say the rest differently.

**Tables and lists carry data, not habit.** A table earns its place when each row holds three values or more; a
two-column table of "label: meaning" becomes a list, the label in bold and a colon after it. A sentence carrying
more than three items becomes bullets.

**Keep a banner or a label whole.** A dashboard banner is the screen's wording: do not split it into bold fragments
with other text between.

**Say what a thing is for before how it works.** The reader decides whether they need the thing from what it does
for them, then reads how it is built.

**Let the tool make the mechanical changes first.** `python3 scripts/tharb.py fix <page> --scope technical --labels`
writes the fixed wordings and the punctuation, leaves every label as the screen says it, and lists what is left for
you, each with its rule. A result joined by «، فـ» is on that list: no cut mends it, only a rewrite.

## The author's hand

An article signed by a person is written in that person's hand. Learn the hand before writing for someone: read
what they wrote, and count it (words in a sentence, how many reach twenty, how the clauses are joined, where the
short sentences fall). What follows holds for any hand.

**Open inside something.** A scene, a number, a name, a date, a sentence someone said. Not with the state of the
world.

| ✗ Opens on a generality | ✓ Opens on a thing |
|---|---|
| في عالم اليوم، هناك العديد من التحديات التي تواجه الكتّاب | قبل بضعة أشهر مرّت عليّ تغريدة تحتفل بكلمة جديدة، وتحتها عشرات الردود |
| يُعد الذكاء الاصطناعي من أهم التقنيات في وقتنا الحاضر | في صيف 1955 كان عالم رياضيات يكتب طلب تمويل لورشة صيفية |

**Let the sentence move, then stop it.** A long sentence that carries the reader with «و», «فـ», «الذي» and «حتى»,
and after it a short one that lands the point. «اعتراضي في مكان آخر تمامًا.»

| ✗ Chopped, or padded | ✓ Carried, then landed |
|---|---|
| بدأنا صغارًا. خسرنا عميلين. ثم تعلمنا. وكبرنا. | خسرنا في السنة الأولى عميلين، وتعلمنا من خسارتهما ما جعلنا نكبر بعدها. |
| many sentences of the same length and shape (STY-004) | sentences of different lengths, some joined |

**Say what a thing is.** Two products that came out on the same day came out on the same day. A paragraph that
argues they complete each other is manufactured significance, and a reader feels it before they can name it. The
same for the shapes machine writing reaches for, each of them a rule: not X but Y (STY-002), the question and the
exclaimed answer (STY-003), the triad (STY-007), the colon that drops a reveal (STY-008), the story with a lesson
at the end (STY-010).

**Be specific.** The thing itself, with a number in it (STY-005).

| ✗ Generic | ✓ Specific |
|---|---|
| حلول مبتكرة لمستقبل أفضل | تخفض المحطة الجديدة انقطاع الكهرباء في الحي إلى ساعة في الشهر |
| جهود حثيثة لتطوير القطاع | أنشأت الوزارة ثلاث مدارس مهنية هذا العام |

**Report speech as Arabic does.** The verb of saying comes before the quotation (SYN-042), «إنّ» after a verb of
saying takes its kasra (SYN-030), a report is attributed with a verb, not with «وفقًا لـ» (LEX-026), and «وأضاف
قائلًا» is one word said twice (LEX-015).

| ✗ Don't write | ✓ Write |
|---|---|
| «سنفتتح الفرع الشهر القادم»، قال المدير التنفيذي. | قال المدير التنفيذي: «سنفتتح الفرع الشهر القادم». |
| قال المدير أنه سيراجع الطلب | قال المدير إنه سيراجع الطلب |
| وفقًا للتقرير، ارتفعت المبيعات | ذكر التقرير أن المبيعات ارتفعت |
| وأضاف قائلًا إن الأسعار ستنخفض | وزاد أن الأسعار ستنخفض |

**News starts with the verb.** When the event is the point, the verb comes first (SYN-016), and the subject comes
before the phrase that describes it (SYN-037).

| ✗ Don't write | ✓ Write |
|---|---|
| الشركة قامت بإطلاق تحديث جديد للمنصة | أطلقت الشركة تحديثًا جديدًا للمنصة |
| في تصريح لها أمس، أكدت الوزارة الموعد | أكدت الوزارة الموعد في تصريحها أمس |

**Plain words.** No rare word where the familiar one says it (STY-016), and no showy word for a plain meaning.

**Stop where it ends.** No summary of what the reader has just read, no "in conclusion", and the lesson, if there is
one, once.

## The brand's hand

A product page or an announcement is held to the rules of marketing and of every text. The claim is a fact with a
number in it. The line is said and not built up to.

| ✗ Don't write | ✓ Write |
|---|---|
| ليست مجرد أرقام، بل حكايات | وراء كل رقم في التقرير حكاية |
| والأجمل؟ الدخول مجاني! | الدخول مجاني |
| الطلب في دقائق. التوصيل في دقائق. الدفع في دقائق. | يسجَّل الطلب في دقيقة، ويصل في ساعة، ويُدفع ثمنه عند الباب |
| نسعى جاهدين لتقديم تجربة استثنائية | يجيب فريق الدعم في ساعتين |

## Titles

A title names the thing that the reader will find. It may ask a question when the text answers it, and it may carry
a number.

| ✗ Title | ✓ Title |
|---|---|
| أشياء مذهلة لا تعرفها عن التخزين السحابي | كيف يخزّن المتجر ملفاته في السحاب |
| المستقبل هنا! | تصدير التقارير بصيغة PDF |
| نقطة تحول في تاريخ القطاع | ثلاث مدارس مهنية جديدة هذا العام |

## Numbers, lists, quotations

- A number in a sentence follows its counted noun: «3 ملفات»، «11 ملفًا»، «ملفان» (NUM-001 to NUM-004). Digits or
  words are the choice of the house; a number written in words takes its forms: «ثلاثة وعشرون طلبًا»، «الذكرى
  الحادية والعشرون» (NUM-010, NUM-011).
- A list in a sentence repeats «و» before every item: «الملفات النصية والجداول والصور» (SYN-029). No dots,
  bullets or bars between the items (PUN-006).
- A quotation takes « », and a verse ﴿ ﴾ (PUN-003). The ellipsis that leaves a sentence hanging is not a quotation
  mark (PUN-008).
- A range is «من … إلى …» (PUN-007). No dash as punctuation (PUN-005).

## Finishing a text

1. Read it aloud, or read it as if aloud. Where you breathe in the middle of a clause, the reader loses the thread.
2. Run `python3 scripts/tharb.py tells <file>`: the sentences with an order joined to its result, with clauses
   chained, with the doer hidden. For an article only the first is a fault; the rest are a look at the hand.
3. Run `python3 scripts/tharb.py check <file> --scope editorial` for the calques a pattern finds.
4. Read the first sentence of every paragraph in a row. If they could open any text on the subject, the text is
   generic (STY-005).
5. Read the last paragraph. If it repeats the one before, cut it.
