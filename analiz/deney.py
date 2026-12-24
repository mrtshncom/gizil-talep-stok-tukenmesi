# -*- coding: utf-8 -*-
"""Kontrollü yeniden sansürleme, stok etiketi gürültüsü ve doğal veri deneyleri.
Kullanım: python3 -I deney.py <cikti_klasor> <senaryo> <katman>
senaryo: S_dusuk | S_orta | S_yuksek | S_ortaZ | N_FN05 ... | N_FP20 | D_CR1 ... D_CR5
katman: 0-3 (dört yuvarlanan başlangıç noktası)
Ortam değişkenleri: LTR (eğitim penceresi, varsayılan 112), PATIKA (ek rastgele patika, varsayılan 0),
SURE (süre havuzu: kapali | km), MAXITER (yineleme sınırı), SIKI (1 verilirse sıkı referans gün tanımı),
ACIK (1 verilirse mağazanın hiç satış yapmadığı günler referans gün sayılmaz).

Tasarım ilkesi: eğitim kümesi, ortak parametreler ve tahminler yalnız başlangıç noktasında bilinen bilgiyle kurulur.
Seri seçimi eğitim penceresine dayanır, test penceresinin ortak değişkenleri son bilinen fiyat durumuyla üretilir,
tahmin 28 günün ve yedi günlük haftaların tamamı için yapılır. Test penceresinin stok durumu yalnız ölçütün hangi
gözlemlerde hesaplanacağını belirler."""
import sys, os, json, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modeller as Mo
import benzetim as Bz
from scipy.stats import poisson as _pois

out, sen, kat = sys.argv[1], sys.argv[2], int(sys.argv[3])
ORIG = [214, 242, 270, 298]; H = 28; LTR = int(os.environ.get('LTR', 112)); CRS = [0.5, 0.75, 0.9, 0.95]
KAPPA = {'S_dusuk': 0.25, 'S_orta': 1.0, 'S_yuksek': 2.0}
TOHUM = 20260427
PATIKA = int(os.environ.get('PATIKA', 0)); SURE = os.environ.get('SURE', 'kapali')
_MI = os.environ.get('MAXITER'); SIKI = bool(os.environ.get('SIKI')); ACIK = bool(os.environ.get('ACIK'))
DAR = PATIKA > 0 or SURE != 'kapali' or bool(_MI) or SIKI or ACIK   # duyarlılık koşusu: dar model kümesi
SONEK = (('' if LTR == 112 else f'_L{LTR}') + (f'_p{PATIKA}' if PATIKA else '') + ('' if SURE == 'kapali' else f'_{SURE}')
         + (f'_i{_MI}' if _MI else '') + ('_siki' if SIKI else '') + ('_acik' if ACIK else ''))

z = np.load(os.path.join(out, 'panel.npz'))
A = z['A']; Yn = z['Y'].astype(np.float64); OH = z['OH'].astype(np.int32); IMP = z['IMP']; NEG = z['NEG']
P, T = A.shape
# Fiyat durumu: kayıtsız günde son bilinen durum taşınır, öncesinde kayıt yoksa tam fiyat (0) alınır.
ST = z['ST'].astype(np.int64)
_son = np.maximum.accumulate(np.where(ST >= 0, np.arange(T)[None, :], -1), axis=1)
STf = np.where(_son >= 0, np.take_along_axis(ST, np.maximum(_son, 0), 1), 0)
ser = pd.read_csv(os.path.join(out, 'seriler.csv'))
SID_all = pd.factorize(ser['Store'])[0]; CID_all = pd.factorize(ser['Product Subcategory'])[0]
DIV_all = pd.factorize(ser['Product Division'])[0]
dow = (np.arange(T) + pd.Timestamp('2025-06-01').dayofweek) % 7
ilk = A.argmax(1); yas = np.arange(T)[None, :] - ilk[:, None]
# ürün yaşı sınıfları: 0-13, 14-27, 28-55, 56-111, 112+ gün ve veri başında zaten mevcut seri (5)
YAS = np.digitize(yas, [14, 28, 56, 112]); YAS = np.where((ilk == 0)[:, None], 5, YAS)
KEY = (YAS * 35 + dow[None, :] * 5 + STf).astype(np.int64)
KNOWN = A & ~IMP & ~NEG & (OH > 0)       # pozitif gün sonu stoklu, açık kayıtlı günler: satış talebin vekili alınır
if SIKI:
    # sıkı tanım: önceki gün de pozitif stoklu ve açık kayıtlı, hesaplanan stok girişi sıfır, iadesiz gün
    _zh = np.load(os.path.join(out, 'panel_ham.npz')); _net = (_zh['G'] - _zh['R']).astype(np.int64)
    _onc = np.zeros_like(KNOWN); _onc[:, 1:] = KNOWN[:, :-1]
    _gir = np.zeros((P, T), np.int64); _gir[:, 1:] = OH[:, 1:].astype(np.int64) - OH[:, :-1] + _net[:, 1:]
    KNOWN = KNOWN & _onc & (_gir == 0) & (_zh['R'] == 0)
