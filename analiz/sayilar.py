# -*- coding: utf-8 -*-
"""Metinde geçen bütün sayılar bu modül üzerinden analiz çıktılarından okunur. Ondalık ayıracı virgüldür."""
import json, os
CIKTI = os.environ.get('CIKTI', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cikti'))
V = json.load(open(os.path.join(CIKTI, 'veri_bilgi.json')))
DN = json.load(open(os.path.join(CIKTI, 'denetim.json')))
EK = json.load(open(os.path.join(CIKTI, 'ek_denetim.json')))
ST = json.load(open(os.path.join(CIKTI, 'sentetik_test.json')))
def _yukle(ad):
    y = os.path.join(CIKTI, ad)
    return json.load(open(y)) if os.path.exists(y) else {}
ES = _yukle('ek_sinama.json')          # ek sağlamlık sınamaları
FD = _yukle('fiyat_durumu.json')       # fiyat durumu ve satış türü karşılaştırması
YS = _yukle('yakinsama_sinama.json')   # gradyan ve yineleme sınırı sınaması
R = _yukle('sonuclar.json')            # deney sonuçları
B_ONYUKLEME = 1000

def n(x):
    """Tam sayı, binler basamağı boşlukla."""
    x = int(round(x))
    s = f'{abs(x):,}'.replace(',', '\u00a0')
    return ('−' if x < 0 else '') + s
def f(x, d=2):
    s = f'{x:.{d}f}'
    if float(s) == 0: s = f'{0:.{d}f}'                                  # eksi işaretli sıfır yazılmaz
    tam, _, kes = s.lstrip('-').partition('.')
    if len(tam) > 3: tam = f'{int(tam):,}'.replace(',', '\u00a0')       # binler basamağı bölünmez boşlukla
    return ('−' if s.startswith('-') else '') + tam + (',' + kes if kes else '')
def us(x, d=1):
    """Bilimsel gösterim: 4,7 × 10⁻⁴ biçiminde."""
    if x == 0: return '0'
    import math
    e = int(math.floor(math.log10(abs(x)))); m = x / 10 ** e
    if float(f'{m:.{d}f}') >= 10: m /= 10; e += 1
    ust = str(e).replace('-', '⁻').translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{m:.{d}f}'.replace('.', ',') + ' × 10' + ust
def yz(x, d=1, isaret=False):
    """Oranı yüzdeye çevirir: %12,3 biçiminde. Pozitif değer işaretsiz, negatif değer eksi işaretiyle yazılır."""
    v = x * 100
    s = f'{abs(v):.{d}f}'
    tam, _, kes = s.partition('.')
    if len(tam) > 3: tam = f'{int(tam):,}'.replace(',', '\u00a0')       # binler basamağı bölünmez boşlukla
    sv = tam + (',' + kes if kes else '')
    if v < 0 and float(s) != 0: return '−\u2060%' + sv                 # işaret ile yüzde arasında satır kırılmaz
    return '%' + sv
def p(x):
    return 'p < 0,001' if x < 0.001 else 'p = ' + f'{x:.3f}'.replace('.', ',')
def pb(x):
    """Önyükleme olasılık değeri. Alt sınır 2/(B+1) değeridir ve hiçbir tekrarın sıfırın karşı yanına düşmediğini belirtir."""
    if x <= 2 / (B_ONYUKLEME + 1) + 1e-12: return 'p < 0,002'
    return 'p = ' + f'{x:.3f}'.replace('.', ',')
def pt(x):
    """Tek yönlü önyükleme olasılık değeri. Alt sınır 1/(B+1) değeridir ve hiçbir tekrarın beklenen yönün dışına düşmediğini belirtir."""
    if x <= 1 / (B_ONYUKLEME + 1) + 1e-12: return 'p < 0,001'
    if x > 0.9995: return 'p > 0,999'
    return 'p = ' + f'{x:.3f}'.replace('.', ',')
def tarih(s):
    """YYYY-AA-GG biçimini GG.AA.YYYY biçimine çevirir."""
    return f'{s[8:10]}.{s[5:7]}.{s[:4]}'
