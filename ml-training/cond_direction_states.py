#!/usr/bin/env python3
"""
Conditional direction search, Arm 1 - the state table. Pre-declared in
docs/research/conditional-direction-search.md (committed BEFORE this ran).

46 states x 3 horizons (4h / 24h / 72h) on csv_exports_v14 (77 crypto, 4H rows, leak-fixed).
Development = everything before the frozen 6-month holdout; selection on development with Holm
across 138 tests; survivors confirmed ONCE on the holdout.

Run:  python3 cond_direction_states.py
"""
import glob, os, sys
import numpy as np
import pandas as pd

from indicator_regime_sweep import btc_regime_series, label as regime_label
from flow_direction_test import holm

FEAT = 'csv_exports_v14'
FOMC = 'fomc_usmpd_events.csv'
BAR_S, WEEK, DAY = 14400, 7 * 86400, 86400
HOLDOUT_MONTHS = 6
FEE = 0.171                       # percent, round trip
ACC_BAR = 0.55
N_BOOT = 10000
MIN_PERIOD_N = 20
HORIZONS = {'4h': 'fwdReturn4H', '24h': 'fwdReturn24H', '72h': 'fwdReturn72H'}
COLS = ['symbol', 'timestamp', 'price', 'atrPercent', 'fundingRateRaw', 'oiChangePct', 'takerRatioRaw',
        'longPctRaw', 'basisPct', 'fearGreedIndex', 'emaRegime', 'atrPercentile', 'dBBPercentB', 'dDivergence',
        'hourBucket', 'isWeekend', 'biasAlignment', 'dStochCross'] + list(HORIZONS.values())


# ─────────────────────────────────────────────────────────────────────────────
# data
# ─────────────────────────────────────────────────────────────────────────────
def load(extra=()):
    cols = list(dict.fromkeys(COLS + list(extra)))
    parts = []
    for fp in sorted(glob.glob(f'{FEAT}/*.csv')):
        f = pd.read_csv(fp, low_memory=False, usecols=cols)
        t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        ts = f['timestamp'].to_numpy(np.int64); px = f['price'].to_numpy(float)
        atr = f['atrPercent'].to_numpy(float)
        atr = np.where(atr > 0, atr, np.nan)
        # r1: this bar's return in ATR, only when the previous row is the previous 4H bar
        r1 = np.full(len(f), np.nan)
        ok = np.r_[False, np.diff(ts) == BAR_S]
        r1[ok] = (px[ok] / px[np.flatnonzero(ok) - 1] - 1.0) * 100.0 / atr[ok]
        # r6: trailing 24h return in ATR, only over six contiguous rows
        r6 = np.full(len(f), np.nan)
        ok6 = np.zeros(len(f), bool); ok6[6:] = (ts[6:] - ts[:-6]) == 6 * BAR_S
        r6[ok6] = (px[ok6] / px[np.flatnonzero(ok6) - 6] - 1.0) * 100.0 / atr[ok6]
        # streak: signed run length of r1's sign (requires contiguity, reset on a gap or NaN)
        streak = np.zeros(len(f), int)
        for i in range(1, len(f)):
            if not ok[i] or np.isnan(r1[i]) or r1[i] == 0:
                streak[i] = 0
            elif r1[i] > 0:
                streak[i] = streak[i - 1] + 1 if streak[i - 1] > 0 else 1
            else:
                streak[i] = streak[i - 1] - 1 if streak[i - 1] < 0 else -1
        f['r1'], f['r6'], f['streak'] = r1, r6, streak
        parts.append(f)
        print(f'  {os.path.basename(fp)[:-4]}', file=sys.stderr, flush=True)
    F = pd.concat(parts, ignore_index=True)
    reg = btc_regime_series()
    F = pd.merge_asof(F.sort_values('timestamp'), reg, left_on='timestamp', right_on='known_ts', direction='backward')
    F['btc_regime'] = regime_label(F['btc_trail']); F.loc[F['btc_trail'].isna(), 'btc_regime'] = np.nan
    d = pd.to_datetime(F['timestamp'], unit='s')
    F['period'] = d.dt.year.astype(str) + np.where(d.dt.month <= 6, 'H1', 'H2')
    F['week'] = F['timestamp'] // WEEK
    F['utc_weekday'] = d.dt.weekday; F['utc_hour'] = d.dt.hour
    return F.reset_index(drop=True)