if ACIK:
    # mağazanın bütün ürünlerinde satışın sıfır olduğu günler (resmî tatil ya da kapalı gün) referans gün sayılmaz
    _ms = np.stack([Yn[SID_all == m].sum(0) for m in range(SID_all.max() + 1)])
    KNOWN = KNOWN & (_ms[SID_all] > 0)

t0 = ORIG[kat]; rng = np.random.default_rng(TOHUM + kat + 1000 * PATIKA)
tr = slice(max(0, t0 - LTR), t0); te = slice(t0, t0 + H)
bas = time.time(); ek_s = {}
DENEY = sen.startswith('S_') or sen.startswith('N_')
if DENEY:
    kap, acik = Bz.stoksuz_donemler(A, OH, t0)
    havuz = Bz.havuz_km(kap, acik) if SURE == 'km' else Bz.havuz_kapali(kap)
    Skap, kap_yok = Bz.kapasite(KNOWN, OH, ORIG[0])
    U = Bz.rastgele_akis(P, TOHUM + 1000 * PATIKA)
    Ys, Cs, olay = Bz.benzet(KNOWN, Yn, Skap, t0, KAPPA.get(sen, 1.0), havuz, U)
    ek_s.update(Bz.olay_ozeti(olay, KNOWN, tr.start, t0), havuz_n=int(len(kap)), havuz_acik=int(len(acik)),
                havuz_medyan=float(np.median(kap)), havuz_ort=float(np.mean(kap)))
    Cgercek = Cs.copy()
    if sen.startswith('N_'):
        tur, eta = sen[2:4], int(sen[4:]) / 100
        if tur == 'FN':
            m_ = Cs & KNOWN[:, :t0] & (rng.random(Cs.shape) < eta); Cs = Cs.copy(); Cs[m_] = False
        else:
            m_ = ~Cs & KNOWN[:, :t0] & (rng.random(Cs.shape) < eta); Cs = Cs.copy(); Cs[m_] = True
    Mall = KNOWN; Dtrue = Yn; Mtest = KNOWN
    Yobs = np.zeros((P, T)); Yobs[:, :t0] = Ys
    Cobs = np.zeros((P, T), bool); Cobs[:, :t0] = Cs
    Cg = np.zeros((P, T), bool); Cg[:, :t0] = Cgercek
else:
    cr = sen[2:]
    # CR5: SR3 bayrağı (yalnız açık kayıtlı sıfır stok sansürlü), örtük sıfır ve negatif stok günleri analizde kalır ve
    # sansürsüz sayılır. SR3'te bu günler analiz dışında bırakılır.
    Cobs = {'CR1': z['C1'], 'CR2': z['C2'], 'CR3': z['C3'], 'CR4': z['C1'], 'CR5': z['C3']}[cr]
    Mall = z['A3'] if cr == 'CR3' else (A & ~NEG if cr == 'CR4' else A)
    Yobs = Yn; Dtrue = Yn; Mtest = Mall

