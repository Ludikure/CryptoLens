#!/usr/bin/env python3
"""
Figures for the book (docs/book/figures/*.png), black and white, 300 dpi, from the batteries' saved outputs in
flow_data/ and the research notes. Each figure names its source in a comment. Run from ml-training/.
"""
import glob, os, zoneinfo
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = '../docs/book/figures'; FD = 'flow_data'
plt.rcParams.update({'font.size': 8, 'font.family': 'serif', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'figure.dpi': 300, 'savefig.dpi': 300,
                     'axes.grid': False, 'legend.frameon': False})
G = {'k': 'black', 'g': '0.55', 'l': '0.82'}


def save(fig, name):
    fig.tight_layout(); fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight'); plt.close(fig); print('wrote', name)


def errbar(ax, x, y, lo, hi, **kw):
    ax.errorbar(x, y, yerr=[np.asarray(y) - np.asarray(lo), np.asarray(hi) - np.asarray(y)], fmt='o', color=G['k'], ms=3.5, capsize=2, lw=0.8, **kw)


# ---------------------------------------------------------------- F01 level classes vs a random price (level-chart-lines.md:116-121; canon-remainder G8 pivots)
def f01():
    rows = [('swing highs / lows', -0.80, -1.32, -0.29), ('S/R clusters', -0.67, -1.18, -0.14), ('rolling VWAP', 1.10, 0.63, 1.55), ('point of control', 1.44, 0.89, 1.96),
            ('value-area high', -1.16, -1.83, -0.51), ('value-area low', 0.15, -0.71, 0.92), ('monthly low (crypto)', -2.19, -3.67, -0.64)]
    pv = pd.read_csv(f'{FD}/g8_pivots.csv')
    H = sorted(pv.H.unique()); best = None
    for h in H:
        d = pv[(pv.H == h) & pv.level.isin(['R1', 'S1'])]
        g = d.assign(x=d.touch - d.exp).groupby('level').x.mean() * 100
        if best is None or abs(g.get('R1', 0) + 3.1) < abs(best[1] + 3.1): best = (h, g.get('R1', 0), g.get('S1', 0))
    h = best[0]; d = pv[(pv.H == h) & pv.level.isin(['R1', 'S1'])]
    for lev in ('R1', 'S1'):
        e = d[d.level == lev]; x = (e.touch - e.exp) * 100
        g = pd.DataFrame({'x': x, 'w': e.week}).groupby('w').x.agg(['sum', 'size']); s, c = g['sum'].to_numpy(), g['size'].to_numpy()
        idx = np.random.default_rng(0).integers(0, len(s), (2000, len(s))); b = s[idx].sum(1) / c[idx].sum(1)
        rows.append((f'floor pivot {lev} ({h}h)', x.mean(), *np.percentile(b, [2.5, 97.5])))
    fig, ax = plt.subplots(figsize=(4.8, 3.2)); y = np.arange(len(rows))
    ax.axvline(0, color=G['k'], lw=0.6); ax.axvspan(-2, 2, color=G['l'], alpha=0.5, lw=0)
    ax.errorbar([r[1] for r in rows], y, xerr=[[r[1] - r[2] for r in rows], [r[3] - r[1] for r in rows]], fmt='o', color=G['k'], ms=3.5, capsize=2, lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
    ax.set_xlabel('hold rate minus a random price at the same distance (percentage points)')
    ax.text(1.95, len(rows) - 0.6, '±2pp bar', ha='right', va='bottom', fontsize=7, color=G['g'])
    save(fig, 'f01_levels_vs_random')


# ---------------------------------------------------------------- F03 the leak's fingerprint (edge-leak-daily-candle.md)
def f03():
    shifts = [0, 1, 2, 3, 4]; leaky = [79.6, 70.3, 62.7, 52.6, 50.8]
    fig, ax = plt.subplots(figsize=(4.4, 2.8))
    ax.plot(shifts, leaky, 'o-', color=G['k'], lw=1, ms=4, label='model with the in-progress daily candle (leak)')
    ax.axhline(50, color=G['g'], lw=0.8, ls='--'); ax.text(4, 50.8, 'chance; the clean model, ~50% at every shift', ha='right', va='bottom', fontsize=7, color=G['g'])
    ax.set_xlabel('label shifted later by N 4-hour bars'); ax.set_ylabel('directional accuracy, %'); ax.set_ylim(45, 85); ax.set_xticks(shifts)
    ax.annotate('a smooth decay is what a real signal looks like —\nand what a leaked one looks like too', xy=(1, 70.3), xytext=(1.6, 78), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6))
    save(fig, 'f03_leak_decay')


