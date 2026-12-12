"""Check every mantra against the book's own transliteration and print the chapters, the mantras
that agree least, and any glyph still unread. Usage: report_yv.py yv_mantras.json (run from a work folder)."""
import json, sys, re, collections
sys.path.insert(0,'/home/claude/tools')
from iast_check import compare
ch=json.load(open(sys.argv[1]))
END=re.compile(r'(?<![ँ२])[।॥]{1,2}\s*[०-९]+\s*(?:[।॥]{1,2}|$)')
rs=[]; unk=collections.Counter(); tot=0
for c in ch:
    print(c['chapter'], len(c['mantras']), [p for p in c['problems'] if 'chapter' not in p])
    for m in c['mantras']:
        tot+=1
        for s in m['sa']: unk.update(x for x in s['unknown'] if not x.startswith('acc:'))
        sa=END.sub('',' '.join(s['text'] for s in m['sa']))
        a,b,sm=compare(sa,m['iast'])
        rs.append((round(sm.ratio(),3) if m['iast'] else 0,f"{c['chapter']}.{m['n']}"))
rs.sort()
print('mantras',tot,'>0.97',sum(r>0.97 for r,_ in rs),'>0.9',sum(r>0.9 for r,_ in rs),'<0.8',sum(r<0.8 for r,_ in rs))
print('lowest',rs[:20]); print('unknown',unk.most_common())
json.dump(rs,open('yv_ratio.json','w'))
