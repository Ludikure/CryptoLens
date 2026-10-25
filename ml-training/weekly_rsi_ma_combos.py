#!/usr/bin/env python3
"""
Weekly RSI + moving-average combinations as long/cash holding systems, judged on exposure-matched timing alpha,
circular-shift random timing, halving-cycle windows and coins that fell - not on beating buy-and-hold.
Pre-declared in docs/research/weekly-rsi-ma-combos.md (3942ac3) BEFORE this ran.

Run:  python3 weekly_rsi_ma_combos.py [fee_per_side_pct]      (default 0.0855)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from weekly_direction import LONG, KL, BOUNDARY, daily_from_csv, daily_from_hourly, weekly, rsi, ema
from trend_systems_holding import wrc, stats
from weekly_holding_systems import daily_positions, trades, holm

FEE = (float(sys.argv[1]) if len(sys.argv) > 1 else 0.0855) / 100
N_SHIFT, MIN_SHIFT_D, MIN_TRADES, WARM = 2000, 182, 5, 50
CYCLES = [pd.Timestamp(x) for x in ('2016-07-09', '2020-05-11', '2024-04-20')]


def hyst(entry, exit_):
    s = np.zeros(len(entry)); cur = 0.0
    for i in range(len(entry)):
        if cur == 0 and i >= WARM and entry[i]: cur = 1.0
        elif cur == 1 and exit_[i]: cur = 0.0
        s[i] = cur
    return s


def rules(w):
    c = w.close.to_numpy(float); r = rsi(w.close).to_numpy()
    MA = {(k, n): (w.close.rolling(n).mean() if k == 'SMA' else ema(w.close, n)).to_numpy() for k in ('SMA', 'EMA') for n in (10, 20, 40, 50)}
    S, comp = {}, {}
    f = lambda x: x.astype(float)
    for k in ('SMA', 'EMA'):
        for n in (20, 40, 50): S[f'close>{k}{n}'] = f(c > MA[k, n])
    for L in (50, 55): S[f'RSI>{L}'] = f(r > L)
    for k in ('SMA', 'EMA'):
        for n in (20, 40, 50):
            for L in (50, 55):
                nm = f'C1 close>{k}{n} & RSI>{L}'; S[nm] = f((c > MA[k, n]) & (r > L)); comp[nm] = (f'close>{k}{n}', f'RSI>{L}')
    for E in (40, 45):
        for n in (40, 50):
            nm = f'C3 RSI<{E} while >SMA{n}, exit <SMA{n}'; S[nm] = hyst((r < E) & (c > MA['SMA', n]), c < MA['SMA', n]); comp[nm] = (f'close>SMA{n}', 'RSI>50')
    for k in ('SMA', 'EMA'):
        for n in (20, 40, 50):
            nm = f'C4 in >{k}{n}&RSI>50, out <{k}{n}'; S[nm] = hyst((c > MA[k, n]) & (r > 50), c < MA[k, n]); comp[nm] = (f'close>{k}{n}', 'RSI>50')
    for k in ('SMA', 'EMA'):
        nm = f'C5 {k}10>{k}40 & RSI>50'; S[nm] = f((MA[k, 10] > MA[k, 40]) & (r > 50)); comp[nm] = (f'close>{k}40', 'RSI>50')
    return pd.DataFrame(S, index=w.last_day), comp


def phases(days, c, min_dd=0.5):
    """bear = ATH peak -> lowest close before the next ATH, when the fall is >= min_dd; bull = trough -> next peak. descriptive."""
    out = []; i = 0; n = len(c)
    peak_i = 0
    while i < n:
        if c[i] >= c[peak_i]: peak_i = i
        i += 1
    # simple pass: list ATH segments
    ath = np.maximum.accumulate(c); new = np.flatnonzero(c >= ath)
    segs = []; k = 0
    while k < len(new):
        p = new[k]; nxt = new[k + 1] if k + 1 < len(new) else n
        if nxt - p > 1:
            t = p + int(np.argmin(c[p:nxt]))
            if c[t] / c[p] - 1 <= -min_dd: segs.append((p, t, nxt if nxt < n else n - 1))
        k += 1
    for p, t, q in segs:
        out.append(('bear', p, t)); out.append(('bull', t, q))
    return out


def run_asset(sym, d, rng, full):
    w = weekly(d); W, comp = rules(w)
    P = daily_positions(d, W)
    r = np.log(d.close).diff().fillna(0).to_numpy(); days = d.day.to_numpy(); c = d.close.to_numpy()
    start = int(np.searchsorted(days, w.last_day.iloc[WARM] + pd.Timedelta(days=2)))
    dev = (days < BOUNDARY); dev[:start] = False
    rd = r[dev]; dd_ = days[dev]; cd = c[dev]; bh = stats(rd)
    win = np.searchsorted(CYCLES, pd.DatetimeIndex(dd_), side='right')
    ph = phases(dd_, cd) if full else []
    rows, X, T = [], [], {}
    for name in W.columns:
        pos = P[name].to_numpy()[dev]
        net = pos * rd - np.abs(np.diff(pos, prepend=0)) * FEE
        e = pos.mean(); x = net - e * rd
        cagr, vol, sh, mdd = stats(net)
        real = net.sum()
        offs = rng.integers(MIN_SHIFT_D, len(pos) - MIN_SHIFT_D, N_SHIFT)
        null = np.array([(np.roll(pos, k) * rd).sum() - np.abs(np.diff(np.roll(pos, k), prepend=0)).sum() * FEE for k in offs])
        pct = float((null < real).mean() + 0.5 * (null == real).mean())
        tr = trades(pos, rd, dd_, cd); T[name] = tr; done = [t for t in tr if t['done']]
        row = dict(asset=sym, rule=name, cagr=cagr, sharpe=sh, d_sharpe=sh - bh[2], maxdd=mdd, exposure=e, trades=len(done),
                   open=len(tr) - len(done), alpha=x.mean() * 365, pct=pct, p=1 - pct)
        if full:
            for wi in range(4):
                m = win == wi
                row[f'a_w{wi}'] = x[m].mean() * 365 if m.sum() > 60 else np.nan
            for j, (kind, a, b) in enumerate(ph):
                lb = rd[a + 1:b + 1].sum(); lr = net[a + 1:b + 1].sum()
                row[f'{kind}{j}'] = (1 - lr / lb) if kind == 'bear' else lr / lb
        rows.append(row); X.append(x)
    R = pd.DataFrame(rows); R['p_holm'] = holm(R.p.to_numpy())
    R['bh_cagr'], R['bh_sharpe'], R['bh_dd'] = bh[0], bh[2], bh[3]
    R['wrc_p'] = wrc(np.array(X).T)[1] if full else np.nan
    R['from'] = str(pd.Timestamp(dd_[0]).date())
    phl = [(k, str(pd.Timestamp(dd_[a]).date()), str(pd.Timestamp(dd_[b]).date()), np.expm1(rd[a + 1:b + 1].sum())) for k, a, b in ph]
    return R, T, comp, phl


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY RSI + MA COMBINATIONS. long/cash, weekly signal -> next daily close, fee {FEE*100:.4f}%/side, development < {BOUNDARY.date()}')
    print('timing alpha = annualised mean of (net - exposure x coin return): what the timing earns after removing the drift paid to any position of that average size')
    out, TR, PH = [], {}, {}
    for sym, path in LONG.items():
        R, T, comp, phl = run_asset(sym, daily_from_csv(path), rng, True); out.append(R); TR[sym] = T; PH[sym] = phl
        print(f"\n== {sym}  from {R['from'].iloc[0]}  B&H CAGR {R.bh_cagr.iloc[0]:+.1%}  Sharpe {R.bh_sharpe.iloc[0]:.2f}  maxDD {R.bh_dd.iloc[0]:.0%}   WRC p (timing alpha) {R.wrc_p.iloc[0]:.3f}")
        print(f"   {'rule':<40}{'CAGR':>8}{'Sharpe':>7}{'maxDD':>7}{'expo':>6}{'trd':>4}{'alpha/yr':>9}{'rand%':>7}{'Holm':>6}  {'cycle windows (alpha/yr)':<34}")
        for _, x in R.sort_values('alpha', ascending=False).iterrows():
            cw = ' '.join(f"{x[f'a_w{i}']:>+7.0%}" if pd.notna(x[f'a_w{i}']) else '     --' for i in range(4))
            print(f"   {x.rule:<40}{x.cagr:>+8.1%}{x.sharpe:>7.2f}{x.maxdd:>7.0%}{x.exposure:>6.0%}{x.trades:>3d}{'+' if x.open else ' '}{x.alpha:>+9.1%}{x.pct*100:>7.1f}{x.p_holm:>6.2f}  {cw}")
        print(f"   bull/bear phases (descriptive): " + '; '.join(f"{k} {a}->{b} {m:+.0%}" for k, a, b, m in phl))
    L = pd.concat(out)
    B = L[L.asset == 'BTC'].set_index('rule')
    phc = [c for c in B.columns if c.startswith('bear') or c.startswith('bull')]
    print('\n== BTC phases: share of each bear fall avoided / each bull rise captured (log terms)')
    print(f"   {'rule':<40}" + ''.join(f'{c:>8}' for c in phc))
    for nm, x in B.sort_values('alpha', ascending=False).head(14).iterrows():
        print(f"   {nm:<40}" + ''.join(f'{x[c]:>8.0%}' for c in phc))
    # panel
    pan = []
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        sym = os.path.basename(f)[:-4].replace('USDT', '')
        R, T, _, _ = run_asset(sym, daily_from_hourly(f), rng, False); pan.append(R)
    PN = pd.concat(pan)
    bhp = PN.groupby('asset').bh_cagr.first()
    print(f"\n== 24-COIN PANEL from {PN['from'].min()}: B&H median CAGR {bhp.median():+.1%}, coins with B&H < 0: {(bhp < 0).sum()} of {len(bhp)}")
    act = PN[(PN.trades + PN.open) > 0]
    S = act.groupby('rule').agg(coins=('asset', 'size'), alpha_pos=('alpha', lambda v: (v > 0).mean()), med_alpha=('alpha', 'median'),
                                med_cagr=('cagr', 'median'), pos_cagr=('cagr', lambda v: (v > 0).mean()), above=('pct', lambda v: (v > 0.5).mean()))
    print(f"   {'rule':<40}{'coins':>6}{'alpha>0':>8}{'med alpha':>10}{'med CAGR':>9}{'CAGR>0':>7}{'rand>50':>8}")
    for nm, x in S.sort_values('med_alpha', ascending=False).iterrows():
        print(f"   {nm:<40}{x.coins:>6.0f}{x.alpha_pos:>8.0%}{x.med_alpha:>+10.1%}{x.med_cagr:>+9.1%}{x.pos_cagr:>7.0%}{x.above:>8.0%}")
    neg = bhp[bhp < 0].index
    sub = PN[PN.asset.isin(neg)].groupby('rule').agg(med_cagr=('cagr', 'median'), pos=('cagr', lambda v: (v > 0).mean()))
    print(f"   on the {len(neg)} coins where B&H lost money: B&H median CAGR {bhp[neg].median():+.1%}; best rules by median CAGR:")
    for nm, x in sub.sort_values('med_cagr', ascending=False).head(8).iterrows():
        print(f"     {nm:<40} median CAGR {x.med_cagr:+.1%}   CAGR > 0 on {x.pos:.0%}")
    # does combining add value
    print('\n== COMBINATION minus its best component, timing alpha pp/yr (BTC, ETH, XRP, panel median)')
    for nm, (a, b) in comp.items():
        dif = []
        for s in ('BTC', 'ETH', 'XRP'):
            Z = L[L.asset == s].set_index('rule').alpha; dif.append(Z[nm] - max(Z[a], Z[b]))
        Pz = PN.pivot(index='asset', columns='rule', values='alpha'); pm = float((Pz[nm] - Pz[[a, b]].max(axis=1)).median())
        add = all(v > 0 for v in dif) and pm > 0
        print(f"   {nm:<40}" + ''.join(f'{v*100:>+7.1f}' for v in dif) + f'{pm*100:>+7.1f}' + ('   ADDS VALUE' if add else ''))
    # verdicts
    print('\n== VERDICTS (pre-declared rule)')
    for nm, b in B.iterrows():
        cyc = sum(1 for i in range(4) if b[f'a_w{i}'] > 0)
        rep = all(L[(L.asset == a) & (L.rule == nm)].pct.iloc[0] > 0.5 for a in ('ETH', 'XRP')) and nm in S.index and S.loc[nm, 'alpha_pos'] >= 0.6
        if b.p_holm < 0.05 and b.alpha > 0 and b.wrc_p < 0.05 and b.trades >= MIN_TRADES and cyc >= 3 and rep: v = 'SUPPORTED (holdout to open)'
        elif b.pct < 0.5 or (b.alpha < 0 and (nm not in S.index or S.loc[nm, 'med_alpha'] <= 0)): v = 'NOT SUPPORTED'
        else: v = 'INCONCLUSIVE'
        print(f"   {nm:<40} rand {b.pct*100:5.1f}%  Holm {b.p_holm:.2f}  alpha {b.alpha:+6.1%}  WRC {b.wrc_p:.2f}  trades {b.trades:>2d}  cycles+ {cyc}/4  ETH/XRP/panel {'yes' if rep else 'no '}  -> {v}")
    tag = f'{FEE*100:.4f}'.replace('.', 'p')
    pd.concat([L, PN]).to_csv(f'flow_data/weekly_combos_{tag}.csv', index=False)


if __name__ == '__main__':
    main()
