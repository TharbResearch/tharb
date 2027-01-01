# The voice: what gives machine writing away

Read this when you write more than a string. The numbers come from counting the same habits in classical prose, an
encyclopedia, help pages people wrote before 2020, a help center written by a machine, and the answers of 18 models.

| Kind of text | Sentences | Joined clauses | What matters most |
|---|---|---|---|
| Interface text | as short as the meaning allows | one step, one sentence | the doer named, no padding |
| Reference prose: documentation, help, reports | short, one idea each | rare | a reader who finds a thing fast |
| Articles and posts | the author's own | as the hand needs, never as the default shape | concrete things said plainly |

## 1. The doer hidden, sentence after sentence

«تُفتح الصفحة». «يُعطَّل الزر». «سيتم إرسال رسالة». The reader is told that things happen and never who does them.

A passive in one sentence is correct Arabic, and people use it more than machines do: 12.7 of every hundred sentences in
the help pages people wrote, 6.0 in the machine's. The fault is the number. A page of passives reads like a bulletin
nobody issued. STY-023 draws the line at one sentence in ten, in a text of twenty or more.

| ✗ Hidden doer | ✓ Named doer, or a verb of appearing |
|---|---|
| يُعطَّل زر تعديل الطلب إذا لم يكن الطلب جديدًا | زر تعديل الطلب يظهر في الطلب الجديد فقط |
| ولا تُحفظ تعديلاتك إلا بالضغط على حفظ | عدّل ما تريد ثم اضغط حفظ. نحفظ التعديلات. |
| سيتم إرسال رمز التحقق إلى هاتفك | نرسل رمز التحقق إلى هاتفك |
| يتم تحديث التطبيق كل أسبوع | يتحدّث التطبيق كل أسبوع |

**Do not overcorrect.** A writer told to name the doer names the store in every sentence, and that reads like a machine
too. In help text the usual subject is the reader: «ترفع»، «تجد»، «يمكنك»، «ستحتاج إلى». Name the store or a third party
where the reader needs to know who acts: money, data sent to another company, a decision made for them. Vary how
sentences open: with the place, the condition or the reader.

| ✗ The store does everything | ✓ The reader is the subject |
|---|---|
| يرفع المتجر منتجاتك إلى Google كل ليلة. يحدّث المتجر أسعارك كل ساعة. يرسل المتجر بيانات طلبك إلى شركة الشحن. يبلغك المتجر برقم التتبع. | ترفع منتجاتك إلى Google كل ليلة. تتحدّث أسعارك كل ساعة. يرسل المتجر بيانات طلبك إلى شركة الشحن. تجد رقم التتبع في صفحة الطلبات. |

**When it is fine.** A status («مُكتمل»، «مُرسلة»), a single message («حُفظت التغييرات», MIC-003), grammar and law
(«يُرفع الفاعل»), and news whose doer is known by office («أُصدر القرار أمس»).

## 2. «كان» holding the sentence up

English needs "was" between a thing and its quality. Arabic does not. Let the noun and its adjective stand together, or
find the verb.

| ✗ With «كان» | ✓ Without it |
|---|---|
| كانت النتيجة واضحة | اتضحت النتيجة |
| كان التأخير مصدر قلق للتجار | أقلق التأخير التجار |
| تراكيب كانت قواعد تمنعها | تراكيب منعتها قواعد |
| الخيار يكون مجانيًا | الخيار مجاني |

**When it is fine.** A past habit: «كان جدي يقول إن الصبر مفتاح الفرج» (SYN-021). A real "was" against an "is no longer".

## 3. An order, then «، فـ», then its result

«اضغط تعديل الطلب، فتظهر لك صفحة التعديل». This habit separates machine-written instructions from everything else
counted: 73 sentences in the machine's help center, none in the 5,397 people wrote.

People do one of three things. They make the result the purpose of the order: «انقر فوق أيقونة المزيد لعرض لوحة معلومات
البث». They leave it out, because the screen shows it. Or, when the reader could not guess it, they give it the next
sentence. They never cut an obvious result into a sentence of its own, as in «اضغط تعديل الطلب. تظهر صفحة التعديل.»

