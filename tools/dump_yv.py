"""Dump visible characters of Yajurveda PDF pages, by line, with font tags.
Usage: dump_yv.py PDF FIRST LAST OUT.json"""
import sys, json
from pdfminer.pdfparser import PDFParser
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfpage import PDFPage
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.converter import PDFPageAggregator
from pdfminer.layout import LTChar, LAParams
def walk(o):
    if isinstance(o, LTChar): yield o; return
    try:
        for x in o: yield from walk(x)
    except TypeError: pass
pdf, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fp = open(pdf, 'rb'); doc = PDFDocument(PDFParser(fp))
rm = PDFResourceManager(); dev = PDFPageAggregator(rm, laparams=None); it = PDFPageInterpreter(rm, dev)
res = {}
for i, page in enumerate(PDFPage.create_pages(doc), 1):
    if i < a: continue
    if i > b: break
    x0, y0, x1, y1 = page.cropbox
    it.process_page(page); lay = dev.get_result()
    chars = []
    for c in walk(lay):
        cx = (c.x0 + c.x1) / 2; cy = (c.y0 + c.y1) / 2
        if not (x0 <= cx <= x1 and y0 <= cy <= y1): continue
        chars.append({'t': c.get_text(), 'f': c.fontname.split('+')[-1], 'x0': round(c.x0, 2), 'x1': round(c.x1, 2),
                      'y0': round(c.y0, 2), 'y1': round(c.y1, 2), 's': round(c.size, 2)})
    res[i] = chars
json.dump(res, open(out, 'w'), ensure_ascii=False)
