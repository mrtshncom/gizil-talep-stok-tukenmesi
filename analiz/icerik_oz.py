# -*- coding: utf-8 -*-
"""Öz ve Abstract. Sayılar ve hipotez kararları analiz çıktılarından okunur."""
from sayilar import *
from icerik_oz_sabit import BASLIK_TR, BASLIK_EN, KISA_BASLIK, AK_TR, AK_EN, BEYAN, DEPO
from tablolar_sonuc import hipotez_kararlari, KIYAS

_S = R['S_orta']; _O = _S['olcut']; _KB = _S['ks_bolusum']; _K = hipotez_kararlari()
def _dk(kod): return _K[kod][0] == 'Doğrulandı'
_SEV = ['S_dusuk', 'S_orta', 'S_yuksek']
_m0 = [R[s]['olcut']['M0']['gk_yanlilik'] for s in _SEV]
_tb0_ters = any(_O[m]['ks_TB0'] < _O['M8']['ks_TB0'] for m in KIYAS)
_c = {m: _O[m]['maliyet90'] for m in ('M0', 'M8S', 'M8')}
_KRG = _S['karsilastirma']['gk_yanlilik_mutlak']
_n_ust = sum(1 for m in KIYAS if _KRG[m]['fark'] < 0 and _KRG[m]['p'] < 0.05)
_SAYI_TR = ['hiçbir', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz']
_SAYI_EN = ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight']
_h4b_dar = sum(R['gurultu'][f'FP{e}']['fark']['gk_yanlilik']['ust'] < 0 for e in ('05', '10')) < 2
_pk = EK['payda_kurulus']['ardisik_net_sifirdan_farkli']; _es = EK['ayni_gun_esles_ayni_payda']

def _en(x, d=1):
    v = x * 100
    return ('−' if v < 0 else '') + f'{abs(v):.{d}f}%'
def _ens(x, d=2): return ('−' if x < 0 else '') + f'{abs(x):.{d}f}'

# Öz metnindeki sözle yazılmış yargılar analiz çıktılarıyla sınanır; çıktı değişirse üretim durur.
assert _n_ust == 6 and _dk('H2b') and _tb0_ters and _dk('H4a')
assert all(x < 0 for x in _m0) and _O['M8']['gk_yanlilik'] < 0

OZ_TR = (
    'Perakende sektöründe stok tükendiğinde satış kayıtları talebin alt sınırına dönüşmekte ve satışla eğitilen modeller talebi sistematik olarak eksik öğrenmektedir. '
    f'Bu çalışma, {n(V["magaza"])} mağaza ve {n(V["sku"])} stok biriminden oluşan açık erişimli bir veri setinde, stok tükenmesinin gizlediği talebin günlük satış ve gün sonu stok kayıtlarından tahmin edilmesini değerlendirmektedir. '
    f'Stok kayıtlarının gün sonu ölçümü olduğu stok akışı özdeşliğiyle denetlenmiş (net hareketi sıfırdan farklı {n(_pk)} ardışık çiftin {yz(_es)}’ünde eşleşme sağlanmıştır) '
    've pozitif stoklu günlerin satışlarından kurulan referans talep, verinin kendi stok kapasiteleri ile tükenme süreleri kullanılarak yeniden sansürlenmiştir. '
    f'Deneyler, satışı talep sayan modellerin kayıp talep payına eşit, sansür şiddetine göre {yz(_m0[0])} ile {yz(_m0[2])} arasında değişen aşağı yönlü bir yanlılığa uğradığını göstermektedir. '
    f'Havuzlu sansürlü ampirik Bayes modeli orta şiddetteki yanlılığı {yz(_O["M8"]["gk_yanlilik"])}’e indirerek sekiz kıyas modelinin {_SAYI_TR[_n_ust]}sında mutlak yanlılık bakımından anlamlı üstünlük sağlamıştır. '
    'Model kendi mimarisindeki tam bilgili kıyasa bütün kıyas modellerinden yakın olsa da, havuzlama yapmayan kıyasla sıralamanın tersine dönmesi '
    f'elde edilen kazancın {yz(_KB["mimari_pay"], 0)}’inin havuzlama mimarisinden kaynaklandığını göstermektedir. '
    'Stok etiketi hataları tahminleri ciddi biçimde saptırmaktadır. '
    'Seyrek satılan ve stok devir hızı düşük ürünler için geçerli olan bu bulgular, model seçimi öncesinde stok kayıt doğruluğu ile ölçüm anının denetlenmesinin kritik önemini vurgulamaktadır.')

OZ_EN = (
    'When a retail item stocks out, sales records become a lower bound on demand, and models trained on sales systematically underestimate demand. '
    f'Using an open-access dataset of {V["magaza"]} stores and {V["sku"]:,} stock keeping units, this study evaluates the estimation of demand hidden by stockouts from daily sales and end-of-day stock records. '
    f'A stock-flow identity was used to verify that stock records are end-of-day measurements (agreement in {_en(_es)} of the {_pk:,} consecutive pairs with nonzero net movement), '
    'and reference demand built from sales on days with positive stock was re-censored using the stock capacities and stockout durations observed in the data. '
    f'The experiments show that models treating sales as demand incur a downward bias equal to the lost demand share, ranging from {_en(_m0[0])} to {_en(_m0[2])} depending on censoring severity. '
    f'The pooled censored empirical Bayes model reduced the bias at medium severity to {_en(_O["M8"]["gk_yanlilik"])} and achieved a significant advantage in absolute bias over {_SAYI_EN[_n_ust]} of the eight benchmark models. '
    'Although the model is closer than every benchmark model to the full-information reference of its own architecture, the reversal of the ranking under a pooling-free reference '
    f'shows that {_en(_KB["mimari_pay"], 0)} of the gain stems from the pooling architecture. '
    'Stock label errors severely distort the estimates. '
    'These findings, which hold for sparsely sold items with low inventory turnover, underline the critical importance of auditing stock record accuracy and the timing of measurement before model selection.')
