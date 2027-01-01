# RTL engineering: one interface for right to left and left to right

How to build one interface that renders correctly in Arabic (right to left) and English (left to right): direction,
CSS logical properties, the bidirectional algorithm, inputs, typography, numbers and dates, icons and components, and
the native platforms. For the wording of the Arabic text read [ui-microcopy.md](ui-microcopy.md). Values marked "measured" were taken in Node 22
(ICU 78, CLDR 48); where engines differ, the text says so.

## 1. Direction first

Put both `lang` and `dir` on the root element and send them in the HTML from the server, so they arrive with the first byte:

```html
<html lang="ar" dir="rtl">
```

✗ `<script>document.documentElement.dir = "rtl";</script>` after paint
✓ `<html lang="ar" dir="rtl">` rendered by the server from the locale of the request

Never set direction after load: a page that paints LTR and flips in JavaScript shows a flash of the wrong direction, mirrors the layout mid-scroll, and lands the focus somewhere else. Decide the direction from the request (the path `/ar/...`, a cookie, or the user profile) and bake it into the initial template. In a client-rendered app, set `lang` and `dir` on `<html>` before the first paint, not in an effect that runs after mount.

When the user switches language, update both attributes, persist the choice, and rerender. The safest switch is a navigation to the locale URL. A hot switch must set `document.documentElement.lang` and `document.documentElement.dir` before the framework reconciles, and components must read direction from CSS (`[dir="rtl"]`), never from a component state flag, or half the page follows the old direction.

```js
document.documentElement.lang = "ar";
document.documentElement.dir = "rtl"; // "ltr" for en
```

Set `dir` at the root only. A nested `dir` is for the mixed-content cases in section 3, not for layout.

## 2. CSS logical properties

Anything that means "the side the text starts from" has a logical pair that flips automatically under `dir="rtl"`. Write it and the RTL build is free:

| Physical | Logical |
|---|---|
| `margin-left` / `margin-right` | `margin-inline-start` / `margin-inline-end` |
| `margin-top` / `margin-bottom` | `margin-block-start` / `margin-block-end` |
| `padding-left` / `padding-right` | `padding-inline-start` / `padding-inline-end` |
| `border-left` / `border-right` | `border-inline-start` / `border-inline-end` |
| `left` / `right` (inset) | `inset-inline-start` / `inset-inline-end` |
| `top` / `bottom` (inset) | `inset-block-start` / `inset-block-end` |
| `border-top-left-radius` | `border-start-start-radius` |
| `border-top-right-radius` | `border-start-end-radius` |
| `border-bottom-left-radius` | `border-end-start-radius` |
| `border-bottom-right-radius` | `border-end-end-radius` |
| `text-align: left` / `right` | `text-align: start` / `end` |
| `float: left` / `right` | `float: inline-start` / `inline-end` |
| `clear: left` / `right` | `clear: inline-start` / `inline-end` |
| `scroll-margin-left` | `scroll-margin-inline-start` |
| `scroll-padding-left` | `scroll-padding-inline-start` |
| `resize: horizontal` / `vertical` | `resize: inline` / `block` (newer engines; test before relying on them) |
| `width` / `height` | `inline-size` / `block-size` |
| `overscroll-behavior-x` / `-y` | no logical pair: the x and y axes are physical |

Shorthands exist for the axes (`margin-inline`, `padding-inline`, `inset-inline`, `border-inline`). Old Safari (before 2021) misses most logical properties; ship physical fallbacks if you support it.

✗ `.card { padding-left: 16px; border-left: 3px solid; text-align: left; }`
✓ `.card { padding-inline-start: 16px; border-inline-start: 3px solid; text-align: start; }`

**Layout needs no CSS.** Under `dir="rtl"` block flow runs top to bottom as always; flexbox `row` runs its main axis from the inline start, so items flow right to left; `row-reverse` reverses relative to that and flips too; `order` reorders along the main axis regardless of direction, which is why pre-logical code used it to fake RTL and why it now double-flips. Grid columns flow right to left. `text-align: start`, `justify-content: flex-start` and list indentation all resolve to the right. Tables, and `position: sticky` with `inset-inline-start`, follow direction.

