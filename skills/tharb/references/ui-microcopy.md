# Interface text: buttons, labels, messages, hints

Read this before writing or reviewing the strings of an app or a website. A string is read in a moment, often on a
phone, by someone who wants to be done. Keep it short and direct, name the doer, and cut what only fills the space.
`python3 scripts/tharb.py rule <id>` prints any rule named here with its evidence.

## Element by element

| Element | Write | Rules |
|---|---|---|
| Buttons and action titles | the verbal noun: «حفظ»، «تعديل»، «تسجيل الدخول» | MIC-001 |
| Advertising and message buttons | the imperative is fine: «اشترك الآن»، «اقرأ المزيد» | MIC-001 |
| Navigation labels | a name is fine: «السابق»، «التالي»، «رجوع» | MIC-001 |
| Field hints and instructions | the imperative, with no «يرجى» and no «قم بـ» | MIC-002, STY-001 |
| Placeholders | an example value, or two words: «اسم المتجر» | MIC-002 |
| Status badges | a participle: «مكتمل»، «معلّق»، «مُرسلة»، «معطّل» | MIC-003 |
| Result messages | one short passive, with no «بنجاح»: «حُفظت التغييرات» | MIC-003 |
| Error messages | «تعذّر» or «لم نتمكن من», then what to do | MIC-004 |
| Empty states | a negation, then the way forward: «لا رسائل جديدة» | NUM-006 |
| Counts | the six forms of the counted noun | NUM-001 to NUM-005 |
| Steps the user follows | «الإرشادات», one step in one sentence | TER-002, TELL-ORDER |
| A future condition | «إذا»: «إذا انتهيت فاضغط حفظ» | SYN-043 |
| A prohibition | «لا تُغلق», «يُحظر», «يجب ألا» | SEM-001 |
| A warning | the verb of the feeling: «احذر» | STY-014 |
| Where a thing is | «في الإعدادات», «من صفحة الطلبات» | SYN-005 |
| Who is addressed | one form from the first string to the last | REG-002 |
| Lists | «و» before every item | SYN-029, PUN-006 |

## Buttons and actions

The verbal noun names the action without ordering the user (MIC-001). It is the convention of Arabic interfaces.

| ✗ Don't write | ✓ Write |
|---|---|
| احفظ | حفظ |
| سجّل دخولك إلى حسابك | تسجيل الدخول إلى حسابك |
| أضف عمودًا | إضافة عمود |
| تم | حسنًا |
| قم بالتنزيل من هنا | تنزيل |

A destructive action is named for what it does, so that the user reads it before pressing it: «حذف الحساب», not
«متابعة». The button beside it is «إلغاء».

A label a dashboard shows is the screen's wording. Put a noun before a bold label, and the label stays outside
the sentence's grammar: «زر **نسخ**», «عمود **الحالة**», «جدول **المستلمون**», «رسالة **أوقفنا الحملة**». One click
verb: «اضغط» for a button or a link, «اختر» for an option from a list or a menu.

| ✗ Don't write | ✓ Write |
|---|---|
| راجع المستلمون قبل تحويل المبلغ | راجع جدول **المستلمون** قبل تحويل المبلغ |
| اضغط الحالة المناسبة من القائمة | اختر الحالة المناسبة من القائمة |
| انقر فوق نسخ ثم الصق الرابط في حملتك | اضغط **نسخ** ثم الصق الرابط في حملتك |

A bold label is kept word for word, even when it holds «تم» or «فشل»: the screen says it, not the writer.
`python3 scripts/tharb.py check <file> --scope technical --labels` leaves bold spans out of the check, as it leaves
quotations.

## Hints, placeholders and instructions

The imperative is the shortest form of a hint (MIC-002). Possession is the attached pronoun (LEX-001).

| ✗ Don't write | ✓ Write |
|---|---|
| يرجى إدخال البريد الإلكتروني الخاص بك | أدخل بريدك الإلكتروني |
| الرجاء القيام باختيار أحد الخيارات | اختر ما يناسبك |
| يُرجى التأكد من صحة الرمز | تأكد من الرمز |
| اضغط هنا من أجل مشاهدة السجلات | عرض السجلات |

«هنا» has a place only when a sentence points at a link beside it (STY-001). A field's name sits in its label, not
in its placeholder alone: the placeholder disappears when the user types.

