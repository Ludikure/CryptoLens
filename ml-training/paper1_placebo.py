#!/usr/bin/env python3
"""
Placebo for Bysik & Slepaczuk (2026): can their cost-aware retention rule, driven by forecasts with
NO skill, produce their headline (long-only XGBoost ARC 65.4%, Sharpe 1.09, MDD -67.4%, 251 trades)?

Pre-declared in docs/research/external-paper1-audit.md (committed before any placebo number).

Run:  python3 paper1_placebo.py
"""
import glob, os
import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
LAM, C, THR = 2.0, 0.001, 0.002          # the paper: lambda * c for a long-only entry/exit
TRADES = 251
PAPER = dict(arc=0.654, sharpe=1.09, mdd=-0.674)
PAPER_BH = dict(arc=0.563, sharpe=0.82, mdd=-0.778)
EXPOSURES = [0.5, 0.6, 0.7, 0.8, 0.9]
# AMENDMENT after the pre-declared data check failed on 2018-01 -> 2026-01 (B&H ARC 26.3% vs the
# paper's 56.3%): the paper's 27 x 3-month test folds end 2026-01-01, so its out-of-sample window
# starts 2019-04-01, where B&H reproduces ARC 57.3% and MDD -77.2%. Its Sharpe (0.82) does NOT
# reproduce under mean/sd (1.03) — a different convention — so the comparison is made RELATIVE to
# buy-and-hold in one convention: Sharpe ratio x1.33, ARC +9.1pp, max-DD improvement +10.4pp.
WINDOW = '2019-04-01'
REL = dict(sharpe_x=1.09 / 0.82, arc_gap=0.654 - 0.563, mdd_gain=-0.674 - -0.778)
SEEDS = 1000


