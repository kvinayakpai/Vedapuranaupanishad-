"""Convert the Yajurveda book's Walkman-Chanakya text layer to Unicode Devanagari,
with the Vedic accent marks the book prints (AsterixSanskrit glyphs) placed on their syllables.

Input to decode(): list of [glyph, [accent glyphs], font] in stream order for one line.
Every glyph value below is checked against the book's own transliteration of the same
mantra (tools/iast_check.py) and against page images; how each glyph was settled is in DECODING.md.
"""
H = '्'
ANU, SVA = '॒', '॑'
CUP = '\u1cd5'   # the cup printed below a syllable (independent svarita), shown with the closest Unicode sign
G = {}
def put(kind, table):
    for k, v in table.items(): G[k] = (kind, v)
# full consonants (and full conjunct glyphs)
put('F', {'d': 'क', 'x': 'ग', 'Ä': 'ङ', 'p': 'च', 'N': 'छ', 't': 'ज', 'V': 'ट', 'B': 'ठ', 'M': 'ड', '<': 'ढ',
          'r': 'त', '/': 'ध', 'n': 'द', 'u': 'न', 'i': 'प', 'c': 'ब', 'e': 'म', ';': 'य', 'j': 'र', 'y': 'ल',
          'o': 'व', 'l': 'स', 'g': 'ह', 'G': 'ळ', 'æ': 'द्र', 'K': 'ज्ञ', '¼': 'द्ध', '|': 'द्य', '}': 'द्व', 'J': 'श्र',
          'Ø': 'क्र', 'Á': 'द्म', ':': 'रू', '#': 'रु', 'Ñ': 'कृ', 'à': 'ह्व', 'í': 'द्द', 'â': 'हृ',
          'Â': 'न्न', 'Ï': 'स्र', 'ã': 'ह्म', 'á': 'ह्य', '‰': 'द्भ', 'Ê': 'ह्ण', 'É': 'ह्न', 'ƒ': 'ङ्क्त', 'ß': 'ह्र',
          '†': 'ङ्घ', 'ChanakyaB:X': 'ङ्ग',
          'ChanakyaB:V': 'ङ्क', '…': 'ङ्ख', 'ChanakyaB:b': 'ड्ढ'})
# half consonants (take the ा stem k to become full)
put('A', {'Chanakyas:ü': 'श्र्', 'D': 'क्', '[': 'ख्', 'X': 'ग्', '?': 'घ्', 'P': 'च्', 'T': 'ज्', '.': 'ण्', 'R': 'त्', 'F': 'थ्', 'è': 'ध्',
          'U': 'न्', 'I': 'प्', 'C': 'ब्', 'H': 'भ्', 'E': 'म्', 'Y': 'ल्', 'O': 'व्', "'": 'श्', 'Ü': 'श्', '"': 'ष्',
          'L': 'स्', '{': 'क्ष्', 'Ù': 'त्त्', '=': 'त्र्', '×': 'ञ्', 'Õ': 'य्', '‹': 'ष्ट्व्'})
put('S', {'z': 'र', 'ª': 'र', 'Ô': 'य'})
put('K', {'~': H})
put('V', {'k': 'ा', 'h': 'ी', 'q': 'ु', 'w': 'ू', '`': 'ृ', 's': 'े', 'S': 'ै'})
put('P', {'f': (False, ''), '¯': (False, 'ं'), '£': (True, ''), '²': (True, 'ं'), 'Chanakyas:|': (False, 'ं')})
put('R', {'Z': '', '±': 'ं'})
put('M', {'a': 'ं', '¡': 'ँ', '%': 'ः', '§': 'ꣳ', '¦': 'ꣳ', 'Chanakyas:¯': 'ं'})
put('I', {'v': 'अ', 'b': 'इ', 'm': 'उ', ',': 'ए', '_': 'ऋ', 'Å': 'ऊ', 'Í': 'ऋ', '½': 'ऋ'})
put('C', {'¨': CUP, 'Chanakyas:~': SVA})   # accent marks that sit in the letter font itself
put('Q', {'Q': ''})                         # stem that turns व→क, प→फ, उ→ऊ
put('N', {'acc: ': '', 'Chanakyas: ': '', 'ChanakyaB: ': ''})
put('X', {'¿': 'ऽ', 'A': '।', ' ': ' ', '&': '-', '-': '-'})
for g, n in zip('úûüýþÿö÷øù', range(10)):
    G[g] = ('X', chr(0x0966 + n))
ACC = {'Æ': ANU, 'É': ANU, 'Ê': ANU, '¼': SVA, '×': SVA}
INDEP_SIGN = {('अ', 'ा'): 'आ', ('आ', 'े'): 'ओ', ('आ', 'ै'): 'औ', ('ए', 'े'): 'ऐ', ('इ', 'R'): 'ई'}

