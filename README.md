# Stok tükenmesinin gizlediği perakende talebinin tahmini: yeniden üretim paketi

Bu depo, "Stok Tükenmesinin Gizlediği Perakende Talebinin Günlük Satış ve Stok Kayıtlarından Tahmini" başlıklı makalenin
bütün analizlerini ham veriden başlayarak yeniden üretmek için gereken kodu, veri kartını, ara çıktıları ve ek tabloları içerir.

*Estimating Retail Demand Hidden by Stockouts from Daily Sales and Stock Records: replication package. All code, the
dataset card, intermediate outputs and appendix tables are provided. Text is in Turkish.*

## Veri

- Kaynak: Smith, J. (2026). *Retail Transactions and Stocks Data* (V1). Mendeley Data. https://doi.org/10.17632/27x8mjm8k4.1
- Lisans: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ham zip dosyası `veri/` klasöründe değiştirilmeden saklanmıştır ve sağlayıcının CC BY 4.0 lisansına tabidir.
- Veri kartı: [`VERI_KARTI.md`](VERI_KARTI.md) (kimlik, SHA-256 özet değerleri, kapsam, alan sözlüğü, ölçüm anı denetimi, kalite bayrakları, sentetik veri sınaması, kullanım sınırları).

## Klasörler

| Klasör | İçerik |
|---|---|
| `analiz/` | Bütün betikler. Makaledeki her sayı `cikti/*.json` dosyalarından otomatik okunur. |
| `cikti/` | `veri_bilgi.json`, `denetim.json`, `ek_denetim.json`, `fiyat_durumu.json`, `sentetik_test.json`, `yakinsama_sinama.json`, `sonuclar.json`, `ek_sinama.json`, `kanit_raporu.csv`, panel dosyaları (`panel.npz`, `panel_ham.npz`, `seriler.csv`), `sekil/` (600 dpi, siyah beyaz), `log/` (her deney koşusunun kaydı ve yakınsama tanıları). |
| `ekler/` | Ek tablolar (`Ek_Tablolar.docx` ve her tablo için CSV). |
| `literatur/` | Atıf yapılan her DOI için Crossref veya DataCite kaydı (`cr/`), atıf yapılan DOI listesi (`dois.txt`), kanıt pasajı aranan kaynakların özet metninin alındığı adres (`ozet/*.kaynak`), literatür tarama kaydı (`tarama_kaydi.json`). Yayıncı hakları nedeniyle özet metinlerinin kendisi depoya konmamıştır. |
| `veri/` | Ham veri zip dosyası. |

## Modeller

| Ad | Tanım |
|---|---|
| M0 | Satışı talep sayan model |
| M1 | Sansür bayraklı günleri silen model |
| M2 | Hareketli pencere ortalamasıyla atama |
| M3 | Seri içi sansürlü Poisson olabilirliği |
| M4 | Çarpım limit (Kaplan-Meier) tahmin edicisi |
| M5 | Sansürlü üstel düzeltme |
| M6 | Gama önselli düzenlileştirilmiş seri içi sansürlü Poisson |
| M7 | Talep olasılığını her dönem güncelleyen aralıklı talep yöntemi (sansür bayrağını kullanmaz) |
| M8 | Havuzlu sansürlü Poisson-gama ampirik Bayes modeli |
| M8S, M8L, M8H, M8K, M8Z, M8D, M8R | M8 sürümleri: sansürü yok sayan, bayraklı günleri silen, hiyerarşisiz, ortak değişkensiz, sıfır şişkin, haftalık düzeyli, etiket hatası karışımlı |
| TB, TB0, TK | Tam bilgili eğitim kıyası (M8 mimarisi), havuzsuz tam bilgili kıyas, test kıyası |

## Betikler