**`direction` and `unicode-bidi`.** `direction: rtl` sets the base direction of the element's inline content. Alone it embeds the content in the surrounding flow; with `unicode-bidi: isolate` the content is sealed from the text around it. The HTML `dir` attribute maps to `unicode-bidi: isolate`, so prefer the attribute over raw CSS. The other values: `plaintext` behaves like `dir="auto"` (the first strong character decides); `bidi-override` and `isolate-override` force the visual order character by character, for text already stored in visual order, almost never for UI.

## 3. The bidirectional algorithm in practice

Arabic letters are strong RTL, Latin letters strong LTR, digits weak, and spaces, slashes, hyphens, colons, dots, parentheses and brackets neutral. Neutrals take the direction of the text around them; when the two sides disagree they take the base direction of the element. A run of digits always renders left to right internally, but the order of the runs follows the base direction. Every bug below comes from that one rule.

Two consequences worth memorizing:

- A composite string («1 / 5», «AB-123-CD», «+961 3 123456») is not one unit; the algorithm may reorder its chunks.
- Isolation changes the outcome: `<bdi>` or `dir="ltr"` gives a fragment its own base direction, so its neutrals resolve against that instead of against the page.

| Case (RTL base) | What renders | Fix |
|---|---|---|
| «1 / 5» | «5 / 1»: the page sits on the right, so an Arabic reader reads it right, but it no longer matches the English build, and a test looking for «1 / 5» fails | `<bdi dir="ltr">1 / 5</bdi>`, or write «الصفحة 1 من 5» |
| «1/5» with no spaces | intact: the slash binds the two digits | nothing |
| «123-AB»، «4512-A» (a code that opens with digits) | «AB-123»، «A-4512»: the Latin part jumps in front of the digits | `<bdi>` or `dir="ltr"` on the code |
| «AB-123-CD» (a code that opens with letters) | intact | nothing |
| «بصيغة .txt» | «txt.»: the dot lands after the letters | `<bdi>.txt</bdi>` |
| «2 GB / 10 GB» | «GB / 10 GB 2»: the first number is torn from its unit | `<bdi dir="ltr">2 GB / 10 GB</bdi>` |
| «9:00-17:00» | intact: the digits bind their separators | nothing |
| «9:00 - 17:00» | «17:00 - 9:00» | keep it tight, or `<bdi>` |
| «+961 3 123456» | «123456 3 961+» | `dir="ltr"` on the display and the input |
| «خصم 10%» | «%10»: the sign lands before the number | `<bdi>10%</bdi>` |
| «راسلنا على support@example.com» | the address intact, at the left end of the line | `<bdi>` around a dynamic address |
| «السعر: 1,299 SAR» | «SAR 1,299»: the code lands before the amount | `Intl.NumberFormat` with `style: "currency"` |
| «iPhone 15 متوفر الآن» | right: the model at the start of the line, then the Arabic | nothing |
| «هل تعمل مع iPhone؟» | right: «؟» closes the line at the left | nothing; type the Arabic «؟» (PUN-001) |
| «تصميم · UX · أداء» | right in an RTL base; inside an LTR wrapper the items come out in reverse | each item in its own element and the separator drawn by CSS (PUN-006) |

The renderings were computed with the bidirectional algorithm itself (the `python-bidi` package). A code breaks when its digits come before its letters, never the other way round.

The tools, and when each is the right one:

