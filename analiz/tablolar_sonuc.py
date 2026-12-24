# -*- coding: utf-8 -*-
"""Analiz sonucuna bağlı ana metin ve ek tabloları. Bütün değerler cikti/sonuclar.json ve cikti/ek_sinama.json
dosyalarından okunur."""
from sayilar import *

SIRA = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M8S', 'M8L', 'M8H', 'M8K', 'M8Z', 'M8D', 'M8R', 'TB', 'TK']
KIYAS = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7']        # H2 kıyas kümesi
TIRE = '–'
KAT_TARIH = {0: '01.01.2026', 1: '29.01.2026', 2: '26.02.2026', 3: '26.03.2026'}
SEV = [('S_dusuk', 'Düşük (κ = 0,25)'), ('S_orta', 'Orta (κ = 1)'), ('S_yuksek', 'Yüksek (κ = 2)')]


def g(*yol):
    x = R
    for k in yol:
        if x is None: return None
        if isinstance(x, dict): x = x.get(str(k)) if str(k) in x else x.get(k)
        elif isinstance(x, list) and isinstance(k, int) and k < len(x): x = x[k]
        else: return None
    return x

def Y(x, d=1, isaret=False): return TIRE if x is None else yz(x, d, isaret)
def F(x, d=3): return TIRE if x is None else f(x, d)
def PD(x): return pb(x).replace('p = ', '').replace('p < ', '< ')
def PT(x): return pt(x).replace('p = ', '').replace('p < ', '< ').replace('p > ', '> ')
def ARALIK(c, d=1, yuzde=True, anahtar='deger'):
    if c is None: return TIRE
    fm = (lambda v: yz(v, d)) if yuzde else (lambda v: f(v, d))
    return f'{fm(c[anahtar])} ({fm(c["alt"])} ile {fm(c["ust"])})'
def FARK(x, d=3, holm=False):
    """Eşleştirilmiş fark ve önyükleme olasılık değeri."""
    if x is None: return TIRE
    return f'{f(x["fark"], d)} ({PD(x["p_holm"] if holm else x["p"])})'
def modeller(sozluk): return [m for m in SIRA if sozluk and m in sozluk]
def kats(d): return sorted(d, key=int) if d else []


# ------------------------------------------------------------------ ana metin
def t_deney_ozet():
    sat = []
    for s, ad in SEV:
        r = g(s)
        if not r: continue
        sat.append([ad, n(r['n_gozlem']), n(r['n_seri']), n(r['n_tam']), Y(r['sansur_orani']), Y(r['sansurlu_satisli_pay']),
                    Y(r['sansurlu_sifir_talep_pay']), Y(r['kayip_payi']), ARALIK(g(s, 'ci', 'M0', 'gk_yanlilik'))])
    kp = g('S_orta', 'kapasite') or {}
    yq = kp.get('yuzdelik', {})
    return ('Yeniden sansürleme deneyinin betimleyici özeti',
            ['Sansür şiddeti', 'Gözlem', 'Seri', 'Tam pencereli gözlem', 'Bayraklı gün oranı', 'Satışlı bayraklı gün payı',
             'Referans talebi sıfır olan bayraklı gün payı', 'Kayıp talep payı', 'M0 GY (%95 aralık)'], sat,
            'Gözlem, dört başlangıç noktasındaki seri-başlangıç çiftidir. Tam pencereli gözlemde test penceresinin 28 günü de referans talep taşımaktadır. '
            'Bayraklı gün oranı eğitim penceresindeki referans günler üzerinden, iki pay bayraklı günler üzerinden, kayıp talep payı referans eğitim talebi üzerinden hesaplanmıştır. '
            'Bayraklı günlerin iki payın dışında kalan bölümü, referans talebin pozitif olduğu ve satışın sıfırda kaldığı günlerdir. '
            'Şiddet arttıkça eğitim penceresinde gözlenen satışı sıfıra inen seriler evrenden çıktığı için gözlem sayısı azalmaktadır. '
            f'Orta şiddette eğitim evrenindeki {n(kp.get("n_seri", 0))} serinin stok kapasitesi medyanı {f(yq.get("50", 0), 0)}, 0,25 ve 0,75 yüzdelikleri {f(yq.get("25", 0), 0)} ve {f(yq.get("75", 0), 0)}, '
            f'0,95 yüzdeliği {f(yq.get("95", 0), 0)}, en büyük değeri {f(yq.get("100", 0), 0)} birimdir. Kapasitesi 1 birim olan seri sayısı {n(kp.get("bir", 0))} olup '
            f'bunların {n(kp.get("kayitsiz", 0))} tanesinde ilk başlangıç noktasından önce pozitif stok kaydı bulunmadığı için kapasite 1 birim alınmıştır.')

def t_ana_olcut():
    O = g('S_orta', 'olcut') or {}
    sat = []
    for m in [m for m in modeller(O) if m in KIYAS + ['M8', 'M8S', 'M8L', 'TB']]:
        o = O[m]
        sat.append([m, Y(o['gk_yanlilik'], 1), Y(o['gk_wape'], 1), F(o.get('kiyas_sapma')) if m != 'TB' else TIRE, F(o['ks_TB0']),
                    F(o['t_wape'], 2), Y(o['t_yanlilik'], 1, True), F(o['crps']), F(o['maliyet90'], 2)])
    t0 = g('S_orta', 'TB0')
    if t0: sat.append(['TB0', TIRE, TIRE, F(t0['kiyas_sapma']), TIRE, F(t0['t_wape'], 2), Y(t0['t_yanlilik'], 1, True), TIRE, TIRE])
    sf = g('S_orta', 'sifir_tahmin')
    if sf: sat.append(['Sıfır tahmin', TIRE, TIRE, TIRE, TIRE, '1,00', Y(-1.0, 1), F(sf['crps']), '9,00'])
    return ('Orta sansür şiddetinde geri kazanım, kıyas sapması, test hatası ve maliyet',
            ['Model', 'GY', 'GAMH', 'KS (TB)', 'KS (TB0)', 'Test GAMH', 'Test yanlılığı', 'SSOS', 'Maliyet (k = 0,90)'], sat,
            f'GY, GAMH ve KS eğitim evreninin {n(g("S_orta", "n_gozlem") or 0)} gözleminde, test ölçütleri ve maliyet tam pencereli {n(g("S_orta", "n_tam") or 0)} gözlemde hesaplanmıştır. '
            'GY ve GAMH referans eğitim talebine, test GAMH ve test yanlılığı gerçekleşen referans test talebine oranlanmıştır. KS oranı kıyas tahmininin toplamına bölünmüştür. '
            'Maliyet talep birimi başına verilmiştir. Sıfır tahmin her seri için sıfır talep öngören dayanak satırıdır. TB ve TB0 sansürlü veriyle kurulamayan tam bilgili kıyaslardır.')