| ✗ Order and result in one sentence | ✓ |
|---|---|
| اضغط تفعيل، فيظهر الزر في متجرك | اضغط «تفعيل» لإظهار الزر في متجرك. |
| اضغط هنا لعرض التفاصيل، وستجد كل شيء | اضغط «عرض التفاصيل» لترى الطلب كاملًا. |
| إذا انتهيت من التعديل فاضغط حفظ، فتحفظ التعديلات | إذا انتهيت من التعديل فاضغط «حفظ». |
| أرسل البلاغ، فيصلك رقمه في رسالة | اضغط «إرسال». يصلك رقم البلاغ في رسالة نصية. |

**The same join after a statement** (TELL-FA). In help text «، فـ» answers إذا, إن and لو, and joins no other result: 162
sentences in the machine's help center, 3 in the people's. Fold the result into the sentence, or join it with «لذلك».

| ✗ A statement, then «، فـ», then its result | ✓ One sentence that holds the result, or «لذلك» |
|---|---|
| يحدّث المتجر الرابط كل ساعة، فتبقى أسعارك محدّثة | يحدّث المتجر الرابط كل ساعة ليبقي أسعارك محدّثة. |
| يعرض المتجر سعر التوصيل قبل الدفع، فلا يفاجأ العميل | يعرض المتجر سعر التوصيل قبل الدفع، لذلك لا يفاجأ عميلك |

## 4. The sentence of two halves

Two short clauses, one comma, «و», full stop: «نراجع الطلبات كل صباح، ونصحح العناوين.» Then the next sentence in the
same mould. Each is correct. Together they give every pair of ideas the same weight, and the reader is never told how one
bears on the other. Of every hundred sentences:

| Text | Two halves |
|---|---:|
| Claude's answers | 10.0 |
| GPT's answers | 9.4 |
| Classical prose | 3.9 |
| A magazine's articles before 2022 | 3.3 |
| Wikipedia | 2.0 |
| News before 2022 | 1.5 |
| Help pages people wrote | 1.4 |

Before you write «، و» and a verb, name what the second half is to the first, and write that.

| The second half is | Write | ✗ | ✓ |
|---|---|---|---|
| the purpose | «لـ» | نراجع الطلبات كل صباح، ونصحح العناوين. | نراجع الطلبات كل صباح لتصحيح العناوين. |
| what comes after, or on condition | «بعد»، «عند»، «إذا» | يسلّم المستأجر المفتاح، ونعيد التأمين. | نعيد التأمين بعد تسليم المفتاح. |
| the cause, or what it leads to | «لأن»، «لذلك» | المخبز قريب من المدرسة، ويزدحم صباحًا. | يزدحم المخبز صباحًا لأنه قريب من المدرسة. |
| a description | an adjective or «الذي» | وصلت النسخة الجديدة، وهي مجانية للمشتركين. | وصلت النسخة الجديدة المجانية للمشتركين. |
| what is left out | «دون»، «وحده» | نشحن الكتب الجديدة، ولا نشحن المستعملة. | نشحن الكتب الجديدة دون المستعملة. |
| the same verb again | one verb, two objects | يبيع المتجر الكتب، ويبيع الدفاتر. | يبيع المتجر الكتب والدفاتر. |
| another idea | a new sentence without «و» | يضم النادي مكتبة صغيرة، ويبدأ التسجيل في مارس. | يضم النادي مكتبة صغيرة. يبدأ التسجيل في مارس. |

**Vary the cure.** One connector put in place of every «، و» is a new habit, and so is a run of clipped sentences
(STY-004, STY-011). Count again after a rewrite.

**What stays.** One or two in a text, a real list, one doer's actions, two orders to one reader.

## 5. A chain of clauses in instructions

In articles «، و» between clauses is ordinary Arabic prose. In help text a machine narrates each step as a small chain,
and often turns to the reader after the comma: «، وترى»، «، وستجد»، «، ويمكنك». Write the step and stop.

