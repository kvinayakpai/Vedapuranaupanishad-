"""Write the repo's Yajurveda data from the decoded book (work/yv_mantras.json).

data/yajurveda/sa/NN.json        {"1.1": "Sanskrit as printed, accents included", ...}
data/yajurveda/mantras/NN.json   {"1.1": {"pages": [35], "printed": "१", "head": "…as the book prints it"}}
data/yajurveda/index.json        chapters: number, mantra count, book pages, closing line (इति …)

Keys are chapter.position. Where the book's own verse-end number differs from the position
(one place: 25.48 is printed ॥४७॥), "printed" keeps the book's number.
Text conventions (all from the printed page): two dandas are written ॥; a word the book breaks
across lines with a hyphen is joined; line wraps become spaces; spacing is collapsed.
"""
import json, re, sys, os
DIG = str.maketrans('०१२३४५६७८९', '0123456789')
def clean(lines):
    out = ''
    for t in lines:
        t = re.sub(r'\s+', ' ', t).strip()
        if not out: out = t
        elif out.endswith('-'): out = out[:-1].rstrip() + t
        else: out += ' ' + t
    out = out.replace('।।', '॥')
    out = re.sub(r'\s+([।॥])', r' \1', out)
    return re.sub(r' {2,}', ' ', out).strip()
def head(h):
    h = h.replace('R° ', 'Ṛ').replace('R°', 'Ṛ').replace('°R', 'Ṛ').replace('°', '')
    return re.sub(r'\s+', ' ', h).strip()
def run(src, dst):
    ch = json.load(open(src))
    os.makedirs(f'{dst}/sa', exist_ok=True); os.makedirs(f'{dst}/mantras', exist_ok=True)
    index = []
    for c in ch:
        n = c['chapter']; sa = {}; meta = {}
        for i, m in enumerate(c['mantras'], 1):
            k = f'{n}.{i}'
            txt = clean(s['text'] for s in m['sa'])
            sa[k] = txt
            pr = re.search(r'॥\s*([०-९]+)\s*॥?\s*$', txt)
            md = {'pages': m['pages'], 'head': head(m['head'])}
            if pr and int(pr.group(1).translate(DIG)) != i: md['printed'] = pr.group(1)
            meta[k] = md
        nn = f'{n:02d}'
        json.dump(sa, open(f'{dst}/sa/{nn}.json', 'w'), ensure_ascii=False, indent=0)
        json.dump(meta, open(f'{dst}/mantras/{nn}.json', 'w'), ensure_ascii=False, indent=0)
        index.append({'chapter': n, 'mantras': len(sa), 'pages': c['pages'],
                      'end': clean(s['text'] for s in c.get('colophon') or [])})
    json.dump({'text': 'yajurveda', 'chapters': index}, open(f'{dst}/index.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