A step never carries the step after it. An order, then «، فـ», then its result is the one habit that marks
machine-written instructions. People put the result in the order as its purpose («لعرض»، «لفتح»), or leave it out when the screen
shows it; a result the reader could not guess gets a sentence of its own. An obvious result cut into a sentence of
its own reads as a machine too.

| ✗ Don't write | ✓ Write |
|---|---|
| اضغط تعديل الطلب، فتظهر لك صفحة التعديل | اضغط «تعديل الطلب» لفتح صفحة التعديل. |
| املأ الحقول ثم اضغط حفظ، فتحفظ بياناتك وتعود إلى القائمة | املأ الحقول ثم اضغط «حفظ». تعود بعدها إلى القائمة. |
| عندما تنتهي من التعديل، اضغط حفظ | إذا انتهيت من التعديل فاضغط حفظ |

Name the doer where you can, and do not add «سوف» or «يمكنك» where the verb says it (STY-017, STY-020).

| ✗ Don't write | ✓ Write |
|---|---|
| سيتم إرسال رمز التحقق إلى هاتفك | نرسل رمز التحقق إلى هاتفك |
| يمكنك تغيير كلمة المرور من خلال الإعدادات | غيّر كلمة المرور في الإعدادات |
| إذا اكتمل الطلب سوف تصلك رسالة تأكيد | إذا اكتمل الطلب وصلتك رسالة تأكيد |
| هناك 3 تحديثات معلقة | 3 تحديثات معلقة |

## Messages: results, errors, empty states

A result message is one sentence, and there the passive is the convention (MIC-003). «بنجاح» is dropped: the message
itself is the news of success.

| ✗ Don't write | ✓ Write |
|---|---|
| تم الحفظ بنجاح | حُفظت التغييرات |
| اكتمل الدفع بنجاح | اكتمل الدفع |
| عملية التحويل الخاصة بكم قد تمت بنجاح | أُرسل المبلغ |

An error states the incapacity, then what the user can do (MIC-004). «فشل» stays only as a noun in analysis
(«نسبة الفشل في الدفع»).

| ✗ Don't write | ✓ Write |
|---|---|
| فشل في الاتصال بالخادم | تعذّر الاتصال بالخادم. أعد المحاولة بعد قليل. |
| فشلت عملية الحفظ | لم نتمكن من الحفظ. تحقق من اتصالك ثم أعد المحاولة. |
| حدث خطأ غير متوقع | تعذّر فتح الملف. نزّله من جديد. |

An empty state says that there is nothing, then what to do. Zero is a negation, never the digit before the noun,
and never a word that changes the meaning, such as «اليوم» for zero days (NUM-006).

| ✗ Don't write | ✓ Write |
|---|---|
| 0 رسائل جديدة | لا رسائل جديدة |
| لديك 0 طلبات | لا طلبات بعد. ابدأ بطلبك الأول. |
| لا توجد منتجات | لا منتجات في هذه الفئة. جرّب فئة أخرى. |

## Counts

Arabic counts in six forms. A string that shows a number has all six, and the number is never glued to the noun
(NUM-005).

| Count | Form | Example |
|---|---|---|
| 0 | a negation | لا ملفات |
| 1 | the singular, with «واحد» if needed | ملف واحد |
| 2 | the dual, with no digit | ملفان (subject), ملفين (object) |
| 3 to 10 | the plural, genitive | 3 ملفات |
| 11 to 99 | the singular, accusative | 11 ملفًا |
| 100 and more | the singular, genitive | 100 ملف |

A larger number follows its last two digits: «103 ملفات», «115 ملفًا». Write the tool's answer rather than your own:
`python3 scripts/tharb.py count 115 --noun ملف`. With no number it prints the six forms to paste into the message file:

```
zero: لا ملفات
one: ملف واحد
two: ملفان (nominative) / ملفين (accusative, genitive)
few (3 to 10): N ملفات
many (11 to 99): N ملفًا
other (100 and more): N ملف
```

In ICU messages the dual is one keyword, so the writer picks the form for the sentence: `=2 {ملفان}` where the dual is
the subject, `=2 {ملفين}` where it is the object. Numbers written in words take the opposite gender to the singular
of the noun: «ثلاثة ملفات», «سبع ساعات» (NUM-007). An ordinal agrees in every part: «الخطوة الثالثة عشرة» (NUM-011).

## Time, place and means