# ---------------------------------------------------------------- F06 golden / death cross by horizon (ma_cross_cells.csv)
def f06():
    c = pd.read_csv(f'{FD}/ma_cross_cells.csv'); c = c[(c['set'] == 'dev') & (c['mode'] == 'sma')]
    order = ['4h', '24h', '72h', '7d', '30d']
    fig, axes = plt.subplots(1, 2, figsize=(4.8, 2.6), sharey=True)
    for ax, side in zip(axes, sorted(c.side.unique())):
        d = c[c.side == side].copy(); d['o'] = d.horizon.map({h: i for i, h in enumerate(order)}); d = d.sort_values('o')
        x = np.arange(len(d)); errbar(ax, x, d.p_correct * 100, d.p_lo * 100, d.p_hi * 100)
        ax.plot(x, d.base * 100, 's', color=G['g'], ms=3.5, label='base rate, same coin-half-year')
        ax.axhline(50, color=G['l'], lw=0.6); ax.set_xticks(x); ax.set_xticklabels(d.horizon); ax.set_title(f'{side} cross', fontsize=8)
    axes[0].set_ylabel('P(the cross\'s direction), %'); axes[0].legend(loc='upper left', fontsize=6.5)
    save(fig, 'f06_cross_by_horizon')


# ---------------------------------------------------------------- F07 what follows a 3-ATR up bar (csv_exports_v14, S3 reproduced)
def f07():
    ev = []
    for f in sorted(glob.glob('csv_exports_v14/*.csv')):
        x = pd.read_csv(f, usecols=['timestamp', 'price', 'atrPercent', 'fwdReturn72H']).sort_values('timestamp'); x = x[pd.to_datetime(x.timestamp) <= '2025-12-28']
        r1 = (x.price / x.price.shift(1) - 1) * 100; ev.append(x[(r1 >= 3 * x.atrPercent.shift(1)) & x.fwdReturn72H.notna()].fwdReturn72H)
    r = pd.concat(ev)
    fig, ax = plt.subplots(figsize=(4.6, 2.8)); ax.hist(r.clip(-40, 60), bins=50, color=G['l'], edgecolor=G['k'], lw=0.4)
    ax.axvline(r.median(), color=G['k'], lw=1); ax.axvline(r.mean(), color=G['k'], lw=1, ls='--'); ax.axvline(0, color=G['g'], lw=0.6)
    ax.text(r.median() - 1, ax.get_ylim()[1] * 0.92, f'median {r.median():+.1f}%', ha='right', fontsize=7); ax.text(r.mean() + 1, ax.get_ylim()[1] * 0.92, f'mean {r.mean():+.1f}%', ha='left', fontsize=7)
    ax.set_xlabel(f'return over the 72 hours after a 4H close ≥ +3 ATR (n {len(r):,}, 77 coins; clipped at −40 / +60)'); ax.set_ylabel('events')
    ax.text(58, ax.get_ylim()[1] * 0.6, f'P(down) {(r < 0).mean():.2f}\nP(≥ +30%) {(r >= 30).mean():.3f}\nmax {r.max():+.0f}%', ha='right', va='top', fontsize=7)
    save(fig, 'f07_s3_distribution')