| Tool | Use it for |
|---|---|
| `<bdi>` | any dynamic fragment dropped into Arabic text: names, titles, file names, codes. It isolates and picks the direction from its content |
| `dir="ltr"` on a fragment | composites that must always read left to right: codes, versions, ranges, phone numbers, «1 / 5» |
| `dir="auto"` on a container | user-written content: names, comments, chat, search. The first strong character sets the base. Its limit: a paragraph that opens with a Latin word gets an LTR base, and its Arabic sentences then order left to right. For paragraphs in an Arabic interface set the base from the interface language, or detect the dominant script |
| `unicode-bidi: plaintext` | CSS-only equivalent of `dir="auto"` when you cannot touch the markup |
| `unicode-bidi: isolate-override` | data already stored in visual order; otherwise avoid |
| `:dir(rtl)` / `:dir(ltr)` | conditional styling per computed direction, for icon flips and one-off physical fixes (Chrome 120+, Safari 16.4+, Firefox 49+) |
| U+200E LRM / U+200F RLM | strong invisible marks for surfaces with no markup: plain-text email, terminals, values stored in a database. Example: U+200E before the dot of «.txt» pins the dot to the letters |
| U+2066 LRI / U+2067 RLI / U+2068 FSI / U+2069 PDI | the same isolation as `<bdi>` in plain text; FSI picks the direction from the first strong character, PDI closes any of them |

In HTML prefer markup (`<bdi>`, `dir`) over invisible characters; keep the characters for strings and plain text. In CSS write them as escapes (`content: "\200E"`), in JavaScript as `"\u200E"`. All eight are in the Unicode charts and supported by the browsers; some old plain-text surfaces mishandle the four isolate marks.

## 4. Inputs

Fields that hold data a machine reads are always left to right, whatever the interface language: email, password, URL, phone, card number, IBAN, API key, OTP. Give each `dir="ltr"`:

```html
<label for="email">البريد الإلكتروني</label>
<input id="email" type="email" dir="ltr" autocomplete="email" placeholder="name@example.com">
```

The label stays in Arabic in its normal place: above the field, or at the inline start of the row. The error is Arabic prose below the field («تعذّر الإرسال، تحقق من العنوان»), in normal flow, never inside the input. The caret starts at the left edge. The placeholder is data-shaped, so it stays left to right too. Do not expect `type="email"` or `type="tel"` to set direction; they do not.

Fields the user writes freely take `dir="auto"`: full names, comments, chat messages, the search box, addresses. Hard `dir="rtl"` rejects a name the user writes in Latin; hard `dir="ltr"` renders an Arabic name backwards. `dir="auto"` picks the base from the first strong character and both render right.

✗ `<input value="أحمد العربي" dir="ltr">`
✓ `<input value="أحمد العربي" dir="auto">`

Numbers typed on Arabic keyboards arrive as Arabic-Indic digits ٠-٩ on some layouts and 0-9 on others. JavaScript parses only the Latin ones: `Number("٤٥")` is `NaN` (measured). Normalize before validating or storing:

```js
function toAsciiDigits(s) {
  return s.replace(/[\u0660-\u0669]/g, d => String(d.charCodeAt(0) - 0x0660))
          .replace(/[\u06F0-\u06F9]/g, d => String(d.charCodeAt(0) - 0x06F0));
}
```

Store canonical ASCII digits, and display digits the user expects with `Intl.NumberFormat` (section 6).

## 5. Typography

Ship a real Arabic webfont; system Arabic stacks are uneven. A working web stack:

```css
font-family: "IBM Plex Sans Arabic", "Noto Sans Arabic", "Segoe UI", Tahoma, sans-serif;
```

Noto Sans Arabic and IBM Plex Sans Arabic carry UI weights; Noto Naskh Arabic and Amiri suit long editorial text. Apple platforms provide SF Arabic, Windows provides Segoe UI and Tahoma, Android Noto Sans Arabic, so the stack lands on all of them.

- **letter-spacing must stay 0.** Browsers apply letter-spacing between joined Arabic letters and pull the word apart, so a heading style written for Latin tracking shreds Arabic. Reset it wherever Arabic can appear:

✗ `.title { letter-spacing: .08em; }` on an Arabic heading
✓ `[dir="rtl"] .title { letter-spacing: 0; }`

- **Line-height**: Arabic carries ascenders, descenders and diacritics that clip under Latin leading. Use 1.5 to 1.7 for body text, and keep it explicit so the Latin and Arabic fonts do not fight over metrics.
- **No case, no italics.** `text-transform: uppercase` is a no-op on Arabic, so the all-caps label habit has no Arabic equivalent: differentiate with weight or size. `font-style: italic` synthesizes an oblique that naskh does not want; emphasize with weight. Avoid a drop cap with `::first-letter`: it splits a joined word.
- **Truncation**: `text-overflow: ellipsis` and `-webkit-line-clamp` work; the ellipsis lands at the inline end (left in RTL), which is correct. Test truncation with real Arabic: words are dense, and a truncated label often reads as a different word. When you cut a string in JavaScript, cut at a grapheme boundary or the harakat detach:

```js
const seg = new Intl.Segmenter("ar", { granularity: "grapheme" });
function cut(s, n) {
  const g = [...seg.segment(s)].map(x => x.segment);
  return g.length <= n ? s : g.slice(0, n).join("").trimEnd() + "…";
}
```

- **Tabular digits**: counters, timers and table columns need `font-variant-numeric: tabular-nums` so digits do not jiggle. Check the Arabic font implements the feature for ٠-٩, or render counters in Latin digits.
- **Weights**: Arabic families often ship fewer weights than their Latin pair, and the browser synthesizes fake bold that smears the joins. Load the real weights you use (400, 600, 700).

## 6. Numbers, dates and plurals in code

**Plurals.** Arabic has six plural categories. `new Intl.PluralRules("ar").select(n)`, measured in Node 22 (ICU 78):

| n | select(n) | «ملف» |
|---|---|---|
| 0 | `zero` | «لا توجد ملفات» |
| 1 | `one` | «ملف واحد» |
| 2 | `two` | «ملفان» |
| 3, 10 | `few` | «3 ملفات» |
| 11, 99 | `many` | «11 ملفًا» |
| 100, 101, 102, 1000 | `other` | «100 ملف» |

The ranges repeat by the last two digits: 103 to 110 select `few`, 111 to 199 `many`, 1000 to 1002 `other` (all measured). Every counted string defines all six and goes through the rules; never concatenate a number and a noun (NUM-001 to NUM-006). In ICU Message Format:

```
{count, plural,
  zero {لا توجد ملفات}
  one {ملف واحد}
  two {ملفان}
  few {# ملفات}
  many {# ملفًا}
  other {# ملف}
}
```

`#` is the number itself. i18next with JSON v4 writes the six as six keys, `files_zero` to `files_other`, each holding `{{count}}`; FormatJS reads the block above. Test with 0, 1, 2, 3, 11 and 100: a missing key falls back to `other` silently, and 2 is where it shows.

✗ `count + " ملفات"` for every count
✓ `t("files", { count })` with the six forms

**Digits.** `Intl.NumberFormat` picks a numbering system per locale (measured, Node 22, ICU 78):

| Locale | format(1234567.89) | numberingSystem |
|---|---|---|
| `ar` | 1,234,567.89 | `latn` |
| `ar-SA`, `ar-EG`, `ar-BH`, `ar-IQ`, `ar-JO`, `ar-KW`, `ar-LB`, `ar-OM`, `ar-QA`, `ar-SD`, `ar-SY`, `ar-YE` | ١٬٢٣٤٬٥٦٧٫٨٩ | `arab` |
| `ar-AE` | 1,234,567.89 | `latn` |
| `ar-MA`, `ar-DZ`, `ar-TN`, `ar-LY` | 1.234.567,89 | `latn` |

