# -*- coding: utf-8 -*-
"""Deney çıktılarının özetlenmesi: hata ölçütleri, ortak indeksli hiyerarşik eşleştirilmiş önyükleme, kesişim-birleşim
sınaması, Holm düzeltmesi, kıyas sapmasının sıralı bölüştürülmesi, karar katmanı, heterojenlik çözümlemesi,
yakınsama tanıları ve duyarlılık koşuları.
Kullanım: python3 -I istatistik.py <cikti_klasor>

Ölçüt kümeleri:
  eğitim penceresi ölçütleri (GY, GAMH) ve kıyas sapması (KS) eğitim evreninin bütün gözlemlerinde,
  ileriye dönük test ölçütleri test penceresinin 28 günü de bilinen gözlemlerde (TAM),
  koşullu geriye dönük ölçütler test penceresinde en az bir bilinen günü olan gözlemlerde (DEG) hesaplanır."""
import sys, os, json
import numpy as np, pandas as pd
import statsmodels.api as sm
out = sys.argv[1]; D = os.path.join(out, 'deney')
B = 1000; TOHUM = 20260427; H = 28
MODELLER = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M8R', 'M8Z', 'M8D', 'M8S', 'M8L', 'M8H', 'M8K', 'TB', 'TK']
HAVUZLU = ['M8', 'M8R', 'M8Z', 'M8D', 'M8S', 'M8L', 'M8H', 'M8K', 'TB', 'TK']
DOGRULAYICI = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7']      # H2 kıyas kümesi: havuzlama yapmayan modeller
KESIFSEL = ['M8S', 'M8L', 'M8H', 'M8K', 'M8Z', 'M8D']                # M8 sürümleriyle keşifsel karşılaştırmalar
CRS = [50, 75, 90, 95]
ser = pd.read_csv(os.path.join(out, 'seriler.csv'))
ALTKAT = pd.factorize(ser['Product Subcategory'])[0]


KOSU_KAYDI = {}
def yukle(sen, son=''):
    """Bir senaryonun başlangıç noktası dosyalarını birleştirir. Yineleme sınırı koşuları tek başlangıç noktasıyla,
    öteki bütün senaryolar dört başlangıç noktasının tamamıyla yüklenir. Eksik ya da sonlu olmayan değer taşıyan dosya hatadır."""
    beklenen = [0] if son.startswith('_i') else [0, 1, 2, 3]
    var = [k for k in beklenen if os.path.exists(os.path.join(D, f'{sen}_k{k}{son}.npz'))]
    if not var: return None
    if var != beklenen: raise RuntimeError(f'{sen}{son}: eksik başlangıç noktası dosyası, bulunan {var}, beklenen {beklenen}')
    parts = []
    for k in beklenen:
        f = os.path.join(D, f'{sen}_k{k}{son}.npz')
        p = dict(np.load(f))
        if len(np.unique(p['idx'])) != len(p['idx']) or np.any(np.diff(p['idx']) <= 0): raise RuntimeError(f'{f}: seri sırası bozuk')
        for x in p:
            if p[x].dtype.kind == 'f' and (x in ('Dtr', 'Dte', 'Ytr') or x.endswith(('_tr', '_te', '_imp'))) and not np.all(np.isfinite(p[x])): raise RuntimeError(f'{f}: {x} sonlu olmayan değer taşıyor')
        KOSU_KAYDI[os.path.basename(f)] = dict(seri=int(len(p['idx'])), boyut=os.path.getsize(f), degisme=int(os.path.getmtime(f)))
        if sen == 'S_orta' and not son and os.path.exists(os.path.join(D, f'S_ortaZ_k{k}.npz')):
            zr = dict(np.load(os.path.join(D, f'S_ortaZ_k{k}.npz')))
            if np.array_equal(zr['idx'], p['idx']):
                for x in zr:
                    if x.startswith('M8Z'): p[x] = zr[x]
        if sen.startswith('N_'):
            ref = dict(np.load(os.path.join(D, f'S_orta_k{k}.npz')))
            if np.array_equal(ref['idx'], p['idx']):
                for x in ref:
                    if x.startswith(('TB_', 'TK_')) and x not in p: p[x] = ref[x]
        parts.append((k, p))
    if not parts: return None
    n0 = len(parts[0][1]['idx'])
    keys = [x for x in parts[0][1] if parts[0][1][x].ndim >= 1 and len(parts[0][1][x]) == n0 and all(x in p for _, p in parts)]
    r = {x: np.concatenate([p[x] for _, p in parts]) for x in keys}
    r['kat'] = np.concatenate([np.full(len(p['idx']), k) for k, p in parts])
    r['skaler'] = {k: {x: p[x].item() for x in p if p[x].ndim == 0} for k, p in parts}
    r['vektor'] = {k: {x: p[x].tolist() for x in p if p[x].ndim == 1 and len(p[x]) != len(p['idx'])} for k, p in parts}
    r['katlar'] = [k for k, _ in parts]
    r['tam'] = r['nte'] == H; r['deg'] = r['nte'] >= 1
    r['TB0_te'] = r['Dtr'] / np.maximum(r['ntr'], 1) * H      # havuzsuz tam bilgili kıyas: serinin gerçek eğitim ortalaması x 28
    return r