| ✗ Don't write | ✓ Write | Rule |
|---|---|---|
| صالح لمدة 7 أيام | صالح 7 أيام | SYN-012 |
| أوقات العمل: 9:00-17:00 | أوقات العمل من 9 إلى 5 | PUN-007 |
| فترة التجربة المجانية | مدة التجربة المجانية | SEM-002 |
| غيّر اللغة عبر الإعدادات | غيّر اللغة في الإعدادات | SYN-005 |
| استرجع حسابك من خلال الضغط على الرابط | تسترجع حسابك بالضغط على الرابط | SYN-005 |
| لا يجب إغلاق المتصفح أثناء التحديث | لا تُغلق المتصفح أثناء التحديث | SEM-001 |
| كن حذرًا عند مشاركة رمز التحقق | احذر مشاركة رمز التحقق | STY-014 |
| اتبع التعليمات التالية | اتبع الإرشادات التالية | TER-002 |

Inside a sentence a range is «من … إلى …». In a compact cell or a table the hyphen stays, inside an isolated span
so that it does not reverse (see [rtl-engineering.md](rtl-engineering.md)).

## Tone: who speaks and to whom

One text addresses its reader in one form, singular («أنت»), plural («أنتم») or the third person («المستخدم»), from
its first string to its last (REG-002). Pick one for the product and write it in the glossary. The formulas of
official letters stay in official letters (REG-003), and one sentence keeps one register: fusha with a dialect word
inside it is the fault, not the dialect (REG-001).

| ✗ Don't write | ✓ Write |
|---|---|
| نحيطكم علمًا بأنه تم تحديث التطبيق | حدّثنا التطبيق |
| نفيدكم بأن طلبكم قيد المعالجة | نجهّز طلبك الآن |
| سجّل دخولك لمتابعة طلبك، ونرجو منكم الانتظار حتى تصلكم الرسالة | سجّل دخولك لمتابعة طلبك. انتظر حتى تصلك الرسالة. |
| اطلب عرضًا توضيحيًا الحين | اطلب الآن عرضًا يوضّح الخدمة |

## The marks on the page

Arabic punctuation in Arabic text: «،» «؛» «؟», fastened to the word before, one space after (PUN-001, PUN-002).
«و» is never followed by a space (PUN-004). A quoted label takes « » (PUN-003). No em dash and no en dash (PUN-005),
no dots, bullets or bars between phrases (PUN-006), no ellipsis left for suspense (PUN-008), no hyphen between two paired
nouns (PUN-009). A term with a clear Arabic equivalent is written in Arabic; the English may follow in parentheses
the first time: «واجهة برمجية (API)» (TER-001). Names of products and units stay as they are.

## A screen, before and after

A settings page for notifications, as a first draft might have it and as it should read.

| ✗ First draft | ✓ Final |
|---|---|
| اضغط على زر "حفظ" | اضغط «حفظ» |
| يرجى العلم بأنه سيتم حفظ تفضيلاتك بنجاح | نحفظ تفضيلاتك. |
| في حال رغبتك في تعطيل التنبيهات، يرجى القيام بإلغاء تحديد الخيار | أزل تحديد الخيار لتعطيل التنبيهات. |
| سيتم إرسال التنبيهات عبر البريد الإلكتروني الخاص بك | نرسل التنبيهات إلى بريدك الإلكتروني. |
| يوجد لديك 0 تنبيهات غير مقروءة | لا تنبيهات غير مقروءة |
| يمكنك إدارة تنبيهاتك من خلال قسم الإعدادات | تجد التنبيهات في الإعدادات. |
| ملاحظة - قد يتأخر وصول التنبيه لمدة 15 دقيقة | قد يتأخر التنبيه 15 دقيقة. |
| لم ينجح تحديث التفضيلات، فحاول مرة أخرى | تعذّر حفظ التفضيلات. أعد المحاولة. |
| تم بنجاح | حُفظت التفضيلات |

## Before you hand the strings over

1. Run `python3 scripts/tharb.py check <folder or file> --scope ui` on every string file. It reads JSON string by
   string under its key.
2. Read what `python3 scripts/tharb.py list ui --reader` names: the rules no pattern can find, among them the forms of buttons, the
   counted noun, the gender of numbers and one form of address.
3. Count each number with `count`, and put all six forms in the message file.
4. Lay the strings out in both directions. A string that grew by a third is normal: Arabic runs longer than English.
   The layout is in [rtl-engineering.md](rtl-engineering.md).
