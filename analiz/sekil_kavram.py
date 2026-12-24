# -*- coding: utf-8 -*-
"""Şekil 1: araştırma modeli. Gözlem mekanizması, bilgi işleme zinciri ve hipotez yönleri (siyah beyaz).
Kullanım: python3 -I sekil_kavram.py <cikti.png>"""
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 7, 'mathtext.fontset': 'dejavuserif'})
out = sys.argv[1]
fig, ax = plt.subplots(figsize=(6.9, 4.2), dpi=600)
ax.set_xlim(0, 22); ax.set_ylim(0, 12.6); ax.axis('off')
Y1, Y2, Y3 = 10.5, 6.3, 1.9          # kutu sıraları
LA, LB = 8.6, 3.85                 # sıralar arasındaki etiket şeritleri

def kutu(x, y, w, h, metin, kalin=False, gri=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.06', fc='0.88' if gri else 'white',
                                ec='black', lw=1.1 if kalin else 0.6))
    ax.text(x, y, metin, ha='center', va='center', fontsize=6.0, linespacing=1.25)

def ok(p1, p2, ls='-', cs='arc3', lw=0.7):
    ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle='-|>', color='black', lw=lw, ls=ls, connectionstyle=cs, mutation_scale=7))

def hip(x, y, m):
    ax.text(x, y, m, fontsize=6.0, ha='center', va='center', linespacing=1.25, bbox=dict(boxstyle='round,pad=0.14', fc='white', ec='black', lw=0.4))

# üst sıra: gözlem mekanizması
ax.text(0.2, 12.1, 'Gözlem mekanizması', fontsize=6.8, fontweight='bold')
kutu(2.6, Y1, 3.8, 1.4, 'Gizil talep\n$D_t$')
kutu(8.2, Y1, 4.6, 1.4, 'Gözlenen satış\n$Y_t=\\min(D_t,A_t)$', gri=True)
kutu(13.8, Y1, 4.0, 1.4, 'Satışa hazır stok\n$A_t$')
kutu(19.3, Y1, 4.6, 1.4, 'Gün sonu stok kaydı\n$O_t=A_t-Y_t$')
ok((4.6, Y1), (5.8, Y1)); ok((11.7, Y1), (10.6, Y1)); ok((15.9, Y1), (16.9, Y1))

# orta sıra: bilgi işleme zinciri
ax.text(0.2, LA, 'Bilgi işleme\nzinciri', fontsize=6.8, fontweight='bold', va='center', linespacing=1.2)
kutu(19.3, Y2, 4.6, 1.9, 'Sansür bayrağı\n$C_t=I(O_t\\leq 0)$\nölçüm anı denetimi')
kutu(11.6, Y2, 8.8, 2.7, 'Sansür bilgisinin kullanımı\nM0, M7: kullanılmaz    M1: silme    M2: atama\nM3, M5, M6: seri içi sansürlü kestirim\nM4: Kaplan–Meier    M8: havuzlu sansürlü model', kalin=True)
kutu(3.4, Y2, 4.6, 1.9, 'Gizil talep tahmini\n$\\hat{D}_t$\n(GY, GAMH, KS, SSOS)')
ok((19.3, Y1 - 0.78), (19.3, Y2 + 1.03))            # stok kaydı -> bayrak
ok((16.9, Y2), (16.15, Y2)); ok((7.05, Y2), (5.85, Y2))
ok((8.2, Y1 - 0.78), (8.2, Y2 + 1.45), ls='--')      # satış -> modeller

# alt sıra: karar
kutu(3.4, Y3, 4.6, 1.5, 'Yenileme kararı\nhaftalık hedef stok', gri=True)
kutu(11.6, Y3, 5.6, 1.5, 'Karar kalitesi\nmaliyet, karşılama oranı')
kutu(19.3, Y3, 4.6, 1.5, 'Stok kaydı hatası\nyanlış negatif (YN)\nyanlış pozitif (YP)')
ok((3.4, Y2 - 1.03), (3.4, Y3 + 0.83)); ok((5.85, Y3), (8.65, Y3))
ok((20.9, Y3 + 0.83), (20.9, Y2 - 1.03), ls='--')

# hipotez etiketleri: kutulardan ve birbirinden ayrı duran şeritlerde
hip(13.8, LA, 'H1 (−, tasarım doğrulaması): sansür şiddeti → M0 yanlılığı')
hip(8.0, LB + 0.55, 'H2a, H2b (−): M8 → |GY|, KS')
hip(11.4, LB - 0.55, 'H3 (+): bayraklı gün oranı → M8 kazancı')
hip(18.55, LB, 'H4a: YN (−), YP (+)\nH4b (−): M8R → |GY|')
hip(7.25, Y3 - 1.25, 'H5 (−): M8 → maliyet')
fig.savefig(out, bbox_inches='tight', pad_inches=0.03); print(out)