# ---------------------------------------------------------------- F09 the trendline trap (level-trend-channels.md)
def f09():
    labels = ['vs a random line\n(how the books test it)', 'vs a horizontal line\nthrough the same pivot', 'vs a random slope\nthrough the same pivot']
    cr = [(4.09, None, None), (-1.12, -1.36, -0.86), (-0.21, -0.48, 0.07)]; st = [(4.23, None, None), (-1.75, -2.17, -1.33), (0.03, -0.40, 0.45)]
    fig, ax = plt.subplots(figsize=(4.6, 2.8)); x = np.arange(3); w = 0.36
    for off, data, lab, col in ((-w / 2, cr, 'crypto', G['k']), (w / 2, st, 'stocks', G['g'])):
        ax.bar(x + off, [d[0] for d in data], w, color=col, edgecolor=G['k'], lw=0.4, label=lab)
        for i, d in enumerate(data):
            if d[1] is not None: ax.errorbar(x[i] + off, d[0], yerr=[[d[0] - d[1]], [d[2] - d[0]]], fmt='none', ecolor='black' if col == G['g'] else 'white', capsize=2, lw=0.8)
    ax.axhline(0, color=G['k'], lw=0.6); ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7); ax.set_ylabel('hold rate of the sloped line, pp'); ax.legend(fontsize=7)
    save(fig, 'f09_channel_trap')


# ---------------------------------------------------------------- F11 gaps revisited (g1_cme_gaps.csv)
def f11():
    g = pd.read_csv(f'{FD}/g1_cme_gaps.csv'); g = g[g.abs_gap >= 0.5]
    hz = ['fill_24h', 'fill_72h', 'fill_7d', 'fill_30d']; lab = ['24h', '72h', '7d', '30d']
    fig, ax = plt.subplots(figsize=(4.4, 2.8)); x = np.arange(4); w = 0.38
    for off, arm, col, name in ((-w / 2, 'weekend', G['k'], 'CME weekend gap'), (w / 2, None, G['l'], 'same-size weekday move (control)')):
        d = g[g.arm == arm] if arm else g[g.arm != 'weekend']
        ax.bar(x + off, [d[h].astype(float).mean() * 100 for h in hz], w, color=col, edgecolor=G['k'], lw=0.4, label=f'{name}, n {len(d):,}')
    ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel('% revisited within'); ax.set_ylim(0, 100); ax.legend(fontsize=7, loc='upper left')
    ax.axhline(95, color=G['g'], lw=0.6, ls='--'); ax.text(3.4, 96, 'the folklore\'s "95%"', ha='right', fontsize=7, color=G['g'])
    save(fig, 'f11_gap_fill')


# ---------------------------------------------------------------- F12 heatmap skill (liquidation-heatmap-forward.md)
def f12():
    fig, ax = plt.subplots(figsize=(4.2, 2.6)); labels = ["the coin's own\nforward map", "another coin's map\npasted onto it", 'one line: beyond the\nprior 7-day high / low']
    v = [2.23, 2.05, 2.75]; ax.bar(labels, v, color=[G['k'], G['l'], G['g']], edgecolor=G['k'], lw=0.4, width=0.6)
    ax.errorbar(0, 2.23, yerr=[[2.23 - 1.77], [2.68 - 2.23]], fmt='none', ecolor='white', capsize=2, lw=0.8); ax.axhline(1, color=G['g'], lw=0.6, ls='--')
    ax.set_ylabel('liquidation $ per hour in predicted buckets,\nrelative to the rest (1 = no skill)'); ax.tick_params(axis='x', labelsize=7)
    save(fig, 'f12_heatmap_skill')