def agirliklar(r, rng):
    """Ortak önyükleme ağırlıkları (B x n). Önce mağazalar, sonra seçilen her mağaza içinde seriler yerine koymalı
    çekilir. Bir serinin bütün başlangıç noktalarındaki gözlemleri birlikte taşınır. Bütün karşılaştırmalarda aynı
    ağırlık matrisi kullanılır."""
    st = r['store']; sid = r['idx']
    useri, inv = np.unique(sid, return_inverse=True)
    smag = np.zeros(len(useri), st.dtype); smag[inv] = st
    mags = np.unique(smag); mser = {m: np.where(smag == m)[0] for m in mags}
    W = np.zeros((B, len(useri)), np.float32)
    for b in range(B):
        for m in rng.choice(mags, len(mags)):
            s = mser[m]; np.add.at(W[b], rng.choice(s, len(s)), 1)
    return W[:, inv]


def oran(W, pay, payda):
    return (W @ pay) / (W @ payda)


def gerekli(r, m):
    return all(f'{m}_{x}' in r for x in ('imp', 'te'))


def _o(pay, payda):
    return float(pay / payda) if payda > 0 else None


def olcutler(r, m, s=None):
    s = np.ones(len(r['idx']), bool) if s is None else s
    tam = s & r['tam']; deg = s & r['deg']
    Dtr = r['Dtr'][s].sum(); Dt = r['Dte'][tam].sum(); Dd = r['Dte'][deg].sum()
    te = r[m + '_te']
    o = dict(n=int(s.sum()), n_tam=int(tam.sum()), n_deg=int(deg.sum()),
             gk_yanlilik=_o(r[m + '_imp'][s].sum() - Dtr, Dtr), gk_wape=_o(r[m + '_impabs'][s].sum(), Dtr),
             gk_wape_medyan=_o(r[m + '_impmedabs'][s].sum(), Dtr), gk_gun_wape=_o(r[m + '_gunabs'][s].sum(), Dtr),
             duzey_yanlilik=_o(r[m + '_tr'][s].sum() - Dtr, Dtr),
             ks_TB0=_o(np.abs(te[s] - r['TB0_te'][s]).sum(), r['TB0_te'][s].sum()),
             t_yanlilik=_o(te[tam].sum() - Dt, Dt), t_wape=_o(np.abs(te[tam] - r['Dte'][tam]).sum(), Dt))
    if 'TB_te' in r:
        o['kiyas_sapma'] = _o(np.abs(te[s] - r['TB_te'][s]).sum(), r['TB_te'][s].sum())
        o['kiyas_yon'] = _o(te[s].sum() - r['TB_te'][s].sum(), r['TB_te'][s].sum())
    if m + '_crps' in r and tam.any():
        o.update(crps=float(r[m + '_crps'][tam].mean()), kapsama80=float(r[m + '_cov80'][tam].mean()),
                 genislik80=float(r[m + '_wid80'][tam].mean()), pinball90=float(r[m + '_pin90'][tam].mean()),
                 destek_enb=float(r[m + '_destek'][tam].max()))
        for cr in CRS:
            c = r[f'{m}_cost{cr}'][tam].sum()
            o[f'maliyet{cr}'] = _o(c, Dt); o[f'maliyetd{cr}'] = _o(r[f'{m}_costd{cr}'][tam].sum(), Dt)
            o[f'karsilama{cr}'] = _o(r[f'{m}_sat{cr}'][tam].sum(), Dt); o[f'stok{cr}'] = _o(r[f'{m}_stok{cr}'][tam].sum(), Dt)
            o[f'sifir_hedef{cr}'] = float((r[f'{m}_stok{cr}'][tam] == 0).mean())
            for ref in ('TB', 'TK'):
                if f'{ref}_cost{cr}' in r:
                    cr_ = r[f'{ref}_cost{cr}'][tam].sum()
                    o[f'pisman_{ref}{cr}'] = _o(c - cr_, Dt)
                    o[f'pismand_{ref}{cr}'] = _o(r[f'{m}_costd{cr}'][tam].sum() - r[f'{ref}_costd{cr}'][tam].sum(), Dt)
                    # ölçekli düzen: modelin ölçeklenen hedef stokunun maliyeti, ölçeklenmeyen kıyas maliyetine göre
                    o[f'pismang_{ref}{cr}'] = None if m in ('M8Z', 'TK') else _o(r[f'{m}_costg{cr}'][tam].sum() - cr_, Dt)
    if m + '_kcrps' in r and deg.any():
        kte = r[m + '_kte']
        o.update(k_yanlilik=_o(kte[deg].sum() - Dd, Dd), k_wape=_o(np.abs(kte[deg] - r['Dte'][deg]).sum(), Dd),
                 kcrps=float(r[m + '_kcrps'][deg].mean()))
        if m + '_kcost90' in r:
            o.update(kkapsama80=float(r[m + '_kcov80'][deg].mean()), kmaliyet90=_o(r[m + '_kcost90'][deg].sum(), Dd),
                     kkarsilama90=_o(r[m + '_ksat90'][deg].sum(), Dd))
            if 'TK_kcost90' in r: o['kpisman_TK90'] = _o(r[m + '_kcost90'][deg].sum() - r['TK_kcost90'][deg].sum(), Dd)
            # aynı koşullu değerlendirme, test penceresinde en az yedi referans günü bulunan gözlemlerde
            yedi = s & (r['nte'] >= 7); Dy = r['Dte'][yedi].sum()
            o.update(n_yedi=int(yedi.sum()), k7_wape=_o(np.abs(kte[yedi] - r['Dte'][yedi]).sum(), Dy),
                     k7maliyet90=_o(r[m + '_kcost90'][yedi].sum(), Dy), k7karsilama90=_o(r[m + '_ksat90'][yedi].sum(), Dy))
    return o