def fomc_rows(F):
    """Row timestamps of the 4H bar containing each SCHEDULED statement, with the surprise sign."""
    ev = pd.read_csv(FOMC, parse_dates=['date_time_et'])
    ev = ev[ev['Unscheduled'] == 0].copy()
    t_utc = ev['date_time_et'].dt.tz_localize('America/New_York').dt.tz_convert('UTC')
    # AMENDMENT (labelled, 2026-10-17): the first run divided the int64 view by 1e9, but pandas holds these
    # datetimes in MICROseconds, so every statement landed in 1970 and S37/S38 matched no row ("too few").
    # Seconds are taken from total_seconds() so the unit cannot matter.
    secs = (t_utc - pd.Timestamp('1970-01-01', tz='UTC')).dt.total_seconds().astype(np.int64)
    ev['bar_ts'] = secs // BAR_S * BAR_S
    ev['sgn'] = -np.sign(ev['ME'].astype(float))             # hawkish (ME > 0) -> DOWN
    ev = ev[ev['sgn'] != 0]
    first = dict(zip(ev['bar_ts'], ev['sgn']))
    nxt = {}
    for b, s in zip(ev['bar_ts'], ev['sgn']):
        for k in range(1, 7):
            nxt[b + k * BAR_S] = s
    s37 = F['timestamp'].map(first); s38 = F['timestamp'].map(nxt)
    return s37.fillna(0).to_numpy(), s38.fillna(0).to_numpy()


# ─────────────────────────────────────────────────────────────────────────────
# states: name -> (mask, predicted side: +1 UP / -1 DOWN / 0 two-sided)
# ─────────────────────────────────────────────────────────────────────────────
def build_states(F):
    g = lambda c: F[c].to_numpy(float)
    r1, r6, st = g('r1'), g('r6'), F['streak'].to_numpy()
    oi = np.clip(g('oiChangePct'), -100, 1000)              # the export has absurd outliers; the thresholds are +-5 / -3
    fr, lp, tk, bs, fg = g('fundingRateRaw'), g('longPctRaw'), g('takerRatioRaw'), g('basisPct'), g('fearGreedIndex')
    ema = F['emaRegime'].to_numpy(); reg = F['btc_regime'].to_numpy()
    atrp, bb, dv = g('atrPercentile'), g('dBBPercentB'), g('dDivergence')
    hb, wk = g('hourBucket'), g('isWeekend')
    ba, sc = F['biasAlignment'].to_numpy(), g('dStochCross')
    s37, s38 = fomc_rows(F)
    nn = lambda x: np.nan_to_num(x, nan=np.inf)             # NaN never satisfies a <= test
    nn_ = lambda x: np.nan_to_num(x, nan=-np.inf)           # NaN never satisfies a >= test
    S = {}
    S['S1 cascade (r1<=-3)'] = (nn(r1) <= -3, +1)
    S['S2 cascade + OI flush'] = ((nn(r1) <= -2) & (nn(oi) <= -3), +1)
    S['S3 squeeze (r1>=+3)'] = (nn_(r1) >= 3, -1)
    S['S4 squeeze + OI flush'] = ((nn_(r1) >= 2) & (nn(oi) <= -3), -1)
    S['S5 24h capitulation (r6<=-5)'] = (nn(r6) <= -5, +1)
    S['S6 24h blow-off (r6>=+5)'] = (nn_(r6) >= 5, -1)
    S['S7 funding hot (>=0.05)'] = (nn_(fr) >= 0.05, -1)
    S['S8 funding negative (<=-0.01)'] = (nn(fr) <= -0.01, +1)
    S['S9 longs crowded (>=65)'] = (nn_(lp) >= 65, -1)
    S['S10 shorts crowded (<=45)'] = ((nn(lp) <= 45) & (lp > 0), +1)
    S['S11 OI surge, price up'] = ((nn_(oi) >= 5) & (nn_(r1) > 0), 0)
    S['S12 OI surge, price down'] = ((nn_(oi) >= 5) & (nn(r1) < 0), 0)
    S['S13 taker buy aggr (>=1.3)'] = (nn_(tk) >= 1.3, 0)
    S['S14 taker sell aggr (<=0.75)'] = ((nn(tk) <= 0.75) & (tk > 0), 0)
    S['S15 basis rich (>=0.10)'] = (nn_(bs) >= 0.10, -1)
    S['S16 basis negative (<=-0.10)'] = (nn(bs) <= -0.10, +1)
    S['S17 extreme fear (<=20)'] = (nn(fg) <= 20, +1)
    S['S18 extreme greed (>=80)'] = (nn_(fg) >= 80, -1)
    S['S19 own EMA regime bullish'] = (ema == 'bullish', +1)
    S['S20 own EMA regime bearish'] = (ema == 'bearish', -1)
    S['S21 BTC 90d RISING'] = (reg == 'RISING', +1)
    S['S22 BTC 90d FALLING'] = (reg == 'FALLING', -1)
    S['S23 vol high (atr pct>=90)'] = (nn_(atrp) >= 90, 0)
    S['S24 vol low (atr pct<=10)'] = (nn(atrp) <= 10, 0)
    S['S25 BB breakout (%B>=1)'] = (nn_(bb) >= 1.0, +1)
    S['S26 BB breakdown (%B<=0)'] = (nn(bb) <= 0.0, -1)
    S['S27 bullish daily divergence'] = (dv == 1, +1)
    S['S28 bearish daily divergence'] = (dv == -1, -1)
    S['S29 4+ down bars'] = (st <= -4, +1)
    S['S30 4+ up bars'] = (st >= 4, -1)
    for k in range(4):
        S[f'S{31 + k} session bucket {k}'] = (hb == k, 0)
    S['S35 weekend'] = (wk == 1, 0)
    S['S36 Monday 00:00 bar'] = ((F['utc_weekday'].to_numpy() == 0) & (F['utc_hour'].to_numpy() == 0), 0)
    S['S37 post-FOMC first bar'] = (s37 != 0, s37)          # per-row predicted side
    S['S38 post-FOMC next 24h'] = (s38 != 0, s38)
    S['S39 bias bullish (control)'] = (ba == 'aligned_bullish', +1)
    S['S40 bias bearish (control)'] = (ba == 'aligned_bearish', -1)
    S['S41 dStoch cross up (control)'] = (sc == 1, +1)
    S['S42 dStoch cross down (control)'] = (sc == -1, -1)
    S['S43 fear + cascade'] = (S['S17 extreme fear (<=20)'][0] & S['S1 cascade (r1<=-3)'][0], +1)
    S['S44 FALLING + funding neg'] = (S['S22 BTC 90d FALLING'][0] & S['S8 funding negative (<=-0.01)'][0], +1)
    S['S45 RISING + funding hot'] = (S['S21 BTC 90d RISING'][0] & S['S7 funding hot (>=0.05)'][0], -1)
    S['S46 cascade on weekend'] = (S['S1 cascade (r1<=-3)'][0] & (wk == 1), +1)
    return S