| Betik | Görev |
|---|---|
| `literatur_tarama.py` | Crossref sorgularıyla literatür taramasını yapar ve `literatur/tarama_kaydi.json` dosyasını yazar (ağ bağlantısı gerektirir). `--guncelle` seçeneği saklanan kayıtlarla eşleşmeleri ağ bağlantısı olmadan yeniden kurar. |
| `kaynak_indir.py` | Atıf yapılan kaynakların künye kayıtlarını ve özet metinlerini indirir (ağ bağlantısı gerektirir). |
| `kaynaklar.py` | Kaynak anahtarı ile DOI eşlemesi, `literatur/cr/` kayıtlarından APA kaynakça satırı. `LIT` ortam değişkeni literatür klasörünü değiştirir. |
| `veri_hazirla.py` | Ham dosyalardan mağaza × ürün × gün panelini kurar. |
| `denetim.py` | Stok kaydının ölçüm anını stok akışı özdeşliğiyle sınar, örtük sıfır kuralını ve SR1–SR3 sansür tanımlarını uygular. |
| `ek_denetim.py` | Denetim paydasının kuruluşu, aynı paydada eşleşme oranları, iade payları, iç boşluklar, sansür riskli günlerin satış durumu, SR4 ve SR5 tanımları, stok devir hızı. |
| `fiyat_durumu.py` | Stok dosyasındaki fiyat durumu alanını satış dosyasındaki satış türüyle karşılaştırır. |
| `sentetik_test.py` | Kimlik, iade-satış bağı (plasebo sınaması), takvim, fiyat, dağılım ve operasyon sınamaları. |
| `modeller.py` | M0–M7 kıyas modelleri ve M8 ailesi (seçim koşullu marjinal olabilirlik, sınırlı bellekli BFGS, analitik gradyan, yakınsama tanıları). |
| `benzetim.py` | Kontrollü yeniden sansürleme benzetimi: stok kapasitesi, başlangıç noktasından önce kapanmış stoksuz dönemlerden süre havuzu, ortak rastgele sayılar. |
| `deney.py` | Bir senaryo ve başlangıç noktası için bütün modelleri çalıştırır. Senaryolar: `S_*` sansür şiddeti, `N_*` etiket gürültüsü, `D_CR*` doğal veri sansür tanımları. Ortam değişkenleri: `LTR` eğitim penceresi, `PATIKA` ek rastgele patika, `SURE` süre havuzu, `MAXITER` yineleme sınırı, `SIKI` sıkı referans gün tanımı, `ACIK` mağazanın bütün ürünlerinde satışın sıfır olduğu günleri referans günlerden çıkaran tanım. Tohum 20260427. |
| `deneyler.sh` | Bütün deney koşularını paralel çalıştırır, çıktısı bulunan koşuyu atlar. |
| `yakinsama_sinama.py` | Analitik gradyanı sayısal yönlü türevle karşılaştırır ve yineleme sınırına duyarlılığı bir alt örnekte sınar. |
| `istatistik.py` | Ölçütler, iki aşamalı hiyerarşik önyükleme (B = 1000), tek yönlü olasılık değerleriyle kesişim-birleşim sınaması, Holm düzeltmesi, kıyas sapmasının sıralı bölüştürülmesi, heterojenlik regresyonu, başlangıç noktası düzeyinde farklar. Eksik ya da bozuk koşu dosyasında hata verir ve kullanılan dosyaların kaydını `sonuclar.json` içine yazar. |
| `ek_sinama.py` | Test penceresindeki talep değişiminin takvim ve seçim bileşenleri, doğal stoksuz dönemlerin sayımı, referans günlerin sıkı tanımı, mağazanın satışsız günleri, taşınan fiyat durumunun gün sayısı. |
| `sekil_kavram.py`, `sekiller.py` | Şekil 1–5. |
| `sayilar.py` | Analiz çıktılarını (`CIKTI` ortam değişkeni, varsayılan `cikti/`) okur ve sayıları Türkçe yazım biçimine çevirir. |
| `icerik_*.py`, `tablolar*.py`, `numaralama.py`, `olustur.py` | Makale metni, tablolar, numaralama ve dergi şablonu üzerine Word çıktısı. Metindeki her sayı `sayilar.py` üzerinden analiz çıktılarından okunur. |
| `baslik_sayfasi.py` | Kör değerlendirme sürecinden ayrı yüklenen başlık sayfası. |
| `ek_tablolar.py` | Ek tabloları Word dosyası ve her tablo için CSV olarak yazar. |
| `kanit.py` | Her atıflı cümlenin destekleyen pasajını kaynağın özet metninde birebir arar ve sonucu `cikti/kanit_raporu.csv` dosyasına yazar. Sonuç üç sınıfta verilir: eşleşti, özet metni yok, pasaj bulunamadı. Eşleşmeyen cümle varsa betik 1 koduyla çıkar. |