def bo_vektor(r, m, olcut):
    """Önyüklenen her ölçüt bir (pay, payda) çiftidir. Alt kümede tanımlı ölçütlerde küme dışı gözlemlerin katkısı sıfırdır."""
    tam = r['tam'].astype(float); deg = r['deg'].astype(float); z = lambda x: np.nan_to_num(x)
    if olcut == 'gk_wape': return r[m + '_impabs'], r['Dtr']
    if olcut == 'gk_wape_medyan': return r[m + '_impmedabs'], r['Dtr']
    if olcut == 'gk_gun_wape': return r[m + '_gunabs'], r['Dtr']
    if olcut == 'gk_yanlilik': return r[m + '_imp'] - r['Dtr'], r['Dtr']
    if olcut == 'kiyas_sapma': return np.abs(r[m + '_te'] - r['TB_te']), r['TB_te']
    if olcut == 'ks_TB0': return np.abs(r[m + '_te'] - r['TB0_te']), r['TB0_te']
    if olcut == 't_wape': return np.abs(r[m + '_te'] - r['Dte']) * tam, r['Dte'] * tam
    if olcut == 't_yanlilik': return (r[m + '_te'] - r['Dte']) * tam, r['Dte'] * tam
    if olcut == 'crps': return z(r[m + '_crps']) * tam, tam
    if olcut == 'maliyet90': return z(r[m + '_cost90']) * tam, r['Dte'] * tam
    if olcut == 'maliyetd90': return z(r[m + '_costd90']) * tam, r['Dte'] * tam
    if olcut == 'k_wape': return np.abs(r[m + '_kte'] - r['Dte']) * deg, r['Dte'] * deg
    if olcut == 'kmaliyet90': return z(r[m + '_kcost90']) * deg, r['Dte'] * deg
    raise KeyError(olcut)


def var_mi(r, m, olcut):
    try:
        bo_vektor(r, m, olcut); return True
    except KeyError:
        return False


def boot_tek(r, W, m, olcut):
    a, b = bo_vektor(r, m, olcut); v = a.sum() / b.sum(); bs = oran(W, a, b)
    return dict(deger=float(v), alt=float(np.percentile(bs, 2.5)), ust=float(np.percentile(bs, 97.5)))


def boot_fark(r, W, a, b, olcut, mutlak=False):
    """Eşleştirilmiş fark (a - b), %95 yüzdelik aralığı ve iki yönlü önyükleme olasılık değeri min{1, 2(k + 1)/(B + 1)}.
    k: farkın sıfırın karşı yanında kaldığı (sıfıra eşit olanlar iki yana da sayılır) önyükleme tekrarı sayısı.
    Yönlü hipotezler için tek yönlü değerler de verilir: p_alt 'fark negatiftir' beklentisinin, p_ust 'fark pozitiftir'
    beklentisinin olasılık değeridir ve (beklenen yönün dışında kalan tekrar sayısı + 1)/(B + 1) ile hesaplanır."""
    pa, qa = bo_vektor(r, a, olcut); pb, qb = bo_vektor(r, b, olcut)
    f = (lambda x: np.abs(x)) if mutlak else (lambda x: x)
    base = f(pa.sum() / qa.sum()) - f(pb.sum() / qb.sum())
    bs = f(oran(W, pa, qa)) - f(oran(W, pb, qb))
    k = min((bs <= 0).sum(), (bs >= 0).sum())
    p = min(1.0, 2 * (k + 1) / (B + 1))
    return dict(fark=float(base), alt=float(np.percentile(bs, 2.5)), ust=float(np.percentile(bs, 97.5)), p=float(p),
                p_alt=float(((bs >= 0).sum() + 1) / (B + 1)), p_ust=float(((bs <= 0).sum() + 1) / (B + 1)))


def holm(ps):
    ps = np.asarray(ps); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for k, i in enumerate(o):
        run = max(run, (m - k) * ps[i]); adj[i] = min(1, run)
    return adj


OLCUT_KARS = ['gk_yanlilik', 'gk_wape', 'gk_wape_medyan', 'kiyas_sapma', 'ks_TB0', 't_wape', 'crps', 'maliyet90']


def karsilastir(r, W, hedef, olcut_listesi=OLCUT_KARS):
    """Hedef modelin eşleştirilmiş karşılaştırmaları. Doğrulayıcı aile (H2 kıyas kümesi) kesişim-birleşim sınamasıyla
    değerlendirildiği için ham olasılık değerleriyle, keşifsel aile ölçüt içinde Holm düzeltmesiyle verilir."""
    kars = {}
    for ad in olcut_listesi:
        mutlak = ad == 'gk_yanlilik'; rows = {}
        for b in DOGRULAYICI + KESIFSEL:
            if not (gerekli(r, b) and var_mi(r, b, ad) and var_mi(r, hedef, ad)): continue
            rows[b] = boot_fark(r, W, hedef, b, ad, mutlak=mutlak); rows[b]['aile'] = 'dogrulayici' if b in DOGRULAYICI else 'kesifsel'
        ks = [b for b in rows if rows[b]['aile'] == 'kesifsel']
        for b, a in zip(ks, holm([rows[b]['p'] for b in ks]) if ks else []): rows[b]['p_holm'] = float(a)
        ds = [b for b in rows if rows[b]['aile'] == 'dogrulayici']
        for b, a in zip(ds, holm([rows[b]['p'] for b in ds]) if ds else []): rows[b]['p_holm'] = float(a)
        kars[ad + ('_mutlak' if mutlak else '')] = rows
    return kars