# ─────────────────────────────────────────────────────────────────────────────
# statistics
# ─────────────────────────────────────────────────────────────────────────────
def cluster_boot_means(x, clusters, seed=0):
    """Bootstrap distribution of mean(x) resampling CLUSTERS with replacement."""
    g = pd.DataFrame({'x': x, 'c': clusters}).groupby('c')['x'].agg(['sum', 'size'])
    s, n = g['sum'].to_numpy(float), g['size'].to_numpy(float)
    if len(s) < 5:
        return None
    idx = np.random.default_rng(seed).integers(0, len(s), size=(N_BOOT, len(s)))
    return s[idx].sum(1) / np.maximum(n[idx].sum(1), 1)


def ci_and_p(correct, up, week, symbol, two_sided):
    """CI on accuracy (wider of week/symbol clusters) and the p-value vs 50%."""
    lo, hi, width, p = np.nan, np.nan, -1, np.nan
    for cl in (week, symbol):
        d = cluster_boot_means(correct, cl)
        if d is None:
            return np.nan, np.nan, np.nan
        l, h = np.percentile(d, [2.5, 97.5])
        if h - l > width:
            lo, hi, width = l, h, h - l
        if two_sided:
            du = cluster_boot_means(up, cl)
            pc = 2 * min((du <= 0.5).mean(), (du >= 0.5).mean())
        else:
            pc = (d <= 0.5).mean()
        p = pc if np.isnan(p) else max(p, pc)                 # the more conservative cluster
    return lo, hi, min(1.0, p)


def evaluate(D, mask, pred, fwd_col, side_fixed=None):
    sel = (np.asarray(mask, bool)) & D[fwd_col].notna().to_numpy()
    d = D.loc[sel, ['symbol', 'week', 'period', fwd_col, 'base_' + fwd_col]].copy()
    if len(d) < 30:
        return None
    up = (d[fwd_col] > 0).to_numpy()
    if isinstance(pred, np.ndarray):                        # per-row predicted side (post-FOMC states)
        side = pred[sel]; two_sided = False; side_lbl, side_val = 'per-row', 0
    else:
        two_sided = (pred == 0)
        if side_fixed is not None:
            side = side_fixed                               # holdout: the side chosen on development
        elif pred != 0:
            side = pred
        else:
            side = 1 if up.mean() >= 0.5 else -1           # two-sided: majority on development (in-sample)
        side_lbl, side_val = ('UP' if side > 0 else 'DOWN'), side
    correct = up == (side > 0)
    lo, hi, p = ci_and_p(correct.astype(float), up.astype(float), d['week'].to_numpy(), d['symbol'].to_numpy(), two_sided)
    pos = tot = 0
    for per, x in d.assign(c=correct).groupby('period'):
        if len(x) < MIN_PERIOD_N:
            continue
        tot += 1; pos += x['c'].mean() > 0.5
    net = np.mean(side * d[fwd_col].to_numpy()) - FEE
    return dict(n=len(d), p_up=up.mean(), acc=correct.mean(), lo=lo, hi=hi, p=p, pos=pos, tot=tot, net=net,
                base_gap=up.mean() - d['base_' + fwd_col].mean(), side=side_lbl, side_val=side_val)


