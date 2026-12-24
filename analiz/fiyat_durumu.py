# -*- coding: utf-8 -*-
"""Fiyat durumu ortak değişkeninin denetimi: stok dosyasındaki durum alanı ile satış dosyasındaki satış türünün
karşılaştırılması ve kayıtsız günlerde durumun taşınması.
Kullanım: python3 -I fiyat_durumu.py <ham_klasor> <cikti_klasor>"""
import sys, os, json
import numpy as np, pandas as pd
ham, out = sys.argv[1], sys.argv[2]
s = pd.read_csv(os.path.join(ham, 'retail_sales_ml_apl.csv'))
ser = pd.read_csv(os.path.join(out, 'seriler.csv'))
z = np.load(os.path.join(out, 'panel.npz')); A = z['A']; ST = z['ST'].astype(np.int64); IMP = z['IMP']
P, T = A.shape
s = s.merge(ser[['Store', 'Product No', 'pid']], on=['Store', 'Product No'])
s['t'] = (pd.to_datetime(s['Transaction Date']) - pd.Timestamp('2025-06-01')).dt.days
# kayıtsız günde son bilinen durum taşınır, öncesinde kayıt yoksa tam fiyat alınır (deney.py ile aynı kural)
son = np.maximum.accumulate(np.where(ST >= 0, np.arange(T)[None, :], -1), axis=1)
STf = np.where(son >= 0, np.take_along_axis(ST, np.maximum(son, 0), 1), 0)
ad = {0: 'tam_fiyat', 1: 'promosyon', 2: 'indirim_1', 3: 'indirim_2', 4: 'tasfiye'}
res = {}
poz = s[s['Qty Sold'] > 0]
for tur, anah in (('Promo', 'promosyon'), ('Markdown Tier 1', 'indirim_1'), ('Markdown Tier 2', 'indirim_2'), ('Clearance', 'tasfiye'), ('Full Price', 'tam_fiyat')):
    g = poz[poz['Sales Type'] == tur][['pid', 't']].drop_duplicates()
    g = g[A[g.pid.values, g.t.values]]
    kod = STf[g.pid.values, g.t.values]
    res['satis_turu_' + anah] = dict(seri_gun=int(len(g)), **{'stok_durumu_' + ad[k]: int((kod == k).sum()) for k in ad})
res['etkin_gun'] = int(A.sum())
res['etkin_gun_durum'] = {ad[k]: int((A & (STf == k)).sum()) for k in ad}
res['ortuk_sifir_gun'] = int(IMP.sum())
res['ortuk_sifir_tasinan_durum'] = {ad[k]: int((IMP & (STf == k)).sum()) for k in ad}
json.dump(res, open(os.path.join(out, 'fiyat_durumu.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