# ---------------------------------------------------------------- F13 candlesticks: 91 cells around 50% (g5_cells.csv)
def f13():
    c = pd.read_csv(f'{FD}/g5_cells.csv'); c = c[c.judged == True] if c.judged.dtype == bool else c[c.judged.astype(str).str.lower() == 'true']
    side = c.side.astype(str).str.lower(); p = np.where(side.str.contains('long|bull'), c.p_long, c.p_short)
    fig, ax = plt.subplots(figsize=(4.4, 2.6)); ax.hist(p * 100, bins=np.arange(44, 66, 1), color=G['l'], edgecolor=G['k'], lw=0.4)
    ax.axvline(50, color=G['k'], lw=1); ax.axvline(55, color=G['g'], lw=0.8, ls='--'); ax.text(55.3, ax.get_ylim()[1] * 0.9, 'the 55% bar', fontsize=7, color=G['g'])
    ax.set_xlabel(f'P(the pattern\'s direction) across {len(c)} candlestick cells, %'); ax.set_ylabel('cells')
    save(fig, 'f13_candles_hist')


# ---------------------------------------------------------------- F14 patterns: excess R vs the matched cell (g4_cells.csv)
def f14():
    c = pd.read_csv(f'{FD}/g4_cells.csv'); c = c[c.judged.astype(str).str.lower() == 'true'].copy(); c['lab'] = c.tf.astype(str) + ' ' + c.pattern.astype(str) + ' ' + c.side.astype(str)
    c = c.sort_values('ex_R'); y = np.arange(len(c))
    fig, ax = plt.subplots(figsize=(4.8, 5.2)); ax.axvline(0, color=G['k'], lw=0.6)
    ax.errorbar(c.ex_R, y, xerr=[c.ex_R - c.rlo, c.rhi - c.ex_R], fmt='o', color=G['k'], ms=2.8, capsize=1.5, lw=0.6)
    ax.set_yticks(y); ax.set_yticklabels(c.lab, fontsize=5.5); ax.set_xlabel('net R per trade, pattern minus its momentum-matched control (95% week-cluster CI)')
    save(fig, 'f14_patterns_forest')


# ---------------------------------------------------------------- F16 leftover indicators (g8_cells.csv) and weekly RSI zones (weekly_direction_amended.csv)
def f16():
    c = pd.read_csv(f'{FD}/g8_cells.csv'); c = c[c.judged.astype(str).str.lower() == 'true'].copy(); c['lab'] = c.pattern.astype(str) + ' ' + c.side.astype(str); c = c.sort_values('p')
    y = np.arange(len(c)); fig, ax = plt.subplots(figsize=(4.8, 4.2)); ax.axvline(50, color=G['k'], lw=0.6); ax.axvspan(45, 55, color=G['l'], alpha=0.5, lw=0)
    ax.errorbar(c.p * 100, y, xerr=[(c.p - c.lo) * 100, (c.hi - c.p) * 100], fmt='o', color=G['k'], ms=2.8, capsize=1.5, lw=0.6)
    ax.set_yticks(y); ax.set_yticklabels(c.lab, fontsize=6); ax.set_xlabel('P(the entry\'s direction) at 72h, % (26 leftover indicator entries, 243k events)')
    save(fig, 'f16_leftovers')
    w = pd.read_csv(f'{FD}/weekly_direction_amended.csv'); w = w[(w.h == 1) & w.cell.str.startswith('RSI ') & ~w.cell.str.contains('&|cross|leaves')]
    order = ['RSI 0-30', 'RSI 30-40', 'RSI 40-50', 'RSI 50-60', 'RSI 60-70', 'RSI 70-100']
    fig, axes = plt.subplots(1, 2, figsize=(4.8, 2.6), sharey=True)
    for ax, panel, title in zip(axes, ('long', 'cross'), ('BTC, ETH, XRP since 2011', '24 coins since 2020')):
        d = w[w.panel == panel].set_index('cell').reindex(order); x = np.arange(len(order))
        ax.bar(x - 0.19, d.p_up * 100, 0.38, color=G['k'], label='P(next week up)'); ax.bar(x + 0.19, d.null * 100, 0.38, color=G['l'], edgecolor=G['k'], lw=0.4, label='shift null')
        ax.set_xticks(x); ax.set_xticklabels(['<30', '30–40', '40–50', '50–60', '60–70', '>70'], fontsize=7); ax.set_title(title, fontsize=8); ax.set_ylim(30, 70); ax.axhline(50, color=G['g'], lw=0.6)
    axes[0].set_ylabel('%'); axes[0].legend(fontsize=6.5, loc='upper left'); fig.text(0.5, -0.02, 'weekly RSI(14) zone at the week\'s close', ha='center', fontsize=8)
    save(fig, 'f16b_weekly_rsi')