def t_karsilastirma():
    K = g('S_orta', 'karsilastirma') or {}; Hh = g('S_orta', 'hipotez') or {}; C = g('S_orta', 'ci', 'M8') or {}
    olc = ['gk_yanlilik_mutlak', 'kiyas_sapma', 'ks_TB0', 'gk_wape', 't_wape']
    hk = ['H2a_GY', 'H2b_KS', 'H2b_KS_TB0', 'H2a_GAMH', 'H2_test_GAMH']
    duz = [abs(C['gk_yanlilik']['deger']) if C.get('gk_yanlilik') else None] + [C.get(x, {}).get('deger') for x in ('kiyas_sapma', 'ks_TB0', 'gk_wape', 't_wape')]
    sat = [['M8 düzeyi'] + [F(v) for v in duz]]
    for m in [m for m in KIYAS if m in K.get('gk_wape', {})]:
        sat.append([f'M8 − {m}'] + [FARK(K.get(o, {}).get(m)) for o in olc])
    sat.append(['Bileşik sınama: tek yönlü en büyük p'] + [PT(Hh[h]['p_enb']) if Hh.get(h) else TIRE for h in hk])
    sat.append(['Bütün farklar M8 lehine ve tek yönlü p < 0,05'] + [('Evet' if Hh[h]['dogrulandi'] else 'Hayır') if Hh.get(h) else TIRE for h in hk])
    for m in ('M8S', 'M8L'):
        if m in K.get('gk_wape', {}): sat.append([f'M8 − {m} (keşifsel)'] + [FARK(K.get(o, {}).get(m), holm=True) for o in olc])
    return ('M8 modelinin kıyas modelleriyle eşleştirilmiş karşılaştırması (orta sansür şiddeti)',
            ['Karşılaştırma', '|GY|', 'KS (TB)', 'KS (TB0)', 'GAMH', 'Test GAMH'], sat,
            'Bütün değerler oran cinsindendir (0,010 bir yüzde puana karşılık gelmektedir). İlk satır M8 modelinin düzeyidir. '
            'Fark satırlarında eşleştirilmiş fark ve ayraç içinde iki yönlü önyükleme olasılık değeri verilmiştir, negatif fark M8 lehinedir. '
            '|GY| sütununda fark mutlak yanlılıklar arasındadır. Bileşik sınama kesişim-birleşim sınamasıdır ve M0–M7 kıyas kümesinin tamamını içermektedir. '
            'Bileşik sınama satırında tek yönlü olasılık değerlerinin en büyüğü verilmiştir ve M8 aleyhine düşen bir farkın bulunduğu sütunda bu değer 0,50 düzeyinin üzerindedir. '
            'Keşifsel satırlarda olasılık değeri M8 sürümleri ailesinde Holm yöntemiyle düzeltilmiştir. '
            'H2a |GY| sütunuyla, H2b KS (TB) sütunuyla sınanmaktadır, öteki sütunlar ikincil ölçütlerdir. Farkların güven aralıkları {EK:karsilastirma_tam} içindedir. Farklar yuvarlanmamış değerlerden hesaplandığı için yuvarlanmış değerlerin farkından son basamakta ayrılabilmektedir.')

def _reg_sutun(H):
    if not H: return {}
    return {a: (k, s, pv) for a, k, s, pv in zip(H['ad'], H['katsayi'], H['se'], H['p'])}

def t_heterojenlik():
    H = g('S_orta', 'heterojenlik') or {}
    ad = [('sabit', 'Sabit'), ('bayrak_orani', 'Bayraklı gün oranı'), ('log_OTA', 'log(OTA)'), ('DK2', 'DK²'), ('log1p_gozlenen_satis', 'log(1 + gözlenen satış)')]
    cols = [_reg_sutun(H), _reg_sutun(H.get('bayrakli')), _reg_sutun(H.get('tam'))]
    hucre = lambda c, a: TIRE if a not in c else f'{f(c[a][0], 3)} ({f(c[a][1], 3)}), {p(c[a][2]).replace("p = ", "").replace("p < ", "< ")}'
    sat = [[et] + [hucre(c, a) for c in cols] for a, et in ad]
    hs = [H, H.get('bayrakli') or {}, H.get('tam') or {}]
    sat.append(['Gözlem'] + [n(h['n']) if h else TIRE for h in hs])
    sat.append(['R²'] + [f(h['r2'], 3) if h else TIRE for h in hs])
    md = H.get('magaza_disarida') or {}; iy = dict(zip(H.get('ad', []), H.get('p_iki_yon', [])))
    pk = lambda x: p(x).replace('p = ', '').replace('p < ', '< ')
    notu = ('Bağımlı değişken M0 ve M8 modellerinin seri düzeyindeki mutlak geri kazanım hatası farkıdır (birim, pozitif değer M8 lehine). '
            'Hücrelerde katsayı, ayraç içinde mağaza düzeyinde kümelenmiş standart hata ve 39 serbestlik dereceli t dağılımından olasılık değeri verilmiştir. '
            'Açıklayıcılar başlangıç noktasında gözlenebilen eğitim satışı ve sansür bayrağından hesaplanmıştır.')
    if md and iy:
        notu += (f' Bayraklı gün oranı katsayısı, bir mağazanın sırayla dışarıda bırakıldığı {n(md["n"])} regresyonda {f(md["enk"], 3)} ile {f(md["enb"], 3)} arasında kalmış, '
                 f'mağaza ve alt kategori düzeyinde iki yönlü kümelemede olasılık değeri {pk(iy["bayrak_orani"])} olmuştur.')
    for anah, et in [('baslangic_etkili', 'Başlangıç noktası etkileri eklendiğinde'), ('tek_satis', 'Eğitim satışı tek birim olan gözlemlerin göstergesi eklendiğinde')]:
        if H.get(anah):
            c = _reg_sutun(H[anah])['bayrak_orani']; notu += f' {et} katsayı {f(c[0], 3)} ({p(c[2])}) olmuştur.'
    if H.get('tam_etkilesim'):
        c = _reg_sutun(H['tam_etkilesim'])['tam_x_bayrak_orani']
        notu += f' Tam pencereli küme göstergesiyle etkileşimde bayraklı gün oranı katsayısının iki küme arasındaki farkı {f(c[0], 3)} ({p(c[2])}) olmuştur.'
    return ('Sansür düzeltmesi kazancının seri nitelikleriyle regresyonu',
            ['Açıklayıcı değişken', 'Bütün gözlemler', 'Bayraklı gün oranı > 0', 'Tam pencereli küme'], sat, notu)

