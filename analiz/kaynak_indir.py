# -*- coding: utf-8 -*-
"""Atıf yapılan kaynakların künye kayıtlarını ve özet metinlerini indirir (ağ bağlantısı gerektirir).
Kullanım: python3 -I kaynak_indir.py [literatur_klasoru]

1) literatur/cr/: kaydı bulunmayan her DOI için Crossref kaydı, Crossref kaydı yoksa DataCite kaydı indirilir.
2) literatur/ozet/<doi>.txt: özet metni sırasıyla Crossref kaydından, .kaynak dosyasında adresi verilen RePEc ya da
   Springer sayfasından, OpenAlex kaydından ve Semantic Scholar kaydından alınır. Metnin alındığı yer .kaynak dosyasına yazılır.
   Özet metinleri yayıncı hakları nedeniyle depoya konmaz, kanit.py bu metinleri yerel klasörden okur.
3) literatur/dois.txt: atıf yapılan DOI listesi yeniden yazılır."""
import sys, os, re, json, time, html, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaynaklar as KY
LIT = sys.argv[1] if len(sys.argv) > 1 else KY.LIT
os.makedirs(os.path.join(LIT, 'cr'), exist_ok=True); os.makedirs(os.path.join(LIT, 'ozet'), exist_ok=True)


def al(u, deneme=4):
    for d in range(deneme):
        try:
            istek = urllib.request.Request(u, headers={'User-Agent': 'kaynak-indir/1.0', 'Accept': 'application/json, text/html'})
            return urllib.request.urlopen(istek, timeout=60).read().decode('utf-8', 'replace')
        except Exception as e:
            if getattr(e, 'code', None) == 404: return None
            time.sleep(4 * (d + 1))
    return None


def duz(s):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
    return re.sub(r'\s+', ' ', s).strip()


def kunye(doi):
    yol = os.path.join(LIT, 'cr', KY.dosya_adi(doi) + '.json')
    if os.path.exists(yol): return json.load(open(yol))
    t = al('https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/'))
    if t is None:
        t = al('https://api.datacite.org/dois/' + urllib.parse.quote(doi, safe='/'))
        if t is None: raise RuntimeError('kayıt bulunamadı: ' + doi)
        x = {'datacite': json.loads(t)}
    else:
        x = json.loads(t)
    json.dump(x, open(yol, 'w'), ensure_ascii=False)
    print('künye indirildi', doi); time.sleep(1)
    return x


def ozet(doi, x):
    taban = os.path.join(LIT, 'ozet', KY.dosya_adi(doi))
    if os.path.exists(taban + '.txt'): return
    eski = open(taban + '.kaynak').read().strip() if os.path.exists(taban + '.kaynak') else ''
    metin, yer = '', ''
    if 'datacite' in x:
        d = x['datacite']['data']['attributes'].get('descriptions') or []
        metin = duz(' '.join(q.get('description', '') for q in d)); yer = 'DataCite kaydındaki açıklama'
    elif x['message'].get('abstract'):
        metin = duz(x['message']['abstract']); yer = 'Crossref kaydındaki özet'
    if not metin and eski.startswith('https://ideas.repec.org/'):
        t = al(eski) or ''
        m = re.search(r'<div id="abstract-body"[^>]*>(.*?)</div>', t, re.S)
        if m: metin = duz(m.group(1)); yer = eski
    if not metin and eski.startswith('https://link.springer.com/'):
        t = al(eski) or ''
        m = re.search(r'id="Abs1-content"[^>]*>(.*?)</div>', t, re.S)
        if m: metin = duz(m.group(1)); yer = eski
    if not metin:
        t = al('https://api.openalex.org/works/https://doi.org/' + urllib.parse.quote(doi, safe='/') + '?select=id,abstract_inverted_index')
        if t:
            j = json.loads(t); inv = j.get('abstract_inverted_index')
            if inv:
                kon = sorted((p, w) for w, ps in inv.items() for p in ps)
                metin = ' '.join(w for _, w in kon); yer = f'OpenAlex özet kaydı ({j["id"]})'
    if not metin:
        t = al('https://api.semanticscholar.org/graph/v1/paper/DOI:' + urllib.parse.quote(doi, safe='/') + '?fields=abstract')
        if t and json.loads(t).get('abstract'):
            metin = duz(json.loads(t)['abstract']); yer = 'Semantic Scholar özet kaydı'
    if metin:
        open(taban + '.txt', 'w').write(metin + '\n'); open(taban + '.kaynak', 'w').write(yer + '\n')
        print('özet', doi, '|', yer)
    else:
        print('ÖZET YOK', doi)
    time.sleep(1)


for anahtar, doi in KY.DOI.items():
    ozet(doi, kunye(doi))
open(os.path.join(LIT, 'dois.txt'), 'w').write('\n'.join(sorted(KY.DOI.values(), key=str.lower)) + '\n')
print('tamam', len(KY.DOI))
