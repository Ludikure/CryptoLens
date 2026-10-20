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
from PIL import Image
ART = Image.open('figures/cover_art.png').convert('RGB')
BG = '#%02x%02x%02x' % ART.resize((1, 1), Image.LANCZOS).crop((0, 0, 1, 1)).getpixel((0, 0)) if False else '#%02x%02x%02x' % tuple(int(v) for v in __import__('numpy').asarray(ART.crop((0, 0, 1024, 300))).reshape(-1, 3).mean(0))
FG = '#1a1a1a'

def fit(img, w_px, h_px):
    """Scale to cover w x h (Lanczos), centre-crop horizontally, keep the bottom (the chart) and crop from the top."""
    s_ = max(w_px / img.width, h_px / img.height); im = img.resize((round(img.width * s_), round(img.height * s_)), Image.LANCZOS)
    x0 = (im.width - w_px) // 2; y0 = im.height - h_px
    return im.crop((x0, y0, x0 + w_px, y0 + h_px))

fig = plt.figure(figsize=(total_w, total_h), dpi=300); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, total_w); ax.set_ylim(0, total_h); ax.axis('off')
fx = bleed + W + spine                        # front cover left edge (front panel runs to the outer bleed)
front = fit(ART, round((W + bleed) * 300), round(total_h * 300))
ax.imshow(front, extent=[fx, total_w, 0, total_h], aspect='auto', zorder=1, interpolation='lanczos')
cx = fx + W / 2
ax.text(cx, total_h - bleed - 1.35, 'The Chart', ha='center', va='center', fontsize=46, family='serif', weight='bold', color=FG, zorder=3)
ax.text(cx, total_h - bleed - 2.05, 'Says Nothing', ha='center', va='center', fontsize=46, family='serif', weight='bold', color=FG, zorder=3)
ax.text(cx, total_h - bleed - 2.85, SUB, ha='center', va='center', fontsize=12.5, family='serif', style='italic', color=FG, linespacing=1.5, zorder=3)
ax.text(cx, total_h - bleed - 3.55, AUTHOR.upper(), ha='center', va='center', fontsize=12, family='serif', color=FG, zorder=3)
# spine
ax.text(bleed + W + spine / 2, total_h / 2, f'{TITLE}   ·   {AUTHOR}', ha='center', va='center', rotation=-90, fontsize=min(11, 34 * spine), family='serif', weight='bold', color=FG)
# back
import textwrap
ax.text(bleed + 0.55, total_h - bleed - 0.9, '\n\n'.join(textwrap.fill(p, 58) for p in BLURB.split('\n\n')), ha='left', va='top', fontsize=10.5, family='serif', color=FG, linespacing=1.45)
ax.text(bleed + 0.55, bleed + 0.75, 'Every number traces to a research note and a script.\nThe data is public; the code is in the appendix.', ha='left', va='bottom', fontsize=9, family='serif', style='italic', color=FG, linespacing=1.4)
# KDP places the ISBN barcode bottom-right of the back cover (2 x 1.2 in) — kept clear
fig.savefig('build/cover_paperback.pdf', dpi=300, facecolor=BG); print(f'paperback cover: {total_w:.3f} x {total_h:.3f} in, spine {spine:.3f} in for {pages} pages; art upscaled {front.width / ART.width:.2f}x')
# Kindle front cover 1600 x 2560
k = fit(ART, 1600, 2560)
fig2 = plt.figure(figsize=(1600 / 300, 2560 / 300), dpi=300); a2 = fig2.add_axes([0, 0, 1, 1]); a2.set_xlim(0, 1600 / 300); a2.set_ylim(0, 2560 / 300); a2.axis('off')
a2.imshow(k, extent=[0, 1600 / 300, 0, 2560 / 300], aspect='auto', interpolation='lanczos'); kx = 800 / 300; kt = 2560 / 300
a2.text(kx, kt - 1.25, 'The Chart', ha='center', va='center', fontsize=40, family='serif', weight='bold', color=FG)
a2.text(kx, kt - 1.9, 'Says Nothing', ha='center', va='center', fontsize=40, family='serif', weight='bold', color=FG)
a2.text(kx, kt - 2.65, SUB, ha='center', va='center', fontsize=11, family='serif', style='italic', color=FG, linespacing=1.5)
a2.text(kx, kt - 3.3, AUTHOR.upper(), ha='center', va='center', fontsize=11, family='serif', color=FG)
fig2.savefig('build/cover_kindle.jpg', dpi=300, pil_kwargs={'quality': 92}); print('kindle cover 1600x2560')