def t_gurultu():
    G = g('gurultu') or {}
    o8 = g('S_orta', 'olcut', 'M8') or {}
    sat = [['Gürültüsüz', Y(g('S_orta', 'sansur_orani')), Y(o8.get('gk_yanlilik')), TIRE, TIRE, Y(o8.get('gk_yanlilik')), TIRE]]
    for tur, ad in [('FN', 'Yanlış negatif'), ('FP', 'Yanlış pozitif')]:
        for e, r_ in [('05', '0,05'), ('10', '0,10'), ('20', '0,20')]:
            x = G.get(f'{tur}{e}')
            if not x: continue
            dn = x.get('denetim') or {}
            ort = lambda a: sum(v[a] for v in dn.values()) / max(len(dn), 1)
            ft = x.get('gy_fark_temiz_M8'); fr = (x.get('fark') or {}).get('gk_yanlilik')
            sat.append([f'{ad}, η = {r_}', Y(x.get('sansur_orani')), Y(x['M8']['gk_yanlilik']),
                        (f'{f(ft["fark"], 3)} ({PT(ft["p_alt" if tur == "FN" else "p_ust"])})' if ft else TIRE),
                        f'{Y(ort("a0"))}, {Y(ort("a1"))}', Y(x['M8R']['gk_yanlilik']) if 'M8R' in x else TIRE,
                        (f'{f(fr["fark"], 3)} ({f(fr["alt"], 3)} ile {f(fr["ust"], 3)})' if fr else TIRE)])
    ek = ''
    dn = (G.get('FN20') or {}).get('denetim') or {}
    if dn and all('b0' in v for v in dn.values()):
        b0 = sum(v['b0'] for v in dn.values()) / len(dn); b1 = sum(v['b1'] for v in dn.values()) / len(dn)
        ek = (f' Denetim bayraksız günleri de içermektedir: %20 yanlış negatif koşulunda bayraksız satışsız günlerin {Y(b0)}, bayraksız satışlı günlerin {Y(b1)} kadarı gerçekte sansürlü çıkmıştır. '
              'Karışım bayraklı günlere uygulandığı için bu paylar modele girmemektedir.')
    return ('Stok etiketi gürültüsü altında M8 ve M8R modellerinin geri kazanım yanlılığı',
            ['Koşul', 'Bayraklı gün oranı', 'M8 GY', 'Gürültüsüz koşula göre GY farkı (tek yönlü p)', 'Denetim payları (satışsız, satışlı)', 'M8R GY', 'M8R − M8 |GY| farkı (%95 aralık)'], sat,
            'Bütün koşullar orta sansür şiddetinin referans talep dizileri ve sansür durumları üzerine kurulmuştur. '
            'GY farkı aynı gözlemlerde gürültülü ve gürültüsüz koşul arasındaki eşleştirilmiş farktır (oran). '
            'Tek yönlü olasılık değeri yanlış negatif koşullarda negatif, yanlış pozitif koşullarda pozitif fark beklentisine göre hesaplanmıştır. '
            'Denetim payları, bayraklı günlerin %5’lik tabakalı örnekleminde gerçekte sansürsüz çıkan günlerin payıdır ve dört başlangıç noktasının ortalamasıdır. '
            'Son sütunda negatif değer M8R lehinedir.' + ek)

def t_karar():
    O = g('S_orta', 'olcut') or {}
    sat = []
    for m in [m for m in modeller(O) if m in KIYAS + ['M8', 'M8S', 'M8L', 'TB', 'TK']]:
        o = O[m]
        sat.append([m] + [F(o.get(f'maliyet{c}'), 2) for c in (50, 75, 90, 95)] +
                   [F(o.get('pisman_TK90'), 2), Y(o.get('karsilama90'), 1), F(o.get('stok90'), 2), Y(o.get('sifir_hedef90'), 1)])
    sat.append(['Stoksuz politika', '1,00', '3,00', '9,00', '19,00', TIRE, '%0,0', '0,00', '%100,0'])
    return ('Haftalık yenileme kararında maliyet, karşılama oranı ve hedef stok',
            ['Model', 'Maliyet k = 0,50', 'k = 0,75', 'k = 0,90', 'k = 0,95', 'TK’ya göre maliyet farkı (k = 0,90)', 'Karşılama oranı (k = 0,90)',
             'Hedef stok (k = 0,90)', 'Sıfır hedef stoklu gözlem payı (k = 0,90)'], sat,
            f'Değerler tam pencereli {n(g("S_orta", "n_tam") or 0)} gözlemde hesaplanmıştır. Maliyet ve hedef stok test penceresinin toplam referans talebine bölünmüştür. '
            'Birim elde tutma maliyeti 1, birim kayıp satış maliyeti k/(1 − k) alınmıştır. Karşılama oranı, hedef stokla karşılanan talebin toplam talebe oranıdır. '
            'Sıfır hedef stoklu gözlem, dört haftanın tamamında hedef stoku sıfır olan gözlemdir. TK test penceresinin referans talebiyle kurulmuştur ve bir maliyet alt sınırı sayılmamaktadır. Farklar yuvarlanmamış değerlerden hesaplandığı için yuvarlanmış değerlerin farkından son basamakta ayrılabilmektedir.')

def t_karar_kat():
    KO = g('S_orta', 'kat_olcut') or {}; KF = g('S_orta', 'kat_fark') or {}
    td = {str(x['baslangic']): x for x in (ES.get('talep_degisimi') or [])}
    sat = []
    for k in kats(KO):
        t = td.get(k, {}); kf = KF.get(k, {})
        fr = lambda b: (f'{f(kf[b]["maliyet90"]["fark"], 2)} ({f(kf[b]["maliyet90"]["alt"], 2)} ile {f(kf[b]["maliyet90"]["ust"], 2)})' if b in kf else TIRE)
        sat.append([KAT_TARIH[int(k)], Y(t.get('takvim'), 0, True), Y(t.get('secim'), 0, True)] +
                   [F(KO[k][m]['maliyet90'], 2) if m in KO[k] else TIRE for m in ('M0', 'M8S', 'M8', 'TB', 'TK')] + [fr('M0'), fr('M8S')])
    return ('Başlangıç noktalarına göre talep değişimi ve yenileme maliyeti (orta sansür şiddeti, k = 0,90)',
            ['Başlangıç noktası', 'Takvim bileşeni', 'Seçim bileşeni', 'M0', 'M8S', 'M8', 'TB', 'TK', 'M8 − M0 (%95 aralık)', 'M8 − M8S (%95 aralık)'], sat,
            'Takvim bileşeni, eğitimde en az 28 referans günü bulunan bütün serilerde referans gün başına talebin test penceresinde eğitim penceresine göre değişimidir. '
            'Seçim bileşeni, eğitimde en az bir satışı bulunan serilerin seçilmesinden gelen ek değişimdir ve iki bileşen çarpımsal olarak birleşmektedir. '
            'Maliyetler tam pencereli gözlemlerde talep birimi başına verilmiştir. Farklar eşleştirilmiş önyüklemeden alınmıştır ve negatif fark M8 lehinedir. Farklar yuvarlanmamış değerlerden hesaplandığı için yuvarlanmış değerlerin farkından son basamakta ayrılabilmektedir.')

