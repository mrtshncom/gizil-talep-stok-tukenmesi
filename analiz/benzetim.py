# -*- coding: utf-8 -*-
"""Kontrollü yeniden sansürleme benzetimi. deney.py ve ek_sinama.py aynı işlevleri kullanır.
Bütün girdiler başlangıç noktasında bilinen bilgiyle sınırlıdır: süre havuzu başlangıç noktasından önce kapanmış
stoksuz dönemlerden kurulur, benzetim başlangıç noktasında durur."""
import numpy as np

NE = 64   # seri başına saklanan rastgele sayı (tükenme olayı) sayısı


def stoksuz_donemler(A, OH, t0):
    """Başlangıç noktası t0 öncesinde gözlenen doğal stoksuz dönemler.
    Dönüş: (kapanan dönemlerin süreleri, t0 anında ya da serinin son kayıt gününde süren dönemlerin o ana kadarki süreleri).
    İkinci küme sağdan sansürlüdür: dönemin gerçek süresi gözlenen süreden kısa olamaz."""
    z0 = (A & (OH <= 0))[:, :t0]
    kap, acik = [], []
    for p in np.where(z0.any(1))[0]:
        a = z0[p]
        d = np.diff(np.r_[0, a.astype(np.int8), 0]); st = np.where(d == 1)[0]; en = np.where(d == -1)[0]
        ak = np.where(A[p, :t0])[0]; la = ak.max()
        for s, e in zip(st, en):
            # e: dönemden sonraki ilk gün. Dönem t0 öncesinde ve serinin son etkin gününden önce bittiyse kapanmıştır.
            if e < t0 and e - 1 < la: kap.append(e - s)
            else: acik.append(e - s)
    return np.array(kap, np.int64), np.array(acik, np.int64)


def havuz_kapali(kap, acik=None):
    """Kapanan dönemlerin görgül dağılımı (süren dönemler havuz dışında). Dönüş: sıralı süreler ve eşit ağırlıklı
    birikimli olasılıklar."""
    v = np.sort(kap); return v, np.arange(1, len(v) + 1) / len(v)


def havuz_km(kap, acik):
    """Süren dönemleri sağdan sansürlü sayan çarpım limit (Kaplan-Meier) dağılımı. Hayatta kalma eğrisi sıfıra
    inmezse kalan kütle gözlenen en uzun süreye verilir."""
    sure = np.r_[kap, acik]; olay = np.r_[np.ones(len(kap), bool), np.zeros(len(acik), bool)]
    t = np.unique(sure[olay]); S = 1.0; F = []
    for x in t:
        risk = (sure >= x).sum(); d = (olay & (sure == x)).sum()
        S *= 1 - d / risk; F.append(1 - S)
    F = np.array(F)
    if F[-1] < 1:
        ust = sure.max()
        if ust > t[-1]: t = np.r_[t, ust]; F = np.r_[F, 1.0]
        else: F[-1] = 1.0
    return t, F


def sure_cek(u, havuz):
    """Birikimli dağılımın tersiyle süre: F(v) >= u koşulunu sağlayan en küçük süre."""
    v, F = havuz
    return v[np.minimum(np.searchsorted(F, u, side='left'), len(v) - 1)]


def kapasite(KNOWN, OH, t_ilk):
    """Serinin stok kapasitesi: ilk başlangıç noktasından önceki pozitif stok kayıtlarının medyanı.
    Kayıt yoksa 1 birim. Dönüş: (kapasite, kapasitesi 1 alınan serilerin göstergesi)."""
    pos = np.where(KNOWN[:, :t_ilk], OH[:, :t_ilk], 0).astype(float); pos[pos <= 0] = np.nan
    yok = np.isnan(pos).all(1)
    with np.errstate(all='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            S = np.nanmedian(pos, axis=1)
    S = np.where(np.isnan(S), 1, np.maximum(1, np.round(S))).astype(np.int64)
    return S, yok


def rastgele_akis(P, tohum):
    """Seri ve olay sırasına bağlı rastgele sayılar: U[p, j], p serisinin j. tükenmesinin süresini belirler.
    Aynı tohumla bütün şiddet düzeyleri ve başlangıç noktaları aynı sayıları kullanır (ortak rastgele sayılar)."""
    return np.random.default_rng(tohum).random((P, NE))


def benzet(KNOWN, Yn, S, t0, kappa, havuz, U):
    """Bilinen talep günleri üzerinde stok benzetimi (0 .. t0-1 günleri).
    Dönüş: satış (P x t0), sansür bayrağı (P x t0), tükenme olayları listesi (seri, gün, dönüş günü)."""
    P = KNOWN.shape[0]
    Ys = np.zeros((P, t0)); Cs = np.zeros((P, t0), bool)
    stok = S.copy(); donus = np.full(P, -1); say = np.zeros(P, np.int64); olay = []
    for t in range(t0):
        geri = (donus >= 0) & (t >= donus)
        stok[geri] = S[geri]; donus[geri] = -1
        k = KNOWN[:, t]
        sat = np.where(k, np.minimum(Yn[:, t], stok), 0)
        Ys[:, t] = sat; stok = stok - sat.astype(np.int64)
        yeni = np.where(k & (stok == 0) & (donus < 0))[0]
        if len(yeni):
            lag = np.maximum(1, np.round(kappa * sure_cek(U[yeni, say[yeni] % NE], havuz))).astype(np.int64)
            donus[yeni] = t + lag; say[yeni] += 1
            olay.append(np.c_[yeni, np.full(len(yeni), t), t + lag])
        Cs[:, t] = k & (stok == 0)
    olay = np.concatenate(olay) if olay else np.zeros((0, 3), np.int64)
    return Ys, Cs, olay


def olay_ozeti(olay, KNOWN, bas, t0):
    """[bas, t0) aralığında başlayan tükenmelerin sınıflaması. Ertesi gün yenilenen olayda stoksuz geçen gün yoktur.
    Havuz dışında eriyen olayda stoksuz günlerin hiçbiri bilinen talep günü olmadığı için sansür süresi gözlenmez."""
    o = olay[(olay[:, 1] >= bas) & (olay[:, 1] < t0)]
    ertesi = o[:, 2] == o[:, 1] + 1
    eriyen = np.array([(e > t + 1) and not KNOWN[p, t + 1:min(e, t0)].any() for p, t, e in o], bool) if len(o) else np.zeros(0, bool)
    return dict(yapay_tukenme=int(len(o)), ertesi_gun_yenilenen=int(ertesi.sum()), havuz_disinda_eriyen=int(eriyen.sum()),
                etkili=int(len(o) - ertesi.sum() - eriyen.sum()))