Do not guess from the country: when the design fixes the digits, ask for them explicitly (`ar-SA-u-nu-latn` or `ar-u-nu-arab`). Let the formatter place the separators: the Arabic decimal «٫» and thousands «٬» differ from the Latin «.» and «,». For money use `style: "currency"`: `new Intl.NumberFormat("ar", { style: "currency", currency: "SAR" }).format(1299)` gives «1,299.00 ر.س.» with the direction marks included; `ar-SA` gives «١٬٢٩٩٫٠٠ ر.س.» (both measured).

**Dates.** All the Arabic locales measured here (`ar`, `ar-SA`, `ar-EG`, `ar-AE`, `ar-MA`) resolve to the Gregorian calendar in Node 22 (ICU 78); older engines resolved `ar-SA` to `islamic-umalqura`, so never rely on the default calendar, ask for it:

```js
new Intl.DateTimeFormat("ar-SA", { dateStyle: "full" }).format(new Date(2026, 2, 14))
// «السبت، ١٤ مارس ٢٠٢٦»  (measured)
new Intl.DateTimeFormat("ar-SA-u-ca-islamic-umalqura", { dateStyle: "full" }).format(new Date(2026, 2, 14))
// «السبت، ٢٥ رمضان ١٤٤٧ هـ»  (measured)
```

Time: `ar`, `ar-EG` and `ar-SA` default to 12-hour with «ص/م» («٢:٣٠ م»), `ar-MA` to 24-hour («14:30», measured). First day of the week: `new Intl.Locale("ar-EG").weekInfo.firstDay` gives 6, Saturday, and `ar-SA` 7, Sunday (measured in Node 22; 1 is Monday). `DateTimeFormat().resolvedOptions()` has no such property. Do not hardcode Monday.

Relative time: `new Intl.RelativeTimeFormat("ar", { numeric: "auto" }).format(-1, "day")` gives «أمس», `format(3, "hour")` «خلال 3 ساعات», `format(-3, "month")` «قبل 3 أشهر» (measured). Lists: `new Intl.ListFormat("ar", { type: "unit" }).format(["ملف","مجلد","صورة"])` gives «ملف، ومجلد، وصورة», and `type: "conjunction"` gives «ملف ومجلد وصورة»: the connector is the attached «و», so join items with the formatter, never with `+` or a comma. `Intl.DurationFormat` does not exist in Node 22; it shipped in browsers during 2024-2025 (Chrome 135, Safari 17.4, Firefox followed in 2025). Guard it with `typeof Intl.DurationFormat === "function"` and fall back to a hand-built string meanwhile.

**Strings in code.**

- `.length` counts UTF-16 units, not characters: «أهلاً» has `.length` 5 and `Array.from("أهلاً").length` 5 (all in the BMP, measured), but 4 grapheme clusters, because the alif and the tanween merge into «اً». Strip harakat before counting letters, and cut strings with `Intl.Segmenter` (section 5), never with `slice` alone.
- There is no case in Arabic: `toLowerCase()` does nothing to «حفظ», so "case-insensitive" matching is silently a no-op. The folds that matter are the harakat and the letter variants people type:

```js
function arFold(s) {
  return s.normalize("NFKD")
    .replace(/[\u064B-\u065F\u0670\u0640]/g, "") // harakat, hamza marks, dagger alif, tatweel
    .replace(/ٱ/g, "ا")                          // alef wasla
    .replace(/ة/g, "ه")                          // taa marbuta
    .replace(/ى/g, "ي");                         // alef maksura
}
// أ، إ، آ collapse to ا: NFKD splits them and the marks are stripped
arFold("أهلًا") === arFold("اهلا") // true (measured)
```

Search with the fold on both sides: `haystackFolded.includes(queryFolded)`. Keep the original strings for display.

- Sort with `Intl.Collator("ar")`:

```js
["أحمد","إبراهيم","آمنة","اسماعيل","عاتفة"].sort(new Intl.Collator("ar").compare)
// آمنة، إبراهيم، أحمد، اسماعيل، عاتفة  (measured: hamza forms sort with alef)
```

