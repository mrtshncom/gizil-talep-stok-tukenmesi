# -*- coding: utf-8 -*-
"""Ek tabloları ayrı bir Word dosyası ve her tablo için bir CSV dosyası olarak yazar.
Tablo, şekil ve kaynak numaraları makaledeki numaralarla aynıdır.
Kullanım: python3 -I ek_tablolar.py <cikis_klasoru>"""
import sys, os, re, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docx
from docx.shared import Pt, Cm
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from icerik_oz_sabit import BASLIK_TR
from tablolar import TUM
import kaynaklar as KY
from numaralama import EK, EK_NO as ENO, numara, cozumle

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

def coz(s): return cozumle(s).replace('$', '')

d = docx.Document()
sec = d.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
for k in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(sec, k, Cm(1.8))
st = d.styles['Normal']; st.font.name = 'Cambria'; st.font.size = Pt(9)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Cambria')

def par(t, b=False, sz=9, sonra=4):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = b; r.font.size = Pt(sz)
    p.paragraph_format.space_after = Pt(sonra); return p

par('Ek Tablolar', b=True, sz=12)
par(BASLIK_TR, sz=10, sonra=10)
kullanilan = set()
for b in EK:
    bas, sut, sat, notu = TUM[b[1]]()
    no = ENO[b[1]]
    p = par(f'Ek Tablo {no}. ' + coz(bas), b=True, sz=9, sonra=2)
    t = d.add_table(rows=1 + len(sat), cols=len(sut)); t.style = 'Table Grid'
    for j, h in enumerate(sut):
        c = t.rows[0].cells[j]; c.text = ''; r = c.paragraphs[0].add_run(coz(h)); r.bold = True; r.font.size = Pt(8)
    for i, row in enumerate(sat):
        for j, h in enumerate(row):
            c = t.rows[i + 1].cells[j]; c.text = ''; r = c.paragraphs[0].add_run(coz(h)); r.font.size = Pt(8)
    if notu: par(coz(notu), sz=7.5, sonra=10)
    with open(os.path.join(OUT, f'ek_tablo_{no:02d}_{b[1]}.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh); cz = lambda x: coz(x).replace('\u2060', '')
        w.writerow([cz(x) for x in sut]); [w.writerow([cz(x) for x in r]) for r in sat]
    for r in sat:
        for h in r:
            for k in re.findall(r'\{R:(\w+)\}', str(h)): kullanilan.add(k)
    for k in re.findall(r'\{R:(\w+)\}', str(notu) + str(bas)): kullanilan.add(k)

if kullanilan:
    par('Ek tablolarda atıf yapılan kaynaklar', b=True, sz=9, sonra=2)
    for k in sorted(kullanilan, key=numara):
        parca, url = KY.apa(k)
        par(f'[{numara(k)}] ' + ''.join(m for m, _ in parca) + (url or ''), sz=8, sonra=2)

cp = d.core_properties
cp.author = ''; cp.last_modified_by = ''; cp.title = 'Ek Tablolar'; cp.comments = ''; cp.revision = 1
d.save(os.path.join(OUT, 'Ek_Tablolar.docx'))
print('ek tablo', len(EK))
