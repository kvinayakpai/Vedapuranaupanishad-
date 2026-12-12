"""Group the classified lines into mantras, chapter by chapter.
Usage: build_mantras.py yv_lines.json OUT.json
A mantra's Sanskrit ends with the book's verse-end mark ॥N॥; the transliteration and English
that follow it belong to that mantra; a bold header line (number, devata, rishi) belongs to the next.
Chapter k runs from the page of its mantra 1 to the page before chapter k+1's."""
import json, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_walkman import decode
STARTS = [35, 53, 74, 100, 121, 149, 171, 204, 241, 271, 295, 337, 392, 425, 451, 489, 521, 568, 613, 659, 699,
          739, 760, 789, 808, 835, 849, 869, 899, 929, 943, 953, 962, 1005, 1032, 1041, 1051, 1064, 1079, 1087]
END = 1094
DIG = str.maketrans('०१२३४५६७८९', '0123456789')
END_RE = re.compile(r"(?<![ँ२])[।॥]{1,2}\s*([०-९]+)\s*(?:[।॥]{1,2}|$)")
def run(src, dst):
    d = json.load(open(src))
    chapters = []
    for ci, a in enumerate(STARTS, 1):
        b = STARTS[ci] - 1 if ci < len(STARTS) else END
        mantras = []; problems = []
        sa = []; heads = []; last = None
        for p in range(a, b + 1):
            for L in d[str(p)]:
                k = L['kind']
                if k == 'sa':
                    if L['size'] > 15.5: continue          # chapter title (यजुर्वेदः) set large
                    u = []
                    t = decode(L['g'], u)
                    sa.append({'p': p, 'text': t, 'unknown': u})
                    m = END_RE.search(t)
                    if m:
                        n = int(m.group(1).translate(DIG))
                        last = {'n': n, 'head': ' '.join(heads), 'sa': sa, 'iast': [], 'en': [], 'pages': sorted({s['p'] for s in sa})}
                        mantras.append(last); sa = []; heads = []
                elif k == 'head' or (k == 'en' and re.match(r'\s*\d+\s*\.?\s*\(', L['text'])):
                    heads.append(L['text'])
                elif k == 'en' and heads and not sa and ' '.join(heads).count('(') > ' '.join(heads).count(')'):
                    heads.append(L['text'])                # header that runs onto a second line (1.22, 5.29 …)
                elif k == 'iast' and last is not None and not sa:
                    last['iast'].append(L['text'])
                elif k == 'en' and last is not None and not sa and not heads:
                    last['en'].append(L['text'])
                    if p not in last['pages']: last['pages'].append(p)
        colophon = sa
        if sa and not sa[0]['text'].strip().startswith('इति'):
            problems.append(f'Sanskrit with no verse-end mark at the end of the chapter: {sa[0]["text"][:40]}')
        ns = [m['n'] for m in mantras]
        for i, n in enumerate(ns, 1):
            if n != i: problems.append(f'mantra {i} is numbered {n}'); break
        chapters.append({'chapter': ci, 'pages': [a, b], 'mantras': mantras, 'problems': problems, 'colophon': colophon})
    json.dump(chapters, open(dst, 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
