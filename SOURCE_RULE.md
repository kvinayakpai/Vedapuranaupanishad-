# Source rule

This site is built only from the books in the Google Drive folder "Vedapuranaupanishad" that the owner of this repository shared. Nothing is added from general knowledge, from other editions or from other commentators, and no text is compared with other traditions.

## One source of truth per text

| Text | The one book it comes from | SHA-256 of the PDF |
|---|---|---|
| Yajurveda | *Yajurveda*, Sanskrit text with transliteration and English translation by Dr. Tulsi Ram, Paropakarini Sabha, Ajmer (file `yajurveda.pdf`, 1,096 pages) | `eca9b71eb04d2b19057eabc5b482d3f1dfbfb7ae815dee444d2b54887827c405` |

Other texts are added to this table when work on them starts. `SURVEY.md` lists what each file in the folder is.

## Rules

1. The Sanskrit is the book's Sanskrit, letter for letter and accent for accent, read from the PDF's text layer and checked against the printed page and the book's own transliteration.
2. A translation, when one is shown, is the book's translation, word for word.
3. Nothing is added from outside the book: no other editions, no other commentators, no general knowledge, no comparison with other traditions.
4. No machine translation is published as the book's text. A draft translation made here is labelled a draft and waits for review by a native reader.
5. The printed page wins. Any hand correction is logged in `OVERRIDES.md` with the date, the page and the exact words.
6. Anything not yet checked is said to be unchecked.

## What is published and what is held back

The book's footer reads: "All rights reserved with publisher. Not for commercial or non-commercial distribution." The Sanskrit of the Yajurveda is published here. The book's transliteration and English translation are kept out of this public repository, because the publisher does not allow their distribution; they are used privately only to check the Sanskrit. The transliteration shown on the site (`data/yajurveda/iast/`) is not the book's: `tools/translit_iast.py` makes it from the repo's own Sanskrit, letter by letter. The PDF itself and its page images are not committed.

## Kannada meaning (added Dec 21)

At the owner's request, `data/yajurveda/kn/NN.json` holds a Kannada meaning for each mantra: a machine translation made by Claude, an AI, directly from the Sanskrit in `data/yajurveda/sa/`. It does not use the book's English (which stays private and unused) or any commentary, and the site labels it as machine-made and possibly wrong. It is added chapter by chapter.