def main():
    print('CONDITIONAL DIRECTION SEARCH - Arm 1, the state table (46 states x 3 horizons)')
    F = load()
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    dev, hold = F[F['timestamp'] < boundary].copy(), F[F['timestamp'] >= boundary].copy()
    for D in (dev, hold):                                   # period base rates, unconditional
        for h, c in HORIZONS.items():
            D['base_' + c] = D.groupby('period')[c].transform(lambda s: (s > 0).mean())
    print(f'  rows {len(F):,}  dev {len(dev):,} ({dev.week.nunique()} weeks)  holdout {len(hold):,} '
          f'({hold.week.nunique()} weeks, from {pd.to_datetime(boundary, unit="s").date()})')
    for h, c in HORIZONS.items():
        print(f'  unconditional P(up {h}): dev {(dev[c] > 0).mean():.4f}  holdout {(hold[c] > 0).mean():.4f}  '
              f'mean |r| {dev[c].abs().mean():.3f}%  breakeven acc {(0.5 + FEE / (2 * dev[c].abs().mean())):.3f}')

    S_dev = build_states(dev.reset_index(drop=True)); S_hold = build_states(hold.reset_index(drop=True))
    dev = dev.reset_index(drop=True); hold = hold.reset_index(drop=True)

    rows = []
    for name, (mask, pred) in S_dev.items():
        for h, c in HORIZONS.items():
            r = evaluate(dev, mask, pred, c)
            rows.append((name, h, r))
    ps = [r['p'] for _, _, r in rows if r is not None and not np.isnan(r['p'])]
    adj = iter(holm(ps))
    print(f'\nDEVELOPMENT ({dev.week.nunique()} weeks). acc = accuracy toward the predicted side (two-sided states: majority side, '
          f'in-sample). gap = P(up|state) - P(up|same half-year). net = mean side x return - {FEE}%')
    print(f"  {'state':<32}{'h':<5}{'n':>8}{'side':>5}{'P(up)':>7}{'acc':>7}   95% CI           {'gap':>7}{'net%':>8}{'half-yrs':>9}{'p':>7}{'holm':>7}  selected")
    selected = []
    for name, h, r in rows:
        if r is None or np.isnan(r['p']):
            print(f'  {name:<32}{h:<5}   too few'); continue
        a = next(adj); r['holm'] = a
        sel = a < 0.05 and r['acc'] >= ACC_BAR and r['tot'] >= 2 and r['pos'] / r['tot'] >= 0.7
        if sel:
            selected.append((name, h, r))
        print(f"  {name:<32}{h:<5}{r['n']:>8,}{r['side'][:4]:>5}{r['p_up']:>7.3f}{r['acc']:>7.3f}   [{r['lo']:.3f}, {r['hi']:.3f}]  "
              f"{r['base_gap']:>+7.3f}{r['net']:>+8.3f}{r['pos']:>5}/{r['tot']:<4}{r['p']:>7.3f}{a:>7.3f}  {'<-- SELECTED' if sel else ''}")

    print(f'\nHOLDOUT (touched once) - {len(selected)} development survivor(s)')
    if not selected:
        print('  none selected on development; the holdout is not opened for any state.')
    for name, h, r in selected:
        mask, pred = S_hold[name]
        side_fixed = r['side_val'] if r['side'] != 'per-row' else None
        rh = evaluate(hold, mask, pred, HORIZONS[h], side_fixed=side_fixed)
        if rh is None:
            print(f'  {name:<32}{h:<5} too few holdout events -> SELECTED-UNCONFIRMED'); continue
        v = ('PREDICTABLE' if rh['acc'] >= ACC_BAR and rh['lo'] > 0.5 and rh['net'] > 0 else
             'SELECTED-UNCONFIRMED' if rh['lo'] <= 0.5 <= rh['hi'] else 'REJECTED')
        print(f"  {name:<32}{h:<5} n {rh['n']:>6,}  acc {rh['acc']:.3f} [{rh['lo']:.3f}, {rh['hi']:.3f}]  net {rh['net']:+.3f}%  "
              f"half-yrs {rh['pos']}/{rh['tot']}  -> {v}")

    out = pd.DataFrame([dict(state=n, horizon=h, **{k: v for k, v in r.items() if k != 'side_val'}) for n, h, r in rows if r is not None])
    os.makedirs('flow_data', exist_ok=True)
    out.to_csv('flow_data/cond_direction_states_dev.csv', index=False)
    pd.to_pickle({'boundary': boundary, 'selected': [(n, h) for n, h, _ in selected]}, 'flow_data/cond_direction_states_meta.pkl')


if __name__ == '__main__':
    main()