# ---------------------------------------------------------------- F17 trend rules vs buy-and-hold (g3_trend_rules.csv)
def f17():
    t = pd.read_csv(f'{FD}/g3_trend_rules.csv'); assets = [a for a in ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT', 'BASKET'] if a in set(t.asset)] or sorted(t.asset.unique())
    fig, ax = plt.subplots(figsize=(4.8, 3.0)); rng = np.random.default_rng(1)
    for i, a in enumerate(assets):
        d = t[t.asset == a]; ax.plot(i + rng.uniform(-0.18, 0.18, len(d)), d.sharpe, 'o', color=G['g'], ms=3, alpha=0.8)
        ax.plot([i - 0.3, i + 0.3], [d.bh_sharpe.iloc[0]] * 2, color=G['k'], lw=1.6); ax.text(i, d.sharpe.max() + 0.08, f"WRC p {d.wrc_p.iloc[0]:.2f}", ha='center', fontsize=6.5)
    ax.set_xticks(range(len(assets))); ax.set_xticklabels([a.replace('USDT', '') for a in assets]); ax.set_ylabel('Sharpe, 2020 → 2025')
    ax.plot([], [], 'o', color=G['g'], label='one of 33 trend rules'); ax.plot([], [], color=G['k'], lw=1.6, label='buy and hold'); ax.legend(fontsize=7, loc='upper right')
    save(fig, 'f17_trend_rules')


# ---------------------------------------------------------------- F19 BTC -> alt cross-correlation by lag (g2_xcorr.csv)
def f19():
    x = pd.read_csv(f'{FD}/g2_xcorr.csv', index_col=0); lags = x.index.to_numpy()
    fig, ax = plt.subplots(figsize=(4.4, 2.8)); pos = np.arange(len(lags))
    ax.errorbar(pos, x.fwd, yerr=[x.fwd - x.lo, x.hi - x.fwd], fmt='o-', color=G['k'], ms=3.5, capsize=2, lw=0.8, label='corr(BTC hour t, alt hour t+lag)')
    ax.fill_between(pos, x.bot, x.top, color=G['l'], alpha=0.6, lw=0, label='within-week shuffle band')
    ax.axhline(0, color=G['g'], lw=0.6); ax.set_xticks(pos); ax.set_xticklabels([str(int(l)) for l in lags]); ax.set_xlabel('lag, hours'); ax.set_ylabel('correlation')
    ax.set_yscale('symlog', linthresh=0.05); ax.legend(fontsize=6.5, loc='upper right')
    ax.annotate(f'lag 1: {x.fwd.iloc[1]:+.3f}', xy=(1, x.fwd.iloc[1]), xytext=(2.2, -0.2), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6))
    save(fig, 'f19_xcorr')