def kesisim_birlesim(rows, rakipler):
    """Bileşik hipotez 'hedef model bütün rakiplerden iyidir' için kesişim-birleşim sınaması: her tekil sınama alfa
    düzeyinde reddedildiğinde bileşik sıfır hipotezi aynı düzeyde reddedilir ve çoklu karşılaştırma düzeltmesi gerekmez.
    Hipotez yönlü olduğu için tekil sınamalar tek yönlüdür (beklenti: fark negatif). Bileşik olasılık değeri tekil tek
    yönlü değerlerin en büyüğüdür. En zayıf karşılaştırma bu değeri veren farktır, eşitlikte sıfıra en yakın (en büyük) fark alınır."""
    x = {b: rows[b] for b in rakipler if b in rows}
    if not x: return None
    zayif = max(x, key=lambda b: (x[b]['p_alt'], x[b]['fark']))
    p_enb = float(x[zayif]['p_alt'])
    return dict(p_enb=p_enb, hepsi_lehte=bool(all(v['fark'] < 0 for v in x.values())),
                en_zayif=zayif, en_zayif_fark=x[zayif]['fark'], en_zayif_p=p_enb, en_zayif_p_iki=x[zayif]['p'],
                dogrulandi=bool(p_enb < 0.05 and all(v['fark'] < 0 for v in x.values())))


def pit_histogram(r, m, J=10):
    """Kesikli dağılımlar için rastgele sayı gerektirmeyen PIT histogramı: gözlem başına koşullu birikimli dağılım
    F(u) = 0 (u <= F(y-1)), (u - F(y-1)) / (F(y) - F(y-1)), 1 (u >= F(y)) biçiminde tanımlanır ve gözlemler üzerinden
    ortalaması alınır. Dilim yüksekliği ortalama fonksiyonun dilim uçlarındaki farkıdır."""
    t = r['tam']; lo = r[m + '_pitl'][t]; hi = r[m + '_pitu'][t]
    u = np.arange(J + 1) / J
    Fb = np.array([np.clip((x - lo) / np.maximum(hi - lo, 1e-300), 0, 1).mean() for x in u])
    return np.diff(Fb).tolist()


def regresyon(y, X, kume, adlar, iki_yon=None):
    Xc = sm.add_constant(X)
    fit = sm.OLS(y, Xc).fit(cov_type='cluster', cov_kwds={'groups': kume}, use_t=True)
    o = dict(ad=['sabit'] + adlar, katsayi=fit.params.tolist(), se=fit.bse.tolist(), p=fit.pvalues.tolist(), n=int(fit.nobs),
             r2=float(fit.rsquared), sd=int(len(np.unique(kume)) - 1), y_ort=float(y.mean()))
    if iki_yon is not None:
        f2 = sm.OLS(y, Xc).fit(cov_type='cluster', cov_kwds={'groups': np.column_stack([kume, iki_yon])}, use_t=True)
        o['se_iki_yon'] = f2.bse.tolist(); o['p_iki_yon'] = f2.pvalues.tolist()
    return o


def olcek_ozeti(r, k):
    """Ölçekli düzenin mağaza çarpanı: son 28 günün satış düzeyinin eğitim penceresi düzeyine oranı."""
    s = r['kat'] == k
    _, ilk = np.unique(r['store'][s], return_index=True)
    g = r['olcek'][s][ilk]
    return dict(n=int(len(g)), ort=float(g.mean()), enk=float(g.min()), enb=float(g.max()))


def tani_tablosu(r):
    """En iyileme tanıları: yineleme sayısı, başarı bayrağı, izdüşümlü gradyanın en büyük mutlak bileşeni, sınırdaki
    parametre sayısı, süre ve dağılım parametresi."""
    t = {}
    for m in HAVUZLU:
        if not all(f'{m}_gnorm' in r['skaler'][k] for k in r['katlar']): continue
        t[m] = {int(k): {x: r['skaler'][k].get(f'{m}_{x}') for x in ('em_tur', 'basari', 'gnorm', 'gnorm2', 'sinirda', 'sure', 'phi',
                                                                    'mesaj', 'kopya', 'nfev', 'ml', 'amac', 'nparam')}
                for k in r['katlar']}
    return t


def ozet(r, ms):
    return dict(n_gozlem=int(len(r['idx'])), n_seri=int(len(np.unique(r['idx']))), n_tam=int(r['tam'].sum()), n_deg=int(r['deg'].sum()),
                sansur_orani=float(np.average(r['cens_rate'], weights=r['ntr'])),
                kayip_payi=float(1 - r['Ytr'].sum() / r['Dtr'].sum()),
                olcut={m: olcutler(r, m) for m in ms})