def t_dogal():
    sat = []
    ms = ['M1', 'M2', 'M5']
    for cr, ad in [('CR1', 'SR1 Geniş'), ('CR2', 'SR2 İhtiyatlı'), ('CR3', 'SR3 Dar'), ('CR4', 'SR4 Negatifsiz geniş'), ('CR5', 'SR5 Dar bayrak, tam küme')]:
        D = g(f'D_{cr}')
        if not D: continue
        sat.append([ad, n(D['n_gozlem']), Y(D['sansur_orani'])] + [Y(g(f'D_{cr}', 'olcut', m, 'kayip_talep_orani', 'deger'), 1) for m in ms]
                   + [ARALIK(g(f'D_{cr}', 'olcut', 'M8', 'kayip_talep_orani')), Y(g(f'D_{cr}', 'olcut', 'M8', 'kayip_tamamlanan_pay'))])
    return ('Doğal veride tahmin edilen kayıp talep',
            ['Sansür tanımı', 'Gözlem', 'Bayraklı gün oranı'] + [f'{m} kayıp oranı' for m in ms] + ['M8 kayıp oranı (%95 aralık)', 'M8 kayıp payı'], sat,
            'Kayıp, eğitim penceresinde tamamlanan talep ile gözlenen satış arasındaki farktır. Kayıp oranı kaybın gözlenen satışa, kayıp payı kaybın tamamlanan talebe oranıdır ve kayıp payı deneydeki kayıp talep payıyla aynı paydayı taşımaktadır. '
            'Doğal veride referans talep bulunmadığı için oranlar tanıma duyarlılığın göstergesidir. Tanımların gözlem kümeleri ayrı olduğu için farklar tanım ve bileşim etkilerini birlikte içermektedir. '
            'Doğal veride kurulan bütün modeller ve test penceresindeki satışa uzaklık {EK:dogal_tam} içinde verilmiştir.')

def hipotez_kararlari():
    """Hipotez kararları analiz çıktılarından türetilir. Dönüş: {kod: (karar, özet)}."""
    k = {}
    # H1: tasarım doğrulaması
    gy = [g(s, 'olcut', 'M0', 'gk_yanlilik') for s, _ in SEV]; kp = [g(s, 'kayip_payi') for s, _ in SEV]
    if all(v is not None for v in gy + kp):
        ozdes = max(abs(a + b) for a, b in zip(gy, kp)) < 1e-9; mono = gy[0] > gy[1] > gy[2]
        k['H1'] = ('Doğrulandı' if ozdes and mono else 'Doğrulanmadı', f'M0 GY: {Y(gy[0])}, {Y(gy[1])}, {Y(gy[2])}')
    Hh = g('S_orta', 'hipotez') or {}
    for kod, anah in (('H2a', 'H2a_GY'), ('H2b', 'H2b_KS'), ('H5', 'H5')):
        h = Hh.get(anah)
        if h: k[kod] = ('Doğrulandı' if h['dogrulandi'] else 'Doğrulanmadı', f'En zayıf karşılaştırma M8 − {h["en_zayif"]}: {f(h["en_zayif_fark"], 3)} (tek yönlü {pt(h["p_enb"])})')
    H = g('S_orta', 'heterojenlik')
    if H:
        c = _reg_sutun(H)['bayrak_orani']
        k['H3'] = ('Doğrulandı' if c[0] > 0 and c[2] < 0.05 else 'Doğrulanmadı', f'Katsayı {f(c[0], 3)} ({p(c[2])})')
    G = g('gurultu') or {}
    fn = [G.get(f'FN{e}', {}).get('gy_fark_temiz_M8') for e in ('05', '10', '20')]; fp = [G.get(f'FP{e}', {}).get('gy_fark_temiz_M8') for e in ('05', '10', '20')]
    if all(fn) and all(fp):
        pe = max([x['p_alt'] for x in fn] + [x['p_ust'] for x in fp])       # yanlış negatifte fark negatif, yanlış pozitifte pozitif beklenir
        ok = all(x['fark'] < 0 for x in fn) and all(x['fark'] > 0 for x in fp) and pe < 0.05
        k['H4a'] = ('Doğrulandı' if ok else 'Doğrulanmadı', ('Altı sınamada tek yönlü p < 0,001' if pe < 0.001 else f'Tek yönlü en büyük {pt(pe)}'))
    fr = (G.get('FP20', {}).get('fark') or {}).get('gk_yanlilik')
    if fr: k['H4b'] = ('Doğrulandı' if fr['ust'] < 0 else 'Doğrulanmadı', f'|GY| farkı {f(fr["fark"], 3)} ({f(fr["alt"], 3)} ile {f(fr["ust"], 3)})')
    return k

def t_hipotez_ozet():
    k = hipotez_kararlari()
    tan = [('H1', 'Tasarım doğrulaması: M0 GY şiddetle birlikte düşer', 'Özdeşlik ve sıralama denetimi'),
           ('H2a', 'M8, |GY| ölçütünde M0–M7 modellerinin her birinden düşük', 'Kesişim-birleşim sınaması'),
           ('H2b', 'M8, TB kıyasına M0–M7 modellerinin her birinden yakın', 'Kesişim-birleşim sınaması'),
           ('H3', 'Kazanç bayraklı gün oranıyla büyür', 'Kümelenmiş regresyon katsayısı'),
           ('H4a', 'Yanlış negatif GY değerini aşağı, yanlış pozitif yukarı kaydırır', 'Kesişim-birleşim sınaması (altı koşul)'),
           ('H4b', '%20 yanlış pozitif hatada M8R, M8 modelinden düşük |GY| verir', '%95 önyükleme aralığı'),
           ('H5', 'k = 0,90 iken M8 maliyeti M0 ve M8S maliyetinden düşük', 'Kesişim-birleşim sınaması')]
    sat = [[kod, ifade, kural, k.get(kod, (TIRE, TIRE))[1], k.get(kod, (TIRE, TIRE))[0]] for kod, ifade, kural in tan]
    return ('Hipotez sınamalarının özeti', ['Hipotez', 'Beklenti', 'Sınama', 'Sonuç', 'Karar'], sat,
            'H1 bir özdeşliğe dayandığı için deney düzeninin doğrulaması olarak raporlanmıştır. Kesişim-birleşim sınamalarında tek yönlü olasılık değerlerinin en büyüğü verilmiştir. H2b kararı TB kıyasına koşulludur ve TB0 kıyasıyla elde edilen sonuç {T:karsilastirma} içinde verilmiştir.' + _h3_notu())

