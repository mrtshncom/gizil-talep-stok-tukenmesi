# -*- coding: utf-8 -*-
"""Analitik gradyanın sayısal türevle karşılaştırılması ve yineleme sınırına duyarlılık.
Kullanım: python3 -I yakinsama_sinama.py <cikti_klasor>
1) Orta şiddet senaryosunun ilk başlangıç noktasından tohumla seçilen 600 serilik alt örnekte, M8 ailesinin her sürümü
   için altı rastgele yönde merkezi farkla yönlü türev hesaplanır ve analitik gradyanla karşılaştırılır.
2) Aynı alt örnekte M8 çözümü 200, 500 ve 2000 yineleme sınırıyla yinelenir.
Sonuç <cikti_klasor>/yakinsama_sinama.json dosyasına yazılır."""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modeller as Mo
import benzetim as Bz
out = sys.argv[1]; TOHUM = 20260427; t0 = 214; LTR = 112
z = np.load(os.path.join(out, 'panel.npz'))
A = z['A']; Yn = z['Y'].astype(np.float64); OH = z['OH'].astype(np.int32); IMP = z['IMP']; NEG = z['NEG']
P, T = A.shape
ST = z['ST'].astype(np.int64)
_son = np.maximum.accumulate(np.where(ST >= 0, np.arange(T)[None, :], -1), axis=1)
STf = np.where(_son >= 0, np.take_along_axis(ST, np.maximum(_son, 0), 1), 0)
ser = pd.read_csv(os.path.join(out, 'seriler.csv'))
dow = (np.arange(T) + pd.Timestamp('2025-06-01').dayofweek) % 7
ilk = A.argmax(1); yas = np.arange(T)[None, :] - ilk[:, None]
YAS = np.digitize(yas, [14, 28, 56, 112]); YAS = np.where((ilk == 0)[:, None], 5, YAS)
KEY = (YAS * 35 + dow[None, :] * 5 + STf).astype(np.int64)
KNOWN = A & ~IMP & ~NEG & (OH > 0)
kap, acik = Bz.stoksuz_donemler(A, OH, t0)
S, _ = Bz.kapasite(KNOWN, OH, t0)
Ys, Cs, _ = Bz.benzet(KNOWN, Yn, S, t0, 1.0, Bz.havuz_kapali(kap), Bz.rastgele_akis(P, TOHUM))
tr = slice(t0 - LTR, t0)
sel = np.where((KNOWN[:, tr].sum(1) >= 28) & ((Ys[:, tr] * KNOWN[:, tr]).sum(1) >= 1))[0]
idx = np.sort(np.random.default_rng(TOHUM).choice(sel, 600, replace=False))
Y = Ys[idx, tr]; M = KNOWN[idx, tr]; C = Cs[idx, tr] & M; K = KEY[idx, tr]
SID = pd.factorize(pd.factorize(ser['Store'])[0][idx])[0]; CID = pd.factorize(pd.factorize(ser['Product Subcategory'])[0][idx])[0]
DIV = pd.factorize(ser['Product Division'])[0][idx]
HAF = np.broadcast_to((np.arange(LTR) // 7)[None, :], Y.shape).copy()


def kur(hafta=None, zs=False, **kw):
    nh = 0 if hafta is None else int(hafta[M].max()) + 1
    g = Mo.gruplar(Y, C, M, K if hafta is None else K + Mo.NK * hafta, True, nk=Mo.NK * max(nh, 1))
    X, p = Mo.tasarim(g, SID, CID, hafta=nh); sb = Mo.referans(SID, CID, hafta=nh)
    zg = DIV[g['i']] if zs else None; nz = int(DIV.max()) + 1 if zs else 0
    mod = Mo.Model8(g, X, p, len(idx), zgrup=zg, nz=nz, sabit=sb, **kw)
    return mod, Mo._baslangic(g, p, nz, X, sabit=sb), sb


def yonlu(mod, th, sb, rs, h=1e-5):
    f0, g0 = mod.f(th); enb = 0.0
    for _ in range(6):
        d = rs.standard_normal(len(th)); d[sb] = 0.0; d /= np.linalg.norm(d)
        say = (mod.f(th + h * d)[0] - mod.f(th - h * d)[0]) / (2 * h)
        enb = max(enb, abs(say - g0 @ d) / max(1.0, abs(say)))
    return float(enb)


res = dict(alt_ornek=len(idx), yon_sayisi=6, adim=1e-5, gradyan={}, yineleme={})
for ad, kw in (('M8', {}), ('M8R', dict(a=(0.3, 0.1))), ('M8L', dict(sil=True)), ('M8D', dict(hafta=HAF)), ('M8Z', dict(zs=True))):
    mod, th, sb = kur(**kw); rs = np.random.default_rng(11)
    bas = yonlu(mod, th, sb, rs)
    r = mod.coz(th, 25)
    res['gradyan'][ad] = dict(baslangic=bas, yirmibes_adim_sonra=yonlu(mod, r.x, sb, rs))
    print(ad, res['gradyan'][ad], flush=True)
for mi in ((200, 500, 2000) if not os.environ.get('HIZLI') else ()):
    mod, th, sb = kur(); mod.coz(th, mi); tn = mod.tani
    res['yineleme'][str(mi)] = dict(tur=tn['tur'], basari=tn['basari'], ml=tn['ml'], phi=mod.son['phi'], gnorm=tn['gnorm'], sure=tn['sure'])
    print(mi, res['yineleme'][str(mi)], flush=True)
json.dump(res, open(os.path.join(out, 'yakinsama_sinama.json'), 'w'), indent=1, ensure_ascii=False)