Build the collator once outside loops; `localeCompare` per item is far slower.

## 7. Icons and components

Mirror icons whose meaning is a direction. Keep icons that depict an object or a universal gesture:

| Mirror in RTL | Never mirror |
|---|---|
| back and forward, next and previous arrows | clock |
| chevrons of breadcrumbs, steppers and disclosure | magnifier |
| send (paper plane), reply | camera |
| indent and outdent, list icons with the bullet on the edge | heart |
| undo and redo (swap their meanings too) | check mark |
| text-alignment icons: align left becomes align right | external link |
| skip and seek arrows, the playhead on a scrubber | code brackets `</>` |
| | play and pause glyphs: every platform keeps them unmirrored; also logos and any icon containing text |

Mirror with a direction-scoped transform, or prefer an auto-mirrored icon set (SF Symbols, Material's `AutoMirrored` variants) or a mirrored `<symbol>` in the sprite when the artwork needs one:

```css
[dir="rtl"] .icon-mirror { transform: scaleX(-1); }
```

✗ `[dir="rtl"] .icon { transform: scaleX(-1); }` on every icon
✓ the `.icon-mirror` class on directional icons only

The transform flips the glyph inside its box and leaves layout alone. Never mirror a component containing text.

Components, one breath each:

- **Tables**: column order, header text and cell flow flip automatically under `dir="rtl"`. Keep numeric, code and date cells `dir="ltr"`. Mirror the sort chevron. Sticky columns anchor with `inset-inline-start`.
- **Charts and time axes**: reverse the x-axis so the earliest category sits at the right; the y-axis stays. Use the library's axis option or feed the categories reversed. Never `scaleX(-1)` the canvas: it mirrors labels and strokes.
- **Carousels**: build on overflow scroll with scroll-snap and direction follows for free; translateX carousels need a sign flip per direction. Swap prev and next, mirror their chevrons, invert drag thresholds.
- **Pagination**: "next" sits at the inline end (left) with a mirrored chevron. Keep «1 / 5» in `<bdi dir="ltr">`, or write «الصفحة 1 من 5» and sidestep the composite.
- **Progress bars**: fill grows from the inline start; if the library animates left to right, flip the transform origin. Indeterminate spinners are direction-neutral.
- **Steppers**: step 1 at the inline start; "next" advances leftward; check marks stay unmirrored.
- **Sidebars and drawers**: the primary sidebar sits at the inline start (right in Arabic). Position with `inset-inline-start`; animate the slide per direction.
- **Tooltips**: anchor with logical offsets, mirror the arrow, `text-align: start`.
- **Modals**: close button at the inline end (top-left in RTL). Keep the footer order Cancel then Save in the DOM and let direction mirror it, so the primary action lands at the inline end.
- **Avatar and name row**: a flex row with the avatar first in the DOM puts it at the inline start; the name truncates at the inline end.
- **Toasts**: anchor to a logical corner with `inset-inline-end`, slide in from that side. The message is page-RTL prose («حُفظت التغييرات»).
- **Notification badges**: mirror the corner (top inline-end); keep the count in plain digits or a `<bdi>`.
- **Scrollbar**: engines move it to the left under RTL by themselves. Raw `scrollLeft` math differs per engine in RTL (Chromium goes negative), so scroll with `scrollIntoView({ inline: "start" })` and scroll-snap, not with arithmetic.
- **Swipe gestures**: swipe-to-delete reveals actions from the inline end; a drawer pulls from the inline start. In pointer handlers, invert the dx sign when `dir` is rtl.
- **Keyboard shortcuts**: ArrowLeft and ArrowRight swap meaning in RTL: left means next. Native inputs and range sliders handle it; in custom sliders, carousels and steppers map the key per direction:

```js
const rtl = document.documentElement.dir === "rtl";
const nextKey = rtl ? "ArrowLeft" : "ArrowRight";
```

## 8. Native platforms

**SwiftUI and UIKit.** `leading` and `trailing` are logical: alignment, stack order and constraints flip under the RTL environment. Use `.leading`, `.trailing`, `leadingAnchor`/`trailingAnchor`; never `.left`, `.right`, `leftAnchor`. `HStack` lays out per direction by itself. SF Symbols mirror automatically where the artwork is directional; custom images need `UIImage.imageFlippedForRightToLeftLayoutDirection()` or a manual `.scaleEffect(x: -1)`. Mark playback controls `.playback` through `semanticContentAttribute` so they never flip. Preview every screen with `.environment(\.layoutDirection, .rightToLeft)`.

**Android Views.** Declare `android:supportsRtl="true"` in the manifest (API 17+) and use `start`/`end` everywhere (`paddingStart`, `layout_alignParentStart`, `android:gravity="start"`); a hardcoded `paddingLeft` breaks the mirror. Set `android:autoMirrored="true"` on directional vector drawables. `android:layoutDirection` on a view overrides the inherited one, for testing. `android:textDirection` controls paragraph direction per view.

**Compose.** Layout direction comes from `LocalLayoutDirection`; composable order, `Arrangement.Start/End` and `Alignment.Start/End` flip with it. Wrap a preview or an isolated screen in `CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) { ... }`. Use the `Icons.AutoMirrored` variants (`Icons.AutoMirrored.Filled.Send`) for directional icons and logical paddings (`Modifier.padding(start = ...)`); never `Alignment.Left/Right`.

## 9. Email, PDF and documents

**Email**: set `dir="rtl"` and `lang="ar"` on the wrapper table and its cell, not only on the paragraph, because clients strip CSS and the layout must mirror even when styles survive. Add `style="direction: rtl; text-align: right"` inline: Outlook's Word engine ignores attributes it does not know. For multi-column rows, order the `<td>` cells right to left in the markup; several clients mishandle `dir` on nested tables, and physical column order is the only bulletproof version. CSS logical properties have no support in email, so physical `text-align: right` and `align="right"` are the tools there. Wrap user data in inline `<bdi>` where the client keeps it.

**PDF**: a PDF draws glyphs, not text, so a library that maps code points to glyphs without a shaping engine (no HarfBuzz or equivalent) draws Arabic disconnected and in the wrong order; render Arabic PDFs through a browser (print to PDF, Playwright) or a shaper-backed engine, and embed the Arabic font. Test with a sentence where the joins show, like «لا يوجد اتصال بالخادم».

## 10. Checklist

Run this before calling an Arabic layout done:

- `<html lang="ar" dir="rtl">` arrives from the server, and nothing sets direction after paint.
- A grep for `padding-left`, `margin-right`, `text-align: left`, `float: left`, `left:` finds only deliberate physical code inside `[dir]` fixes.
- Composites («1 / 5», codes, file names, phone numbers, URLs) are wrapped in `<bdi>`; email, phone, card, IBAN, URL, password and OTP inputs are `dir="ltr"`; names, comments and search are `dir="auto"`.
- Icons that mean a direction flip; clock, magnifier, camera, heart, check mark, external link and code brackets do not.
- Every counted string has all six plural forms and goes through plural rules; no number is concatenated with a noun.
- Money, dates and lists come from `Intl.NumberFormat`, `Intl.DateTimeFormat` and `Intl.ListFormat`; the calendar is requested explicitly.
- `letter-spacing` is 0 wherever Arabic appears; line-height is 1.5 or more; no fake italics; real font weights are loaded.
- Charts reverse the x-axis; carousels, progress bars, steppers, drawers, toasts and modals all anchor to the inline start or end.
- Arrow keys swap roles when `dir` is rtl, and swipe gestures invert.
- Search strips harakat and folds أ إ آ ٱ ة ى; sorting uses `Intl.Collator("ar")`.
- Viewed with Arabic-Indic digits (`ar-EG`) and Latin digits (`ar`, `ar-MA`) both, because users see both.