def t_uygulama():
    sat = [
        ['M0, M7', 'Günlük satış kaydı', 'Satış kaydının eksiksizliği', 'Stok kaydı bulunmayan işletme, sansür oranı düşük ürün'],
        ['M1–M6', 'Satış ve gün sonu stok kaydı', 'Stok kaydının ölçüm anı, örtük sıfır kuralı, sansür bayrağının tanımı', 'Seri başına yeterli sansürsüz günü olan ürün'],
        ['M8, M8L', 'Satış, gün sonu stok kaydı, mağaza ve ürün hiyerarşisi, fiyat durumu', 'Öncekilere ek olarak en iyileme yakınsaması ve seri seçim kuralı', 'Çok sayıda seyrek serinin birlikte tahmini, toplam talep düzeyinin geri kazanımı'],
        ['M8R', 'Öncekilere ek olarak fiziksel sayım örneklemi', 'Sayımın satış durumuna ve bayrağa göre tabakalanması', 'Yanlış pozitif stok etiketinin yaygın olduğu kayıt sistemi'],
        ['Yenileme kararı', 'Tahmin dağılımı, maliyet oranı', 'Takvim etkisi ve seçim kaynaklı düzey kayması', 'Karar öncesinde düzey düzeltmesi yapılabilen işletme'],
    ]
    return ('Modellerin gerektirdiği veri ve denetimler', ['Model', 'Gereken veri', 'Gereken denetim', 'Uygun kullanım durumu'], sat, '')


# ------------------------------------------------------------------ ekler
def _h3_notu():
    H = g('S_orta', 'heterojenlik') or {}
    pi = dict(zip(H.get('ad', []), H.get('p_iki_yon') or [])).get('bayrak_orani')
    if pi is None or pi < 0.05: return ''
    return f' H3 kararı mağaza düzeyinde kümelenmiş standart hataya dayanmaktadır, mağaza ve alt kategori düzeyinde iki yönlü kümelemede olasılık değeri {f(pi, 3)} olmuştur.'


def t_yakinsama():
    T = g('S_orta', 'tani') or {}
    sat = []
    def satir(ad, t):
        ks = kats(t)
        sat.append([ad, ', '.join(str(t[k]['em_tur']) for k in ks), f'{sum(1 for k in ks if t[k]["basari"])} / {len(ks)}',
                    f'{sum(1 for k in ks if "REDUCTION OF F" in str(t[k].get("mesaj")))} / {len(ks)}',
                    us(max(t[k]['gnorm'] for k in ks)), str(max(t[k]['sinirda'] for k in ks)), ', '.join(f(t[k]['phi'], 2) for k in ks)])
    for m in [m for m in SIRA if m in T]:
        if all(T[m][k].get('kopya') for k in T[m]): continue
        satir(m, T[m])
    for s, ad in (('S_orta_i200', '200 yineleme sınırı'), ('S_orta_i500', '500 yineleme sınırı')):
        Ti = g(s, 'tani') or {}
        for m in [m for m in ('M8', 'M8S', 'M8L', 'TB') if m in Ti]: satir(f'{m}, {ad}', Ti[m])
    ek = ''
    a = g('S_orta_i200', 'kat_olcut', '0', 'M8'); b = g('S_orta', 'kat_olcut', '0', 'M8')
    ta = g('S_orta_i200', 'tani', 'M8', '0'); tb = g('S_orta', 'tani', 'M8', '0')
    if a and b and ta and tb:
        ek = (f' İlk başlangıç noktasında {"200 yineleme sınırında duran" if ta["em_tur"] >= 200 else "200 yineleme sınırıyla elde edilen"} M8 çözümünün log marjinal olabilirliği ana çözümden {f(tb["ml"] - ta["ml"], 2)} birim düşüktür, '
              f'iki çözüm arasında GY farkı {f(100 * (a["gk_yanlilik"] - b["gk_yanlilik"]), 2)} yüzde puan, KS farkı {f(a["kiyas_sapma"] - b["kiyas_sapma"], 4)}, '
              f'maliyet farkı {f(a["maliyet90"] - b["maliyet90"], 3)} olmuştur.')
    return ('Havuzlu modellerin en iyileme tanıları (orta sansür şiddeti)',
            ['Model', 'Yineleme sayısı (dört başlangıç noktası)', 'Başarı bayrağı', 'Göreli azalma eşiğinde sonlanan çözüm', 'İzdüşümlü gradyanın en büyük bileşeni', 'Sınırdaki parametre', 'ϕ (dört başlangıç noktası)'], sat,
            'Ana çözümler en çok 1 000 yinelemeyle elde edilmiştir. Gradyan bileşeni dört başlangıç noktasının en büyük değeridir. '
            'Öteki çözümler izdüşümlü gradyan eşiğinde ya da yineleme sınırında sonlanmıştır. Yineleme sınırlı satırlar ilk başlangıç noktasında yapılan duyarlılık koşularıdır.' + ek)

def t_siddet():
    sat = []
    for s, ad in SEV:
        O = g(s, 'olcut') or {}
        ms = [m for m in modeller(O) if m != 'TK']
        for m in ms:
            o = O[m]
            sat.append([ad if m == ms[0] else '', m, Y(o['gk_yanlilik']), Y(o['gk_wape']), Y(o.get('gk_gun_wape')),
                        F(o.get('kiyas_sapma')) if m != 'TB' else TIRE, F(o['ks_TB0']), F(o['t_wape'], 2), F(o.get('crps')), F(o.get('maliyet90'), 2)])
    return ('Sansür şiddeti senaryolarında bütün modellerin ölçütleri',
            ['Şiddet', 'Model', 'GY', 'GAMH', 'Gün düzeyi GAMH', 'KS (TB)', 'KS (TB0)', 'Test GAMH', 'SSOS', 'Maliyet (k = 0,90)'], sat,
            'Gün düzeyi GAMH, bayraklı günlerdeki mutlak farkların toplamının referans eğitim talebine oranıdır. Etiket hatalı, sıfır şişkin, haftalık düzeyli ve hiyerarşisiz sürümler orta şiddette çalıştırılmıştır.')

