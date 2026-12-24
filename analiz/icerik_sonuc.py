# -*- coding: utf-8 -*-
"""Bulgular, tartışma ve sonuç. Sayılar ve hipotez kararları analiz çıktılarından okunur.
Atıflı cümlelerin pasajları kaynağın kayıtlı özet metninde birebir aranır (kanit.py)."""
from sayilar import *
from tablolar_sonuc import hipotez_kararlari, KIYAS, KAT_TARIH

def O(m): return (m, None, None, None)
def A(m, k, pasaj, konum='özet'): return (m, k, pasaj, konum)

S = R['S_orta']; OL = S['olcut']; KR = S['karsilastirma']; HP = S['hipotez']; HT = S['heterojenlik']
SEV = ['S_dusuk', 'S_orta', 'S_yuksek']
KARAR = hipotez_kararlari()
def dk(kod): return KARAR[kod][0] == 'Doğrulandı'
def karar(kod): return f'{kod} doğrulanmıştır.' if dk(kod) else f'{kod} doğrulanmamıştır.'
def liste(ms):
    ms = list(ms)
    return ms[0] if len(ms) == 1 else ', '.join(ms[:-1]) + ' ve ' + ms[-1]
def gy(m, s='S_orta'): return R[s]['olcut'][m]['gk_yanlilik']
def ol(m, o, s='S_orta'): return R[s]['olcut'][m][o]
def fk(o, m): return KR[o][m]
def aralik(c, d=3): return f'{f(c["alt"], d)} ile {f(c["ust"], d)}'
def _ptv(x):
    """Tek yönlü olasılık değerinin cümle içindeki yazımı."""
    return '0,999 düzeyinin üzerindedir' if x > 0.9995 else '0,001 düzeyinin altındadır' if x < 0.001 else f'{f(x, 3)} olmuştur'
def pd_(x): return pb(x).replace('p = ', '').replace('p < ', '< ')
GUN = {0: '1 Ocak', 1: '29 Ocak', 2: '26 Şubat', 3: '26 Mart'}

# ---- 4.1
_ota = S['ota']; _sd = EK['stok_devir']; _kat = [str(k) for k in S['katlar']]
_tuk = [S['olay'][k]['yapay_tukenme'] for k in _kat]
_gy0 = [gy('M0', s) for s in SEV]; _kp = [R[s]['kayip_payi'] for s in SEV]
H1_OK = KARAR['H1'][0] == 'Doğrulandı'
_AKO = S['alt_kume']['ozellik']

# ---- 4.2
_mutlak = sorted(KIYAS + ['M8'], key=lambda m: abs(gy(m)))
_gy_zayif = [m for m in KIYAS if not (fk('gk_yanlilik_mutlak', m)['fark'] < 0 and fk('gk_yanlilik_mutlak', m)['p'] < 0.05)]
_ks_sirali = sorted(KIYAS, key=lambda m: ol(m, 'kiyas_sapma'))
_ks0_iyi = [m for m in KIYAS if ol(m, 'ks_TB0') < ol('M8', 'ks_TB0')]
_ks0_sirali = sorted(KIYAS, key=lambda m: ol(m, 'ks_TB0'))
_ks0_anlamli = [m for m in _ks0_iyi if fk('ks_TB0', m)['p'] < 0.05]
_KB = S['ks_bolusum']; _KB0 = S['ks_bolusum_TB0']
_tw = sorted(KIYAS, key=lambda m: ol(m, 't_wape'))
_L = {o: fk(o, 'M8L') for o in ('gk_yanlilik_mutlak', 'kiyas_sapma', 't_wape')}
_Lg = fk('gk_wape', 'M8L'); _Lm = fk('maliyet90', 'M8L')
_L_ters = all(x['fark'] > 0 and x['p_holm'] < 0.05 for x in (_Lg, _L['t_wape'])) and ol('M8L', 't_yanlilik') < ol('M8', 't_yanlilik') and gy('M8L') < gy('M8')
_Sx = {o: fk(o, 'M8S') for o in ('gk_yanlilik_mutlak', 'kiyas_sapma', 't_wape')}
_m1 = fk('gk_yanlilik_mutlak', 'M1')
_g0 = fk('gk_wape', 'M0')
_L_ustun = _L['gk_yanlilik_mutlak']['fark'] < 0 and _L['gk_yanlilik_mutlak']['p_holm'] < 0.05

# ---- 4.3
def _kats(h, ad='bayrak_orani'):
    j = h['ad'].index(ad); return h['katsayi'][j], h['se'][j], h['p'][j]
_h_tum = _kats(HT); _h_bay = _kats(HT['bayrakli']); _h_tam = _kats(HT['tam'])
_h_dis = _kats(HT['tam_disi']) if HT.get('tam_disi') else None
_sifir_test = S['test']['sifir_talep_tam']
_sifir_enk = all(OL[m]['t_wape'] > 1.0 for m in ('M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M8S', 'M8L', 'TB')) and S['TB0']['t_wape'] > 1.0
_denetim_ad = {'log_OTA': 'ortalama talep aralığının logaritması', 'DK2': 'DK²', 'log1p_gozlenen_satis': 'gözlenen satış hacminin logaritması'}
_den_anl = [(a, _kats(HT, a)) for a in _denetim_ad if _kats(HT, a)[2] < 0.05]
_DL = S['sansur_dilim']; _dl_son = _DL[-1]
_dl_sifir_hepsi = all(abs(_DL[0][m]['gk_yanlilik']) < 5e-4 for m in ('M0', 'M1', 'M8') if m in _DL[0]) if _DL[0]['ust'] == 0 else False

# ---- 4.4
GU = R['gurultu']
def ggy(t, m): return GU[t][m]['gk_yanlilik']
_fn = [GU[f'FN{e}']['gy_fark_temiz_M8'] for e in ('05', '10', '20')]; _fp = [GU[f'FP{e}']['gy_fark_temiz_M8'] for e in ('05', '10', '20')]
_h4a_p = max([x['p_alt'] for x in _fn] + [x['p_ust'] for x in _fp])   # yanlış negatifte fark negatif, yanlış pozitifte pozitif beklenir
_fr = {e: GU[f'FP{e}']['fark']['gk_yanlilik'] for e in ('05', '10', '20')}
_fr_fn = {e: GU[f'FN{e}']['fark']['gk_yanlilik'] for e in ('05', '10', '20')}
def _den(t, a): return sum(v[a] for v in GU[t]['denetim'].values()) / len(GU[t]['denetim'])
def _azalan(v): return all(v[j + 1] < v[j] for j in range(len(v) - 1))
_prof = [v for v in (S.get('a_profil') or {}).values() if v] + [v for t in ('FP05', 'FP10', 'FP20') for v in (GU[t].get('a_profil') or {}).values() if v]
_prof_azalan = all(_azalan(v) for v in _prof)
_p_iki = dict(zip(S['heterojenlik'].get('ad', []), S['heterojenlik'].get('p_iki_yon') or [])).get('bayrak_orani')
_r_fp = [ggy(f'FP{e}', 'M8R') for e in ('05', '10', '20')]
_ga = GU['FP20'].get('kayip_bolusum')
_ga_mek = bool(_ga) and all(x < gy('M8') for x in _r_fp) and _ga['kayipli']['M8R'] < _ga['kayipli']['M8_temiz'] and \
    abs(_ga['kayipsiz']['M8R'] - _ga['kayipsiz']['M8_temiz']) < abs(_ga['kayipli']['M8R'] - _ga['kayipli']['M8_temiz'])
_fp_kucuk_ters = [e for e in ('05', '10') if _fr[e]['alt'] > 0]
_fp_kucuk_destek = [e for e in ('05', '10') if _fr[e]['ust'] < 0]
_fn_etkisiz = all(abs(_fr_fn[e]['fark']) < 5e-4 for e in _fr_fn)

# ---- 4.5
_c = {m: ol(m, 'maliyet90') for m in ('M0', 'M8S', 'M8', 'M8L', 'TB', 'TK')}
_f0 = fk('maliyet90', 'M0'); _fs = fk('maliyet90', 'M8S')
_kiyas_maliyet = sorted(KIYAS, key=lambda m: ol(m, 'maliyet90'))
_stoksuz_alti = all(ol(m, 'maliyet90') < 9 for m in KIYAS + ['M8', 'M8S'])
_TD = {str(x['baslangic']): x for x in ES['talep_degisimi']}
_KF = S['kat_fark']; _KO = S['kat_olcut']
_s_lehte = [int(k) for k in _kat if _KF[k]['M8S']['maliyet90']['ust'] < 0]
_s_aleyhte = [int(k) for k in _kat if _KF[k]['M8S']['maliyet90']['alt'] > 0]
_s_belirsiz = [int(k) for k in _kat if int(k) not in _s_lehte + _s_aleyhte]
_0_lehte = [int(k) for k in _kat if _KF[k]['M0']['maliyet90']['ust'] < 0]
_tak = [_TD[k]['takvim'] for k in _kat]; _sec = [_TD[k]['secim'] for k in _kat]
_dusen = [k for k in _kat if _TD[k]['secilen'] < 0]
_mek = len(_dusen) > 0 and all(_KF[k]['M8S']['maliyet90']['fark'] > 0 for k in _dusen)   # talebin düştüğü her noktada M8S nokta maliyeti düşük
_ot = [j for j in range(len(_kat)) if j != 0]
_duzen = {'devirli': ol('M8', 'maliyetd90') - ol('M8S', 'maliyetd90'), 'olcekli': ol('M8', 'pismang_TK90') - ol('M8S', 'pismang_TK90'),
          'kosullu': ol('M8', 'kmaliyet90') - ol('M8S', 'kmaliyet90')}
