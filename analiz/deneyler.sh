#!/bin/bash
# Bütün deney koşularını paralel çalıştırır. Kullanım: bash deneyler.sh <cikti_klasoru> [paralel_sayi] [agir_paralel_sayi]
# Çıktısı bulunan koşu atlanır. Başarısız koşu varsa adları yazılır ve betik 1 koduyla çıkar.
# Bellek yükü yüksek koşular (yanlış pozitif etiket senaryoları) ikinci paralel sayısıyla çalıştırılır (varsayılan: paralel_sayi - 1).
# Süreç başına bellek kullanımı 3 ile 4 GB arasındadır.
# Koşu satırı: eğitim_penceresi senaryo başlangıç ek_patika süre_havuzu yineleme_sınırı referans_gün_tanımı ("-": varsayılan, siki, acik)
set -e
cd "$(dirname "$0")"
C=$1; P=${2:-4}; PA=${3:-$(( P > 1 ? P - 1 : 1 ))}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$C/deney" "$C/log"
export C
tek() {
  read -r L s k p u mi sk <<< "$1"
  ad="${s}_k${k}"
  [ "$L" != 112 ] && ad="${ad}_L${L}"
  [ "$p" != 0 ] && ad="${ad}_p${p}"
  [ "$u" != kapali ] && ad="${ad}_${u}"
  [ "$mi" != - ] && ad="${ad}_i${mi}"
  [ "$sk" != - ] && ad="${ad}_${sk}"
  if [ -f "$C/deney/$ad.npz" ]; then echo "var $ad"; return 0; fi
  if [ "$mi" != - ]; then export MAXITER=$mi; fi
  if [ "$sk" = siki ]; then export SIKI=1; fi
  if [ "$sk" = acik ]; then export ACIK=1; fi
  if LTR=$L PATIKA=$p SURE=$u python3 -I deney.py "$C" "$s" "$k" > "$C/log/$ad.log" 2>&1; then echo "bitti $ad"; else echo "HATA $ad"; fi
}
export -f tek
kos() { xargs -P "$1" -I{} bash -c 'tek "{}"'; }
: > "$C/log/deneyler_ozet.txt"

# 1) ana senaryolar: sansür şiddeti ve yanlış negatif etiket
{
  for s in S_orta S_dusuk S_yuksek N_FN20 N_FN10 N_FN05; do for k in 0 1 2 3; do echo "112 $s $k 0 kapali - -"; done; done
} | kos "$P" | tee -a "$C/log/deneyler_ozet.txt"

# 2) yanlış pozitif etiket senaryoları: etiket hatası karışımı süreç başına daha çok bellek kullanır
for s in N_FP20 N_FP10 N_FP05; do for k in 0 1 2 3; do echo "112 $s $k 0 kapali - -"; done; done | kos "$PA" | tee -a "$C/log/deneyler_ozet.txt"

# 3) doğal veri ve duyarlılık: sansür tanımları, 56 günlük pencere, iki ek rastgele patika, sağdan sansürlü süre havuzu,
#    sıkı referans gün tanımı, mağazanın satışsız günlerinin dışarıda bırakıldığı tanım, yineleme sınırı, sıfır şişkin sürüm
{
  for s in D_CR1 D_CR3 D_CR2 D_CR4 D_CR5; do for k in 0 1 2 3; do echo "112 $s $k 0 kapali - -"; done; done
  for k in 0 1 2 3; do echo "56 S_orta $k 0 kapali - -"; done
  for p in 1 2; do for k in 0 1 2 3; do echo "112 S_orta $k $p kapali - -"; done; done
  for k in 0 1 2 3; do echo "112 S_orta $k 0 km - -"; done
  for k in 0 1 2 3; do echo "112 S_orta $k 0 kapali - siki"; done
  for k in 0 1 2 3; do echo "112 S_orta $k 0 kapali - acik"; done
  for mi in 200 500; do echo "112 S_orta 0 0 kapali $mi -"; done
  for k in 0 1 2 3; do echo "112 S_ortaZ $k 0 kapali - -"; done
} | kos "$P" | tee -a "$C/log/deneyler_ozet.txt"

# 4) bütün geçmişi kullanan eğitim penceresi: uzun pencere nedeniyle iki paralel süreçle
for k in 0 1 2 3; do echo "999 S_orta $k 0 kapali - -"; done | kos "$(( P > 2 ? 2 : P ))" | tee -a "$C/log/deneyler_ozet.txt"

if grep -q '^HATA' "$C/log/deneyler_ozet.txt"; then
  echo "Başarısız koşular:"; grep '^HATA' "$C/log/deneyler_ozet.txt"; exit 1
fi