def t_kat():
    sat = []
    KO = g('S_orta', 'kat_olcut') or {}
    for k in kats(KO):
        ms = [m for m in ['M0', 'M1', 'M6', 'M8', 'M8S', 'M8L', 'TB'] if m in KO[k]]
        for j, m in enumerate(ms):
            o = KO[k][m]
            sat.append([f'{KAT_TARIH[int(k)]} (n = {n(o["n"])}, tam pencereli {n(o["n_tam"])})' if j == 0 else '', m, Y(o['gk_yanlilik']), Y(o['gk_wape']),
                        F(o.get('kiyas_sapma')) if m != 'TB' else TIRE, Y(o.get('t_yanlilik'), 1, True), F(o.get('t_wape'), 2), F(o.get('maliyet90'), 2)])
    return ('Başlangıç noktalarına göre ölçütler (orta sansür şiddeti)',
            ['Başlangıç noktası', 'Model', 'GY', 'GAMH', 'KS (TB)', 'Test yanlılığı', 'Test GAMH', 'Maliyet (k = 0,90)'], sat,
            'Test ölçütleri ve maliyet tam pencereli gözlemlerde hesaplanmıştır.')

def t_karsilastirma_tam():
    K = g('S_orta', 'karsilastirma') or {}
    ad = [('gk_yanlilik_mutlak', '|GY|'), ('gk_wape', 'GAMH'), ('kiyas_sapma', 'KS (TB)'), ('ks_TB0', 'KS (TB0)'), ('t_wape', 'Test GAMH'),
          ('crps', 'SSOS'), ('maliyet90', 'Maliyet (k = 0,90)')]
    sat = []
    for o, et in ad:
        for j, m in enumerate(modeller(K.get(o))):
            x = K[o][m]; kes = x.get('aile') == 'kesifsel'
            sat.append([et if j == 0 else '', f'M8 − {m}', f(x['fark'], 4), f'{f(x["alt"], 4)} ile {f(x["ust"], 4)}', PD(x['p']), PD(x['p_holm']) if kes else TIRE])
    return ('M8 modelinin bütün eşleştirilmiş karşılaştırmaları (orta sansür şiddeti)',
            ['Ölçüt', 'Fark', 'Değer', '%95 aralık', 'p', 'Holm p'], sat,
            'İki aşamalı hiyerarşik önyükleme (önce mağaza, sonra mağaza içindeki seri), B = 1 000. Bütün modellere her tekrarda aynı ağırlıklar uygulanmıştır. '
            'İki yönlü olasılık değeri min{1, 2(b + 1)/(B + 1)} ile hesaplanmıştır, b farkın sıfırın karşı yanında kaldığı tekrar sayısıdır ve ulaşılabilecek en küçük değer 0,002 düzeyindedir. '
            'Holm düzeltmesi M8 sürümlerinden oluşan keşifsel ailede uygulanmıştır, M0–M7 karşılaştırmaları tek yönlü olasılık değerlerine dayanan kesişim-birleşim sınamasıyla değerlendirilmiştir.')

def t_olasiliksal():
    O = g('S_orta', 'olcut') or {}; PIT = g('S_orta', 'pit') or {}; KU = g('S_orta', 'kuyruk') or {}
    sat = []
    for m in modeller(O):
        o = O[m]
        if o.get('crps') is None: continue
        pit = PIT.get(m); pits = TIRE
        if pit: pits = ' '.join(f'{100 * v:.0f}' for v in pit)
        sat.append([m, F(o['crps']), Y(o['kapsama80']), F(o['genislik80'], 2), F(o['pinball90']), F(o['t_wape'], 2), Y(o['t_yanlilik'], 1, True), pits])
    return ('Test penceresinde olasılıksal tahmin ölçütleri ve olasılık tümlev dönüşümünün dağılımı (orta sansür şiddeti)',
            ['Model', 'SSOS', '%80 kapsama', 'Aralık genişliği', 'Kantil kaybı (0,90)', 'Test GAMH', 'Test yanlılığı', 'Dönüşümün onda birlik dilim payları (%)'], sat,
            'Aralık genişliği, gözlem başına %80 tahmin aralığının (0,90 ve 0,10 kantilleri arasındaki farkın) birim cinsinden ortalamasıdır. '
            'Dilim payları olasılık tümlev dönüşümünün rastgele sayı gerektirmeyen sürümüyle hesaplanmıştır ve kalibre bir tahminde her dilim %10 pay almaktadır. '
            'Yuvarlama nedeniyle satır toplamları %100 değerinden bir ya da iki puan sapabilmektedir.'
            + (f' Tahmin dağılımlarının hesaplama desteği dışında kalan olasılık kütlesi bütün modellerde en çok {us(max(v for v in KU.values() if v is not None))} düzeyindedir.' if KU else ''))

def t_parametre():
    r = g('S_orta') or {}
    sat = []
    for k in kats(r.get('m2_w')):
        ons = (r.get('M6_onsel') or {}).get(k) or [None, None]; u = (r.get('M3_ust_sinir') or {}).get(k) or {}
        dn = (r.get('denetim') or {}).get(k) or {}
        sat.append([KAT_TARIH[int(k)], str(r['m2_w'][k]), f(r['m5_alfa'][k], 3), f'{F(ons[0], 2)}, {F(ons[1], 1)}', n(r['M3_sinir'][k] or 0),
                    ', '.join(f'{Y(u.get(f"M3_gy_ust{x}"), 0, True)} ({n(u.get(f"M3_sinir_ust{x}") or 0)})' for x in (1, 2, 5, 10)),
                    f'{n(dn.get("denetim_n0") or 0)}, {n(dn.get("denetim_n1") or 0)}'])
    return ('Kıyas modellerinin ayarları ve seri içi sansürlü Poisson modelinin üst sınır duyarlılığı (orta sansür şiddeti)',
            ['Başlangıç noktası', 'M2 w', 'M5 düzeltme katsayısı', 'M6 önseli (biçim, oran)', 'M3 sınır çözümü', 'M3 GY ve sınır çözümü: üst sınır 1, 2, 5, 10', 'Denetim örneklemi (satışsız, satışlı)'], sat,
            'M3 sınır çözümü, seri içi olabilirliğin arama aralığının üst sınırında en büyüklendiği seri sayısıdır. Üst sınır duyarlılığında her üst sınır için M3 GY değeri ve ayraç içinde sınır çözümü sayısı verilmiştir. '
            'Denetim örneklemi, bayraklı günlerden çekilen %5’lik örneklemin gün sayısıdır.')