| ✗ A chain of clauses | ✓ Steps, one sentence each |
|---|---|
| يفتح المنتج من رابطه وحده، ويُنشأ الرابط عند الحفظ، وينفع في البيع الخاص | يفتح المنتج من رابطه. ينشأ الرابط عند الحفظ. ينفع الرابط في البيع الخاص. |
| أوقفنا متجرك، وترى فوق لوحة التحكم نافذة تبقى مفتوحة | أوقفنا متجرك. فوق لوحة التحكم نافذة مفتوحة. |
| بعد الدفع يعالج طلبك، ويمكنك متابعته من صفحة الطلبات | بعد الدفع نعالج طلبك في بضع دقائق. تتابع طلبك من صفحة الطلبات. |

A list of the reader's own actions stays: «تعدّل السعر، وتضيف صورًا، وتحذف خيارًا».

## 6. The register that looks classical

Drop «تم», write every past action as a passive, join the clauses with «ثم»، «حيث» and «مما», and the text looks old and
reads like no one's. Models write «حيث» four times as often as people, and «مما» fourteen times.

Use each word for its own meaning: «ثم» for an order in time, «حيث» for a place, «مما» for a part of a whole. Drop a
connector that only moves the sentence along (STY-001), and choose the plain word (STY-016).

| ✗ The literary default | ✓ The plain word |
|---|---|
| يبقى الطلب معلّقًا ريثما يدفع العميل | يبقى الطلب معلّقًا حتى يدفع العميل |
| انتهى الربط، إذ يظهر التأكيد في الصفحة | انتهى الربط. يظهر التأكيد في الصفحة |
| متى أردت تعديل السعر افتح المنتج | إذا أردت تعديل السعر افتح المنتج |
| هذا ما آلت إليه صفحة الطلبات بعد التحديث | هذا ما وصلت إليه صفحة الطلبات بعد التحديث |

«يمكنك» before a plain step is padding: write «غيّر كلمة المرور». For a choice the reader may take or leave, it is the
word: «يمكنك إلغاء الطلب قبل شحنه» (STY-020).

## 7. The shapes machine writing reaches for

| Shape | Example | Rule | Write instead |
|---|---|---|---|
| Not X, but Y | ليست مجرد أرقام، بل حكايات | STY-002 | the positive claim, on its own |
| A question, then an exclaimed reveal | تقارير بطيئة؟ انسَها! | STY-003 | a plain statement |
| The same template, sentence after sentence | الطلب في دقائق. التوصيل في دقائق. | STY-004 | sentences of different shapes |
| The generic line | حلول مبتكرة لمستقبل أفضل | STY-005 | the thing itself, with a number |
| A word after its synonym | بقية الدول الأخرى | STY-006 | one of the two |
| Parallel triads out of habit | سرعة في التنفيذ، ودقة في الأرقام، ووضوح في التقارير | STY-007 | the things in the number they come in |
| The colon reveal | والنتيجة: مبيعات أعلى | STY-008 | the point in its own sentence |
| An emoji carrying the tone | أطلقنا الميزة أخيرًا 🚀 | STY-009 | the tone in the words |
| The stock story in a post | a meeting, a surprising answer, a lesson | STY-010 | the details only the teller knows |
| One sentence on each line | بدأنا صغارًا. خسرنا. ثم تعلمنا. | STY-011 | sentences together in a paragraph |
| «بشري» for work people do | مراجعة بشرية | STY-012 | who does it, or nothing |
| A feeling called a «مصدر» | كان التأخير مصدر قلق | STY-018 | the verb of the feeling |
| A fronted adverbial and a comma | في الوقت الحاضر، لم تعد هذه الطريقة مستعملة | STY-019 | the adverb in its place |

One more has no rule: significance manufactured around a plain fact. Say what a thing is.

## What is not a mark

Fixing these makes the text worse.

- **A long sentence.** The machine's help center has the shortest sentences of all: 9.0 words against 12.9 in the pages
  people wrote.
- **A sentence that opens with «و» or «فـ»** in an article: 25 of every hundred in a magazine's.
- **One passive, or one joined clause.** The number is the mark.
- **The usages in [acceptable-arabic.md](acceptable-arabic.md).**