def order(acc, mods):
    """ं ँ ः go before the accent marks (browsers draw a broken glyph otherwise); ꣳ, a letter, stays after."""
    marks = ''.join(m for m in mods if m in 'ंँः')
    rest = ''.join(m for m in mods if m not in 'ंँः')
    return marks + acc + rest

class Syl:
    __slots__ = ('cons', 'vow', 'mods', 'reph', 'pre', 'indep', 'acc')
    def __init__(self):
        self.cons = ''; self.vow = ''; self.mods = ''; self.reph = False; self.pre = None; self.indep = ''; self.acc = ''
    def open_cluster(self):
        return self.cons.endswith(H) and not self.vow and not self.indep
    def text(self):
        acc = ''.join(sorted(set(self.acc), key=self.acc.index))
        if self.indep:
            return ('र्' if self.reph else '') + self.indep + self.vow + order(acc, self.mods)
        out = ('र्' if self.reph else '') + self.cons
        mods = self.mods
        if self.pre is not None:
            out += 'ि'
            if self.pre[0]: out = 'र्' + out
            mods = self.pre[1] + mods
        return out + self.vow + order(acc, mods)

def decode(glyphs, unknown=None):
    out = []; pend = None; pend_acc = ''; cur = None
    def new():
        nonlocal cur, pend, pend_acc
        cur = Syl(); out.append(cur)
        if pend is not None:
            cur.pre = pend; pend = None
            cur.acc += pend_acc; pend_acc = ''
        return cur
    g2 = glyphs
    for ch, accs, font in g2:
        acc = ''.join(ACC.get(a, '') for a in accs)
        if unknown is not None:
            for a in accs:
                if a not in ACC: unknown.append('acc:' + a)
        key = ch if 'Walkman' in font else font[:9] + ':' + ch
        kind, val = G.get(key, ('?', ch))
        if kind == 'N': continue
        if kind == 'C':
            if cur is not None: cur.acc += val
            continue
        if kind == 'Q':
            if cur is not None and not cur.indep and 'व' in cur.cons:
                i = cur.cons.rfind('व'); cur.cons = cur.cons[:i] + 'क' + cur.cons[i+1:]; continue
            if cur is not None and cur.indep == 'उ' and not cur.vow:
                cur.indep = 'ऊ'; continue
            if cur is not None and not cur.indep and 'त्त' in cur.cons:
                i = cur.cons.rfind('त्त'); cur.cons = cur.cons[:i] + 'क्त' + cur.cons[i+3:]; continue
            if cur is not None and not cur.indep and 'प' in cur.cons:
                i = cur.cons.rfind('प'); cur.cons = cur.cons[:i] + 'फ' + cur.cons[i+1:]; continue
            kind, val = 'F', 'क'             # stem standing alone (ना॑कः, 32.6)
        if kind == '?':
            if unknown is not None: unknown.append(key)
            out.append('⁇' + ch); cur = None; continue
        if kind in ('F', 'A'):
            if cur is not None and cur.open_cluster():
                cur.cons += val
                if pend is not None and cur.pre is None:
                    cur.pre = pend; pend = None; cur.acc += pend_acc; pend_acc = ''
            else:
                new().cons = val
            cur.acc += acc
        elif kind == 'S':
            if cur is None or cur.indep: new().cons = H + val
            elif cur.cons.endswith(H): cur.cons += val
            else: cur.cons += H + val
            cur.acc += acc
        elif kind == 'K':
            if cur is not None and not cur.vow and not cur.indep and cur.cons and not cur.cons.endswith(H):
                cur.cons += H
            if cur is not None: cur.acc += acc
        elif kind == 'V':
            if cur is None: new()
            cur.acc += acc
            if cur.open_cluster() and val in ('ा',):
                cur.cons = cur.cons[:-1]; continue
            if cur.indep and not cur.vow and (cur.indep, val) in INDEP_SIGN:
                cur.indep = INDEP_SIGN[(cur.indep, val)]; continue
            if cur.vow == 'ा' and val == 'े': cur.vow = 'ो'
            elif cur.vow == 'ा' and val == 'ै': cur.vow = 'ौ'
            elif cur.vow == 'े' and val == 'ा': cur.vow = 'ो'      # ा set after a reph glyph (8.11, p209)
            elif cur.vow == 'ै' and val == 'ा': cur.vow = 'ौ'
            elif cur.vow == val: pass                             # a sign printed twice in the text layer (1.27, p49)
            else: cur.vow += val
        elif kind == 'P':
            pend = val; pend_acc = acc
        elif kind == 'R':
            if cur is None: new()
            if cur.indep == 'इ' and not cur.vow and not val: cur.indep = 'ई'
            else: cur.reph = True
            cur.mods += val
            cur.acc += acc
        elif kind == 'M':
            if cur is None: new()
            cur.mods += val; cur.acc += acc
        elif kind == 'I':
            new().indep = val; cur.acc += acc
        else:
            out.append(val); cur = None
    res = ''.join(o if isinstance(o, str) else o.text() for o in out)
    if pend is not None: res += 'ि⁇'
    return res
