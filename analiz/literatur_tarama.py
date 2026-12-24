# -*- coding: utf-8 -*-
"""Literatür taramasının yeniden üretilebilir kaydı.
Crossref arayüzünde aşağıdaki sorgular çalıştırılır, her sorgu için toplam kayıt sayısı ve ilgi sırasına göre ilk N kayıt
saklanır. Çalışmada atıf yapılan kaynakların bu kayıtlarda bulunup bulunmadığı ayrıca işaretlenir.
Kullanım: python3 -I literatur_tarama.py <literatur_klasoru>             (sorguları çalıştırır)
          python3 -I literatur_tarama.py <literatur_klasoru> --guncelle  (saklanan kayıtlarla eşleşmeleri yeniden kurar)
İkinci kullanım ağ bağlantısı gerektirmez ve tarama tarihini değiştirmez: kaynakça değiştiğinde eşleşme listeleri saklanan
sorgu kayıtlarından yeniden hesaplanır."""
import sys, os, json, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaynaklar as KY
LIT = sys.argv[1]
N = 50
SORGULAR = [
    'censored demand estimation lost sales retail',
    'stockout demand estimation sales data',
    'inventory record inaccuracy demand estimation',
    'newsvendor censored demand',
    'intermittent demand forecasting retail',
    'zero-inflated count demand',
    'empirical Bayes demand pooling retail',
    'forecast accuracy inventory performance',
    'probabilistic forecast evaluation count data',
    'data quality information systems',
]
FILTRE = 'until-pub-date:2026-10-31'
YOL = os.path.join(LIT, 'tarama_kaydi.json')


def esle(kayit):
    """Atıf yapılan kaynakların sorgu kayıtlarıyla eşleşmesi ve benzersiz kayıt sayısı."""
    hedef = {v.lower(): k for k, v in KY.DOI.items()}
    bulunan = set(); tum = []
    for s in kayit['sorgular']:
        dois = [r['doi'].lower() for r in s['kayitlar']]; tum += dois
        s['atif_yapilan_eslesme'] = sorted(hedef[d] for d in dois if d in hedef); bulunan.update(s['atif_yapilan_eslesme'])
    kayit['benzersiz_kayit'] = len(set(tum)); kayit['toplam_kayit'] = len(tum)
    kayit['sorgularda_bulunan_atif'] = sorted(bulunan)
    kayit['sorgular_disi_atif'] = sorted(set(KY.DOI) - bulunan)
    return kayit


if '--guncelle' in sys.argv:
    kayit = json.load(open(YOL))
else:
    kayit = {'tarih': time.strftime('%Y-%m-%d'), 'arayuz': 'https://api.crossref.org/works', 'filtre': FILTRE, 'ilk_n': N, 'sorgular': []}
    for q in SORGULAR:
        u = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': q, 'rows': N, 'filter': FILTRE,
                                                                         'select': 'DOI,title,type,issued'})
        for deneme in range(4):
            try:
                m = json.load(urllib.request.urlopen(u, timeout=60))['message']; break
            except Exception as e:
                time.sleep(5 * (deneme + 1))
        else:
            raise RuntimeError('sorgu başarısız: ' + q)
        kayit['sorgular'].append(dict(sorgu=q, toplam=m['total-results'], incelenen=len(m['items']),
                                      tur={t: sum(1 for it in m['items'] if it.get('type') == t) for t in {it.get('type') for it in m['items']}},
                                      kayitlar=[dict(doi=it['DOI'], baslik=(it.get('title') or [''])[0]) for it in m['items']]))
        time.sleep(1)
kayit = esle(kayit)
json.dump(kayit, open(YOL, 'w'), ensure_ascii=False, indent=1)
for s in kayit['sorgular']: print(s['sorgu'], s['toplam'], s['incelenen'], s['atif_yapilan_eslesme'])
print('benzersiz kayıt', kayit['benzersiz_kayit'], 'sorgularda', len(kayit['sorgularda_bulunan_atif']), 'dışında', len(kayit['sorgular_disi_atif']))
