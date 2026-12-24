# -*- coding: utf-8 -*-
"""Atıf, tablo, şekil ve ek tablo numaraları. Numaralar belgedeki ilk geçiş sırasına göre verilir.
Makale (olustur.py) ve ek tablo dosyası (ek_tablolar.py) aynı numaraları bu modülden alır."""
import re
from icerik_giris import GIRIS
from icerik_yontem import YONTEM
from icerik_sonuc import SONUC
from icerik_ek import EK
from tablolar import TUM
import kaynaklar as KY

BLOKLAR = GIRIS + YONTEM + SONUC

NUM = {}
def numara(k):
    if k not in KY.DOI: raise KeyError('DOI eşlemesi yok: ' + k)
    if k not in NUM: NUM[k] = len(NUM) + 1
    return NUM[k]
TABLO_NO = {}; SEKIL_NO = {}; EK_NO = {}
def _ek_gecis(metin):
    for k in re.findall(r'\{EK:(\w+)\}', str(metin)):
        if k not in EK_NO: EK_NO[k] = len(EK_NO) + 1
def _tablo_tara(anahtar):
    bas, sut, sat, notu = TUM[anahtar]()
    for hucre in [bas] + list(sut) + [x for r in sat for x in r] + [notu]:
        for k in re.findall(r'\{R:(\w+)\}', str(hucre)): numara(k)
        _ek_gecis(hucre)
def tara_blok(b):
    if b[0] == 'p':
        for (m, k, _, _) in b[1]:
            for kk in re.findall(r'\{R:(\w+)\}', m): numara(kk)
            if k: numara(k)
            _ek_gecis(m)
    elif b[0] in ('hip', 'madde', 'liste'):
        for m in (b[1] if isinstance(b[1], list) else [b[1]]): _ek_gecis(m)
    elif b[0] == 'table':
        TABLO_NO[b[1]] = len(TABLO_NO) + 1
        _tablo_tara(b[1])
    elif b[0] == 'fig':
        SEKIL_NO[b[1]] = len(SEKIL_NO) + 1; _ek_gecis(b[2])
for b in BLOKLAR: tara_blok(b)
# Ek tablolar metindeki ilk geçiş sırasıyla numaralanır ve o sırayla dizilir.
_ek_anahtar = [b[1] for b in EK if b[0] == 'table']
_eksik = [k for k in _ek_anahtar if k not in EK_NO]; _fazla = [k for k in EK_NO if k not in _ek_anahtar]
if _eksik or _fazla: raise RuntimeError(f'Ek tablo eşleşmesi bozuk. Metinde anılmayan: {_eksik}. Ek listesinde olmayan: {_fazla}')
EK = [('table', k) for k in sorted(_ek_anahtar, key=EK_NO.get)]
for b in EK: _tablo_tara(b[1])
if len(EK_NO) != len(_ek_anahtar): raise RuntimeError('Ek tablo notlarında ek listesinde olmayan tablo anılıyor')
_atifsiz = [k for k in KY.DOI if k not in NUM]
if _atifsiz: raise RuntimeError('Kaynak kaydı var, metinde atıf yok: ' + ', '.join(_atifsiz))


def cozumle(s):
    s = re.sub(r'\{R:(\w+)\}', lambda x: f'[{numara(x.group(1))}]', str(s))
    s = re.sub(r'\{T:(\w+)\}', lambda x: f'Tablo {TABLO_NO[x.group(1)]}', s)
    s = re.sub(r'\{EK:(\w+)\}', lambda x: f'Ek Tablo {EK_NO[x.group(1)]}', s)
    s = re.sub(r'\{S:(\w+)\}', lambda x: f'Şekil {SEKIL_NO[x.group(1)]}', s)
    return s
