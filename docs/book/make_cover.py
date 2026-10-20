#!/usr/bin/env python3
"""Plain typographic cover for KDP: full-wrap paperback PDF (back + spine + front, with 0.125in bleed) sized from the
built PDF's page count, and a 1600x2560 front-cover JPG for Kindle. Run after build.sh. Black on cream, no stock art."""
import subprocess, re
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import image as mpimg

TITLE, SUB, AUTHOR = 'The Chart Says Nothing', 'Six hundred thousand candles,\nfifty myths, zero that survived a control', 'Ludikure'
BLURB = ("Every technical-analysis rule you were taught, tested against the one control the books never use: a random "
         "price at the same distance, a random bar with the same momentum, a shuffled calendar.\n\n"
         "Six years of crypto, every hour, dozens of coins. Support and resistance, trendlines, candlesticks, chart patterns, "
         "RSI, MACD, the golden cross, gaps, liquidation maps, on-chain cycle indicators, the weekly chart. Fifty myths, "
         "six hundred thousand events, and one number at the end: zero survived.\n\n"
         "This is the record of how each one was measured, what the control said, and the handful of things that did "
         "hold up — none of which is a forecast.")
pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', 'build/book.pdf'], capture_output=True, text=True).stdout).group(1))
spine = pages * 0.002252                      # KDP white paper, inches
bleed, W, H = 0.125, 6.0, 9.0
total_w, total_h = 2 * bleed + 2 * W + spine, 2 * bleed + H
BG, FG = '#f4efe6', '#111111'

fig = plt.figure(figsize=(total_w, total_h), dpi=300); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, total_w); ax.set_ylim(0, total_h); ax.axis('off')
fx = bleed + W + spine                        # front cover left edge
# front
ax.text(fx + W / 2, total_h - bleed - 2.0, TITLE, ha='center', va='center', fontsize=34, family='serif', weight='bold', color=FG)
ax.text(fx + W / 2, total_h - bleed - 2.95, SUB, ha='center', va='center', fontsize=12.5, family='serif', style='italic', color=FG, linespacing=1.5)
im = mpimg.imread('figures/f01_levels_vs_random.png'); ih = 3.0; iw = ih * im.shape[1] / im.shape[0]
ax.imshow(im, extent=[fx + (W - iw) / 2, fx + (W + iw) / 2, bleed + 1.7, bleed + 1.7 + ih], aspect='auto', zorder=2)
ax.text(fx + W / 2, bleed + 1.0, AUTHOR, ha='center', va='center', fontsize=15, family='serif', color=FG)
# spine
ax.text(bleed + W + spine / 2, total_h / 2, f'{TITLE}   ·   {AUTHOR}', ha='center', va='center', rotation=-90, fontsize=min(11, 40 * spine), family='serif', weight='bold', color=FG)
# back
import textwrap
ax.text(bleed + 0.55, total_h - bleed - 0.9, '\n'.join(textwrap.fill(p, 58) for p in BLURB.split('\n\n')).replace('\n\n', '\n\n'), ha='left', va='top', fontsize=10.5, family='serif', color=FG, linespacing=1.45, wrap=False)
ax.text(bleed + 0.55, bleed + 0.75, 'Every number traces to a research note and a script.\nThe data is public; the code is in the appendix.', ha='left', va='bottom', fontsize=9, family='serif', style='italic', color=FG, linespacing=1.4)
# KDP places the ISBN barcode bottom-right of the back cover (2 x 1.2 in) — kept clear
fig.savefig('build/cover_paperback.pdf', dpi=300, facecolor=BG); print(f'paperback cover: {total_w:.3f} x {total_h:.3f} in, spine {spine:.3f} in for {pages} pages')
# Kindle front cover 1600 x 2560
fig2 = plt.figure(figsize=(1600 / 300, 2560 / 300), dpi=300); fig2.patch.set_facecolor(BG); a2 = fig2.add_axes([0, 0, 1, 1]); a2.set_xlim(0, 6); a2.set_ylim(0, 9.6); a2.axis('off')
a2.text(3, 7.7, TITLE, ha='center', va='center', fontsize=34, family='serif', weight='bold', color=FG)
a2.text(3, 6.75, SUB, ha='center', va='center', fontsize=12.5, family='serif', style='italic', color=FG, linespacing=1.5)
a2.imshow(im, extent=[(6 - iw) / 2, (6 + iw) / 2, 1.9, 1.9 + ih], aspect='auto')
a2.text(3, 1.1, AUTHOR, ha='center', va='center', fontsize=15, family='serif', color=FG)
fig2.savefig('build/cover_kindle.jpg', dpi=300, facecolor=BG, pil_kwargs={'quality': 92}); print('kindle cover 1600x2560')