ntr = Mall[:, tr].sum(1); ytr = (Yobs * Mall)[:, tr].sum(1)
# Seçim yalnız başlangıç noktasında bilinen bilgiyle yapılır: eğitimde en az 28 geçerli gün ve en az 1 birim satış.
sel = (ntr >= 28) & (ytr >= 1)
idx = np.where(sel)[0]; n = len(idx)
Y = Yobs[idx, tr]; C = Cobs[idx, tr] & Mall[idx, tr]; M = Mall[idx, tr]; K = KEY[idx, tr]
SID = pd.factorize(SID_all[idx])[0]; CID = pd.factorize(CID_all[idx])[0]; DIV = DIV_all[idx]
Mte = Mtest[idx, te]; Kte_g = KEY[idx, te]
ST_son = STf[idx, t0 - 1]
Kte = (YAS[idx, te] * 35 + dow[te][None, :] * 5 + ST_son[:, None]).astype(np.int64)   # son bilinen fiyat durumuyla
Dgun = Dtrue[idx, te] * Mte; Dte = Dgun.sum(1); nte = Mte.sum(1)
TAM = nte == H; DEG = nte >= 1
tam_i = np.where(TAM)[0]; deg_i = np.where(DEG)[0]
Dtr_g = Dtrue[idx, tr] * M
HAF = np.broadcast_to(((np.arange(tr.start, tr.stop) - tr.start) // 7)[None, :], Y.shape).copy()
_cz = C & M
ek_s.update(sansurlu_gun=int(_cz.sum()), sansurlu_sifir_talep=int((_cz & (Dtrue[idx, tr] == 0)).sum()),
            sansurlu_sifir_satis=int((_cz & (Y == 0)).sum()), Dte_max=float(Dte.max()),
            fiyat_degisen_gun=int(((STf[idx, te] != ST_son[:, None]) & Mte).sum()), test_gecerli_gun=int(Mte.sum()),
            bos_hafta=int(sum((Mte[DEG][:, w * 7:(w + 1) * 7].sum(1) == 0).sum() for w in range(4))))
sonuc = dict(idx=idx, SID=SID, store=SID_all[idx], Dte=Dte, Dtr=Dtr_g.sum(1), Ytr=(Y * M).sum(1), ntr=M.sum(1),
             nte=nte, cens_rate=_cz.sum(1) / np.maximum(M.sum(1), 1),
             gizli=((Dtr_g - Y * M) * (M & ~C)).sum(1))      # bayraksız günlerde gizlenen kayıp (etiket hatası)
if DENEY:
    sonuc['kap'] = Skap[idx]; sonuc['kap_yok'] = kap_yok[idx]
    sonuc['sans_satisli'] = (_cz & (Y >= 1)).sum(1); sonuc['sans_gun'] = _cz.sum(1)
else:
    Ute = Mte & ~Cobs[idx, te]
    sonuc['Dte_unc'] = (Dtrue[idx, te] * Ute).sum(1); sonuc['nte_unc'] = Ute.sum(1)
haftalar = [slice(w * 7, (w + 1) * 7) for w in range(4)]
_sn = np.zeros_like(M); _sn[:, -28:] = M[:, -28:]
_ys = np.bincount(SID, weights=(Y * _sn).sum(1)); _ns = np.bincount(SID, weights=_sn.sum(1))
_ya = np.bincount(SID, weights=(Y * M).sum(1)); _na = np.bincount(SID, weights=M.sum(1))
with np.errstate(all='ignore'):
    _g = np.where((_ys > 0) & (_na > 0) & (_ns > 0), (_ys / np.maximum(_ns, 1)) / (_ya / np.maximum(_na, 1)), 1.0)
OLCEK = _g[SID]; sonuc['olcek'] = OLCEK
Dw = np.stack([Dgun[:, w].sum(1) for w in haftalar], 1); sonuc['Dw'] = Dw
nw = np.stack([Mte[:, w].sum(1) for w in haftalar], 1)
# seri özellikleri: başlangıç noktasında gözlenebilen eğitim satışından
pozn = ((Y > 0) & M).sum(1)
sonuc['ADI'] = M.sum(1) / np.maximum(pozn, 1)
with np.errstate(all='ignore'):
    yp = np.where((Y > 0) & M, Y, np.nan); mu_p = np.nanmean(yp, 1); sd_p = np.nanstd(yp, 1)
sonuc['CV2'] = np.nan_to_num((sd_p / mu_p) ** 2)

# ---------------------------------------------------------------- modeller
ana = (sen == 'S_orta' and LTR == 112 and not DAR)
ZONLY = sen == 'S_ortaZ'
modeller = {}
if DAR or ZONLY:
    basit = {'M0': Mo.m0(Y, C, M), 'M1': Mo.m1(Y, C, M)}
else:
    w2 = Mo.m2_secim(Y, C, M); sonuc['m2_w'] = w2
    lam5, a5 = Mo.m5_secim(Y, C, M); sonuc['m5_alfa'] = a5
    basit = {'M0': Mo.m0(Y, C, M), 'M1': Mo.m1(Y, C, M), 'M2': Mo.m2(Y, C, M, w2), 'M3': Mo.m3(Y, C, M),
             'M4': Mo.m4_km(Y, C, M), 'M5': lam5}
    sonuc['M3_sinir'] = int((basit['M3'] >= Mo.LG[-1] * 0.999).sum())
    if sen.startswith('S_'):
        ons = Mo.m3_onsel(Y, C, M); sonuc['M6_onsel'] = np.array(ons)
        basit['M6'] = Mo.m3(Y, C, M, onsel=ons); basit['M7'] = Mo.tsb(Y, C, M)
    if sen.startswith('N_'): basit.pop('M0')
for ad, lam in basit.items():
    modeller[ad] = dict(tip='poisson', lam=lam)

m8ler = {'M8': dict()}
if ana or sen.startswith('N_'):
    # Etiket hatası payları, eğitim penceresindeki günlerin %5'lik rastgele bir denetim örnekleminde (fiziksel sayım
    # benzeri) gerçek durumun gözlenmesiyle tahmin edilir. Denetim satış durumuna (satışsız, satışlı) ve bayrağa göre
    # tabakalıdır. a0, a1: bayraklı günde gerçekte sansürsüz olma payı. b0, b1: bayraksız günde gerçekte sansürlü olma payı.
    rd = np.random.default_rng(TOHUM + 100 + kat + 1000 * PATIKA); Cgt = Cg[idx, tr]
    def denetle(maske, hedef_sansurlu):
        ii, tt = np.where(maske)
        if len(ii) == 0: return 0.0, 0, 0.0
        ns = max(1, int(round(0.05 * len(ii)))); g = Cgt[ii, tt]
        x = g if hedef_sansurlu else ~g
        sec = rd.choice(len(ii), ns, replace=False); p_ = float(np.mean(x[sec]))
        tek = np.array([np.mean(x[rd.choice(len(ii), ns, replace=False)]) for _ in range(200)])   # denetim çekilişi yinelemeleri
        return p_, int(ns), float(tek.std())
    a0, n0, s0 = denetle(_cz & (Y == 0), False); a1, n1, s1 = denetle(_cz & (Y >= 1), False)
    b0, nb0, sb0 = denetle(M & ~C & (Y == 0), True); b1, nb1, sb1 = denetle(M & ~C & (Y >= 1), True)
    ek_s.update(a0=a0, a1=a1, b0=b0, b1=b1, denetim_n0=n0, denetim_n1=n1, denetim_nb0=nb0, denetim_nb1=nb1,
                a0_ss=s0, a1_ss=s1, b0_ss=sb0, b1_ss=sb1,
                a_hat=float((a0 * n0 + a1 * n1) / max(n0 + n1, 1)), denetim_n=int(n0 + n1))
    m8ler['M8R'] = dict(etiket=((a0, a1), 0.0))
if ana or sen.startswith('D_'):
    m8ler['M8D'] = dict(hafta=HAF)
if ZONLY:
    # sıfır şişkin sürüm bellek yükü nedeniyle ayrı koşuda çalıştırılır ve istatistik aşamasında ana senaryoya eklenir
    m8ler = {'M8': dict(), 'M8Z': dict(sifir_sisme=DIV)}
if (sen.startswith('S_') or sen.startswith('D_')) and not ZONLY:
    m8ler['M8S'] = dict(cens=False)
if sen.startswith('S_') and not ZONLY:
    m8ler['M8L'] = dict(sil=True)
if ana:
    m8ler.update({'M8H': dict(hiyerarsi=False), 'M8K': dict(hiyerarsi=False, kovaryat=False)})
if sen.startswith('S_') and not ZONLY:
    m8ler['TB'] = dict(cens=False, _gercek=True)
    if not DAR: m8ler['TK'] = dict(cens=False, _test=True)
for ad, kw in m8ler.items():
    gercek = kw.pop('_gercek', False); testk = kw.pop('_test', False)
    kopya = False
    if testk:
        fit = Mo.m8(Dgun, np.zeros_like(Mte), Mte, Kte_g, SID, CID, cens=False, secim=False)
    elif ad == 'M8R' and a0 == 0.0 and a1 == 0.0:
        # denetim hata bulmadığında etiket hatalı sürüm M8 ile aynı modeldir ve aynı çözüm paylaşılır
        fit = dict(modeller['M8']['fit']); fit['a'] = (0.0, 0.0); kopya = True
    elif ad in ('M8R', 'M8Z', 'M8D', 'M8S', 'M8L', 'TB'):
        # aynı parametre uzayındaki sürümler M8 çözümünden başlatılır
        f8 = modeller['M8']['fit']
        fit = Mo.m8(Dtr_g if gercek else Y, C, M, K, SID, CID, bas=(f8['beta'], np.log(f8['phi'])), **kw)
    else:
        fit = Mo.m8(Dtr_g if gercek else Y, C, M, K, SID, CID, **kw)
    modeller[ad] = dict(tip='m8', fit=fit, kw=kw, testk=testk)
    if ad == 'M8' and (ana or sen.startswith('N_')):
        prof = Mo.a_profili(Y, C, M, K, SID, CID, fit)
        sonuc['a_profil'] = np.array([prof[x] for x in sorted(prof)]); sonuc['a_aday'] = np.array(sorted(prof))
    tn = fit['tani']
    sonuc[f'{ad}_phi'] = fit['phi']; sonuc[f'{ad}_em_tur'] = fit['em_tur']; sonuc[f'{ad}_kopya'] = kopya
    for x in ('basari', 'gnorm', 'gnorm2', 'amac', 'ml', 'sinirda', 'sure', 'nfev', 'nparam'): sonuc[f'{ad}_{x}'] = tn[x]
    sonuc[f'{ad}_mesaj'] = tn['mesaj']
    if fit['pz'] is not None: sonuc[ad + '_pz'] = np.asarray(fit['pz'])
    print(ad, 'sure', round(tn['sure'], 1), 'phi', round(fit['phi'], 4), 'tur', fit['em_tur'], 'basari', tn['basari'],
          'gnorm', f"{tn['gnorm']:.3g}", 'a', fit['a'], 'kopya', kopya, flush=True)

# ---------------------------------------------------------------- tamamlama ve tahmin
ii_c, tt_c = np.where(_cz); y_c = Y[ii_c, tt_c].astype(float); D_c = Dtrue[idx, tr][ii_c, tt_c]
UGl = Mo.UG[None, :]


def sonsal_tamamla(fit, mu_c, q_c):
    """Sansürlü hücrelerde tamamlanan talep: koşullu beklenti seri çarpanının her ızgara noktasında hesaplanır ve
    sonsal ağırlıklarla toplanır. Etiket hatalı sürümde günün gerçekten sansürlü olma olasılığı da her ızgara
    noktasında güncellenir."""
    W = fit['W']; a = fit['a']; a0_, a1_ = (a, a) if np.ndim(a) == 0 else a
    eu = W @ Mo.UG; ed = np.empty(len(y_c))
    s0 = y_c == 0
    if a0_ > 0:
        j0 = np.where(s0)[0]
        for ch in Mo._parcalar(len(j0)):
            j = j0[ch]; m = UGl * mu_c[j][:, None]; w = 1 - a0_
            pi = w / (w + (1 - w) * np.exp(-m))
            ed[j] = (W[ii_c[j]] * pi * m).sum(1)
    else:
        ed[s0] = eu[ii_c[s0]] * mu_c[s0] * (1.0 if q_c is None else (1 - q_c[s0]))
    j1 = np.where(~s0)[0]
    for ch in Mo._parcalar(len(j1)):
        j = j1[ch]; m = UGl * mu_c[j][:, None]; yy = y_c[j][:, None]
        E = Mo.kosullu_beklenti(yy, m)
        if a1_ > 0:
            w = 1 - a1_; p1 = np.clip(Mo.gammainc(yy, m), 1e-300, 1); p0 = np.exp(Mo._logpmf(yy, m))
            pi = w * p1 / (w * p1 + (1 - w) * p0); E = pi * E + (1 - pi) * yy
        ed[j] = (W[ii_c[j]] * E).sum(1)
    return ed


def dagilim(f, rows, D, duzeyler, K0):
    """Uyarlanır destekli tahmin dağılımından ölçütler. Destek, toplam kütle 1 - 1e-10 düzeyine ulaşana kadar
    genişletildiği için kantil eşiğine her gözlemde erişilir ve skorun kuyruk terimleri hesaba girer."""
    m = len(rows); o = dict(crps=np.zeros(m), Fl=np.zeros(m), Fu=np.zeros(m), K=np.zeros(m), kutle=np.ones(m))
    for a in duzeyler: o[a] = np.zeros(m)
    if m == 0: return o
    for r, Pm in Mo.tam_dagilim(lambda rr, K_: f(rows[rr], K_), m, K0):
        cdf = np.cumsum(Pm, 1); Kk = Pm.shape[1] - 1; d = D[rows[r]]; ks = np.arange(Kk + 1)
        dd = np.minimum(d, Kk).astype(int)
        o['crps'][r] = ((cdf - (ks[None, :] >= d[:, None])) ** 2).sum(1) + np.maximum(d - Kk - 1, 0)
        for a in duzeyler: o[a][r] = (cdf < a).sum(1)
        o['Fu'][r] = np.where(d > Kk, 1.0, np.take_along_axis(cdf, dd[:, None], 1)[:, 0])
        o['Fl'][r] = np.where(d >= 1, np.take_along_axis(cdf, np.minimum(np.maximum(d - 1, 0), Kk).astype(int)[:, None], 1)[:, 0], 0.0)
        o['K'][r] = Kk; o['kutle'][r] = cdf[:, -1]
    return o


def bos(): return np.full(n, np.nan)

for ad, md in modeller.items():
    tb = time.time(); zipli = False
    if md['tip'] == 'poisson':
        lam = md['lam']
        mtr = lam * M.sum(1); te_i = lam * H; kte = lam * nte
        f_ay = lambda r, K_, lam=lam: Mo.poisson_pmf(lam[r] * H, K_)
        f_kay = lambda r, K_, lam=lam: Mo.poisson_pmf(lam[r] * nte[r], K_)
        f_h = lambda w, lam=lam: (lambda r, K_: Mo.poisson_pmf(lam[r] * 7, K_))
        f_hg = lambda w, lam=lam: (lambda r, K_: Mo.poisson_pmf(OLCEK[r] * lam[r] * 7, K_))
        f_hk = lambda w, lam=lam: (lambda r, K_: Mo.poisson_pmf(lam[r] * nw[r, w], K_))
        if not DENEY: mte_u = lam * sonuc['nte_unc']
        ed = y_c.copy() if ad in ('M0', 'M7') else Mo.kosullu_beklenti(y_c, lam[ii_c])
    else:
        fit = md['fit']; W = fit['W']; eu = W @ Mo.UG
        qz = None if fit['pz'] is None else fit['pz'][DIV]; zipli = qz is not None
        szs = 1.0 if qz is None else (1 - qz)[:, None]          # sıfır şişkin sürümde Poisson bileşeninin payı
        mu_tr = Mo.m8_mu(fit, K, M, SID, CID, hafta=HAF if fit['nh'] else None)
        mu_te = Mo.m8_mu(fit, Kte_g if md['testk'] else Kte, np.ones_like(Mte), SID, CID)   # 28 günün tamamı
        mtr = eu * (mu_tr * szs).sum(1); te_i = eu * (mu_te * szs).sum(1); kte = eu * (mu_te * szs * Mte).sum(1)
        tot = mu_te.sum(1); totk = (mu_te * Mte).sum(1)
        toth = [mu_te[:, w].sum(1) for w in haftalar]; tothk = [(mu_te * Mte)[:, w].sum(1) for w in haftalar]
        if zipli:
            f_ay = lambda r, K_: Mo.zip_karisim_pmf(W[r], mu_te[r], qz[r], K_)
            f_h = lambda w: (lambda r, K_: Mo.zip_karisim_pmf(W[r], mu_te[r][:, haftalar[w]], qz[r], K_))
        else:
            f_ay = lambda r, K_: Mo.karisim_pmf(W[r], tot[r], K_)
            f_kay = lambda r, K_: Mo.karisim_pmf(W[r], totk[r], K_)
            f_h = lambda w: (lambda r, K_: Mo.karisim_pmf(W[r], toth[w][r], K_))
            f_hg = lambda w: (lambda r, K_: Mo.karisim_pmf(W[r], OLCEK[r] * toth[w][r], K_))
            f_hk = lambda w: (lambda r, K_: Mo.karisim_pmf(W[r], tothk[w][r], K_))
        sonuc[ad + '_eu'] = eu
        if not DENEY: mte_u = eu * (mu_te * Ute).sum(1)
        if ad == 'M8S' or md['testk']:
            ed = y_c.copy()
        else:
            ed = sonsal_tamamla(fit, mu_tr[ii_c, tt_c], None if qz is None else qz[ii_c])
    ek = np.bincount(ii_c, weights=ed - y_c, minlength=n)
    sonuc[ad + '_imp'] = sonuc['Ytr'] + ek
    sonuc[ad + '_impabs'] = np.abs(sonuc[ad + '_imp'] - sonuc['Dtr'])
    # gün düzeyi mutlak hata: bayraklı günlerdeki fark ile bayraksız günlerde gizlenen kayıp birlikte
    sonuc[ad + '_gunabs'] = np.bincount(ii_c, weights=np.abs(ed - D_c), minlength=n) + sonuc['gizli']
    med = _pois.ppf(0.5, np.maximum(ek, 1e-12)); med = np.where(ek <= 1e-12, 0, med)
    sonuc[ad + '_impmed'] = sonuc['Ytr'] + med; sonuc[ad + '_impmedabs'] = np.abs(sonuc[ad + '_impmed'] - sonuc['Dtr'])
    sonuc[ad + '_tr'] = mtr; sonuc[ad + '_te'] = te_i; sonuc[ad + '_kte'] = kte
    if not DENEY:
        sonuc[ad + '_kayip'] = ek; sonuc[ad + '_te_unc'] = mte_u
        o = dagilim(f_kay, deg_i, Dte, (0.1, 0.9), 60)
        v = bos(); v[deg_i] = o['crps']; sonuc[ad + '_kcrps'] = v
        continue
    # ileriye dönük tahmin dağılımı: 28 günün tamamı gözlenen gözlemlerde ölçülür
    o = dagilim(f_ay, tam_i, Dte, (0.1, 0.9), 30 if zipli else 60)
    D = Dte[tam_i]
    for ky, val in (('crps', o['crps']), ('pin90', np.where(D >= o[0.9], 0.9 * (D - o[0.9]), 0.1 * (o[0.9] - D))),
                    ('cov80', ((D >= o[0.1]) & (D <= o[0.9])).astype(float)), ('wid80', o[0.9] - o[0.1]),
                    ('pitl', o['Fl']), ('pitu', o['Fu']), ('q90', o[0.9]), ('destek', o['K'])):
        v = bos(); v[tam_i] = val; sonuc[f'{ad}_{ky}'] = v
    sonuc[f'{ad}_kuyruk'] = float(1 - o['kutle'].min()) if len(tam_i) else 0.0
    # karar katmanı: yedi günlük haftalar için hedef stok
    Sh = [dagilim(f_h(w), tam_i, Dw[:, w], CRS, 14) for w in range(4)]
    Shg = None if (zipli or md.get('testk')) else [dagilim(f_hg(w), tam_i, Dw[:, w], CRS, 14) for w in range(4)]
    for cr in CRS:
        p_ = cr / (1 - cr); c_ = int(round(cr * 100)); m_ = len(tam_i)
        cost = np.zeros(m_); stok = np.zeros(m_); sat = np.zeros(m_); costd = np.zeros(m_); I = np.zeros(m_); costg = np.zeros(m_)
        for w in range(4):
            S = Sh[w][cr]; d = Dw[tam_i, w]
            cost += np.maximum(S - d, 0) + p_ * np.maximum(d - S, 0); stok += S; sat += np.minimum(S, d)
            # devirli: hafta sonu kalan stok sonraki haftaya geçer, stok aşağı çekilemez
            poz = np.maximum(S, I); st_ = np.minimum(poz, d); I = poz - st_
            costd += I + p_ * (d - st_)
            Sg = S if Shg is None else Shg[w][cr]
            costg += np.maximum(Sg - d, 0) + p_ * np.maximum(d - Sg, 0)
        for ky, val in (('cost', cost), ('stok', stok), ('sat', sat), ('costd', costd), ('costg', costg)):
            v = bos(); v[tam_i] = val; sonuc[f'{ad}_{ky}{c_}'] = v
    # koşullu geriye dönük sürüm: tahmin ve hedef stok test penceresinin bilinen günleriyle ölçeklenir
    if not zipli:
        o = dagilim(f_kay, deg_i, Dte, (0.1, 0.9), 60); D = Dte[deg_i]
        for ky, val in (('kcrps', o['crps']), ('kpin90', np.where(D >= o[0.9], 0.9 * (D - o[0.9]), 0.1 * (o[0.9] - D))),
                        ('kcov80', ((D >= o[0.1]) & (D <= o[0.9])).astype(float))):
            v = bos(); v[deg_i] = val; sonuc[f'{ad}_{ky}'] = v
        Shk = [dagilim(f_hk(w), deg_i, Dw[:, w], (0.9,), 14) for w in range(4)]
        cost = np.zeros(len(deg_i)); stok = np.zeros(len(deg_i)); sat = np.zeros(len(deg_i))
        for w in range(4):
            S = Shk[w][0.9]; d = Dw[deg_i, w]
            cost += np.maximum(S - d, 0) + 9.0 * np.maximum(d - S, 0); stok += S; sat += np.minimum(S, d)
        for ky, val in (('kcost90', cost), ('kstok90', stok), ('ksat90', sat)):
            v = bos(); v[deg_i] = val; sonuc[f'{ad}_{ky}'] = v
    print(ad, 'dagilim suresi', round(time.time() - tb, 1), flush=True)

# M3 arama aralığının üst sınırına duyarlılık (ana senaryo)
if ana:
    for ust in (1.0, 2.0, 5.0, 10.0):
        l3 = Mo.m3(Y, C, M, ust=ust); e3 = Mo.kosullu_beklenti(y_c, l3[ii_c])
        ek_s[f'M3_gy_ust{int(ust)}'] = float((e3 - y_c).sum() + sonuc['Ytr'].sum() - sonuc['Dtr'].sum()) / float(sonuc['Dtr'].sum())
        ek_s[f'M3_sinir_ust{int(ust)}'] = int((l3 >= ust * 0.999).sum())

sonuc.update(ek_s)
os.makedirs(os.path.join(out, 'deney'), exist_ok=True)
hedef = os.path.join(out, 'deney', f'{sen}_k{kat}{SONEK}.npz'); gecici = hedef + f'.{os.getpid()}.tmp.npz'
np.savez_compressed(gecici, **{k: np.asarray(v) for k, v in sonuc.items()})
os.replace(gecici, hedef)
gm = _cz.sum() / M.sum(); lost = 1 - (Y * M).sum() / max(Dtr_g.sum(), 1)
print(sen, kat, 'seri', n, 'tam', int(TAM.sum()), 'deg', int(DEG.sum()), 'sansur', round(float(gm), 4), 'kayip_pay', round(float(lost), 4),
      'sure', round(time.time() - bas, 1),
      {ad: (round(float((sonuc[ad + '_imp'].sum() - sonuc['Dtr'].sum()) / sonuc['Dtr'].sum()), 4),
            round(float(sonuc[ad + '_impabs'].sum() / sonuc['Dtr'].sum()), 4)) for ad in modeller}, flush=True)
