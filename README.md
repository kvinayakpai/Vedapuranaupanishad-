# Veda · Purāṇa · Upaniṣad

A reading site for the texts in the owner's Drive folder "Vedapuranaupanishad", built only from those books. See `SOURCE_RULE.md` for the rule and `SURVEY.md` for what each file is.

The first text is the **Yajurveda**, from Dr. Tulsi Ram's edition: it is the only book in the folder that has the original Sanskrit, so it comes first, verse-keyed, as the playbook asks.

## Where things are

| Path | What it holds |
|---|---|
| `index.html` | Landing page: the whole collection, with what each book is and how far it has got |
| `yajurveda.html`, `site/` | The Yajurveda reader: chapters, mantras with their accent marks, search, one-mantra focus view |
| `data/yajurveda/sa/NN.json` | The Sanskrit, keyed `chapter.mantra` (for example `1.1`), as printed, accents included |
| `data/yajurveda/mantras/NN.json` | For each mantra: the PDF page(s), the book's heading line (devatā and ṛṣi, as the book prints it in English), and the book's own number where it differs |
| `data/yajurveda/index.json` | The 40 chapters: mantra counts, PDF pages, and each chapter's closing line (इति …) |
| `tools/` | The scripts that read the book (see `DECODING.md`) |
| `_state.txt` | Where the work stands |
| `MEMORY.md` | Decisions and facts a later session needs |
| `OVERRIDES.md` | Every hand correction, with date and exact words |

## Rebuilding the Yajurveda data

The PDF is not in this repository. With `yajurveda.pdf` (checksum in `SOURCE_RULE.md`) and `pdfminer.six`:

```
python3 tools/dump_yv.py yajurveda.pdf 1 1096 work/yv_chars.json
python3 tools/segment_yv.py work/yv_chars.json work/yv_lines.json
python3 tools/build_mantras.py work/yv_lines.json work/yv_mantras.json
python3 tools/report_yv.py work/yv_mantras.json
python3 tools/export_yv.py work/yv_mantras.json data/yajurveda
python3 tools/translit_iast.py data/yajurveda
```

## Chapters

| Chapter | Mantras | PDF pages | Chapter | Mantras | PDF pages |
|---|---|---|---|---|---|
| 1 | 31 | 35–52 | 21 | 61 | 699–738 |
| 2 | 34 | 53–73 | 22 | 34 | 739–759 |
| 3 | 63 | 74–99 | 23 | 65 | 760–788 |
| 4 | 37 | 100–120 | 24 | 40 | 789–807 |
| 5 | 43 | 121–148 | 25 | 48 | 808–834 |
| 6 | 37 | 149–170 | 26 | 26 | 835–848 |
| 7 | 48 | 171–203 | 27 | 45 | 849–868 |
| 8 | 63 | 204–240 | 28 | 46 | 869–898 |
| 9 | 40 | 241–270 | 29 | 60 | 899–928 |
| 10 | 34 | 271–294 | 30 | 22 | 929–942 |
| 11 | 83 | 295–336 | 31 | 22 | 943–952 |
| 12 | 117 | 337–391 | 32 | 16 | 953–961 |
| 13 | 58 | 392–424 | 33 | 97 | 962–1004 |
| 14 | 31 | 425–450 | 34 | 58 | 1005–1031 |
| 15 | 65 | 451–488 | 35 | 22 | 1032–1040 |
| 16 | 66 | 489–520 | 36 | 24 | 1041–1050 |
| 17 | 99 | 521–567 | 37 | 21 | 1051–1063 |
| 18 | 77 | 568–612 | 38 | 28 | 1064–1078 |
| 19 | 95 | 613–658 | 39 | 13 | 1079–1086 |
| 20 | 90 | 659–698 | 40 | 17 | 1087–1094 |

Total: 1976 mantras.
