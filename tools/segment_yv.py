"""Split the Yajurveda pages into lines and classify them.
Reads yv_chars.json (visible chars, stream order); writes yv_lines.json:
per page, a list of lines {kind, y, chars|text} in reading order.
kinds: head (mantra header, bold), sa (Sanskrit, Walkman font, with accent glyphs),
iast (Nalanda italic transliteration), en (English), other."""
import json, sys
d = json.load(open(sys.argv[1]))
out = {}
def kind_of(f):
    if 'Walkman' in f or f.startswith('Chanakya'): return 'sa'
    if 'Asterix' in f: return 'acc'
    if f.startswith('Nalanda'): return 'iast'
    if f.startswith('TimesNewRomanPS-Bold') or f.startswith('Times New Roman,Bold'): return 'bold'
    if f.startswith('TimesNewRoman') or f.startswith('Times New Roman'): return 'en'
    return 'other'
for p, chars in d.items():
    lines = []  # each: dict(y, chars=[...])
    for c in chars:
        k = kind_of(c['f'])
        c['k'] = k
        if k in ('acc',): continue
        if c['f'].startswith('Helvetica'): continue      # watermark letters
        if c['f'].startswith('Garamond'): continue       # the ~~~ rule
        yb = c['y0']
        for L in lines:
            if abs(L['y'] - yb) < 4.5 and (L['kind'] == k or {L['kind'], k} <= {'bold', 'en', 'iast'}):
                L['chars'].append(c); break
        else:
            lines.append({'y': yb, 'kind': k, 'chars': [c]})
    # attach each accent glyph to the Sanskrit glyph typed just before it (stream order);
    # checked on pp.35, 41: the mark sits on that glyph's syllable
    last = None
    for c in chars:
        if c['k'] == 'sa' and c['t'].strip(): last = c
        elif c['k'] == 'acc' and last is not None and abs(last['y0'] - c['y0']) < 14:
            last.setdefault('acc', []).append(c['t'])
        elif c['k'] == 'acc':
            c.setdefault('orphan', True)
    lines.sort(key=lambda L: -L['y'])
    res = []
    for L in lines:
        if L['kind'] == 'sa':
            res.append({'kind': 'sa', 'y': L['y'], 'size': max(g['s'] for g in L['chars']), 'g': [[g['t'], g.get('acc', []), g['f']] for g in L['chars']]})
        else:
            L['chars'].sort(key=lambda c: c['x0'])
            txt = ''
            prev = None
            for c in L['chars']:
                if prev is not None and c['x0'] - prev['x1'] > 1.5 and not txt.endswith(' '): txt += ' '
                txt += c['t']; prev = c
            kinds = {c['k'] for c in L['chars']}
            k = 'head' if 'bold' in kinds and 'Devata' in txt or 'Devatå' in txt else ('iast' if kinds == {'iast'} else ('en' if 'en' in kinds or 'bold' in kinds else 'other'))
            res.append({'kind': k, 'y': L['y'], 'text': txt, 'size': max(c['s'] for c in L['chars'])})
    out[p] = res
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
