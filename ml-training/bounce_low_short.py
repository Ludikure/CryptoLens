#!/usr/bin/env python3
"""Shorting after a bounce off a fresh 90-day low — pre-declared in docs/research/bounce-low-short.md.

The paper bot's structure, through `_payoff`: market SHORT at the 4H close, 1 ATR stop, 5 ATR (5R)
target, 72h, 0.171% round trip. State at a 4H close: the trailing-90-day low (540 4H bars, this bar
included) was set within the last D days, and the close is at least B x ATR(14) above it.

    python bounce_low_short.py power     # CI width from a time-shifted placebo; no state outcome is read
    python bounce_low_short.py dev       # development verdict (2020 -> 2025-12-28)
    python bounce_low_short.py holdout   # ONE look, only if dev returned SUPPORTED
"""
import os, sys
import numpy as np
import pandas as pd
import _canon_common as CC
import channel_breakout_test as CB
from rally_precursors import wk_boot_mean, wk_boot_diff
from _payoff import simulate, PayoffParams

PRM = PayoffParams(wait_h=0, hold_h=72, stop_atr=1.0, tp_atr=5.0, fee_pct=0.171)
WIN = 540                      # 90 days of 4H bars
PRIMARY = (7, 2.0)             # (D days, B ATR)
GRID = [(d, b) for d in (3, 7, 14) for b in (1.0, 2.0, 3.0)]
BOT5 = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT', 'ADAUSDT']
BAR = 0.10                     # R per skipped trade
CACHE = 'flow_data/pool_cache_1r5r'


def frame(sym):
    os.makedirs(CACHE, exist_ok=True); f = f'{CACHE}/{sym}.pkl'
    if os.path.exists(f):
        return pd.read_pickle(f)
    p = CC.hourly(sym); b = CC.bars4h(p); a = CC.atr(b)
    h, l, c, ts = (b[k].to_numpy(float) for k in ('high', 'low', 'close')), None, None, None
    h, l, c = b['high'].to_numpy(float), b['low'].to_numpy(float), b['close'].to_numpy(float)
    ts = b['ts'].to_numpy(np.int64)
    n = len(b); days = np.full(n, np.nan); bounce = np.full(n, np.nan)
    # trailing window must be 540 CONTIGUOUS bars: a hole in the 4H series voids the state
    contig = np.zeros(n, bool)
    gap = np.concatenate([[True], np.diff(ts) != CB.BAR_S])
    run_start = np.maximum.accumulate(np.where(gap, np.arange(n), 0))
    contig = (np.arange(n) - run_start + 1) >= WIN
    s = pd.Series(l)
    lo = s.rolling(WIN, min_periods=WIN).min().to_numpy()
    # bars since the LAST bar that printed the window minimum
    for i in np.where(contig)[0]:
        w = l[i - WIN + 1:i + 1]; k = WIN - 1 - int(np.argmin(w[::-1]))
        days[i] = (WIN - 1 - k) / 6.0
        bounce[i] = (c[i] - lo[i]) / a[i]
    feat = pd.DataFrame(dict(timestamp=ts, price=c, atrPercent=a / c * 100))
    o, _ = simulate(feat, p, symbol=sym, depth_atr=0.0, side='SHORT', anchor='bar_close', entry_mode='market', params=PRM)
    out = pd.DataFrame({'symbol': sym, 'timestamp': ts, 'days': days, 'bounce': bounce})
    out['SHORT'] = o.set_index('timestamp')['oppR'].reindex(ts).to_numpy()
    out['hit'] = o.set_index('timestamp')['fillR'].reindex(ts).to_numpy() > 3 if 'fillR' in o else np.nan
    mf = CB.momentum_frame(sym, b).set_index('timestamp')
    out['r1'] = mf['r1'].reindex(ts).to_numpy(); out['r6'] = mf['r6'].reindex(ts).to_numpy()
    out['LONG'] = np.nan
    out['f6'] = pd.Series(c).shift(-6).to_numpy() / c - 1; out['f18'] = pd.Series(c).shift(-18).to_numpy() / c - 1
    out['half'] = CB.half_year(ts); out['week'] = ts // CC.WEEK
    out.to_pickle(f); return out


def load():
    return pd.concat([frame(s) for s in CC.SYMS], ignore_index=True)


def state(F, d, b):
    return (F['days'] <= d) & (F['bounce'] >= b)


def ci_mean(x, w, seed=0):
    bt = wk_boot_mean(np.asarray(x, float), np.asarray(w), seed=seed)
    return (np.nan, np.nan) if bt is None else tuple(np.percentile(bt, [2.5, 97.5]))