_ana_isaret = _fs['fark'] < 0
_duzen_ayni = all((v < 0) == _ana_isaret for v in _duzen.values())
_olc = S['olcek']['0']; _olc_a = _KO['0']['M8']['pisman_TK90']; _olc_g = _KO['0']['M8']['pismang_TK90']
if _olc['ort'] > 1 and _olc_g > _olc_a:
    _olc_c = (f'Aralık ayının yüksek satışı çarpanı büyütmekte, test penceresinin talebi ise düşmektedir ve ölçekleme bu başlangıçta M8 modelinin '
              f'TK’ya göre maliyet farkını {f(_olc_a, 2)} değerinden {f(_olc_g, 2)} değerine yükseltmiştir.')
elif _olc_g > _olc_a:
    _olc_c = f'Ölçekleme bu başlangıçta M8 modelinin TK’ya göre maliyet farkını {f(_olc_a, 2)} değerinden {f(_olc_g, 2)} değerine yükseltmiştir.'
else:
    _olc_c = f'Ölçekleme bu başlangıçta M8 modelinin TK’ya göre maliyet farkını {f(_olc_a, 2)} değerinden {f(_olc_g, 2)} değerine indirmiştir.'
_olc_c += f' İlk değer bu başlangıçtaki M8 maliyeti ({f(_KO["0"]["M8"]["maliyet90"], 2)}) ile TK maliyetinin ({f(_KO["0"]["TK"]["maliyet90"], 2)}) farkıdır ({{T:karar_kat}}).'
_kfark = {c: ol('M8', f'maliyet{c}') - ol('M0', f'maliyet{c}') for c in (50, 75, 90, 95)}

# ---- 4.6
_CR = [c for c in ('CR1', 'CR2', 'CR3', 'CR4', 'CR5') if f'D_{c}' in R]
_SRAD = {'CR1': 'SR1', 'CR2': 'SR2', 'CR3': 'SR3', 'CR4': 'SR4', 'CR5': 'SR5'}
_ks_d = {c: R[f'D_{c}']['olcut']['M8']['kayip_talep_orani']['deger'] for c in _CR}
_bo_d = {c: R[f'D_{c}']['sansur_orani'] for c in _CR}
_bo_enb_c = max(_bo_d, key=_bo_d.get); _bo_enb = _bo_d[_bo_enb_c]; _bo_enb_ad = _bo_enb_c.replace('CR', 'SR')
_kt_d = {c: R[f'D_{c}']['olcut']['M8']['kayip_tamamlanan_pay'] for c in _CR}
_d_enk = min(_ks_d, key=_ks_d.get); _d_enb = max(_ks_d, key=_ks_d.get)
_DUY = [s for s in ('S_orta_L56', 'S_orta_L999', 'S_orta_p1', 'S_orta_p2', 'S_orta_km', 'S_orta_siki', 'S_orta_acik') if s in R]
_duy_gy = [R[s]['olcut']['M8']['gk_yanlilik'] for s in _DUY]
_duy_ks = all(R[s]['olcut']['M8']['kiyas_sapma'] < R[s]['olcut']['M0']['kiyas_sapma'] for s in _DUY)
_duy_gym = all(abs(R[s]['olcut']['M8']['gk_yanlilik']) < abs(R[s]['olcut']['M0']['gk_yanlilik']) for s in _DUY)
_TN = S['tani']; _havuzlu = [m for m in _TN if not all(_TN[m][k].get('kopya') for k in _TN[m])]
_tum_basari = all(_TN[m][k]['basari'] for m in _havuzlu for k in _TN[m])
_enb_tur = max(_TN[m][k]['em_tur'] for m in _havuzlu for k in _TN[m])
_enb_gn = max(_TN[m][k]['gnorm'] for m in _havuzlu for k in _TN[m])
_ft_dur = [(m, k) for m in _havuzlu for k in _TN[m] if 'REDUCTION OF F' in str(_TN[m][k].get('mesaj'))]
_gn_oran = max(_TN[m][k]['gnorm'] / abs(_TN[m][k]['amac']) for m in _havuzlu for k in _TN[m])
_n_coz = sum(len(_TN[m]) for m in _havuzlu)
if not _ft_dur:
    _dur_c = 'Çözümlerin tamamı izdüşümlü gradyan eşiğinde sonlanmıştır.'
else:
    _dur_c = ((f'Çözümlerin tamamı' if len(_ft_dur) == _n_coz else f'Toplam {n(_n_coz)} çözümün {n(len(_ft_dur))} tanesi') +
              f' amaç fonksiyonundaki göreli azalma eşiğinde sonlanmış, bu çözümlerde gradyan bileşeni 10⁻⁵ eşiğinin üzerinde kalmıştır. '
              f'Gradyan bileşeninin amaç fonksiyonunun değerine oranı en çok {us(_gn_oran)} düzeyindedir.')
_sinirda = sum(_TN[m][k]['sinirda'] for m in _havuzlu for k in _TN[m])
_i2 = R.get('S_orta_i200'); _t2 = _i2['tani']['M8']['0'] if _i2 else None
_i2o = _i2['kat_olcut']['0']['M8'] if _i2 else None; _a0 = _KO['0']['M8']
_m3s = [S['M3_sinir'][k] or 0 for k in _kat]


