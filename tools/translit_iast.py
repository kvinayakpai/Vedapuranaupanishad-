"""Make an IAST transliteration from the decoded Devanagari, mechanically, letter by letter.

This is generated from the repo's own Sanskrit (data/yajurveda/sa), not taken from the book's
transliteration, which stays unpublished (see SOURCE_RULE.md).

Conventions
- ं and ꣳ -> ṁ, ँ -> m̐, ः -> ḥ, ऽ -> ', । -> |, ॥ -> ||, Devanagari digits -> 0-9.
- Accents follow the Devanagari marks: anudātta (॒) -> a line below the vowel (U+0331),
  svarita (॑), and the cup printed below (U+1CD5), -> a stroke above the vowel (U+030D). Udātta is unmarked, as in the Devanagari.

python3 tools/translit_iast.py data/yajurveda   # writes data/yajurveda/iast/NN.json
"""
import json, glob, os, re, sys

V = {'अ': 'a', 'आ': 'ā', 'इ': 'i', 'ई': 'ī', 'उ': 'u', 'ऊ': 'ū', 'ऋ': 'ṛ', 'ॠ': 'ṝ', 'ऌ': 'ḷ',
     'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au'}
M = {'ा': 'ā', 'ि': 'i', 'ी': 'ī', 'ु': 'u', 'ू': 'ū', 'ृ': 'ṛ', 'ॄ': 'ṝ', 'ॢ': 'ḷ',
     'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au'}
C = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
             'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ'.split()))
OTHER = {'ं': 'ṁ', 'ꣳ': 'ṁ', 'ँ': 'm̐', 'ः': 'ḥ', 'ऽ': "'", '।': '|', '॥': '||', 'ॐ': 'oṁ', '-': '-', ' ': ' '}
DIG = dict(zip('०१२३४५६७८९', '0123456789'))
ACC = {'॒': '̱', '॑': '̍', '\u1cd5': '̍'}
VOWELS = set('aāiīuūṛṝḷeo')


def translit(s):
    out = []          # list of strings
    vpos = None       # index in out of the last vowel written
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in C:
            out.append(C[ch]); nxt = s[i + 1] if i + 1 < len(s) else ''
            if nxt == '्':
                i += 2; continue
            if nxt in M:
                out.append(M[nxt]); vpos = len(out) - 1; i += 2; continue
            out.append('a'); vpos = len(out) - 1; i += 1; continue
        if ch in V:
            out.append(V[ch]); vpos = len(out) - 1
        elif ch in ACC:
            if vpos is not None:
                out[vpos] += ACC[ch]
        elif ch in DIG:
            out.append(DIG[ch])
        elif ch in OTHER:
            out.append(OTHER[ch])
            if ch in '।॥ ':
                pass
        else:
            raise ValueError(f'no IAST for {ch!r} (U+{ord(ch):04X}) in {s[:40]}…')
        i += 1
    t = ''.join(out)
    t = re.sub(r'\|\|(\d+)\|\|', r'|| \1 ||', t)
    return t


def run(d):
    os.makedirs(f'{d}/iast', exist_ok=True)
    n = 0
    for f in sorted(glob.glob(f'{d}/sa/*.json')):
        sa = json.load(open(f))
        out = {k: translit(v) for k, v in sa.items()}
        n += len(out)
        json.dump(out, open(f'{d}/iast/{os.path.basename(f)}', 'w'), ensure_ascii=False, indent=0)
    print('mantras', n)


if __name__ == '__main__':
    run(sys.argv[1])