def t_dilim():
    sat = []
    ms = ['M0', 'M1', 'M6', 'M8', 'M8L', 'TB']
    for d in g('S_orta', 'sansur_dilim') or []:
        et = '%0' if d['ust'] == 0 else f'{">%0" if d["alt"] == 0 else ">" + Y(d["alt"])} – {Y(d["ust"])}'
        sat.append(['Bayraklı gün oranı ' + et, n(d['n'])] + [(Y(d[m]['gk_yanlilik']) + ' / ' + Y(d[m]['gk_wape'])) if m in d else TIRE for m in ms])
    for d in g('S_orta', 'ota_dilim') or []:
        et = f'>{f(d["alt"], 2)} – {f(d["ust"], 2)}' if d['ust'] < 1e6 else f'>{f(d["alt"], 0)}'
        sat.append(['OTA ' + et, n(d['n'])] + [(Y(d[m]['gk_yanlilik']) + ' / ' + Y(d[m]['gk_wape'])) if m in d else TIRE for m in ms])
    return ('Seri dilimlerine göre geri kazanım yanlılığı ve GAMH (orta sansür şiddeti)',
            ['Dilim', 'Gözlem'] + ms, sat,
            'Hücrelerde önce GY, eğik çizgiden sonra GAMH verilmiştir. Pozitif bayrak oranlı gözlemler oranın medyanı ve 0,80 yüzdeliğiyle üç dilime bölünmüştür. '
            'OTA dilimlerinde 1,32 eşiği aralıklı talep sınıflandırmasından alınmıştır ve gözlemi bulunmayan dilimde hücreler boş bırakılmıştır.')

def t_aprofil():
    sat = []
    aday = ['0', '0,05', '0,10', '0,20', '0,35', '0,50']
    def satir(ad, prof):
        ks = [k for k in kats(prof) if prof[k]]
        for k in ks:
            v = prof[k]
            sat.append([ad if k == ks[0] else '', KAT_TARIH[int(k)]] + [f(x - v[0], 1) for x in v])
    if g('S_orta', 'a_profil'): satir('Gürültüsüz', g('S_orta', 'a_profil'))
    for t, ad in [('FP05', 'Yanlış pozitif, η = 0,05'), ('FP10', 'Yanlış pozitif, η = 0,10'), ('FP20', 'Yanlış pozitif, η = 0,20')]:
        pr = g('gurultu', t, 'a_profil')
        if pr: satir(ad, pr)
    return ('Etiket hatası payı için kısmi profil log olabilirlik (a = 0 değerine göre fark)',
            ['Koşul', 'Başlangıç noktası'] + [f'a = {x}' for x in aday], sat,
            'Değerler M8 çözümünün ortak katsayıları sabit tutulup ϕ her a değeri için yeniden en büyüklenerek hesaplanmıştır ve bu yüzden kısmi profildir. '
            'Olabilirlik bütün satırlarda a arttıkça azalmaktadır. Sansürlü bileşen stok düzeyinin olasılığını içermediği için davranış olabilirliğin yapısından gelmektedir.')

def t_dogal_tam():
    sat = []
    for cr, ad in [('CR1', 'SR1'), ('CR2', 'SR2'), ('CR3', 'SR3'), ('CR4', 'SR4'), ('CR5', 'SR5')]:
        O = g(f'D_{cr}', 'olcut') or {}
        for j, m in enumerate(modeller(O)):
            o = O[m]; kt = o.get('kayip_talep_orani')
            sat.append([ad if j == 0 else '', m, ARALIK(kt) if kt else TIRE, Y(o.get('kayip_tamamlanan_pay')), Y(o['t_yanlilik_satis'], 1, True), F(o['t_wape_satis'], 2),
                        Y(o['t_yanlilik_stoklu'], 1, True), F(o['crps_satis'])])
    return ('Doğal veride kurulan modellerin kayıp talep oranı ve test penceresindeki satışa uzaklığı',
            ['Tanım', 'Model', 'Kayıp oranı (%95 aralık)', 'Kayıp payı', 'Satışa göre yanlılık', 'Satışa göre GAMH', 'Bayraksız günlerde yanlılık', 'SSOS (satış)'], sat,
            'Test penceresindeki satış, stok tükenmesi nedeniyle talebin alt sınırıdır. Bayraksız günler sütunu, ilgili sansür tanımına göre sansürsüz sayılan test günleriyle sınırlıdır. '
            'Satışa uzaklık, test penceresinde en az bir geçerli günü olan gözlemlerde ve tahmin geçerli gün sayısıyla ölçeklenerek hesaplanmıştır (koşullu geriye dönük değerlendirme). '
            'Kayıp oranı kaybın gözlenen satışa, kayıp payı kaybın tamamlanan talebe oranıdır. Sansürü kullanmayan M0 ve M8S için kayıp oranı tanımlı tutulmamıştır. '
            'Doğal veri koşuları M0–M5 modellerini ve M8, M8S ile M8D modellerini içermektedir.')

def t_alt_kume():
    ak = g('S_orta', 'alt_kume') or {}
    oz = ak.get('ozellik') or {}
    ms = [m for m in ['M0', 'M1', 'M6', 'M8', 'M8L'] if m in (ak.get('tam') or {})]
    a, b = oz.get('tam'), oz.get('tam_disi')
    sat = []
    if a and b:
        sat = [['Gözlem', n(a['n']), n(b['n'])], ['Bayraklı gün oranı', Y(a['bayrak_orani']), Y(b['bayrak_orani'])],
               ['Gözlem başına referans gün', F(a['ort_referans_gun'], 1), F(b['ort_referans_gun'], 1)],
               ['Gözlem başına satış (birim)', F(a['ort_satis'], 2), F(b['ort_satis'], 2)],
               ['Gözlem başına referans talep (birim)', F(a['ort_talep'], 2), F(b['ort_talep'], 2)],
               ['Kayıp talep payı', Y(a['kayip_payi']), Y(b['kayip_payi'])]]
        sat += [[f'{m} GY', Y(ak['tam'][m]['gk_yanlilik']), Y(ak['tam_disi'][m]['gk_yanlilik'])] for m in ms]
    dd = oz.get('deg_disi')
    return ('Tam pencereli küme ile bu kümeye girmeyen gözlemlerin eğitim penceresi nitelikleri ve geri kazanım yanlılığı (orta sansür şiddeti)',
            ['Nitelik', 'Tam pencereli küme', 'Tam pencereli kümeye girmeyen gözlemler'], sat,
            'Tam pencereli küme, test penceresinin 28 günü de referans talep taşıyan gözlemlerdir ve üyelik test dönemindeki stok durumuna bağlıdır. '
            'Bütün nitelikler eğitim penceresinde hesaplanmıştır. Modeller iki kümenin birleşimi olan eğitim evreninde kurulmuştur. '
            + (f'Test penceresinde hiç referans günü bulunmayan {n(dd["n"])} gözlem ikinci sütunun içindedir.' if dd else ''))

