# How the Yajurveda's Sanskrit is read

The book's PDF has a text layer in old, non-Unicode fonts. The Sanskrit is set in Walkman-Chanakya (with a few letters from Chanakya Sanskrit and Chanakya Bold), and the Vedic accent marks in AsterixSanskrit. `tools/decode_walkman.py` turns that into Unicode Devanagari.

## Steps

1. `tools/dump_yv.py` writes every visible character with its font, size and position. Characters outside the page's visible area are dropped: some pages carry hidden text there.
2. `tools/segment_yv.py` groups characters into lines and sorts each line into Sanskrit, accent marks, transliteration, English, or a mantra heading. Each accent glyph is joined to the Sanskrit glyph it follows in the text stream (position on the page put marks one syllable off).
3. `tools/decode_walkman.py` maps glyphs to letters and assembles syllables: the pre-written i-sign, the r-hook (reph), half letters completed by the ā-stem, and the stem that turns व into क, प into फ and उ into ऊ.
4. `tools/build_mantras.py` splits each chapter at the book's verse-end marks ॥N॥.
5. `tools/report_yv.py` checks every mantra against the book's own transliteration of it (`tools/iast_check.py`).
6. `tools/export_yv.py` writes `data/yajurveda/`.

## How the glyph table was settled

Each glyph was read from words where the book's transliteration says what the letter is, and the doubtful ones were checked on page images at 300 to 900 dpi (pages 34, 35, 41, 55, 197, 834). Page 34 prints the alphabet, which settled ङ. Examples: `Á` is द्म (vidmā, 12.19), `Ä` is ङ (aṅghri, 2.8), `Õ` is a half य that the book uses for य्य (सूर्य्य, page 55), `Ê` is ह्ण in the letter font and the anudātta underline in the accent font.

Result for all 40 chapters: 1,976 mantras, every chapter numbered 1 to N without gaps, no glyph left unread. Against the book's transliteration, 1,943 mantras agree at 97% or more and all but two at 90% or more. The remaining differences are spelling conventions of the two layers (the Sanskrit doubles letters after r, as in वर्द्ध and सूर्य्य, which the transliteration does not), and a few places where the transliteration leaves something out (32.7 prints a closing quotation in Sanskrit only).

## Conventions in the data

- Accents: anudātta is U+0952 ( ॒ ), svarita U+0951 ( ॑ ), placed after the vowel sign and after ं, ँ or ः (browsers draw a broken glyph when the accent comes first), and before ꣳ.
- The book's nasal sign before sibilants is written ꣳ (U+A8F3).
- Two dandas are written ॥. The book's ँ२॥ (as in म॒हाँ२॥ऽइन्द्रो॑, page 197) is kept as printed.
- A word the book breaks across lines with a hyphen is joined; other line wraps become spaces.
- Spellings are the book's, including the doubled letters after r.