SONUC = [
 ('h1', '4. Bulgular'),
 ('h2', '4.1. Analiz kümesi ve deney düzeninin doğrulanması (AS1, H1)'),
 ('p', [
  O('Analiz kümesi seyrek satışlı ve stok devir hızı düşük serilerden oluşmaktadır.'),
  O(f'Kayıtlı günlerdeki satışın yıla ölçeklenip ortalama gün sonu stokuna bölünmesiyle hesaplanan stok devir hızı veri setinin tamamında {f(_sd["genel"], 2)} olmuş, en az 112 gün kaydı ve satışı olan {n(_sd["satisli_seri"])} serinin medyanı {f(_sd["medyan"], 2)} düzeyinde kalmıştır.'),
  O(f'Bu hızda bir birim stok ortalama {f(_sd["stok_gun"], 0)} gün elde kalmaktadır.'),
  O(f'Orta sansür şiddetinde dört başlangıç noktası {n(S["n_seri"])} seriden {n(S["n_gozlem"])} gözlem üretmiş ve gözlemlerin {n(S["n_tam"])} tanesi tam pencereli kümeye girmiştir.'),
  O(f'Tam pencereli kümeye girmeyen gözlemlerde eğitim penceresinin bayraklı gün oranı {yz(_AKO["tam_disi"]["bayrak_orani"])}, kümeye giren gözlemlerde {yz(_AKO["tam"]["bayrak_orani"])} olmuştur ({{EK:alt_kume}}).'),
  O(f'Gözlemlerin {yz(_ota["ust60_pay"])} kadarında ortalama talep aralığı 60 günün üzerindedir ve aralığın medyanı {f(_ota["medyan"], 1)} gündür.'),
  O(f'Gözlemlerin {yz(_ota["tek_satis_pay"])} kadarında eğitim penceresinin toplam satışı tek birimdir.'),
  O(f'Tam pencereli gözlemlerin {yz(S["test"]["sifir_talep_tam"])} kadarında test penceresinin referans talebi sıfırdır.'),
  O('Bulgular bu yüzden stok devir hızı düşük ürünlerin talep yapısı için geçerlidir.'),
 ]),
 ('p', [
  O('Yeniden sansürleme deneyi üç şiddet düzeyinde kademeli bir sansür yapısı üretmiştir ({T:deney_ozet}).'),
  O(f'Bayraklı gün oranı düşük şiddette {yz(R["S_dusuk"]["sansur_orani"])}, orta şiddette {yz(S["sansur_orani"])} ve yüksek şiddette {yz(R["S_yuksek"]["sansur_orani"])} olmuştur.'),
  O(f'Orta şiddette benzetim başlangıç noktası başına {n(min(_tuk))} ile {n(max(_tuk))} arasında yapay stok tükenmesi üretmiştir.'),
  O(f'Aynı şiddette bayraklı günlerin {yz(S["sansurlu_satisli_pay"])} kadarında satış gözlenmiş, {yz(S["sansurlu_sifir_talep_pay"])} kadarında referans talep sıfır çıkmıştır.'),
  O('Referans talebi sıfır olan bayraklı gün kayıp talep taşımamaktadır ve sansür düzeltmesinin kazanabileceği alan satışlı bayraklı günlerle sınırlı kalmaktadır.'),
  O('Serilerin stok kapasitesi düşüktür ve kapasite dağılımı tablonun notunda verilmiştir.'),
 ]),
 ('table', 'deney_ozet'),
 ('p', [
  O('Tasarım doğrulaması beklenen mekanizmayı üretmiştir.' if H1_OK else 'Tasarım doğrulaması beklenen mekanizmayı üretmemiştir.'),
  O(f'M0 modelinin GY değeri düşük, orta ve yüksek şiddette {yz(_gy0[0])}, {yz(_gy0[1])} ve {yz(_gy0[2])} olmuştur.'),
  O('Değer her düzeyde eksi işaretli kayıp talep payına eşittir ve şiddet arttıkça düşmektedir.'),
  O('H1 bir özdeşliği denetlediği için sonuç tasarım doğrulaması olarak raporlanmış ve keşif hipotezlerinin sınamasından ayrı tutulmuştur.'),
  O('Modellerin GY değerlerinin şiddetle değişimi {S:sekil2_siddet} içinde, bütün ölçütler {EK:siddet} içinde verilmiştir.'),
 ]),
 ('fig', 'sekil2_siddet', f'Sansür şiddetine göre geri kazanım yanlılığı. Noktalar eğitim evreninin bütün gözlemlerinde hesaplanan değerleri (n = {n(R["S_dusuk"]["n_gozlem"])}, {n(S["n_gozlem"])} ve {n(R["S_yuksek"]["n_gozlem"])}), dikey çizgiler %95 önyükleme aralığını göstermektedir. Sansürlü günü satış kadar sayan M0 ve M8S modellerinin değerleri eşit olduğu için iki çizgi üst üste düşmektedir.'),

 ('h2', '4.2. Geri kazanım ve kıyas sapması (AS2, H2)'),
 ('p', [
  O('M8 modeli toplam talep düzeyini M0–M7 modellerinin her birinden düşük mutlak yanlılıkla geri kazanmıştır ({T:ana_olcut}).' if dk('H2a') else
    'M8 modeli toplam talep düzeyini düşük bir mutlak yanlılıkla geri kazanmış, üstünlüğü ise M0–M7 modellerinin tamamında anlamlı çıkmamıştır ({T:ana_olcut}).'),
  O(f'Orta şiddette M8 modelinin GY değeri {yz(gy("M8"))}, M0 modelinin değeri {yz(gy("M0"))} olmuştur.'),
  O(f'Mutlak yanlılığı en düşük üç model sırasıyla {liste(_mutlak[:3])} modelleridir.'),
 ] + ([O(f'M8 ile {liste(_gy_zayif)} arasındaki |GY| farkı M8 lehine ve 0,05 düzeyinde anlamlı çıkmamıştır ({{T:karsilastirma}}).')] if _gy_zayif else
      [O('M8 ile sekiz kıyas modelinin her biri arasındaki |GY| farkı negatiftir ve 0,05 düzeyinde anlamlıdır ({T:karsilastirma}).')]) + [
  O(f'Kesişim-birleşim sınamasında en zayıf karşılaştırma M8 − {HP["H2a_GY"]["en_zayif"]} farkıdır ({f(HP["H2a_GY"]["en_zayif_fark"], 3)}, tek yönlü {pt(HP["H2a_GY"]["p_enb"])}).'),
  O(karar('H2a')),
  O((f'Seri düzeyindeki GAMH ölçütünde M8 − M0 farkı {f(_g0["fark"], 3)} olmuştur ({pb(_g0["p"])}) ve toplam yanlılıktaki azalma her seride daha doğru bir tamamlama anlamına gelmemektedir.' if not (_g0['fark'] < 0 and _g0['p'] < 0.05) else
     f'Seri düzeyindeki GAMH ölçütünde de M8 − M0 farkı negatiftir ({f(_g0["fark"], 3)}, {pb(_g0["p"])}).')),
 ]),
 ('table', 'ana_olcut'),
 ('p', [
  O('M8 modelinin test penceresi tahmini TB kıyasına M0–M7 modellerinin her birinden yakındır.' if dk('H2b') else
    'M8 modelinin TB kıyasına yakınlığı M0–M7 modellerinin tamamında anlamlı bir üstünlüğe ulaşmamıştır.'),
  O(f'M8 modelinin KS değeri {f(ol("M8", "kiyas_sapma"), 3)}, kıyas modelleri içinde TB tahminine en yakın olan {_ks_sirali[0]} modelinin değeri {f(ol(_ks_sirali[0], "kiyas_sapma"), 3)} olmuştur.'),
  O(f'En zayıf karşılaştırma M8 − {HP["H2b_KS"]["en_zayif"]} farkıdır ({f(HP["H2b_KS"]["en_zayif_fark"], 3)}, tek yönlü {pt(HP["H2b_KS"]["p_enb"])}).'),
  O(karar('H2b')),
  O('Karar TB kıyasına koşulludur: TB modeli M8 mimarisiyle kurulduğu için KS ölçütü aynı mimariyi paylaşan modeli kayırmaktadır.'),
 ] + ([O(f'Havuzsuz TB0 kıyasında sıralama tersine dönmektedir: M8 modelinin KS değeri {f(ol("M8", "ks_TB0"), 3)} iken {_ks0_sirali[0]} modelinin değeri {f(ol(_ks0_sirali[0], "ks_TB0"), 3)} olmuş ve sekiz kıyas modelinin {n(len(_ks0_iyi))} tanesi TB0 tahminine M8 modelinden yakın çıkmıştır.'),
       O('TB0 serinin kendi eğitim ortalamasını kullandığı için seri içi yöntemleri kayırmaktadır ve iki kıyas birlikte değerlendirilmiştir.')] if _ks0_iyi else
      [O(f'Havuzsuz TB0 kıyasında da M8 en yakın modeldir: M8 modelinin KS değeri {f(ol("M8", "ks_TB0"), 3)}, en yakın kıyas modeli olan {_ks0_sirali[0]} modelinin değeri {f(ol(_ks0_sirali[0], "ks_TB0"), 3)} olmuştur.')]) + [
  O(f'Gerçekleşen talebe uzaklıkta test GAMH değeri M8 için {f(ol("M8", "t_wape"), 2)}, TB için {f(ol("TB", "t_wape"), 2)}, TB0 için {f(S["TB0"]["t_wape"], 2)} ve sıfır tahmin için 1,00 olmuştur.'),
 ] + ([O(f'Sıfır tahmin tablodaki bütün modellerden düşük test GAMH vermektedir, çünkü tam pencereli gözlemlerin {yz(_sifir_test)} kadarında test talebi sıfırdır ve seçilen serilerin test talebi eğitim talebinin altında kalmaktadır.')] if _sifir_enk else []) + [
  O('Tam bilgili kıyasların test hatası da yüksektir ve seyrek seride 28 günlük talebin öngörülebilirliği sınırlı kalmaktadır.'),
 ]),
 ('table', 'karsilastirma'),
 ('p', [
  O('KS kazancının büyük bölümü M0 ile M8S arasındaki mimari farkta oluşmaktadır.' if _KB['mimari_pay'] > 0.5 else 'KS kazancının büyük bölümü M8S ile M8 arasındaki sansür düzeltmesinde oluşmaktadır.'),
  O(f'M0, M8S ve M8 sıralamasında KS düşüşünün {yz(_KB["mimari_pay"])} kadarı (%95 aralık {yz(_KB["mimari_pay_alt"])} ile {yz(_KB["mimari_pay_ust"])}) mimari farka, {yz(_KB["sansur_pay"])} kadarı sansür düzeltmesine düşmektedir.'),
  O('Mimari fark havuzlamayı, ortak değişkenleri ve büzülmeyi birlikte içermektedir.'),
  O('Pay TB kıyasına özgüdür.' + (' TB0 kıyasında M0 ile M8 arasındaki toplam fark M8 aleyhine olduğu için aynı bölüştürme anlam taşımamaktadır.' if _KB0['toplam'] < 0 else
    f' TB0 kıyasında mimari farkın payı {yz(_KB0["mimari_pay"])} olmuştur.')),
 ]),
 ('p', [
  O('Sansürlü olabilirliğin bayraklı günleri silmeye göre katkısı sınırlı kalmıştır.' if not _L_ustun else
    'Sansürlü olabilirlik bayraklı günleri silen havuzlu modele göre mutlak yanlılığı düşürmüştür.'),
  O(f'Havuzlu silme modeli M8L {yz(gy("M8L"))}, M8 modeli {yz(gy("M8"))} GY değeri vermiş ve |GY| farkı {f(_L["gk_yanlilik_mutlak"]["fark"], 3)} olmuştur (Holm düzeltmeli {pb(_L["gk_yanlilik_mutlak"]["p_holm"])}).'),
  O(f'İki model arasındaki KS farkı {f(_L["kiyas_sapma"]["fark"], 3)} düzeyindedir (Holm düzeltmeli {pb(_L["kiyas_sapma"]["p_holm"])}).'),
  O((f'Bayraklı günlerin {yz(S["sansurlu_sifir_talep_pay"])} kadarında referans talep sıfır olduğu için bayraklı günü silmek ile alt sınır olarak işlemek arasındaki bilgi farkı küçüktür.' if not _L_ustun else
     f'Fark satışlı bayraklı günlerin taşıdığı alt sınır bilgisinden doğmaktadır ve bu günler bayraklı günlerin {yz(S["sansurlu_satisli_pay"])} kadarını oluşturmaktadır.')),
] + ([O(f'Seri düzeyindeki GAMH ve test GAMH ölçütlerinde sıralama tersine dönmektedir: M8 − M8L farkı GAMH için {f(_Lg["fark"], 3)}, test GAMH için {f(_L["t_wape"]["fark"], 3)} olmuştur ({("iki farkta da Holm düzeltmeli " + pb(_Lg["p_holm"])) if pb(_Lg["p_holm"]) == pb(_L["t_wape"]["p_holm"]) else ("Holm düzeltmeli " + pb(_Lg["p_holm"]) + " ve " + pb(_L["t_wape"]["p_holm"]))}).'),
       O('Bayraklı günlerin çoğunda referans talep sıfır olduğu için bu günlere daha az talep ekleyen model seri düzeyinde daha küçük mutlak hata vermektedir.'),
       O(f'M8L modelinin test yanlılığı {yz(ol("M8L", "t_yanlilik"))}, M8 modelinin test yanlılığı {yz(ol("M8", "t_yanlilik"))} düzeyindedir.'),
       O(f'Tam pencereli gözlemlerin {yz(_sifir_test)} kadarında test talebi sıfır olduğu için düzeyi düşük tutan tahmin seri düzeyinde daha küçük mutlak hata vermektedir.')] if _L_ters else []) + [
  O((f'Seri içi silme modeli M1 toplam yanlılıkta M8 modelinden anlamlı biçimde ayrılmamaktadır ({pb(_m1["p"])}).' if _m1['p'] >= 0.05 else
     f'Seri içi silme modeli M1 toplam yanlılıkta M8 modelinin gerisinde kalmaktadır ({pb(_m1["p"])}).' if _m1['fark'] < 0 else
     f'Seri içi silme modeli M1 toplam yanlılıkta M8 modelinden düşük bir mutlak değer vermektedir ({pb(_m1["p"])}).')),
 ]),
 ('p', [
  O(f'Sansürü yok sayan havuzlu M8S modeline göre M8 modelinin KS farkı {f(_Sx["kiyas_sapma"]["fark"], 3)} olmuştur (Holm düzeltmeli {pb(_Sx["kiyas_sapma"]["p_holm"])}).'),
  O((f'Gerçekleşen test talebine uzaklıkta sıralama değişmektedir: M8 − M8S test GAMH farkı {f(_Sx["t_wape"]["fark"], 3)} olmuştur (Holm düzeltmeli {pb(_Sx["t_wape"]["p_holm"])}) ve M8S gerçekleşen talebe daha yakındır.' if (_Sx['t_wape']['fark'] > 0 and _Sx['t_wape']['p_holm'] < 0.05) else
     f'Gerçekleşen test talebine uzaklıkta M8 − M8S test GAMH farkı {f(_Sx["t_wape"]["fark"], 3)} olmuştur (Holm düzeltmeli {pb(_Sx["t_wape"]["p_holm"])}) ve M8 gerçekleşen talebe daha yakındır.' if (_Sx['t_wape']['fark'] < 0 and _Sx['t_wape']['p_holm'] < 0.05) else
     f'Gerçekleşen test talebine uzaklıkta M8 − M8S test GAMH farkı {f(_Sx["t_wape"]["fark"], 3)} düzeyindedir (Holm düzeltmeli {pb(_Sx["t_wape"]["p_holm"])}) ve iki model birbirinden ayrılmamaktadır.')),
  O('M8 sürümlerinin bütün ölçütleri {EK:m8surum} içinde yer almaktadır.'),
 ]),

 ('h2', '4.3. Seri niteliklerine göre kazanç (AS3, H3)'),
 ('p', [
  O('Sansür düzeltmesinin kazancı bayraklı gün oranıyla birlikte büyümektedir ({T:heterojenlik}).' if dk('H3') else
    'Sansür düzeltmesinin kazancı bayraklı gün oranıyla anlamlı bir ilişki göstermemiştir ({T:heterojenlik}).'),
  O(f'Bütün gözlemlerde bayraklı gün oranının katsayısı {f(_h_tum[0], 3)} olmuştur ({p(_h_tum[2])}).'),
  O(karar('H3')),
 ] + ([O(f'Katsayı, bayraklı gün oranındaki 10 yüzde puanlık artışın seri başına mutlak hata kazancını {f(0.1 * _h_tum[0], 3)} birim büyütmesi anlamına gelmektedir.')] if dk('H3') else []) + [
  O(f'Koşullu ilişki ayrı raporlanmıştır: pozitif bayrak oranlı {n(HT["bayrakli"]["n"])} gözlemde katsayı {f(_h_bay[0], 3)} ({p(_h_bay[2])}), tam pencereli {n(HT["tam"]["n"])} gözlemde {f(_h_tam[0], 3)} ({p(_h_tam[2])}) düzeyindedir.'),
] + ([O(f'Mağaza ve alt kategori düzeyinde iki yönlü kümelemede olasılık değeri {f(_p_iki, 3)} olmuştur ve sonuç kümeleme tercihine duyarlıdır.')] if (dk('H3') and _p_iki is not None and _p_iki >= 0.05) else []) + [
  O(('İlişki tam pencereli kümede anlamlılığını yitirmektedir ve koşulsuz sonuç bu kümeye taşınamamaktadır.' if _h_tam[2] >= 0.05 else
     'İlişki tam pencereli kümede de aynı yönde ve anlamlıdır.') if dk('H3') else 'Alt kümelerdeki katsayılar da aynı sonucu vermektedir.' if (_h_tam[2] >= 0.05 and _h_bay[2] >= 0.05) else 'Alt kümelerdeki katsayılar koşulsuz sonuçtan ayrılmaktadır.'),
 ] + ([O(f'Kümeye girmeyen {n(HT["tam_disi"]["n"])} gözlemde katsayı {f(_h_dis[0], 3)} ({p(_h_dis[2])}) düzeyindedir ve ilişki bu gözlemlerde yoğunlaşmaktadır.')] if (_h_dis and _h_dis[2] < 0.05 and _h_tam[2] >= 0.05) else []) + [
 ] + ([O('Keşifsel denetim değişkenlerinden ' + liste([f'{_denetim_ad[a]} ({f(c[0], 3)}, {p(c[2])})' for a, c in _den_anl]) + ' anlamlı katsayı almıştır.')] if _den_anl else
      [O('Keşifsel denetim değişkenlerinin hiçbiri 0,05 düzeyinde anlamlı katsayı almamıştır.')]) + [
  O(f'Regresyonun açıklama gücü düşüktür (R² = {f(HT["r2"], 3)}) ve seri nitelikleri kazancın küçük bir bölümünü açıklamaktadır.'),
  O('Bayraklı gün oranı dilimlerine göre GY değerleri {S:sekil3_dilim} ve {EK:dilim} içinde verilmiştir.'),
  O(f'En yüksek dilimde M0 modelinin GY değeri {yz(_dl_son["M0"]["gk_yanlilik"])}, M8 modelinin değeri {yz(_dl_son["M8"]["gk_yanlilik"])} olmuştur.'),
 ]),
 ('table', 'heterojenlik'),
 ('fig', 'sekil3_dilim', f'Bayraklı gün oranı dilimlerine göre geri kazanım yanlılığı (orta sansür şiddeti, n = {n(S["n_gozlem"])} gözlem). Çubuklar dilimdeki gözlemlerin toplam talebi üzerinden hesaplanan nokta değerleridir ve dilim başına gözlem sayısı eksen etiketinde verilmiştir.'
  + (' Bayraklı günü bulunmayan dilimde tamamlanacak gün olmadığı için bütün modellerin değeri sıfırdır.' if _dl_sifir_hepsi else '')),

 ('h2', '4.4. Stok etiketi hatası (AS4, H4)'),
 ('p', [
  O('Etiket hatasının türü geri kazanım yanlılığının kaydığı yönü belirlemektedir ({T:gurultu}).' if dk('H4a') else
    'Etiket hatasının geri kazanım yanlılığına etkisi altı koşulun tamamında beklenen yönde ve anlamlı çıkmamıştır ({T:gurultu}).'),
  O(f'M8 modelinin gürültüsüz koşuldaki GY değeri {yz(gy("M8"))} iken %20 yanlış negatif hatada {yz(ggy("FN20", "M8"))}, %20 yanlış pozitif hatada {yz(ggy("FP20", "M8"))} olmuştur.'),
  O(f'Gürültüsüz koşula göre fark yanlış negatif oranlarında {f(_fn[0]["fark"], 3)}, {f(_fn[1]["fark"], 3)} ve {f(_fn[2]["fark"], 3)}, yanlış pozitif oranlarında {f(_fp[0]["fark"], 3)}, {f(_fp[1]["fark"], 3)} ve {f(_fp[2]["fark"], 3)} düzeyindedir.'),
  O('Altı tekil sınamanın tamamında tek yönlü olasılık değeri 0,001 düzeyinin altındadır.' if _h4a_p < 0.001 else
    f'Altı tekil sınamanın en büyük tek yönlü olasılık değeri {_ptv(_h4a_p)}.'),
  O(karar('H4a')),
  O('Yanlış pozitif hatanın etkisi yanlış negatif hatanın etkisinden büyüktür, çünkü sansürsüz günler çoğunluktadır ve aynı hata oranı daha çok günü etkilemektedir.' if abs(_fp[2]['fark']) > abs(_fn[2]['fark']) else
    'Yanlış negatif hatanın etkisi yanlış pozitif hatanın etkisinden büyüktür.'),
 ]),
 ('table', 'gurultu'),
 ('p', [
  O('Denetim örneklemiyle beslenen M8R modeli %20 yanlış pozitif hatada yukarı yönlü kaymayı azaltmıştır.' if dk('H4b') else
    'Denetim örneklemiyle beslenen M8R modeli %20 yanlış pozitif hatada mutlak yanlılığı anlamlı biçimde düşürmemiştir.'),
  O(f'Bu koşulda M8R modelinin GY değeri {yz(ggy("FP20", "M8R"))}, M8 modelinin değeri {yz(ggy("FP20", "M8"))} olmuş ve |GY| farkının %95 aralığı {aralik(_fr["20"])} çıkmıştır.'),
  O(karar('H4b')),
  O(f'Denetim bu koşulda satışsız bayraklı günlerin {yz(_den("FP20", "a0"))} kadarını, satışlı bayraklı günlerin {yz(_den("FP20", "a1"))} kadarını hatalı bulmuştur.'),
  O((f'%5 ve %10 oranlarında |GY| farkının aralığı sırasıyla {aralik(_fr["05"])} ve {aralik(_fr["10"])} olmuştur.' if not dk('H4b') else
     f'Sonuç %20 hata oranına özgüdür: %5 ve %10 oranlarında |GY| farkının aralığı sırasıyla {aralik(_fr["05"])} ve {aralik(_fr["10"])} olmuştur.' if len(_fp_kucuk_destek) < 2 else
     f'Fark %5 ve %10 oranlarında da sıfırın altındadır (aralıklar sırasıyla {aralik(_fr["05"])} ve {aralik(_fr["10"])}), hipotez ise %20 oranı için kurulmuştur.')),
 ] + ([O(f'{" ve ".join("%" + str(int(e)) for e in _fp_kucuk_ters)} oranında aralık sıfırın üzerindedir ve karışım modeli bu koşulda mutlak yanlılığı büyütmüştür.')] if _fp_kucuk_ters else []) + [
 ] + ([O(f'M8R modelinin GY değeri üç yanlış pozitif oranında {yz(_r_fp[0])}, {yz(_r_fp[1])} ve {yz(_r_fp[2])} olmuştur ve karışım düzeltmesi yanlılığı gürültüsüz koşuldaki {yz(gy("M8"))} değerinin altına taşımıştır.')] if all(x < gy("M8") for x in _r_fp) else []) + [
 ] + ([O(f'Kaymanın kaynağı eğitim penceresinde referans talebi gözlenen satışı aşan gözlemlerdir: GY değerinin bu gözlemlerden gelen bölümü gürültüsüz M8 çözümünde {yz(_ga["kayipli"]["M8_temiz"])}, %20 yanlış pozitif hatadaki M8R çözümünde {yz(_ga["kayipli"]["M8R"])} olmuş, öteki gözlemlerden gelen bölüm {yz(_ga["kayipsiz"]["M8_temiz"])} ve {yz(_ga["kayipsiz"]["M8R"])} düzeyinde kalmıştır.'),
        O('Karışım payı evrenin tamamı için ortak alındığı için gerçekten sansürlü günlerin tamamlama ağırlığı da düşmekte ve bu günlerin bulunduğu serilerde tamamlama eksik kalmaktadır.')] if _ga_mek else []) + [
  O('Yanlış negatif hatada M8R ile M8 aynı sonucu vermektedir, çünkü karışım bayraklı günlere uygulanmakta ve bayrağı kalkmış gün modele sansürsüz girmektedir.' if _fn_etkisiz else
    f'Yanlış negatif hatada M8R ile M8 arasındaki |GY| farkı %20 oranında {f(_fr_fn["20"]["fark"], 3)} düzeyinde kalmıştır.'),
  O('Hata payı bu olabilirlik yapısında satış ve bayrak verisinden tahmin edilememektedir: kısmi profil olabilirlik bütün koşullarda pay arttıkça azalmaktadır ({EK:aprofil}).' if _prof_azalan else
    'Kısmi profil olabilirliğin hata payı boyunca davranışı {EK:aprofil} içinde verilmiştir.'),
  O('Yanlılığın hata oranıyla değişimi {S:sekil4_gurultu} içinde gösterilmektedir.'),
 ]),
 ('fig', 'sekil4_gurultu', f'Etiket hata oranına göre geri kazanım yanlılığı (orta sansür şiddeti, n = {n(S["n_gozlem"])} gözlem). Dikey çizgiler %95 önyükleme aralığını göstermektedir. Gürültüsüz koşulda ve yanlış negatif hatada M8 ile M8R değerleri üst üste düşmektedir.'),

 ('h2', '4.5. Yenileme kararı ve maliyet (AS5, H5)'),
 ('p', [
  O('Geri kazanımdaki iyileşme kritik oran 0,90 iken yenileme maliyetine yansımıştır ({T:karar}).' if dk('H5') else
    'Geri kazanımdaki iyileşme kritik oran 0,90 iken yenileme maliyetine iki karşılaştırmanın birlikte gerektirdiği ölçüde yansımamıştır ({T:karar}).'),
  O(f'Talep birimi başına maliyet M0 için {f(_c["M0"], 2)}, M8S için {f(_c["M8S"], 2)}, M8 için {f(_c["M8"], 2)} ve TB için {f(_c["TB"], 2)} olmuştur.'),
  O(f'M8 − M0 farkı {f(_f0["fark"], 3)} ({pb(_f0["p"])}), M8 − M8S farkı {f(_fs["fark"], 3)} ({pb(_fs["p"])}) düzeyindedir.'),
] + ([O(f'M8 − {HP["H5"]["en_zayif"]} farkı beklenen yönün tersine düştüğü için kesişim-birleşim sınamasının tek yönlü olasılık değeri {_ptv(HP["H5"]["p_enb"])}.')] if HP["H5"]["en_zayif_fark"] > 0 else []) + [
  O(karar('H5')),
  O(f'Kıyas modelleri içinde en düşük maliyeti {_kiyas_maliyet[0]} modeli vermiştir ({f(ol(_kiyas_maliyet[0], "maliyet90"), 2)}).'),
] + ([O(f'M8 sürümleri içinde havuzlu silme modeli M8L {f(_c["M8L"], 2)} maliyet vermiş ve M8 − M8L farkı {f(_Lm["fark"], 3)} olmuştur (Holm düzeltmeli {pb(_Lm["p_holm"])}).')] if _Lm['fark'] > 0 else []) + [
  O('Modellerin tamamı hiç stok tutmayan politikanın 9,00 birimlik maliyetinin altında kalmaktadır.' if _stoksuz_alti else 'Modellerin bir bölümü hiç stok tutmayan politikanın 9,00 birimlik maliyetini aşmaktadır.'),
  O(f'Gerçekleşen karşılama oranı M8 için {yz(ol("M8", "karsilama90"))}, M0 için {yz(ol("M0", "karsilama90"))} olmuştur ve kritik oran bir karşılama oranı hedefi olarak yorumlanmamaktadır.'),
  O(f'M8 modelinde gözlemlerin {yz(ol("M8", "sifir_hedef90"))} kadarında dört haftanın hedef stoku da sıfırdır.'),
 ]),
 ('table', 'karar'),
 ('p', [
  O('Maliyet sonucu başlangıç noktasına göre değişmektedir ({T:karar_kat}).'),
  O(f'Talep değişiminin takvim bileşeni {GUN[0]} başlangıcında {yz(_tak[0], 0, True)}, seçim bileşeni {yz(_sec[0], 0, True)} olmuştur.'),
  O((f'{GUN[0]} başlangıcında takvim etkisi seçim etkisinden büyüktür ve düşüşü tek bir kaynağa bağlamak mümkün olmamaktadır.' if abs(_tak[0]) > abs(_sec[0]) else
     f'{GUN[0]} başlangıcında takvim etkisi seçim etkisi kadar büyüktür ve düşüşü tek bir kaynağa bağlamak mümkün olmamaktadır.' if abs(_tak[0]) >= 0.75 * abs(_sec[0]) else
     f'{GUN[0]} başlangıcında seçim etkisi takvim etkisinden büyüktür.')),
  O(f'Öteki üç başlangıç noktasında takvim bileşeni {yz(min(_tak[j] for j in _ot), 0, True)} ile {yz(max(_tak[j] for j in _ot), 0, True)}, seçim bileşeni {yz(min(_sec[j] for j in _ot), 0, True)} ile {yz(max(_sec[j] for j in _ot), 0, True)} arasında kalmıştır.'),
  O('Seçim bileşeni her başlangıç noktasında negatiftir ve eğitimde en az bir satış koşulunun yarattığı ortalamaya dönüşü yansıtmaktadır.' if all(x < 0 for x in _sec) else
    'Seçim bileşeninin işareti başlangıç noktasına göre değişmektedir.'),
 ] + ([O(f'M8 modeli {liste(GUN[k] for k in _s_lehte)} başlangıcında M8S modelinden anlamlı biçimde düşük maliyet vermiştir.')] if _s_lehte else []) +
     ([O(f'M8S modeli {liste(GUN[k] for k in _s_aleyhte)} başlangıcında M8 modelinden anlamlı biçimde düşük maliyet vermiştir.')] if _s_aleyhte else []) +
     ([O(f'{liste(GUN[k] for k in _s_belirsiz)} başlangıcında iki model arasındaki farkın aralığı sıfırı içermektedir.')] if _s_belirsiz else []) + [
  O('M8 − M0 farkının aralığı dört başlangıç noktasının tamamında sıfırın altında kalmıştır.' if len(_0_lehte) == 4 else
    f'M8 − M0 farkının aralığı dört başlangıç noktasının {n(len(_0_lehte))} tanesinde sıfırın altında kalmıştır.'),
 ] + ([O('Seçilen serilerin talebinin test döneminde düştüğü başlangıç noktalarında sansür düzeltmesinin yükselttiği düzey fazla stok maliyetine dönüşmekte, düzeyi düşük tutan M8S modeli bu noktalarda daha düşük nokta maliyet vermektedir.')] if _mek else []) + [
 ]),
 ('p', [
  O('Devirli, ölçekli ve koşullu geriye dönük düzenlerin sonuçları {EK:karar_ek} içinde, başlangıç noktalarına göre bütün ölçütler {EK:kat} içinde verilmiştir.'),
  O('M8 ile M8S arasındaki maliyet farkının işareti üç düzende de ana düzenle aynıdır.' if _duzen_ayni else 'M8 ile M8S arasındaki maliyet farkının işareti düzene göre değişmektedir.'),
  O(f'Ölçek çarpanı {GUN[0]} başlangıcında mağazalar arasında {f(_olc["ort"], 2)} ortalamasını almaktadır ({f(_olc["enk"], 2)} ile {f(_olc["enb"], 2)} arası).'),
  O(_olc_c),
  O(f'M8 ile M0 arasındaki maliyet farkı kritik oran 0,50 iken {f(_kfark[50], 3)}, 0,95 iken {f(_kfark[95], 3)} olmuştur ({{S:sekil5_karar}}).'),
 ]),
 ('table', 'karar_kat'),
 ('fig', 'sekil5_karar', f'Kritik orana göre TK’ya kıyasla maliyet farkı (orta sansür şiddeti, tam pencereli n = {n(S["n_tam"])} gözlem). Değerler talep birimi başına nokta tahminleridir, k = 0,90 için farkların önyükleme aralıkları ek tablolarda verilmiştir. Maliyetleri birbirine yakın modellerin çizgileri kısmen üst üste düşmektedir.'),

 ('h2', '4.6. Doğal veri ve sağlamlık sınamaları (AS6)'),
 ('p', [
  O('Doğal veride tahmin edilen kayıp talep sansür bayrağının tanımına duyarlıdır ({T:dogal}).'),
  O(f'M8 modelinin tahmin ettiği kayıp talebin gözlenen satışa oranı {_SRAD[_d_enk]} tanımında {yz(_ks_d[_d_enk])}, {_SRAD[_d_enb]} tanımında {yz(_ks_d[_d_enb])} olmuştur.'),
  O(f'Aynı kayıp tamamlanan talebe oranlandığında pay {yz(min(_kt_d.values()))} ile {yz(max(_kt_d.values()))} arasında kalmaktadır.'),
  O(f'Bu payda deneydeki kayıp talep payıyla aynıdır ve deneyin üç şiddet düzeyi {yz(min(_kp))} ile {yz(max(_kp))} arasındaki payları taramıştır.'),
 ] + ([O(f'{_bo_enb_ad} tanımında eğitim günlerinin {yz(_bo_enb)} kadarı bayraklıdır ve tahmin bu tanımda gözlemden çok modelin dağılım varsayımına dayanmaktadır.')] if _bo_enb >= 0.4 else []) + [
  O('Doğal veride referans talep bulunmadığı için oranlar tanıma duyarlılığın göstergesi olarak yorumlanmaktadır.'),
 ]),
 ('table', 'dogal'),
 ('p', [
  O('Ana sonuçlar sağlamlık sınamalarında korunmuştur ({EK:duyarlilik}).' if (_duy_ks and _duy_gym) else 'Ana sonuçların bir bölümü sağlamlık sınamalarında değişmiştir ({EK:duyarlilik}).'),
  O(f'M8 modelinin GY değeri eğitim penceresi, rastgele patika, süre havuzu ve referans gün tanımı değiştirildiğinde {yz(min(_duy_gy))} ile {yz(max(_duy_gy))} arasında kalmıştır.'),
  O('M8 modeli bu düzenlerin tamamında M0 modelinden düşük mutlak yanlılık ve düşük KS değeri vermiştir.' if (_duy_ks and _duy_gym) else
    'M8 ile M0 arasındaki sıralama bu düzenlerin bir bölümünde değişmiştir.'),
 ]),
 ('p', [
  O((f'Havuzlu modellerin bütün ana çözümleri başarı bayrağıyla ve en çok {n(_enb_tur)} yinelemeyle sonlanmış, izdüşümlü gradyanın en büyük bileşeni {us(_enb_gn)} düzeyinde kalmıştır ({{EK:yakinsama}}).' if _tum_basari else
     f'Havuzlu modellerin ana çözümlerinin bir bölümü başarı bayrağı almamıştır ve tanılar {{EK:yakinsama}} içinde verilmiştir.')),
  O(_dur_c),
 ] + ([O(f'M8 modelinin {GUN[0]} başlangıcında 200 yineleme sınırında duran çözümünün gradyan bileşeni {us(_t2["gnorm"])} olmuş, bu çözüm ile ana çözüm arasındaki GY farkı {f(100 * abs(_i2o["gk_yanlilik"] - _a0["gk_yanlilik"]), 2)} yüzde puanda kalmıştır.')] if (_t2 and _t2['em_tur'] >= 200) else
      [O('Yineleme sınırı 200 alındığında çözüm sınıra ulaşmadan sonlanmış ve ana çözümle aynı sonucu vermiştir.')] if _t2 else []) + [
  O(f'Seri içi sansürlü Poisson modeli M3 başlangıç noktası başına {n(min(_m3s))} ile {n(max(_m3s))} arasında seride arama aralığının üst sınırına yerleşmiştir ({{EK:parametre}}).'),
  O(f'Tahmin dağılımlarının %80 aralık kapsama oranı M8 için {yz(ol("M8", "kapsama80"))}, M0 için {yz(ol("M0", "kapsama80"))} olmuştur ({{EK:olasiliksal}}).'),
 ] + ([O(f'Kapsama oranları adlandırılan %80 düzeyinin üzerindedir, çünkü kesikli ve seyrek talepte aralık sınırları tam sayıdır ve tam pencereli gözlemlerin {yz(_sifir_test)} kadarında gerçekleşen talep sıfırdır.')] if min(ol("M8", "kapsama80"), ol("M0", "kapsama80")) > 0.85 else []) + [
  O('Hipotez sınamalarının sonuçları {T:hipotez_ozet} içinde özetlenmiştir.'),
 ]),
 ('table', 'hipotez_ozet'),

 ('h1', '5. Tartışma'),
 ('h2', '5.1. Geri kazanım ve kıyasın seçimi'),
 ('p', [
  O('Deney düzeni, satışı talep sayan modelin eğitim penceresindeki yanlılığını tanım gereği kayıp talep payına eşitlemektedir.'),
  A('Literatürdeki yanlılık sonucu örneklem dışı tahmine ilişkindir ve yanlılığı tükenme sıklığına bağlamaktadır.', 'wecker78',
    'The forecasting bias that results and the effect on the prediction error variance are explored and are seen to depend on the frequency of stockouts'),
  O('Buradaki doğrulama aynı mekanizmanın deney içinde beklendiği gibi çalıştığını göstermekte, yeni bir ampirik sonuç olarak sunulmamaktadır.'),
  A('Saatlik etiketli veride yeniden sansürlenmiş talepteki yanlılığın büyük bölümünü gideren karar destek yaklaşımı, etiketin güvenilir olduğu bir veri yapısına dayanmaktadır.', 'yin26',
    'treats stockout-flagged observations as lower bounds ... reduces re-censored demand bias from −8.1% to −1.3%'),
  O('Günlük gün sonu kaydından türetilen bayrakla ulaşılan geri kazanım aynı yöndedir, bayrağın ölçüm anı denetimi ise bu veri yapısında ek bir koşul olarak öne çıkmaktadır.'),
 ]),
 ('p', [
  O('Kıyas modelinin seçimi, havuzlu modelin üstünlüğüne ilişkin sonucu belirlemektedir.'),
  A('Küresel yöntemlerin türdeş olmayan seri kümelerinde verdiği doğruluk, seriler arası bilgi paylaşımının seyrek seride kazanç getirebileceğine işaret etmektedir.', 'montero21',
    'Global methods that fit a single forecasting method to all time series in a set have recently shown surprising accuracy, even when forecasting large groups of heterogeneous time series.'),
  A('Havuzlamanın başarısı verinin niteliklerine ve ortak etkenlere bağlıdır.', 'fildes22',
    'success depends on the data characteristics and common factors influencing sales and potential demand'),
  O('Çalışmanın iki kıyası bu koşulluluğu somutlaştırmaktadır: aynı mimariyle kurulan kıyas havuzlu modeli, serinin kendi ortalamasıyla kurulan kıyas seri içi yöntemleri öne çıkarmaktadır.' if _ks0_iyi else
    'Çalışmanın iki kıyası aynı sonucu vermekte ve havuzlu modelin üstünlüğü kıyasın kuruluşundan bağımsız kalmaktadır.'),
  O('Kazancın havuzlamaya ve sansür düzeltmesine bölüştürülmesi de seçilen kıyasa ve bölüştürme sırasına koşulludur.'),
  A('Yöntemlerin tam veriden ve yapay olarak kesilmiş veriden elde edilen tahminlerle karşılaştırıldığı düzen tek bir kıyasa dayanmaktadır.', 'agrawal96',
    "The method's effectiveness is demonstrated by comparing parameter estimates from the complete data set to estimates obtained by artificially truncating the data to simulate lost sales."),
  O('İkinci ve mimariden bağımsız bir kıyasın eklenmesi, aynı düzenin yorumunu daraltan bir denetim işlevi görmektedir.'),
 ]),
 ('h2', '5.2. Silme, sansürlü olabilirlik ve seri nitelikleri'),
 ('p', [
  O('Sansürlü olabilirliğin silmeye göre kazancı, bayraklı günlerin taşıdığı bilgiyle sınırlıdır.'),
  A('Kayıp satış dönemlerinde bilinen tek şey talebin satıştan büyük olduğudur.', 'nahmias94',
    'In periods when lost sales occur demand is not observed; one knows only that demand is larger than sales.'),
  O('Satışı sıfır olan bayraklı gün bu alt sınır bilgisini de taşımamaktadır ve stok devir hızı düşük ürünlerde bayraklı günlerin çoğu bu türdendir.'),
  A('Kesikli talepte kayıp satış göstergesinin varlığı etkin keşif ihtiyacını büyük ölçüde ortadan kaldırmaktadır.', 'besbes13',
    'in the discrete demand case, the need for active exploration almost disappears as soon as a lost sales indicator (that records whether demand was censored or not) becomes available, in addition to the censored demand samples'),
  O('Bulgular göstergenin değerini onaylamakta, göstergenin olabilirliğe alt sınır olarak girmesinin bayraklı günleri silmeye göre ek bir kazanç sağladığını ortaya koymaktadır.' if _L_ustun else
    'Bulgular göstergenin değerini onaylamakta, göstergeyi kullanma biçimleri arasındaki farkın ise seyrek talepte daraldığını ortaya koymaktadır.'),
] + ([O('Kazanç toplam düzeyde ve kıyas sapmasında ortaya çıkmakta, seri düzeyindeki hatada ve gerçekleşen test talebine uzaklıkta ise havuzlu silme modeli daha düşük değer vermektedir.')] if (_L_ustun and _L_ters) else []) + [
  A('Stok devir hızı düşük ürünler için esnek dağılımlı modellerin önerilmesi, seri düzeyindeki belirsizliğin tahmin dağılımına taşınması gereğiyle uyumludur.', 'snyder12',
    'We conclude that inventory planning should be based upon dynamic models using distributions that are more flexible than the traditional Poisson scheme.'),
  O('Seri niteliklerinin kazancı sınırlı ölçüde açıklaması, düzeltmenin değerinin önceden hangi seride ortaya çıkacağını kestirmeyi güçleştirmektedir.'),
 ]),
 ('h2', '5.3. Stok etiketi hatasının yönü'),
 ('p', [
  O('Etiket hatasının türü, sansür düzeltmesinin talebi hangi yönde kaydıracağını belirlemektedir.'),
  A('Stok belirsizliğinin hesaba katılmaması talep tahmininde sistematik aşağı yönlü yanlılık doğurmaktadır.', 'mersereau15',
    'When the firm does not account for inventory uncertainty when estimating demand, we discover and characterize a systematic downward bias in demand estimation'),
  O('Yanlış negatif etiket altındaki bulgular bu sonuçla aynı yöndedir.' if all(x['fark'] < 0 for x in _fn) else 'Yanlış negatif etiket altındaki bulgular bu sonuçtan ayrılmaktadır.'),
  O('Yanlış pozitif etiket ters yönde bir kayma üretmekte ve sansür düzeltmesi hatalı bayrak karşısında talebi olduğundan büyük göstermektedir.' if all(x['fark'] > 0 for x in _fp) else
    'Yanlış pozitif etiketin etkisi oranlara göre değişmektedir.'),
  A('Mağaza stok kayıtlarının büyük bölümünün hatalı çıkması, etiket hatasının uygulamada istisna sayılamayacağını düşündürmektedir.', 'dehoratius08',
    'Examining nearly 370,000 inventory records from 37 stores of one retailer, we find 65% to be inaccurate.'),
  A('Fark edilmeyen küçük stok kayıpları kayıtta stok görünen fakat rafta bulunmayan ürünler üretmektedir.', 'kang05',
    'even a small rate of stock loss undetected by the information system can lead to inventory inaccuracy that disrupts the replenishment process and creates severe out-of-stock situations'),
  A('Analitik yaklaşımların teknolojinin sağladığı görünürlüğün yerini tutabileceği görüşü, küçük bir denetim örnekleminin karışım modeline taşıdığı bilgiyle sınırlı bir destek bulmaktadır.', 'chen15',
    'intelligent analytical approaches can potentially substitute for visibility provided by technology'),
  O('Hata payı satış ve bayrak verisinden tahmin edilemediği için fiziksel sayım bu yaklaşımın zorunlu girdisidir.'),
  A('Fiziksel stok düzeyine dair olasılık dağılımının stok denetimi politikalarına temel alınması, karışım modelinin gereksindiği sayımın hangi ürünlerde yapılacağını seçmek için bir yol sunmaktadır.', 'dehoratius08b',
    'We also demonstrate the use of this distribution as the basis for practical replenishment and inventory audit policies'),
 ]),
 ('h2', '5.4. Kuramsal değerlendirme'),
 ('p', [
  O('Bulgular, kayıt kalitesinden karar faydasına uzanan bilgi zincirinin halkalarını bir mekanizma yorumu olarak desteklemektedir.'),
  A('Bilgi işleme görüşü bilgi sistemlerini belirsizliği yöneten örgütsel müdahaleler arasında saymaktadır.', 'galbraith74',
    'The framework provides a basis for integrating organizational interventions, such as information systems and group problem solving, which have been treated separately before.'),
  O('Stok kaydı talep belirsizliğini azaltan bir bilgi kaynağıdır, katkısı ise kaydın ölçüm anının bilinmesine ve etiketin doğruluğuna bağlı kalmaktadır.'),
  A('Veri kalitesi yöntemlerinin veri kalitesi boyutları üzerinden sınıflandırılması, aynı kaydın farklı boyutlarda farklı sonuç verebileceğini hatırlatmaktadır.', 'batini09',
    'Methodologies are compared along several dimensions, including the methodological phases and steps, the strategies and techniques, the data quality dimensions, the types of data, and, finally, the types of information systems addressed by each methodology.'),
  O('Stok kaydı akış tutarlılığı boyutunda yüksek uyum verirken sansür bayrağının doğruluğu ayrı bir denetim gerektirmektedir.'),
  A('Bilgi sistemleri başarı modeli başarıyı çok boyutlu bir bağımlı değişken saymaktadır.', 'delone03',
    'Ten years ago, we presented the DeLone and McLean Information Systems (IS) Success Model as a framework and model for measuring the complex-dependent variable in IS research.'),
  O('Geri kazanımdaki iyileşmenin maliyete aynı ölçüde yansımaması, bilgi kalitesi ile net fayda arasındaki bağın doğrudan kurulamayacağını düşündürmektedir.' if not dk('H5') else
    'Geri kazanımdaki iyileşmenin maliyete yansıması, bilgi kalitesi ile net fayda arasındaki bağla uyumludur.'),
  O('Çalışma kuramları sınamamakta, sansürlü talep bulgularını bu çerçevelerin diliyle yorumlamaktadır.'),
 ]),
 ('h2', '5.5. Yönetsel değerlendirme'),
 ('p', [
  O('Uygulayıcı için ilk adım modelin seçimi olmamakta, stok kaydının denetimi olmaktadır.'),
  O('Kaydın gün içindeki ölçüm anı ve sıfır stokun kayda geçme biçimi bilinmeden kurulan sansür bayrağı düzeltmenin yönünü tersine çevirebilmektedir.'),
  O('Modellerin gerektirdiği veri ve denetimler {T:uygulama} içinde özetlenmiştir.'),
  O(('Stok etiketinin yüksek oranda yanlış pozitif hata taşıdığı bir kayıt sisteminde küçük bir fiziksel sayım örneklemi düzeltmenin yukarı yönlü kaymasını sınırlamaktadır.' if len(_fp_kucuk_destek) < 2 else
     'Stok etiketinin yanlış pozitif hata taşıdığı bir kayıt sisteminde küçük bir fiziksel sayım örneklemi düzeltmenin yukarı yönlü kaymasını sınırlamaktadır.') if dk('H4b') else
    'Stok etiketinin hata taşıdığı bir kayıt sisteminde fiziksel sayım örneklemi düzeltmenin yönünü denetlemenin aracıdır.'),
  A('Tahmin doğruluğu ile stok performansı arasındaki bağın zayıf kalabildiği sonucu, karar katmanının ayrıca sınanması gereğini desteklemektedir.', 'theodorou25',
    'this relationship may often be weak'),
  O('Talep düzeyinin mevsim sonunda düştüğü dönemlerde sansür düzeltmesi tek başına maliyet kazancı üretmemekte ve yenileme kararından önce bir düzey düzeltmesi gerekmektedir.'),
 ]),
 ('table', 'uygulama'),
 ('h2', '5.6. Sınırlılıklar ve takip eden araştırmalar'),
 ('p', [
  O('Sonuçların geçerlilik alanı veri setinin ve deney düzeninin özellikleriyle sınırlıdır.'),
  O('Verinin kökeni sağlayıcı beyanına dayanmaktadır ve iç tutarlılık sınamaları, birbirine bağlı satış ile stok üreten ortak bir benzetimi dışlayamamaktadır.'),
  O('Veri tek bir işletmenin tek satış kanalından gelmekte ve serilerin çoğu stok devir hızı düşük ürünlere ait olmaktadır.'),
  O('Referans talep, pozitif stoklu günlerde satışın talebe eşit olduğu varsayımına dayanan bir vekildir.'),
  O('Eğitimde en az bir satış koşulu ortalamaya dönüş yaratmakta, tam pencereli kümenin üyeliği başlangıç noktasında bilinmeyen test dönemi stok durumuna bağlı kalmaktadır.'),
  O('Koşullu geriye dönük benzetimde hedef stok test penceresindeki bilinen gün sayısıyla ölçeklenmektedir ve bu bilgi başlangıç noktasında bilinmemektedir.'),
  O('TB kıyası M8 mimarisini paylaşmakta ve KS ölçütüne dayanan sonuçlar bu kıyasa koşullu kalmaktadır.'),
  O('Yenileme benzetimi anında teslim, serbest sipariş büyüklüğü ve ikamesiz talep varsayan yalın bir haftalık düzendir.'),
  O('Önyükleme aralıkları havuzlu modellerin tahmin edilen ortak parametrelerine koşulludur ve seri örneklemesinden doğan belirsizliği yansıtmaktadır.'),
 ]),
 ('p', [
  O('Başka araştırmalar düzeni saatlik stok kaydı ya da fiziksel sayım içeren verilerde yineleyerek referans talep vekilini bağımsız bir ölçümle sınayabilir.'),
  O('Stok devir hızı yüksek ürünlerde satışlı bayraklı günlerin payı yükseldiği için sansürlü olabilirliğin silmeye göre kazancı bu ürünlerde yeniden ölçülebilir.'),
  O('Takvim etkisini ve ürün yaşam döngüsünü karar katmanına taşıyan bir düzey düzeltmesi, geri kazanım ile maliyet arasındaki bağın daha sıkı sınanmasını sağlayabilir.'),
  O('Etiket hata payının stok düzeyini de modelleyen bir olabilirlikle veriden tahmin edilmesi denetim ihtiyacını azaltabilecek bir araştırma yönüdür.'),
 ]),

 ('h1', '6. Sonuç'),
 ('p', [
  O('Çalışma, günlük satış ve gün sonu stok kayıtlarından gizil talebi öğrenen yöntemleri denetlenebilir bir yeniden sansürleme düzeninde sınamıştır.'),
  O('Stok kaydının gün sonu ölçümü olduğu stok akışı özdeşliğiyle doğrulanmış ve sansür bayrağı bu sonuca dayandırılmıştır.'),
  O('Deney düzeni beklenen mekanizmayı üretmiş, satışı talep sayan modelin yanlılığı sansür şiddetiyle birlikte büyümüştür.'),
  O(('Havuzlu sansürlü model toplam talep düzeyini bütün kıyas modellerinden düşük mutlak yanlılıkla geri kazanmıştır.' if dk('H2a') else
     f'Havuzlu sansürlü model toplam talep düzeyini düşük bir mutlak yanlılıkla geri kazanmış, üstünlüğü {liste(_gy_zayif)} {"modeline" if len(_gy_zayif) == 1 else "modellerine"} karşı anlamlı çıkmamıştır.')),
  O(('Modelin tam bilgili tahmine yakınlığı aynı mimariyle kurulan kıyasa göre ölçüldüğünde bütün kıyas modellerinden iyidir ve bu sonuç kıyasa koşulludur.' if dk('H2b') else
     'Modelin tam bilgili tahmine yakınlığı aynı mimariyle kurulan kıyasa göre bütün kıyas modellerinden anlamlı biçimde iyi çıkmamıştır.')
    + (' Havuzlama yapmayan kıyasla sıralama tersine dönmektedir.' if _ks0_iyi else ' Havuzlama yapmayan kıyas da aynı sıralamayı vermektedir.')),
  O(f'Aynı kıyasla ölçülen kazancın {yz(_KB["mimari_pay"], 0)} kadarı havuzlu mimariye, kalan bölümü sansür düzeltmesine düşmektedir.'),
 ]),
 ('p', [
  O(('Sansür düzeltmesinin kazancı bayraklı gün oranıyla birlikte büyümüş, sonuç kümeleme tercihine ve gözlem kümesine duyarlı kalmıştır.' if ((_p_iki is not None and _p_iki >= 0.05) or _h_tam[2] >= 0.05) else
     'Sansür düzeltmesinin kazancı bayraklı gün oranıyla birlikte büyümüştür.') if dk('H3') else
    'Sansür düzeltmesinin kazancı ile bayraklı gün oranı arasında anlamlı bir ilişki bulunmamıştır.'),
  O('Etiket hatasının türü düzeltmenin yönünü belirlemiştir: yanlış negatif hata talebi aşağı, yanlış pozitif hata yukarı kaydırmaktadır.' if dk('H4a') else
    'Etiket hatasının türüne göre beklenen kayma altı koşulun tamamında doğrulanmamıştır.'),
  O(('Denetim örneklemiyle beslenen karışım modeli %20 yanlış pozitif hata altında kaymayı azaltmıştır ve sonuç bu hata oranıyla sınırlıdır.' if len(_fp_kucuk_destek) < 2 else
     'Denetim örneklemiyle beslenen karışım modeli üç yanlış pozitif hata oranında da kaymayı azaltmıştır.') if dk('H4b') else
    'Denetim örneklemiyle beslenen karışım modeli %20 yanlış pozitif hata altında anlamlı bir iyileşme sağlamamıştır.'),
  O('Hata payı bu olabilirlik yapısında satış ve bayrak verisinden tahmin edilememekte, dışsal bir sayım gerektirmektedir.'),
  O('Geri kazanımdaki iyileşme haftalık yenileme maliyetine yansımıştır.' if dk('H5') else
    'Geri kazanımdaki iyileşme haftalık yenileme maliyetine aynı ölçüde yansımamış, maliyet sonucu başlangıç noktasındaki takvim ve seçim etkilerine göre değişmiştir.'),
  O('Doğal veride tahmin edilen kayıp talep sansür bayrağının tanımına duyarlı kalmıştır.'),
 ]),
 ('p', [
  O('Çalışmanın literatüre katkısı, günlük stok kaydından türetilen sansür bayrağını veriden denetleyen ve kazancı iki ayrı kıyasla bölüştüren yeniden üretilebilir bir sınama düzenidir.'),
  O('Uygulayıcı açısından sonuç, sansür düzeltmesinden önce stok kaydının ölçüm anının ve etiket doğruluğunun denetlenmesi gerektiğidir.'),
  O('Sonuçlar tek bir açık veri setindeki stok devir hızı düşük ürünler için geçerlidir ve stok devir hızı yüksek ürünlerde, saatlik stok kaydı taşıyan verilerde yeniden sınanması gerekmektedir.'),
 ]),
]
