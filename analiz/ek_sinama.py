# -*- coding: utf-8 -*-
"""Ek sağlamlık sınamaları: test penceresindeki talep değişiminin takvim ve seçim bileşenleri, doğal stoksuz dönemlerin
sayımı, referans talep günlerinin sıkı tanımı, mağazanın satışsız günleri, fiyat durumunun taşındığı günler.
Kullanım: python3 -I ek_sinama.py <cikti_klasor>"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benzetim as Bz
out = sys.argv[1]
D = os.path.join(out, 'deney')
ORIG = [214, 242, 270, 298]; LTR = 112; H = 28
res = {}

z = np.load(os.path.join(out, 'panel.npz'))
A = z['A']; Yn = z['Y'].astype(float); OH = z['OH'].astype(np.int64); IMP = z['IMP']; NEG = z['NEG']
P, T = A.shape
KNOWN = A & ~IMP & ~NEG & (OH > 0)
YK = Yn * KNOWN

# 1) Test penceresindeki günlük talep değişimi. Takvim bileşeni, seçimden bağımsız evrende (eğitimde en az 28 bilinen
#    günü olan bütün seriler) bilinen gün başına talebin test ve eğitim pencereleri arasındaki değişimidir. Seçilen
#    kümedeki (eğitimde en az bir birim satış) değişim takvim ile seçim bileşenlerinin çarpımıdır.
rtm = []
for k, t0 in enumerate(ORIG):
    f = os.path.join(D, f'S_orta_k{k}.npz')
    if not os.path.exists(f): continue
    tr = slice(t0 - LTR, t0); te = slice(t0, t0 + H)
    ntr = KNOWN[:, tr].sum(1); nte = KNOWN[:, te].sum(1); ytr = YK[:, tr].sum(1); yte = YK[:, te].sum(1)
    ev = ntr >= 28
    takvim = yte[ev].sum() / nte[ev].sum() / (ytr[ev].sum() / ntr[ev].sum()) - 1
    d = np.load(f); idx = d['idx']
    sec = yte[idx].sum() / nte[idx].sum() / (ytr[idx].sum() / ntr[idx].sum()) - 1
    dis = ev.copy(); dis[idx] = False
    rtm.append(dict(baslangic=k, n_evren=int(ev.sum()), n_secilen=int(len(idx)), takvim=float(takvim), secilen=float(sec),
                    secim=float((1 + sec) / (1 + takvim) - 1),
                    secilmeyen_test_birim=float(yte[dis].sum()), secilen_test_birim=float(yte[idx].sum()),
                    tek_birim_payi=float((d['Ytr'] == 1).mean()),
                    egitim_gunluk=float(ytr[ev].sum() / ntr[ev].sum()), test_gunluk=float(yte[ev].sum() / nte[ev].sum())))
res['talep_degisimi'] = rtm

# 2) Doğal stoksuz dönemler (bütün dönem): kapanan dönemler ve serinin son kayıt gününde süren dönemler
kap, acik = Bz.stoksuz_donemler(A, OH, T)
res['stoksuz_donem'] = dict(kapanan=int(len(kap)), suren=int(len(acik)), suren_pay=float(len(acik) / (len(kap) + len(acik))),
                            kapanan_medyan=float(np.median(kap)), kapanan_ort=float(kap.mean()))

# 3) Referans talep günlerinin sıkı tanımı: önceki gün de pozitif stoklu ve açık kayıtlı, hesaplanan stok girişi sıfır,
#    iadesiz gün
zh = np.load(os.path.join(out, 'panel_ham.npz')); net = (zh['G'] - zh['R']).astype(np.int64)
onc = np.zeros_like(KNOWN); onc[:, 1:] = KNOWN[:, :-1]
gir = np.zeros((P, T), np.int64); gir[:, 1:] = OH[:, 1:] - OH[:, :-1] + net[:, 1:]
SK = KNOWN & onc & (gir == 0) & (zh['R'] == 0)
res['siki_bilinen'] = dict(bilinen_gun=int(KNOWN.sum()), siki_gun=int(SK.sum()), gun_pay=float(SK.sum() / KNOWN.sum()),
                           bilinen_birim=float(YK.sum()), siki_birim=float((Yn * SK).sum()),
                           birim_pay=float((Yn * SK).sum() / YK.sum()),
                           girisli_gun=int((KNOWN & onc & (gir > 0)).sum()), iadeli_gun=int((KNOWN & (zh['R'] > 0)).sum()),
                           onceki_gun_yok=int((KNOWN & ~onc).sum()))

# 4) Mağazanın bütün ürünlerinde satışın sıfır olduğu günler (resmî tatil ya da kapalı gün) ve bu günlere düşen referans günler
import pandas as pd
ser = pd.read_csv(os.path.join(out, 'seriler.csv')); sid = pd.factorize(ser['Store'])[0]; nm = int(sid.max()) + 1
ms = np.stack([Yn[sid == m].sum(0) for m in range(nm)]); ma = np.stack([A[sid == m].sum(0) for m in range(nm)])
kapali = (ms == 0) & (ma > 0)
gun = kapali.sum(0); yogun = [int(t) for t in np.where(gun > nm / 2)[0]]
res['magaza_satissiz'] = dict(magaza_gun=int((ma > 0).sum()), satissiz=int(kapali.sum()), pay=float(kapali.sum() / (ma > 0).sum()),
                              yogun_gun=[str((pd.Timestamp('2025-06-01') + pd.Timedelta(days=t)).date()) for t in yogun],
                              yogun_gun_magaza=[int(gun[t]) for t in yogun], yogun_pay=float(gun[yogun].sum() / max(kapali.sum(), 1)),
                              referans_gun=int((KNOWN & kapali[sid]).sum()), referans_pay=float((KNOWN & kapali[sid]).sum() / KNOWN.sum()))

# 5) Fiyat durumunun önceki günden taşındığı günler: stok kaydı bulunmayan etkin günler
ST = z['ST']
res['fiyat_tasinan'] = dict(etkin=int((A & (ST < 0)).sum()), referans=int((KNOWN & (ST < 0)).sum()))
json.dump(res, open(os.path.join(out, 'ek_sinama.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