def power(F):
    dev = F[(F.timestamp < CC.BOUNDARY) & F.SHORT.notna() & F.days.notna()]
    m = state(dev, *PRIMARY)
    print(f"development rows {len(dev):,}; primary state events {int(m.sum()):,} in {dev[m].week.nunique()} weeks, "
          f"{dev[m].symbol.nunique()} symbols; by half-year:")
    print(dev[m].groupby('half').size().to_string())
    # Placebo for width only: the state's (symbol, timestamp) set moved by k x 52 weeks, ONE offset for all
    # symbols, so week clustering is kept; outcomes at those shifted rows say nothing about the state.
    key = dev.set_index(['symbol', 'timestamp'])['SHORT']
    E = dev.loc[m, ['symbol', 'timestamp']]
    widths = []
    for k in (-3, -2, -1, 1, 2, 3):
        sh = E.assign(timestamp=E.timestamp + k * 52 * CC.WEEK)
        x = key.reindex(pd.MultiIndex.from_frame(sh)).to_numpy(); ok = ~np.isnan(x)
        if ok.sum() < 200: continue
        lo, hi = ci_mean(x[ok], (sh.timestamp.to_numpy() // CC.WEEK)[ok])
        widths.append((hi - lo) / 2); print(f"  shift {k:+d}y: n {ok.sum():,}  95% CI half-width {widths[-1]:.3f}R")
    print(f"median half-width {np.median(widths):.3f}R vs bar {BAR}R")
    allw = dev.SHORT; print(f"(unconditional SHORT oppR sd {allw.std():.2f}R — the take-all mean is NOT printed here)")


def verdict_block(D_, label, judge=True):
    m = state(D_, *PRIMARY); S = D_[m]; R_ = D_[~m]
    x, w = S.SHORT.to_numpy(), S.week.to_numpy()
    lo, hi = ci_mean(x, w)
    dbt = wk_boot_diff(x, w, R_.SHORT.to_numpy(), R_.week.to_numpy())
    dlo, dhi = np.percentile(dbt, [2.5, 97.5])
    print(f"\n[{label}] primary D<={PRIMARY[0]}d B>={PRIMARY[1]} ATR")
    print(f"  state  n {len(S):6,}  weeks {S.week.nunique():4}  mean {x.mean():+.3f}R [{lo:+.3f}, {hi:+.3f}]  median {np.median(x):+.3f}  target {np.mean(x > 3):.1%}")
    print(f"  rest   n {len(R_):6,}             mean {R_.SHORT.mean():+.3f}R  median {R_.SHORT.median():+.3f}  target {np.mean(R_.SHORT > 3):.1%}")
    print(f"  state - rest {x.mean() - R_.SHORT.mean():+.3f}R [{dlo:+.3f}, {dhi:+.3f}]")
    return dict(mean=x.mean(), lo=lo, hi=hi, d=x.mean() - R_.SHORT.mean(), dlo=dlo, dhi=dhi)


def dev_run(F):
    dev = F[(F.timestamp < CC.BOUNDARY) & F.SHORT.notna() & F.days.notna()].copy()
    v = verdict_block(dev, 'DEVELOPMENT, 24 symbols')
    m = state(dev, *PRIMARY)
    # half-years
    hy = dev[m].groupby('half').SHORT.agg(['size', 'mean']); hy = hy[hy['size'] >= 20]
    neg = int((hy['mean'] < 0).sum()); print(f"  half-years with >=20 events: {len(hy)}, state mean < 0 in {neg}")
    print(hy.round(3).to_string())
    # bot coins
    b5 = dev[dev.symbol.isin(BOT5)]; m5 = state(b5, *PRIMARY)
    lo5, hi5 = ci_mean(b5[m5].SHORT, b5[m5].week)
    print(f"  bot's 5 coins: state n {int(m5.sum())}  mean {b5[m5].SHORT.mean():+.3f}R [{lo5:+.3f}, {hi5:+.3f}]  rest {b5[~m5].SHORT.mean():+.3f}R")
    # plateau grid
    print("  grid (state mean R / n):")
    gneg = 0
    for d, b in GRID:
        g = dev[state(dev, d, b)].SHORT; gneg += int(g.mean() < 0)
        print(f"    D<={d:2}d B>={b:.0f}: n {len(g):6,}  mean {g.mean():+.3f}R")
    # control 2: momentum-matched cell expectation (symbol x half x r1 x r6, signed for SHORT)
    P_ = dev.copy(); P_['b1'] = pd.cut(-P_['r1'], CB.R1_EDGES, labels=False); P_['b6'] = pd.cut(-P_['r6'], CB.R6_EDGES, labels=False)
    cell = P_.groupby(['symbol', 'half', 'b1', 'b6'])['SHORT'].agg(['mean', 'size']); cell = cell[cell['size'] >= 5]['mean']
    S = P_[m]; exp = cell.reindex(pd.MultiIndex.from_frame(S[['symbol', 'half', 'b1', 'b6']])).to_numpy()
    ok = ~np.isnan(exp); ex = S.SHORT.to_numpy()[ok] - exp[ok]; elo, ehi = ci_mean(ex, S.week.to_numpy()[ok])
    print(f"  control 2, state minus momentum-matched cell: {ex.mean():+.3f}R [{elo:+.3f}, {ehi:+.3f}]  (n {ok.sum():,})")
    # control 3: fresh low, NO bounce (short near the low) vs the bounce
    near = dev[(dev.days <= PRIMARY[0]) & (dev.bounce < 1.0)].SHORT
    print(f"  control 3, fresh low but bounce < 1 ATR: n {len(near):,}  mean {near.mean():+.3f}R  (state {v['mean']:+.3f}R)")
    # verdict
    sup = (v['hi'] < 0 and v['d'] <= -BAR and v['dhi'] < 0 and neg >= np.ceil(2 / 3 * len(hy))
           and b5[m5].SHORT.mean() < 0 and gneg >= 7)
    notsup = v['lo'] > -BAR
    print(f"\n  grid cells with state mean < 0: {gneg}/9")
    print("  VERDICT (dev):", 'SUPPORTED' if sup else ('NOT SUPPORTED' if notsup else 'INCONCLUSIVE'))


def holdout(F):
    h = F[(F.timestamp >= CC.BOUNDARY) & F.SHORT.notna() & F.days.notna()].copy()
    verdict_block(h, f'HOLDOUT 2025-12-29 -> {pd.to_datetime(h.timestamp.max(), unit="s"):%Y-%m-%d}')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'power'
    F = load()
    {'power': power, 'dev': dev_run, 'holdout': holdout}[mode](F)
