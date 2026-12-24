# -*- coding: utf-8 -*-
"""Bulgular şekilleri (siyah beyaz, 600 dpi). Kullanım: python3 -I sekiller.py <cikti_klasor> <sekil_klasor>"""
import sys, os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

C, S = sys.argv[1], sys.argv[2]
os.makedirs(S, exist_ok=True)
R = json.load(open(os.path.join(C, 'sonuclar.json')))
plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 8, 'axes.linewidth': 0.6, 'mathtext.fontset': 'dejavuserif',
                     'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.unicode_minus': True, 'savefig.dpi': 600, 'axes.prop_cycle': matplotlib.cycler(color=['black'])})
# siyah beyaz: modeller çizgi türü, işaret ve gri tonuyla ayrılır
STIL = {'M0': dict(c='0.0', ls='--', m='s', mfc='white'), 'M1': dict(c='0.35', ls=':', m='^', mfc='0.35'),
        'M2': dict(c='0.55', ls='-.', m='D', mfc='white'), 'M6': dict(c='0.45', ls=(0, (5, 1, 1, 1)), m='P', mfc='white'),
        'M5': dict(c='0.25', ls=(0, (1, 1)), m='*', mfc='0.25'), 'M7': dict(c='0.6', ls=':', m='x', mfc='0.6'),
        'M8': dict(c='0.0', ls='-', m='o', mfc='0.0'), 'M8R': dict(c='0.3', ls='-', m='v', mfc='white'),
        'M8S': dict(c='0.5', ls='--', m='h', mfc='0.5'), 'M8L': dict(c='0.4', ls='-.', m='X', mfc='white'),
        'TB': dict(c='0.7', ls='-', m='', mfc='0.7')}
TARAMA = {'M0': '////', 'M1': '....', 'M6': '\\\\\\\\', 'M8': '', 'M8L': 'xxx', 'TB': '++'}
DOLGU = {'M0': 'white', 'M1': 'white', 'M6': 'white', 'M8': '0.15', 'M8L': 'white', 'TB': '0.75'}
GEN = 12.0 / 2.54
yuzde = FuncFormatter(lambda v, _: ('−' if v < -1e-12 else '') + '%' + f'{abs(v) * 100:.0f}')
def ondalik(d): return FuncFormatter(lambda v, _: (f'{v:.{d}f}').replace('-', '−').replace('.', ','))

def kaydet(fig, ad):
    fig.savefig(os.path.join(S, ad + '.png'), bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)

def cizgi(ax, x, y, m, lw=None, alt=None, ust=None):
    s = STIL[m]
    ax.plot(x, y, color=s['c'], ls=s['ls'], marker=s['m'] or None, ms=4, mfc=s['mfc'], mec=s['c'], lw=lw or (1.5 if m == 'M8' else 1.0), label=m)
    if alt is not None:
        ax.errorbar(x, y, yerr=[np.array(y) - np.array(alt), np.array(ust) - np.array(y)], fmt='none', ecolor=s['c'], elinewidth=0.6, capsize=1.8, capthick=0.6)

def yz1(v): return '%' + f'{v * 100:.1f}'.replace('.', ',')

# Şekil 2: sansür şiddetine göre geri kazanım yanlılığı (%95 önyükleme aralığıyla)
fig, ax = plt.subplots(figsize=(GEN, GEN * 0.58))
sen = [s for s in ['S_dusuk', 'S_orta', 'S_yuksek'] if s in R]
x = [R[s]['sansur_orani'] for s in sen]
for m in ['M0', 'M1', 'M6', 'M8', 'M8S', 'M8L', 'TB']:
    if all(m in R[s]['olcut'] for s in sen):
        ci = [R[s].get('ci', {}).get(m, {}).get('gk_yanlilik') for s in sen]
        vr = all(c is not None for c in ci)
        cizgi(ax, x, [R[s]['olcut'][m]['gk_yanlilik'] for s in sen], m,
              alt=[c['alt'] for c in ci] if vr else None, ust=[c['ust'] for c in ci] if vr else None)
ax.axhline(0, color='0.6', lw=0.5, zorder=1)
ax.yaxis.set_major_formatter(yuzde)
ax.set_xticks(x); ax.set_xticklabels([yz1(v) for v in x])
ax.set_xlabel('Eğitim penceresinde bayraklı gün oranı')
ax.set_ylabel('Geri kazanım yanlılığı (GY)')
ax.legend(ncol=7, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.15), fontsize=7, handlelength=2.4, columnspacing=0.8)
kaydet(fig, 'sekil2_siddet')

# Şekil 3: bayraklı gün oranı dilimlerine göre geri kazanım yanlılığı (orta şiddet, sıfır dilimi dahil)
dil = R['S_orta']['sansur_dilim']
def et(d):
    if d['ust'] == 0: return '%0'
    return ('>%0' if d['alt'] == 0 else '>' + yz1(d['alt'])) + '–' + yz1(min(d['ust'], 1))