# ---------------------------------------------------------------- F20 calendar quiet days (g7_calendar.csv)
def f20():
    c = pd.read_csv(f'{FD}/g7_calendar.csv'); n = len(c) // 2; c['coin'] = ['BTC'] * n + ['ETH'] * (len(c) - n)
    fig, ax = plt.subplots(figsize=(4.8, 2.8)); names = c.name.iloc[:n].str.replace('"', '').tolist(); x = np.arange(n)
    for off, coin, col in ((-0.17, 'BTC', G['k']), (0.17, 'ETH', G['g'])):
        d = c[c.coin == coin]; ax.errorbar(x + off, d.ratio, yerr=[d.ratio - d.rlo, d.rhi - d.ratio], fmt='o', color=col, ms=3.5, capsize=2, lw=0.8, label=coin)
    ax.axhline(1, color=G['k'], lw=0.6); ax.axhspan(0.8, 1.25, color=G['l'], alpha=0.5, lw=0); ax.set_xticks(x); ax.set_xticklabels([s.replace(' (', '\n(') for s in names], fontsize=6.5)
    ax.set_ylabel('|daily return| relative to ordinary days'); ax.legend(fontsize=7); ax.text(n - 0.6, 1.26, '±20–25% size bar', ha='right', fontsize=7, color=G['g'])
    save(fig, 'f20_calendar')


# ---------------------------------------------------------------- F21 FOMC surprises vs BTC (fomc_usmpd_events.csv + Coinbase hourly)
def f21():
    ev = pd.read_csv('fomc_usmpd_events.csv'); ev = ev[(ev.Unscheduled == 0)].copy()
    et = zoneinfo.ZoneInfo('America/New_York'); ev['t'] = pd.to_datetime(ev.date_time_et).dt.tz_localize(et).dt.tz_convert('UTC').dt.tz_localize(None)
    px = pd.read_csv('flow_data/ext/coinbase_btcusd_1h.csv'); tcol = [c for c in px.columns if c in ('ts', 'timestamp', 'time')][0]
    px['t'] = pd.to_datetime(px[tcol], unit='s') if np.issubdtype(px[tcol].dtype, np.number) else pd.to_datetime(px[tcol]); px = px.set_index('t').sort_index()
    ccol = 'close' if 'close' in px.columns else px.columns[-2]
    rows = []
    for _, e in ev.iterrows():
        t0 = e.t.floor('h'); 
        try: p0 = px[ccol].asof(t0 - pd.Timedelta(hours=1)); p2 = px[ccol].asof(t0 + pd.Timedelta(hours=1))
        except Exception: continue
        if pd.notna(p0) and pd.notna(p2) and t0 >= px.index.min() + pd.Timedelta(hours=2) and t0 <= px.index.max() - pd.Timedelta(hours=2): rows.append((e.ME, (p2 / p0 - 1) * 100, e.Date))
    d = pd.DataFrame(rows, columns=['surprise', 'ret2h', 'date']); r = np.corrcoef(d.surprise, d.ret2h)[0, 1]
    fig, ax = plt.subplots(figsize=(4.4, 3.0)); ax.scatter(d.surprise * 100, d.ret2h, s=14, color=G['k'])
    b = np.polyfit(d.surprise * 100, d.ret2h, 1); xs = np.linspace(d.surprise.min() * 100, d.surprise.max() * 100, 10); ax.plot(xs, np.polyval(b, xs), color=G['g'], lw=0.8)
    ax.axhline(0, color=G['l'], lw=0.6); ax.axvline(0, color=G['l'], lw=0.6)
    ax.set_xlabel('monetary-policy surprise (SF Fed USMPD "ME"), basis points, hawkish →'); ax.set_ylabel('BTC return over the 2 hours from the statement, %')
    ax.text(0.02, 0.04, f'{len(d)} scheduled meetings, r = {r:+.2f}', transform=ax.transAxes, fontsize=7); save(fig, 'f21_fomc')
    print('   fomc rows', len(d), 'r', round(r, 3), d.date.min(), d.date.max())