def load():
    fs = sorted(glob.glob(f'{HERE}/flow_data/spot_1h/*.csv'))
    d = pd.concat([pd.read_csv(f, header=None, usecols=[0, 4], names=['ts', 'close']) for f in fs])
    d['ts'] = d['ts'].astype('int64')
    d['ts'] = d['ts'].where(d['ts'] <= 10**14, d['ts'] // 1000)
    d = d.drop_duplicates('ts').sort_values('ts')
    d['t'] = pd.to_datetime(d['ts'], unit='ms', utc=True)
    d = d[(d['t'] >= WINDOW) & (d['t'] <= '2026-01-01')].reset_index(drop=True)
    return d


def metrics(net, hours_per_year=8760):
    """net: (seeds, T) hourly simple returns. ARC compounding; two Sharpe conventions."""
    eq = np.cumprod(1 + net, axis=-1)
    years = net.shape[-1] / hours_per_year
    arc = eq[..., -1] ** (1 / years) - 1
    asd = net.std(axis=-1) * np.sqrt(hours_per_year)
    sharpe_mean = net.mean(axis=-1) * hours_per_year / asd          # arithmetic mean / sd
    ir_arc = arc / asd                                             # ARC / ASD (Slepaczuk's IR*)
    peak = np.maximum.accumulate(eq, axis=-1)
    mdd = (eq / peak - 1).min(axis=-1)
    return arc, sharpe_mean, ir_arc, mdd


def params_for(exposure, n_hours):
    """Normal (mu, s) so the long-only rule switches ~TRADES times and is long `exposure` of the time."""
    L = 2 * n_hours / TRADES                 # mean length of one flat+long cycle, hours
    p_dn = 1 / (exposure * L)                # exit hazard while long
    p_up = 1 / ((1 - exposure) * L)          # entry hazard while flat
    a, b = norm.ppf(1 - p_up), norm.ppf(p_dn)
    s = 2 * THR / (a - b)
    return THR - a * s, s


def placebo(r, exposure, seeds=SEEDS, chunk=100):
    mu, s = params_for(exposure, len(r))
    out = []
    for c0 in range(0, seeds, chunk):
        rng = np.random.default_rng(10_000 * int(exposure * 100) + c0)
        f = rng.normal(mu, s, size=(chunk, len(r)))
        code = np.where(f > THR, 1, np.where(f < -THR, -1, 0))          # retain unless |f| clears the cost bar
        idx = np.where(code != 0, np.arange(len(r)), -1)
        last = np.maximum.accumulate(idx, axis=1)
        pos = np.where(last >= 0, np.take_along_axis(code, np.clip(last, 0, None), axis=1) == 1, False).astype(float)
        dpos = np.abs(np.diff(pos, axis=1, prepend=0.0))
        # the position chosen at hour t earns the return t -> t+1 (paper's close-to-close timing)
        net = pos[:, :-1] * r[None, 1:] - C * dpos[:, :-1]
        a_, sm, ir, md = metrics(net)
        out.append(pd.DataFrame({'arc': a_, 'sharpe': sm, 'ir': ir, 'mdd': md,
                                 'trades': dpos.sum(1), 'exposure': pos.mean(1)}))
    return pd.concat(out, ignore_index=True)


def main():
    d = load()
    px = d['close'].to_numpy(float)
    r = np.r_[0.0, px[1:] / px[:-1] - 1]
    print(f"hourly bars {len(d):,}  {d['t'].iloc[0]} -> {d['t'].iloc[-1]}")
    arc, sm, ir, mdd = metrics(r[None, 1:])
    bh = dict(arc=arc[0], sharpe=sm[0], mdd=mdd[0])
    print(f"DATA CHECK buy-and-hold: ARC {arc[0]:.1%} (paper 56.3%)  Sharpe mean/sd {sm[0]:.2f}  ARC/ASD {ir[0]:.2f} "
          f"(paper 0.82)  MDD {mdd[0]:.1%} (paper -77.8%)")
    print(f"PAPER vs its own B&H: Sharpe x{REL['sharpe_x']:.2f}, ARC {REL['arc_gap']:+.1%}, max DD {REL['mdd_gain']:+.1%} better")

    print(f"\nPLACEBO: skill-free forecasts, the paper's rule (0.20% bar, 10 bp/change), {SEEDS} seeds per exposure;"
          f" every metric RELATIVE to buy-and-hold in the same convention")
    print(f"  {'exposure':>9}{'trades':>8}{'Sharpe/B&H p5/p50/p95':>26}{'ARC−B&H p5/p50/p95':>28}{'DD gain p50':>12}"
          f"{'P(Sharpe≥x1.33)':>17}{'P(all three ≥ paper)':>22}")
    for e in EXPOSURES:
        p = placebo(r, e)
        sx = p['sharpe'] / bh['sharpe']; ag = p['arc'] - bh['arc']; dg = p['mdd'] - bh['mdd']
        q = lambda x, k: np.percentile(x, k)
        allthree = ((sx >= REL['sharpe_x']) & (ag >= REL['arc_gap']) & (dg >= REL['mdd_gain'])).mean()
        print(f"  {p['exposure'].mean():>9.0%}{p['trades'].mean():>8.0f}"
              f"      {q(sx,5):>5.2f} {q(sx,50):>5.2f} {q(sx,95):>5.2f}"
              f"      {q(ag,5):>+7.1%} {q(ag,50):>+7.1%} {q(ag,95):>+7.1%}"
              f"{q(dg,50):>+12.1%}{(sx >= REL['sharpe_x']).mean():>17.1%}{allthree:>22.1%}")

    # funding a long perp would have paid (the paper applies none)
    fs = sorted(glob.glob(f'{HERE}/flow_data/fund_hist/*.csv'))
    fu = pd.concat([pd.read_csv(f) for f in fs])
    fu['t'] = pd.to_datetime(fu['calc_time'], unit='ms', utc=True)
    yr = fu.groupby(fu['t'].dt.year)['last_funding_rate'].sum()
    print(f"\nFUNDING a continuously-long BTCUSDT perp would have paid (Binance, sum of settled rates):")
    print("  " + "  ".join(f"{y}: {v:+.1%}" for y, v in yr.items()) + f"   mean {yr.mean():+.1%}/yr")
    print(f"  at 70-90% time in market: ~{0.7 * yr.mean():.1%} to {0.9 * yr.mean():.1%} per year, against the paper's "
          f"+9.1pp/yr ARC gap to buy-and-hold")


if __name__ == '__main__':
    main()
