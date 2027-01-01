# Third-party credits

The Qur'an text is from [tanzil.net](https://tanzil.net), unmodified. Alexandria, Amiri Quran, [Noto Sans Arabic](https://fonts.google.com/specimen/Noto+Sans+Arabic) and Jost are under the
SIL Open Font License. Model makers' logos are from [Simple Icons](https://simpleicons.org).

The browser [spelling vocabulary](../site/static/spelling-ar.json) is a separate adaptation of
[Robyn Speer's wordfreq 3.1.1](https://github.com/rspeer/wordfreq) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We filtered Arabic word forms,
grouped their frequencies into bands and checked spellings with Mohamed Kebdani's
[Ayaspell Arabic dictionary](https://github.com/LibreOffice/dictionaries/tree/master/ar)
using [Spylls](https://github.com/zverok/spylls).
Rebuild the vocabulary with `uv run site/lexicon.py`. Normal site builds use the checked-in file.

When you start editing, the browser loads [Hunspell](https://github.com/hunspell/hunspell)
and Ayaspell in a local Web Worker. The vocabulary ranks plausible typos while Hunspell
checks unfamiliar words and suggests alternatives for the selected word. No text leaves
the browser for these checks. The [vendor directory](../site/static/hunspell) contains
the runtime files from [hunspell-wasm 0.3.0 by Rotem Dan](https://github.com/rotemdan/hunspell-wasm)
and the same Ayaspell ar.aff and ar.dic used by the vocabulary generator (ar.dic compressed
with gzip). They are separate works distributed under [MPL 1.1](../site/static/hunspell/LICENSE.txt).
The dictionary's [license notice](../site/static/hunspell/ayaspell.txt) accompanies the files.

Wordfreq credits include [Wikipedia](https://www.wikipedia.org/), the University of Leeds
[Internet Corpus](http://corpus.leeds.ac.uk/list.html), [ParaCrawl](https://paracrawl.eu/),
[OpenSubtitles](https://www.opensubtitles.org/) via [OPUS](https://opus.nlpl.eu/),
[Google Books Ngram Viewer](https://books.google.com/ngrams), and the freely available
[SUBTLEX data](http://crr.ugent.be/programs-data/subtitle-frequencies) by Marc Brysbaert et al.