fig, ax = plt.subplots(figsize=(GEN, GEN * 0.58))
ms = [m for m in ['M0', 'M1', 'M6', 'M8', 'M8L', 'TB'] if all(m in d for d in dil)]
gw = 0.84 / len(ms)
for j, m in enumerate(ms):
    y = [d[m]['gk_yanlilik'] for d in dil]
    ax.bar(np.arange(len(dil)) + (j - (len(ms) - 1) / 2) * gw, y, width=gw * 0.92, color=DOLGU[m], label=m,
           edgecolor='black', linewidth=0.5, hatch=TARAMA[m])
ax.axhline(0, color='black', lw=0.5)
ax.set_xticks(np.arange(len(dil)))
ax.set_xticklabels([et(d) + '\n(n = ' + f'{d["n"]:,}'.replace(',', ' ') + ')' for d in dil], fontsize=6.5)
ax.yaxis.set_major_formatter(yuzde)
ax.set_xlabel('Serinin eğitim penceresindeki bayraklı gün oranı')
ax.set_ylabel('Geri kazanım yanlılığı (GY)')
ax.legend(ncol=6, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.14), fontsize=7, handlelength=1.6, columnspacing=0.8)
kaydet(fig, 'sekil3_dilim')

# Şekil 4: etiket gürültüsü (%95 önyükleme aralığıyla)
g = R.get('gurultu', {})
if all(f'{t}{e}' in g for t in ('FN', 'FP') for e in ('05', '10', '20')):
    fig, axs = plt.subplots(1, 2, figsize=(GEN, GEN * 0.52), sharey=True)
    eta = [0, 0.05, 0.10, 0.20]
    for ax, tur, bas in zip(axs, ['FN', 'FP'], ['Yanlış negatif', 'Yanlış pozitif']):
        for m in ['M1', 'M2', 'M8', 'M8R']:
            y = [R['S_orta']['olcut'][m]['gk_yanlilik']] + [g[f'{tur}{e}'][m]['gk_yanlilik'] for e in ['05', '10', '20']]
            ci = [R['S_orta'].get('ci', {}).get(m, {}).get('gk_yanlilik')] + [g[f'{tur}{e}'].get('ci', {}).get(m, {}).get('gk_yanlilik') for e in ['05', '10', '20']]
            vr = all(c is not None for c in ci)
            cizgi(ax, eta, y, m, alt=[c['alt'] for c in ci] if vr else None, ust=[c['ust'] for c in ci] if vr else None)
        ax.axhline(0, color='0.6', lw=0.5)
        ax.set_title(bas, fontsize=8)
        ax.set_xticks(eta); ax.set_xticklabels(['0', '0,05', '0,10', '0,20'])
        ax.set_xlabel(r'Etiket hata oranı $\eta$')
    axs[0].yaxis.set_major_formatter(yuzde)
    axs[0].set_ylabel('Geri kazanım yanlılığı (GY)')
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h[:4], l[:4], ncol=4, frameon=False, fontsize=7, loc='upper center', bbox_to_anchor=(0.5, 1.07), handlelength=2.4)
    fig.tight_layout(w_pad=0.6)
    kaydet(fig, 'sekil4_gurultu')

# Şekil 5: kritik orana göre TK'ya kıyasla maliyet farkı, haftalık ve devirli düzen
fig, axs = plt.subplots(1, 2, figsize=(GEN, GEN * 0.54), sharey=True)
crs = [50, 75, 90, 95]
for ax, anah, bas in zip(axs, ['pisman_TK', 'pismand_TK'], ['Haftalık yenileme', 'Devirli stok']):
    for m in ['M0', 'M1', 'M6', 'M7', 'M8', 'M8S', 'TB']:
        if m in R['S_orta']['olcut']:
            cizgi(ax, range(len(crs)), [R['S_orta']['olcut'][m][f'{anah}{c}'] for c in crs], m)
    ax.axhline(0, color='0.6', lw=0.5)
    ax.set_title(bas, fontsize=8)
    ax.set_xticks(range(len(crs))); ax.set_xticklabels(['0,50', '0,75', '0,90', '0,95'], fontsize=7)
    ax.set_xlabel('Kritik oran $k$')
axs[0].set_ylabel('TK’ya göre maliyet farkı')
axs[0].yaxis.set_major_formatter(ondalik(1))
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, ncol=7, frameon=False, fontsize=7, loc='upper center', bbox_to_anchor=(0.5, 1.07), handlelength=2.2, columnspacing=0.7)
fig.tight_layout(w_pad=0.6)
kaydet(fig, 'sekil5_karar')
print('tamam')