def t_duyarlilik():
    sat = []
    tan = [('S_orta', 'Ana düzen (112 gün)'), ('S_orta_L56', 'Eğitim penceresi 56 gün'), ('S_orta_L999', 'Eğitim penceresi bütün geçmiş'),
           ('S_orta_p1', 'Ek rastgele patika 1'), ('S_orta_p2', 'Ek rastgele patika 2'), ('S_orta_km', 'Sağdan sansürlü süre havuzu'),
           ('S_orta_siki', 'Sıkı referans gün tanımı'), ('S_orta_acik', 'Mağazanın satışsız günleri dışarıda')]
    for s, ad in tan:
        O = g(s, 'olcut') or {}
        ms = [m for m in ['M0', 'M1', 'M8', 'M8S', 'M8L'] if m in O]
        for j, m in enumerate(ms):
            o = O[m]
            sat.append([f'{ad} (n = {n(g(s, "n_gozlem") or 0)}, tam pencereli {n(g(s, "n_tam") or 0)})' if j == 0 else '', m, Y(g(s, 'sansur_orani')) if j == 0 else '', Y(o['gk_yanlilik']), Y(o['gk_wape']),
                        F(o.get('kiyas_sapma')), F(o.get('t_wape'), 2), F(o.get('maliyet90'), 2)])
    return ('Sağlamlık sınamaları: eğitim penceresi, rastgele patika, süre havuzu ve referans gün tanımı (orta sansür şiddeti)',
            ['Düzen', 'Model', 'Bayraklı gün oranı', 'GY', 'GAMH', 'KS (TB)', 'Test GAMH', 'Maliyet (k = 0,90)'], sat,
            'Ek rastgele patikalar tükenme sürelerini ve denetim çekilişlerini belirleyen tohumu değiştirmektedir. Sağdan sansürlü süre havuzu, başlangıç noktasında süren stoksuz dönemleri çarpım limit dağılımıyla hesaba katmaktadır. '
            'Sıkı referans gün tanımı, önceki günü de pozitif stoklu, hesaplanan stok girişi sıfır ve iadesiz günleri kullanmaktadır. '
            'Son düzende mağazanın bütün ürünlerinde satışın sıfır olduğu günler referans gün sayılmamıştır. Test GAMH ve maliyet tam pencereli kümede hesaplanmıştır ve bu küme son düzende satışsız günü bulunan mağazaların serilerini dışarıda bırakmaktadır.')

def t_karar_ek():
    O = g('S_orta', 'olcut') or {}
    sat = []
    for m in [m for m in modeller(O) if m in KIYAS + ['M8', 'M8S', 'M8L', 'TB', 'TK']]:
        o = O[m]
        sat.append([m, F(o.get('maliyet90'), 2), F(o.get('maliyetd90'), 2), F(o.get('pisman_TK90'), 2), F(o.get('pismand_TK90'), 2), F(o.get('pismang_TK90'), 2),
                    F(o.get('k7maliyet90'), 2), F(o.get('kmaliyet90'), 2), Y(o.get('kkarsilama90')), F(o.get('k_wape'), 2)])
    ts = g('S_orta', 'test') or {}
    return ('Yenileme kararının öteki düzenleri (orta sansür şiddeti, k = 0,90)',
            ['Model', 'Maliyet', 'Devirli maliyet', 'TK’ya göre fark', 'Devirli düzende fark', 'Ölçekli düzende fark', 'Koşullu geriye dönük maliyet (en az 7 gün)',
             'Koşullu geriye dönük maliyet (en az 1 gün)', 'Koşullu geriye dönük karşılama oranı (en az 1 gün)', 'Koşullu geriye dönük test GAMH (en az 1 gün)'], sat,
            f'İlk beş sütun test penceresinin 28 günü de referans talep taşıyan {n(g("S_orta", "n_tam") or 0)} gözlemde hesaplanmıştır. '
            f'Koşullu geriye dönük sütunlar test penceresinde en az yedi referans günü bulunan {n(g("S_orta", "olcut", "M8", "n_yedi") or 0)} ve en az bir referans günü bulunan {n(g("S_orta", "n_deg") or 0)} gözlemde hesaplanmıştır. '
            'Koşullu değerlendirmede tahmin ve hedef stok test penceresindeki referans gün sayısıyla ölçeklenmiş'
            + (f', referans günü bulunmayan {n(ts["bos_hafta"])} seri-hafta ({n(ts["hafta"])} seri-hafta içinde) maliyete girmemiştir. ' if ts.get('bos_hafta') is not None else '. ')
            + 'Ölçekli düzende modelin ölçeklenen hedef stokunun maliyeti ölçeklenmeyen TK maliyetiyle karşılaştırılmıştır.')

def t_m8surum():
    O = g('S_orta', 'olcut') or {}; K = g('S_orta', 'karsilastirma') or {}
    sat = []
    for m in [m for m in ['M8', 'M8S', 'M8L', 'M8H', 'M8K', 'M8Z', 'M8D', 'M8R'] if m in O]:
        o = O[m]
        sat.append([m, Y(o['gk_yanlilik']), Y(o['gk_wape']), F(o.get('kiyas_sapma')), F(o['t_wape'], 2), F(o.get('crps')), F(o.get('maliyet90'), 2),
                    TIRE if m == 'M8' else FARK(K.get('kiyas_sapma', {}).get(m), holm=True), TIRE if m == 'M8' else FARK(K.get('maliyet90', {}).get(m), holm=True)])
    pz = g('S_orta', 'M8Z_pz') or {}
    pzv = [v for v in pz.values() if v]
    ek = ''
    if pzv:
        enk = min(min(v) for v in pzv); enb = max(max(v) for v in pzv)
        ek = f' M8Z sürümünde bölüm başına yapısal sıfır olasılığı {Y(enk)} ile {Y(enb)} arasında tahmin edilmiştir.'
    return ('M8 modelinin sürümleri (orta sansür şiddeti)',
            ['Model', 'GY', 'GAMH', 'KS (TB)', 'Test GAMH', 'SSOS', 'Maliyet (k = 0,90)', 'KS farkı: M8 − sürüm (Holm p)', 'Maliyet farkı: M8 − sürüm (Holm p)'], sat,
            'Gürültüsüz koşulda denetim hata bulmadığı için M8R ile M8 aynı çözümü paylaşmaktadır.' + ek)

TUM = {'deney_ozet': t_deney_ozet, 'ana_olcut': t_ana_olcut, 'karsilastirma': t_karsilastirma, 'heterojenlik': t_heterojenlik, 'gurultu': t_gurultu,
       'karar': t_karar, 'karar_kat': t_karar_kat, 'dogal': t_dogal, 'hipotez_ozet': t_hipotez_ozet, 'uygulama': t_uygulama,
       'yakinsama': t_yakinsama, 'siddet': t_siddet, 'kat': t_kat, 'karsilastirma_tam': t_karsilastirma_tam, 'olasiliksal': t_olasiliksal,
       'parametre': t_parametre, 'dilim': t_dilim, 'aprofil': t_aprofil, 'dogal_tam': t_dogal_tam, 'alt_kume': t_alt_kume, 'duyarlilik': t_duyarlilik,
       'karar_ek': t_karar_ek, 'm8surum': t_m8surum}