sonuc = {}
rng = np.random.default_rng(TOHUM)
# 1) yeniden sansürleme senaryoları
for sen in ['S_dusuk', 'S_orta', 'S_yuksek']:
    r = yukle(sen)
    if r is None: continue
    ms = [m for m in MODELLER if gerekli(r, m)]
    W = agirliklar(r, rng)
    sk = r['skaler']; gd = {}; gdt = {}
    for k in r['katlar']:
        s = r['kat'] == k; t = s & r['tam']
        gd[int(k)] = float((r['Dte'][s].sum() / r['nte'][s].sum()) / (r['Dtr'][s].sum() / r['ntr'][s].sum()) - 1)
        gdt[int(k)] = float((r['Dte'][t].sum() / r['nte'][t].sum()) / (r['Dtr'][t].sum() / r['ntr'][t].sum()) - 1)
    us, ui = np.unique(r['idx'], return_index=True); kap = r['kap'][ui]
    sonuc[sen] = dict(ozet(r, ms), katlar=r['katlar'], n_magaza=int(len(np.unique(r['store']))),
                      n_gozlem_kat={int(k): int((r['kat'] == k).sum()) for k in r['katlar']},
                      n_tam_kat={int(k): int(((r['kat'] == k) & r['tam']).sum()) for k in r['katlar']},
                      n_deg_kat={int(k): int(((r['kat'] == k) & r['deg']).sum()) for k in r['katlar']},
                      Dtr=float(r['Dtr'].sum()), Dte=float(r['Dte'].sum()), Dte_tam=float(r['Dte'][r['tam']].sum()),
                      # sansürlü günler başlangıç noktası başına verilir: eğitim pencereleri örtüştüğü için toplanmaz
                      sansurlu_gun={int(k): v['sansurlu_gun'] for k, v in sk.items()},
                      sansurlu_gun_toplam=int(r['sans_gun'].sum()), sansurlu_satisli_toplam=int(r['sans_satisli'].sum()),
                      sansurlu_satisli_pay=float(r['sans_satisli'].sum() / max(r['sans_gun'].sum(), 1)),
                      sansurlu_sifir_talep_pay=float(sum(v['sansurlu_sifir_talep'] for v in sk.values()) / max(sum(v['sansurlu_gun'] for v in sk.values()), 1)),
                      sansurlu_sifir_satis_pay=float(sum(v['sansurlu_sifir_satis'] for v in sk.values()) / max(sum(v['sansurlu_gun'] for v in sk.values()), 1)),
                      olay={int(k): {x: v.get(x) for x in ('yapay_tukenme', 'ertesi_gun_yenilenen', 'havuz_disinda_eriyen', 'etkili',
                                                           'havuz_n', 'havuz_acik', 'havuz_medyan', 'havuz_ort')} for k, v in sk.items()},
                      kapasite=dict(n_seri=int(len(us)), bir=int((kap == 1).sum()), kayitsiz=int(r['kap_yok'][ui].sum()),
                                    yuzdelik={str(q): float(np.percentile(kap, q)) for q in (5, 25, 50, 75, 90, 95, 99, 100)},
                                    ort=float(kap.mean()), bir_gozlem=int((r['kap'] == 1).sum()), kayitsiz_gozlem=int(r['kap_yok'].sum())),
                      test=dict(fiyat_degisen_gun=int(sum(v['fiyat_degisen_gun'] for v in sk.values())),
                                gecerli_gun=int(sum(v['test_gecerli_gun'] for v in sk.values())),
                                bos_hafta=int(sum(v['bos_hafta'] for v in sk.values())), hafta=int(4 * r['deg'].sum()),
                                Dte_max=float(max(v['Dte_max'] for v in sk.values())), sifir_talep_tam=float((r['Dte'][r['tam']] == 0).mean())),
                      M3_sinir={int(k): v.get('M3_sinir') for k, v in sk.items()},
                      ci={m: {o: boot_tek(r, W, m, o) for o in ('gk_yanlilik', 'gk_wape', 'gk_wape_medyan', 'kiyas_sapma', 'ks_TB0',
                                                                 't_wape', 't_yanlilik', 'crps', 'maliyet90') if var_mi(r, m, o)} for m in ms},
                      kat_olcut={int(k): {m: olcutler(r, m, r['kat'] == k) for m in ms} for k in r['katlar']},
                      gunluk_degisim=gd, gunluk_degisim_tam=gdt, tani=tani_tablosu(r),
                      m5_alfa={int(k): v.get('m5_alfa') for k, v in sk.items()}, m2_w={int(k): v.get('m2_w') for k, v in sk.items()},
                      M6_onsel={int(k): r['vektor'][k].get('M6_onsel') for k in r['katlar']},
                      olcek={int(k): olcek_ozeti(r, k) for k in r['katlar']})
    if sen != 'S_orta': continue
    R = sonuc['S_orta']
    def _ozellik(s):
        # alt kümenin eğitim penceresi nitelikleri: gözlem sayısı, bayraklı gün oranı, gözlem başına satış ve referans talep, kayıp talep payı
        return dict(n=int(s.sum()), bayrak_orani=float(np.average(r['cens_rate'][s], weights=r['ntr'][s])),
                    ort_satis=float(r['Ytr'][s].mean()), ort_talep=float(r['Dtr'][s].mean()),
                    kayip_payi=float(1 - r['Ytr'][s].sum() / r['Dtr'][s].sum()), ort_referans_gun=float(r['ntr'][s].mean()))
    R['alt_kume'] = dict(tam={m: olcutler(r, m, r['tam']) for m in ms}, tam_disi={m: olcutler(r, m, ~r['tam']) for m in ms},
                         deg_disi_n=int((~r['deg']).sum()),
                         ozellik=dict(tam=_ozellik(r['tam']), tam_disi=_ozellik(~r['tam']), deg_disi=_ozellik(~r['deg']) if (~r['deg']).any() else None))
    K = karsilastir(r, W, 'M8'); R['karsilastirma'] = K
    # hipotez sınamaları: bileşik hipotezler kesişim-birleşim sınamasıyla
    R['hipotez'] = dict(
        H2a_GY=kesisim_birlesim(K['gk_yanlilik_mutlak'], DOGRULAYICI), H2a_GAMH=kesisim_birlesim(K['gk_wape'], DOGRULAYICI),
        H2b_KS=kesisim_birlesim(K['kiyas_sapma'], DOGRULAYICI), H2b_KS_TB0=kesisim_birlesim(K['ks_TB0'], DOGRULAYICI),
        H2_test_GAMH=kesisim_birlesim(K['t_wape'], DOGRULAYICI),
        H5=kesisim_birlesim(K['maliyet90'], ['M0', 'M8S']))
    # kıyas sapmasının M0 -> M8S -> M8 sıralamasında bölüştürülmesi (iki kıyas modeliyle)
    for anah, olc in (('ks_bolusum', 'kiyas_sapma'), ('ks_bolusum_TB0', 'ks_TB0')):
        ks = {m: bo_vektor(r, m, olc) for m in ('M0', 'M8S', 'M8')}
        v = {m: ks[m][0].sum() / ks[m][1].sum() for m in ks}; bsv = {m: oran(W, *ks[m]) for m in ks}
        top = v['M0'] - v['M8']; mim = v['M0'] - v['M8S']; san = v['M8S'] - v['M8']
        with np.errstate(all='ignore'):
            bpay = (bsv['M0'] - bsv['M8S']) / (bsv['M0'] - bsv['M8'])
        R[anah] = dict(M0=v['M0'], M8S=v['M8S'], M8=v['M8'], toplam=top, mimari=mim, sansur=san,
                       mimari_pay=mim / top if top != 0 else None, sansur_pay=san / top if top != 0 else None,
                       mimari_pay_alt=float(np.nanpercentile(bpay, 2.5)), mimari_pay_ust=float(np.nanpercentile(bpay, 97.5)),
                       toplam_pozitif_pay=float(((bsv['M0'] - bsv['M8']) > 0).mean()))
    # maliyet farkının aynı sıralamada bölüştürülmesi (k = 0,90)
    mv = {m: bo_vektor(r, m, 'maliyet90') for m in ('M0', 'M8S', 'M8')}
    v = {m: mv[m][0].sum() / mv[m][1].sum() for m in mv}
    R['maliyet_bolusum'] = dict(v, toplam=v['M0'] - v['M8'], mimari=v['M0'] - v['M8S'], sansur=v['M8S'] - v['M8'],
                                mimari_pay=(v['M0'] - v['M8S']) / (v['M0'] - v['M8']))
    # başlangıç noktası başına eşleştirilmiş maliyet ve test hatası farkları (aynı ağırlık matrisiyle, kat dışı gözlem sıfır katkılı)
    mk = {}
    for k in r['katlar']:
        rk = dict(r); rk['tam'] = r['tam'] & (r['kat'] == k)
        mk[int(k)] = {b: {o: boot_fark(rk, W, 'M8', b, o) for o in ('maliyet90', 't_wape', 'crps')} for b in ('M0', 'M8S', 'M8L', 'TB') if gerekli(r, b)}
    R['kat_fark'] = mk
    # heterojenlik: seri düzeyinde M8'in M0'a göre mutlak geri kazanım hatası azalışı (birim).
    # Açıklayıcılar başlangıç noktasında gözlenebilen eğitim satışı ve bayraktan türetilir.
    y = r['M0_impabs'] - r['M8_impabs']
    Xa = np.column_stack([np.log(r['ADI']), r['CV2'], r['cens_rate'], np.log1p(r['Ytr'])])
    adl = ['log_OTA', 'DK2', 'bayrak_orani', 'log1p_gozlenen_satis']
    kume = r['store']; ak = ALTKAT[r['idx']]
    Hh = regresyon(y, Xa, kume, adl, iki_yon=ak)
    if len(r['katlar']) > 1:
        katd = np.column_stack([(r['kat'] == k).astype(float) for k in r['katlar'][1:]])
        Hh['baslangic_etkili'] = regresyon(y, np.column_stack([Xa, katd]), kume, adl + [f'kat{k}' for k in r['katlar'][1:]])
    Hh['tek_satis'] = regresyon(y, np.column_stack([Xa, (r['Ytr'] == 1).astype(float)]), kume, adl + ['tek_birim_satis'])
    sp = r['cens_rate'] > 0
    Hh['bayrakli'] = regresyon(y[sp], Xa[sp], kume[sp], adl)
    Hh['tam'] = regresyon(y[r['tam']], Xa[r['tam']], kume[r['tam']], adl)
    Hh['tam_disi'] = regresyon(y[~r['tam']], Xa[~r['tam']], kume[~r['tam']], adl)
    tm = r['tam'].astype(float)
    Hh['tam_etkilesim'] = regresyon(y, np.column_stack([Xa, tm, tm * Xa[:, adl.index('bayrak_orani')]]), kume, adl + ['tam', 'tam_x_bayrak_orani'])
    lo = []
    for mg in np.unique(kume):
        s_ = kume != mg; lo.append(sm.OLS(y[s_], sm.add_constant(Xa[s_])).fit().params[1 + adl.index('bayrak_orani')])
    Hh['magaza_disarida'] = dict(enk=float(min(lo)), enb=float(max(lo)), n=len(lo))
    # gün başına ölçeklenen bağımlı değişken: hata azalışının gerçek eğitim talebine oranı
    R['heterojenlik'] = Hh
    # sansür oranı dilimleri (sıfır dilimi ayrı)
    cr_ = r['cens_rate']; pos = cr_[cr_ > 0]
    q = np.quantile(pos, [0.5, 0.8]) if len(pos) else [0, 0]
    dms = [m for m in ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M8S', 'M8L', 'M8Z', 'TB'] if gerekli(r, m)]
    dil = []
    for a, b, et in [(0, 0, '0'), (0, q[0], 'd1'), (q[0], q[1], 'd2'), (q[1], 1.0, 'd3')]:
        s = (cr_ == 0) if et == '0' else ((cr_ > a) & (cr_ <= b))
        dd = dict(alt=float(a), ust=float(b), n=int(s.sum()), n_sansurlu_gun=int(r['sans_gun'][s].sum()))
        for m in dms:
            o = olcutler(r, m, s); dd[m] = dict(gk_yanlilik=o['gk_yanlilik'], gk_wape=o['gk_wape'], gk_wape_medyan=o['gk_wape_medyan'])
        dil.append(dd)
    R['sansur_dilim'] = dil
    # ortalama talep aralığı dilimleri (aralıklı talep sınıflamasının 1,32 eşiği ilk dilimin üst sınırıdır)
    dil = []
    for a, b in [(0, 1.32), (1.32, 30), (30, 60), (60, 1e9)]:
        s = (r['ADI'] > a) & (r['ADI'] <= b)
        dd = dict(alt=a, ust=b, n=int(s.sum()))
        if s.sum():
            for m in dms:
                o = olcutler(r, m, s); dd[m] = dict(gk_yanlilik=o['gk_yanlilik'], gk_wape=o['gk_wape'])
        dil.append(dd)
    R['ota_dilim'] = dil
    R['ota'] = dict(ust60_pay=float((r['ADI'] > 60).mean()), medyan=float(np.median(r['ADI'])), tek_satis_pay=float((r['Ytr'] == 1).mean()),
                    enk=float(r['ADI'].min()))
    R['pit'] = {m: pit_histogram(r, m) for m in ms if m + '_pitl' in r}
    R['M8Z_pz'] = {int(k): r['vektor'][k].get('M8Z_pz') for k in r['katlar']}
    R['a_profil'] = {int(k): r['vektor'][k].get('a_profil') for k in r['katlar']}
    R['a_aday'] = r['vektor'][r['katlar'][0]].get('a_aday')
    R['denetim'] = {int(k): {x: sk[k].get(x) for x in ('a0', 'a1', 'b0', 'b1', 'a_hat', 'denetim_n', 'denetim_n0', 'denetim_n1',
                                                        'denetim_nb0', 'denetim_nb1', 'a0_ss', 'a1_ss', 'b0_ss', 'b1_ss')} for k in r['katlar']}
    R['M3_ust_sinir'] = {int(k): {x: sk[k].get(x) for x in sk[k] if x.startswith(('M3_gy_ust', 'M3_sinir_ust'))} for k in r['katlar']}
    R['kuyruk'] = {m: max(sk[k].get(f'{m}_kuyruk') or 0.0 for k in r['katlar']) for m in ms}
    # havuzsuz tam bilgili kıyasın kendi test başarımı ve TB tahminine uzaklığı
    tm_ = r['tam']; t0_ = r['TB0_te']
    R['TB0'] = dict(t_yanlilik=_o(t0_[tm_].sum() - r['Dte'][tm_].sum(), r['Dte'][tm_].sum()),
                    t_wape=_o(np.abs(t0_[tm_] - r['Dte'][tm_]).sum(), r['Dte'][tm_].sum()),
                    kiyas_sapma=_o(np.abs(t0_ - r['TB_te']).sum(), r['TB_te'].sum()))
    R['sifir_tahmin'] = dict(crps=float(r['Dte'][tm_].mean()))

# 2) gürültü senaryoları
gur = {}
_temiz = yukle('S_orta')
for tur in ['FN', 'FP']:
    for eta in ['05', '10', '20']:
        r = yukle(f'N_{tur}{eta}')
        if r is None: continue
        ms = [m for m in ['M1', 'M2', 'M3', 'M4', 'M5', 'M8', 'M8R'] if gerekli(r, m)]
        sk = r['skaler']; W = agirliklar(r, rng)
        g_ = {m: olcutler(r, m) for m in ms}
        g_['denetim'] = {int(k): {x: v.get(x) for x in ('a0', 'a1', 'b0', 'b1', 'a_hat', 'denetim_n', 'a0_ss', 'a1_ss')} for k, v in sk.items()}
        g_['a_profil'] = {int(k): r['vektor'][k].get('a_profil') for k in r['katlar']}
        g_['sansur_orani'] = float(np.average(r['cens_rate'], weights=r['ntr']))
        g_['gizli_pay'] = float(r['gizli'].sum() / r['Dtr'].sum())
        g_['tani'] = tani_tablosu(r)
        g_['fark'] = {o: boot_fark(r, W, 'M8R', 'M8', o, mutlak=(o == 'gk_yanlilik')) for o in ('gk_yanlilik', 'gk_wape', 'gk_gun_wape', 'kiyas_sapma')
                      if var_mi(r, 'M8R', o) and var_mi(r, 'M8', o)}
        # H4a: aynı gözlemlerde gürültülü ve gürültüsüz koşul arasındaki yanlılık farkı (işaretli), eşleştirilmiş önyükleme
        rt = _temiz
        if rt is not None and np.array_equal(rt['idx'], r['idx']):
            for m in ('M8', 'M8R'):
                if m + '_imp' not in r or 'M8_imp' not in rt: continue
                pay = r[m + '_imp'] - rt['M8_imp']; bs = oran(W, pay, r['Dtr'])
                kk = min((bs <= 0).sum(), (bs >= 0).sum())
                g_[f'gy_fark_temiz_{m}'] = dict(fark=float(pay.sum() / r['Dtr'].sum()), alt=float(np.percentile(bs, 2.5)),
                                                ust=float(np.percentile(bs, 97.5)), p=float(min(1.0, 2 * (kk + 1) / (B + 1))),
                                                p_alt=float(((bs >= 0).sum() + 1) / (B + 1)), p_ust=float(((bs <= 0).sum() + 1) / (B + 1)))
            # tamamlama hatasının, referans talebi gözlenen satışı aşan (kayıp talebi bulunan) ve aşmayan gözlemlere bölüştürülmesi (toplam referans talebe oranla)
            gz = (r['Dtr'] - r['Ytr']) > 0; Dt = r['Dtr'].sum()
            g_['kayip_bolusum'] = {ad: {mod: float((src[anah][mk] - r['Dtr'][mk]).sum() / Dt)
                                        for mod, src, anah in (('M8R', r, 'M8R_imp'), ('M8', r, 'M8_imp'), ('M8_temiz', rt, 'M8_imp')) if anah in src}
                                   for ad, mk in (('kayipli', gz), ('kayipsiz', ~gz))}
            g_['kayip_bolusum']['n_kayipli'] = int(gz.sum())
        g_['ci'] = {m: {o: boot_tek(r, W, m, o) for o in ('gk_yanlilik', 'gk_wape')} for m in ms}
        gur[f'{tur}{eta}'] = g_
sonuc['gurultu'] = gur

# 3) doğal veri
for cr in ['CR1', 'CR2', 'CR3', 'CR4', 'CR5']:
    r = yukle(f'D_{cr}')
    if r is None: continue
    ms = [m for m in ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M8', 'M8D', 'M8S'] if gerekli(r, m)]
    W = agirliklar(r, rng); deg = r['deg']; o = {}
    for m in ms:
        Dte = r['Dte'][deg]; Du = r['Dte_unc']; kte = r[m + '_kte'][deg]
        o[m] = dict(t_yanlilik_satis=_o(kte.sum() - Dte.sum(), Dte.sum()), t_wape_satis=_o(np.abs(kte - Dte).sum(), Dte.sum()),
                    crps_satis=float(r[m + '_kcrps'][deg].mean()),
                    t_yanlilik_stoklu=_o(r[m + '_te_unc'].sum() - Du.sum(), Du.sum()),
                    t_wape_stoklu=_o(np.abs(r[m + '_te_unc'] - Du).sum(), Du.sum()),
                    egitim_duzey=float(r[m + '_tr'].sum() / r['Ytr'].sum() - 1))
        if m not in ('M0', 'M8S'):
            kp = r[m + '_imp'] - r['Ytr']; Y = r['Ytr']; bs = oran(W, kp, Y)
            o[m]['kayip_talep_orani'] = dict(deger=float(kp.sum() / Y.sum()), alt=float(np.percentile(bs, 2.5)), ust=float(np.percentile(bs, 97.5)))
            o[m]['kayip_tamamlanan_pay'] = float(kp.sum() / (Y.sum() + kp.sum()))
    sk = r['skaler']
    sonuc[f'D_{cr}'] = dict(n_gozlem=int(len(r['idx'])), n_seri=int(len(np.unique(r['idx']))), n_deg=int(deg.sum()),
                            n_gozlem_kat={int(k): int((r['kat'] == k).sum()) for k in r['katlar']},
                            sansur_orani=float(np.average(r['cens_rate'], weights=r['ntr'])),
                            Ytr=float(r['Ytr'].sum()), Dte=float(r['Dte'].sum()), Dte_unc=float(r['Dte_unc'].sum()),
                            sansurlu_gun={int(k): v['sansurlu_gun'] for k, v in sk.items()},
                            sansurlu_sifir_satis_pay=float(sum(v['sansurlu_sifir_satis'] for v in sk.values()) / max(sum(v['sansurlu_gun'] for v in sk.values()), 1)),
                            M3_sinir={int(k): v.get('M3_sinir') for k, v in sk.items()}, olcut=o, tani=tani_tablosu(r))

# 4) duyarlılık koşuları: eğitim penceresi, ek rastgele patikalar, süre havuzu, yineleme sınırı
for ad, son in [('S_orta_L56', '_L56'), ('S_orta_L999', '_L999'), ('S_orta_p1', '_p1'), ('S_orta_p2', '_p2'), ('S_orta_km', '_km'),
                ('S_orta_i200', '_i200'), ('S_orta_i500', '_i500'), ('S_orta_siki', '_siki'), ('S_orta_acik', '_acik')]:
    r = yukle('S_orta', son)
    if r is None: continue
    ms = [m for m in MODELLER if gerekli(r, m)]
    sonuc[ad] = dict(ozet(r, ms), katlar=r['katlar'], tani=tani_tablosu(r),
                     olay={int(k): {x: v.get(x) for x in ('yapay_tukenme', 'etkili', 'havuz_n', 'havuz_acik', 'havuz_medyan', 'havuz_ort')}
                           for k, v in r['skaler'].items()},
                     kat_olcut={int(k): {m: olcutler(r, m, r['kat'] == k) for m in ms} for k in r['katlar']})


def temiz(o):
    if isinstance(o, dict): return {str(k): temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [temiz(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.bool_,)): return bool(o)
    if isinstance(o, np.ndarray): return temiz(o.tolist())
    return o


sonuc['kosu_kaydi'] = KOSU_KAYDI
_gecici = os.path.join(out, 'sonuclar.json.gecici')
json.dump(temiz(sonuc), open(_gecici, 'w'), ensure_ascii=False, indent=1)
os.replace(_gecici, os.path.join(out, 'sonuclar.json'))
print('tamam', list(sonuc.keys()))
