"""Compare each decoded Sanskrit mantra with the book's own transliteration of it.
Both are reduced to a plain letter skeleton (no accents, spaces, punctuation; all nasals as N),
so what differs is a misread glyph, a line the parser put in the wrong place, or a
real difference between the book's Devanagari and its transliteration (to be checked on the page)."""
import re, unicodedata, difflib
V = {'अ': 'a', 'आ': 'ā', 'इ': 'i', 'ई': 'ī', 'उ': 'u', 'ऊ': 'ū', 'ऋ': 'ṛ', 'ॠ': 'ṝ', 'ऌ': 'ḷ', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au'}
M = {'ा': 'ā', 'ि': 'i', 'ी': 'ī', 'ु': 'u', 'ू': 'ū', 'ृ': 'ṛ', 'ॄ': 'ṝ', 'ॢ': 'ḷ', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au'}
C = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
             'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ'.split()))
def translit(s):
    out = []; i = 0
    s = re.sub('[॒॑\u1cd5]', '', s)
    while i < len(s):
        ch = s[i]
        if ch in C:
            out.append(C[ch]); nxt = s[i + 1] if i + 1 < len(s) else ''
            if nxt == '्': i += 2; continue
            if nxt in M: out.append(M[nxt]); i += 2; continue
            out.append('a'); i += 1; continue
        if ch in V: out.append(V[ch])
        elif ch in 'ंꣳ': out.append('ṁ')
        elif ch == 'ः': out.append('ḥ')
        elif ch == 'ँ': out.append('ṁ')
        elif ch in '⁇': out.append('#')
        elif ch.isspace(): out.append(' ')
        i += 1
    return ''.join(out)
NAL = [('~m', 'ṁ'), ('≈', 'ṁ'), ('å', 'ā'), ('Å', 'Ā'), ('∂', 'ī'), ('∫', 'Ī'), ('æ', 'ṛ'), ('¶', 'ṣ'), ('ƒ', 'ṇ'),
       ('‹', 'ś'), ('›', 'Ś'), ('¨', 'ḥ'), ('¢', 'ṭ'), ('¤', 'ñ'), ('Œ', 'ḍ'), ('í', "'"), ('ñ', '–')]
def nalanda(s):
    s = re.sub(r'μ\s*u|u\s*μ', 'ū', s).replace('μ', 'ū')
    for a, b in NAL: s = s.replace(a, b)
    return s
def skel(s, from_iast=False):
    s = s.lower()
    s = re.sub(r'-\s+', '', s)
    s = re.sub(r"[^a-zāīūṛṝḷṭḍṇñṅśṣṁḥ#]", '', s)
    s = re.sub('[ṁṅñṇnm](?=[^aāiīuūṛeo]|$)', 'N', s)
    return s
def compare(sa_text, iast_lines):
    a = skel(translit(sa_text)); b = skel(nalanda(' '.join(iast_lines)))
    return a, b, difflib.SequenceMatcher(None, a, b, autojunk=False)