## Çalıştırma

Python 3.13 ile sınanmıştır (kütüphane sürümleri `gereksinimler.txt` dosyasında ve makalenin yazılım ek tablosunda verilmiştir).

```
pip install -r gereksinimler.txt
unzip veri/Retail_Transactions_and_Stocks_Data.zip -d veri/ham
bash analiz/yeniden_uret.sh "veri/ham/Retail Transactions and Stocks Data" cikti_yeni teslim_yeni [dergi_sablonu.docx]
```

Şablon verilmezse analizler, şekiller ve ek tablolar üretilir, makale ve başlık sayfası adımları atlanır. Doksan deney koşusu dört çekirdekli bir ortamda dört paralel süreçle toplam 33 süreç saati tutmuştur (yaklaşık 9 saat) ve süreç başına 3 ile 4 GB bellek kullanır. Bellek 16 GB altındaysa `deneyler.sh` ikinci bağımsız değişkeniyle paralel süreç sayısı düşürülmelidir. Başarısız bir koşu olursa `deneyler.sh` koşunun adını yazar ve betik durur. Betik yeniden çalıştırıldığında çıktısı bulunan koşular atlanır. Bütün koşuların durumu `cikti_yeni/log/deneyler_ozet.txt` dosyasında tutulur.

Ara deney dosyaları (`cikti/deney/*.npz`) boyutları nedeniyle depoya eklenmemiştir ve `deneyler.sh` tarafından yeniden üretilir. Bu dosyalara `istatistik.py` ve `ek_sinama.py` ihtiyaç duyar. Şekil, ek tablo ve metin adımları depodaki `cikti/` klasörüyle doğrudan çalışır:

```
cd analiz
python3 -I sekiller.py ../cikti ../sekil_yeni
CIKTI=../cikti python3 -I ek_tablolar.py ../ekler_yeni
```

Word çıktısındaki denklemler için sistemde pandoc kurulu olmalıdır.

### Kaynak-kanıt denetimi

`kanit.py` özet metinlerini `literatur/ozet/<doi>.txt` dosyalarından okur. Bu metinler yayıncı hakları nedeniyle depoda tutulmaz. Denetimi yinelemek için önce özetler indirilir:

```
cd analiz
python3 -I kaynak_indir.py ../literatur
CIKTI=../cikti python3 -I kanit.py
```

Özet metni indirilemeyen kaynak raporda "özet metni yok" sınıfında görünür. Pasaj eşleşmesi pasajın kaynakta birebir geçtiğini gösterir, cümlenin kapsamı ayrıca okunarak denetlenmelidir. Depodaki `kanit_raporu.csv` dosyası son denetimin sonucudur.

## Lisans

Kod [MIT lisansı](LICENSE) ile, çıktılar ve ek tablolar CC BY 4.0 ile paylaşılmaktadır. Ham veri sağlayıcının CC BY 4.0 lisansına tabidir.

## Atıf

Şahin, M. (2026). Stok tükenmesinin gizlediği perakende talebinin günlük satış ve stok kayıtlarından tahmini. *Journal of Investigations on Engineering & Technology*, *9*(1), 52–89. https://doi.org/10.5281/zenodo.25766210

Veri setini kullanırken lütfen veri sağlayıcısına da atıf yapınız.