# ---------------------------------------------------------------- F23 MVRV and hash ribbons, own series (own_btc_daily.csv)
def f23():
    d = pd.read_csv('flow_data/ext/chain/own_btc_daily.csv', parse_dates=['time']).set_index('time'); d = d[d.index >= '2013-01-01']
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.8, 4.0), sharex=True, gridspec_kw={'height_ratios': [2, 1.2]})
    a1.plot(d.index, d.PriceUSD, color=G['k'], lw=0.7); a1.set_yscale('log'); a1.set_ylabel('BTC, USD (log)')
    under = d.CapMVRVCur < 1; a1.fill_between(d.index, 0, 1, where=under, color=G['l'], alpha=0.8, lw=0, transform=a1.get_xaxis_transform())
    a2.plot(d.index, d.CapMVRVCur, color=G['k'], lw=0.7); a2.axhline(1, color=G['g'], lw=0.8, ls='--'); a2.axhline(3, color=G['g'], lw=0.8, ls='--'); a2.set_ylabel('MVRV'); a2.set_ylim(0, 5)
    a2.fill_between(d.index, 0, 5, where=under, color=G['l'], alpha=0.8, lw=0)
    a1.set_title('shaded: MVRV below 1', fontsize=8)
    save(fig, 'f23_mvrv')


# ---------------------------------------------------------------- F24 the size model's calibration (CLAUDE.md, v14 crypto out-of-fold)
def f24():
    pred = [15, 40, 55, 65, 77.5]; act = [23.7, 39.4, 55.9, 64.1, 75.9]; labs = ['< 30', '30–50', '50–60', '60–70', '70–85']; n = [6356, 32656, 23153, 15189, 9136]
    fig, ax = plt.subplots(figsize=(3.6, 3.4)); ax.plot([0, 100], [0, 100], color=G['l'], lw=0.8); ax.plot(pred, act, 'o-', color=G['k'], ms=4, lw=0.9)
    for p, a, l, k in zip(pred, act, labs, n): ax.annotate(f'{l}%\n(n {k:,})', xy=(p, a), xytext=(6, -14), textcoords='offset points', fontsize=6.5)
    ax.set_xlabel('predicted probability of a ≥1.5-ATR move within 24h, %'); ax.set_ylabel('realized, %'); ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    save(fig, 'f24_calibration')


# ---------------------------------------------------------------- F27 big weeks per year by coin (tail_frequency_by_coin.py)
def f27():
    KL = 'vision_backfill/klines_long'; coins = ['BTC', 'ETH', 'SOL', 'XRP']; th = [0.10, 0.20, 0.30, 0.50]; M = []
    for c in coins:
        p = pd.read_csv(f'{KL}/{c}USDT.csv').sort_values('ts').drop_duplicates('ts'); d = p.groupby(p.ts // 86400).agg(close=('close', 'last'), n=('ts', 'size')); d = d[d.n >= 20]
        d.index = pd.to_datetime(d.index * 86400, unit='s'); d = d[d.index <= '2025-12-28']; yrs = (d.index.max() - d.index.min()).days / 365.25
        wr = d.close.resample('W-SUN').last().dropna().pct_change().dropna(); M.append([(wr >= t).sum() / yrs for t in th])
    M = np.array(M); fig, ax = plt.subplots(figsize=(4.6, 2.8)); x = np.arange(len(th)); w = 0.2; cols = [G['k'], '0.4', G['g'], G['l']]
    for i, c in enumerate(coins): ax.bar(x + (i - 1.5) * w, M[i], w, color=cols[i], edgecolor=G['k'], lw=0.4, label=c)
    ax.set_xticks(x); ax.set_xticklabels(['≥ +10%', '≥ +20%', '≥ +30%', '≥ +50%']); ax.set_ylabel('calendar weeks per year, 2020–2025'); ax.legend(fontsize=7)
    save(fig, 'f27_big_weeks')


if __name__ == '__main__':
    import sys
    which = sys.argv[1:] or ['f01', 'f03', 'f06', 'f07', 'f09', 'f11', 'f12', 'f13', 'f14', 'f16', 'f17', 'f19', 'f20', 'f21', 'f23', 'f24', 'f27']
    for w in which:
        try: globals()[w]()
        except Exception as e: print('FAILED', w, type(e).__name__, e)
