#!/usr/bin/env python3
"""
Indicator x regime interaction sweep. Pre-declared in docs/research/indicator-regime-sweep.md
(committed BEFORE this ran). Question: does any production indicator's edge over an equally strong
bar DIFFER between a bear market and a bull market?

  signals   12 production columns from csv_exports_v14, event-ised (first 4H row the condition holds)
  regime    BTC trailing 90-day return (RISING > +10%, FALLING < -10%), causal; secondary: emaRegime
  trade     G1 - market at the 4H close, 2 ATR stop, 6 ATR target, 72h, 0.171% round trip
  control   momentum-matched bars in the same symbol x half-year x REGIME x r1 bin x r6 bin
  statistic Delta = excess(RISING) - excess(FALLING); Holm across 24; symbol consistency

Run:  python3 indicator_regime_sweep.py
"""
import glob, os, sqlite3, sys
import numpy as np
import pandas as pd

from _payoff import simulate, PayoffParams
import channel_breakout_test as CB
from flow_direction_test import holm

FEAT, PATH = CB.FEAT, CB.PATH
G1 = (2.0, 6.0)
APP = {'LONG': (4.0, 6.0), 'SHORT': (2.0, 3.0)}
FEE = 0.171
WEEK, DAY = 7 * 86400, 86400
MIN_CELL, N_BOOT = 5, 10000
UP, DOWN, TRAIL_D = 0.10, -0.10, 90          # inherited from phase3_regime_split.py, not tuned
BAR = 0.04                                   # the pre-declared interaction bar, in R
MIN_SYM_EVENTS = 20
COLS = ['timestamp', 'price', 'atrPercent', 'biasAlignment', 'emaRegime', 'dStochCross', 'dMacdCross',
        'hStochCross', 'hMacdCross', 'dEmaCross', 'dRsi', 'dBBPercentB', 'dDivergence', 'hRsi', 'dAdx',
        'dAdxBullish']
FAMILIES = ['P1 daily Stoch cross', 'P2 bias alignment', 'P3 union (shipped)', 'P4 daily MACD cross',
            'P5 4H Stoch cross', 'P6 4H MACD cross', 'P7 daily EMA cross', 'P8 daily RSI 30/70',
            'P9 daily BB extreme', 'P10 daily divergence', 'P11 4H RSI 30/70', 'P12 ADX>25 onset']
REGIMES = ['RISING', 'NEUTRAL', 'FALLING']
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'marketscope-worker', 'marketscope.db')


# ─────────────────────────────────────────────────────────────────────────────
# regime
# ─────────────────────────────────────────────────────────────────────────────
def btc_regime_series():
    """Daily BTC closes from the hourly path. The close of calendar day D is KNOWN at (D+1) 00:00 UTC;
    trailing return over 90 CALENDAR days. Returns (known_ts, trail), sorted."""
    p = pd.read_csv(f'{PATH}/BTCUSDT.csv').sort_values('ts').drop_duplicates('ts')
    day = p['ts'].to_numpy(np.int64) // DAY
    g = p.groupby(day)['close'].last()
    full = pd.RangeIndex(g.index.min(), g.index.max() + 1)
    c = g.reindex(full).ffill()
    trail = c / c.shift(TRAIL_D) - 1.0
    out = pd.DataFrame({'known_ts': (c.index.to_numpy(np.int64) + 1) * DAY, 'btc_trail': trail.to_numpy()})
    return out.dropna().reset_index(drop=True)


def label(trail):
    return np.where(trail > UP, 'RISING', np.where(trail < DOWN, 'FALLING', 'NEUTRAL'))


def crosscheck_db(reg):
    """Agreement with the same definition on the box's own 1d archive (phase3_regime_split's source)."""
    try:
        con = sqlite3.connect(DB)
        b = pd.read_sql("SELECT timestamp/1000 AS ts, close FROM candles WHERE symbol='BTCUSDT' AND interval='1d' "
                        "ORDER BY timestamp", con)
    except Exception as e:
        print(f'  (db cross-check skipped: {e})'); return
    b['known_ts'] = b['ts'].astype(np.int64) + DAY
    b['db_trail'] = b['close'] / b['close'].shift(TRAIL_D) - 1.0
    m = reg.merge(b[['known_ts', 'db_trail']], on='known_ts').dropna()
    agree = (label(m['btc_trail']) == label(m['db_trail'])).mean()
    print(f'  regime cross-check vs marketscope.db 1d: {len(m):,} days overlap, label agreement {agree:.1%}, '
          f'max |trail diff| {np.abs(m.btc_trail - m.db_trail).max():.4f}')


# ─────────────────────────────────────────────────────────────────────────────
# events
# ─────────────────────────────────────────────────────────────────────────────
def turns(cond):
    c = np.asarray(pd.Series(cond).fillna(False).astype(bool))
    out = np.zeros(len(c), bool); out[1:] = c[1:] & ~c[:-1]
    return out


def detect(f):
    """Per family x side: boolean event mask over the rows of f (sorted, full)."""
    ev = {}
    sc, ba, mc = f['dStochCross'], f['biasAlignment'], f['dMacdCross']
    for side, sg, al, opp in (('LONG', 1, 'aligned_bullish', 'aligned_bearish'),
                              ('SHORT', -1, 'aligned_bearish', 'aligned_bullish')):
        p1 = turns(sc == sg)
        p2 = turns(ba == al)
        ev[('P1 daily Stoch cross', side)] = p1
        ev[('P2 bias alignment', side)] = p2
        ev[('P3 union (shipped)', side)] = (p1 & (ba != opp).to_numpy()) | (p2 & (sc != -sg).to_numpy())
        ev[('P4 daily MACD cross', side)] = turns(mc == sg)
        ev[('P5 4H Stoch cross', side)] = (f['hStochCross'] == sg).to_numpy()
        ev[('P6 4H MACD cross', side)] = (f['hMacdCross'] == sg).to_numpy()
        ev[('P7 daily EMA cross', side)] = turns(sg * f['dEmaCross'] > 0)
        ev[('P8 daily RSI 30/70', side)] = turns(f['dRsi'] < 30) if sg > 0 else turns(f['dRsi'] > 70)
        ev[('P9 daily BB extreme', side)] = turns(f['dBBPercentB'] <= 0.1) if sg > 0 else turns(f['dBBPercentB'] >= 0.9)
        ev[('P10 daily divergence', side)] = turns(f['dDivergence'] == sg)
        ev[('P11 4H RSI 30/70', side)] = turns(f['hRsi'] < 30) if sg > 0 else turns(f['hRsi'] > 70)
        ev[('P12 ADX>25 onset', side)] = turns(f['dAdx'] > 25) & ((f['dAdxBullish'] == (1 if sg > 0 else 0)).to_numpy())
    return ev


# ─────────────────────────────────────────────────────────────────────────────
# statistics
# ─────────────────────────────────────────────────────────────────────────────
def p_two_sided_diff(a, b_, col):
    """P-value for mean(a) - mean(b) != 0, cluster bootstrap by week and symbol (jointly resampled);
    the LARGER of the two (more conservative)."""
    ps = []
    for by in ('week', 'symbol'):
        keys = np.array(sorted(set(a[by].unique()) | set(b_[by].unique())))
        if len(keys) < 5:
            return np.nan
        sa, na = CB._cluster_sums(a, col, by, keys); sb, nb = CB._cluster_sums(b_, col, by, keys)
        idx = np.random.default_rng(17).integers(0, len(keys), size=(N_BOOT, len(keys)))
        d = sa[idx].sum(1) / np.maximum(na[idx].sum(1), 1) - sb[idx].sum(1) / np.maximum(nb[idx].sum(1), 1)
        ps.append(2 * min((d <= 0).mean(), (d >= 0).mean()))
    return float(min(1.0, max(ps)))


def sym_consistency(dR, dF, pooled_sign):
    k = m = 0
    for s in set(dR['symbol']) & set(dF['symbol']):
        r, f_ = dR[dR.symbol == s], dF[dF.symbol == s]
        if len(r) < MIN_SYM_EVENTS or len(f_) < MIN_SYM_EVENTS:
            continue
        m += 1; k += np.sign(r['excess'].mean() - f_['excess'].mean()) == pooled_sign
    return int(k), int(m)


def verdict(delta, lo, hi, holm_p, k, m):
    if abs(delta) >= BAR and (lo > 0 or hi < 0) and holm_p < 0.05 and m >= 5 and k / m >= 0.7:
        return 'REGIME-DEPENDENT'
    if -BAR < lo and hi < BAR:
        return 'NOT REGIME-DEPENDENT'
    return 'INCONCLUSIVE'


# ─────────────────────────────────────────────────────────────────────────────
def main():
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{FEAT}/*.csv')} &
                  {os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')})
    reg = btc_regime_series()
    print(f'INDICATOR x REGIME SWEEP - {len(syms)} symbols, G1 2 ATR / 3R / 72h, net of {FEE}% round trip')
    crosscheck_db(reg)
    rows = []
    for s in syms:
        f = pd.read_csv(f'{FEAT}/{s}.csv', low_memory=False, usecols=COLS)
        t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
        p = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p)
        m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        good = set(m.loc[(m['close'] - m['price']).abs() / m['price'] <= 0.01, 'timestamp'])
        ev = detect(f)                                   # on the FULL frame, so a dropped row cannot fake a transition
        f['good'] = f['timestamp'].isin(good)
        f = pd.merge_asof(f, reg, left_on='timestamp', right_on='known_ts', direction='backward')
        f['regime'] = label(f['btc_trail']); f.loc[f['btc_trail'].isna(), 'regime'] = np.nan
        f['period'] = CB.half_year(f['timestamp'].to_numpy())
        mom = CB.momentum_frame(s, b).dropna(subset=['r1', 'r6'])
        fm = f.merge(mom[['timestamp', 'r1', 'r6']], on='timestamp', how='left')
        fsim = f.loc[f['good'], ['timestamp', 'price', 'atrPercent']].reset_index(drop=True)

        for side, sg in (('LONG', 1), ('SHORT', -1)):
            fm['b1'] = np.digitize(sg * fm['r1'], CB.R1_EDGES[1:-1]); fm['b6'] = np.digitize(sg * fm['r6'], CB.R6_EDGES[1:-1])
            sims = {}
            for gname, (st, tp) in (('G1', G1), ('APP', APP[side])):
                o, _ = simulate(fsim, p, symbol=s, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                                params=PayoffParams(wait_h=0, hold_h=72, stop_atr=st, tp_atr=tp, fee_pct=FEE))
                sims[gname] = o[['timestamp', 'oppR']].rename(columns={'oppR': gname})
            S = fm.merge(sims['G1'], on='timestamp').merge(sims['APP'], on='timestamp')
            S = S.dropna(subset=['r1', 'r6', 'regime'])
            cell = (S.groupby(['period', 'regime', 'b1', 'b6'])['G1'].agg(['mean', 'size']).reset_index())
            cell = cell[cell['size'] >= MIN_CELL].rename(columns={'mean': 'ctrl'})
            cell_e = (S.dropna(subset=['emaRegime']).groupby(['period', 'emaRegime', 'b1', 'b6'])['G1']
                      .agg(['mean', 'size']).reset_index())
            cell_e = cell_e[cell_e['size'] >= MIN_CELL].rename(columns={'mean': 'ctrl_ema'})
            ta = S.groupby('regime')['G1'].mean().rename('take_all').reset_index()
            ta_e = S.groupby('emaRegime')['G1'].mean().rename('take_all_ema').reset_index()
            base = (S.merge(cell[['period', 'regime', 'b1', 'b6', 'ctrl']], on=['period', 'regime', 'b1', 'b6'], how='left')
                     .merge(cell_e[['period', 'emaRegime', 'b1', 'b6', 'ctrl_ema']], on=['period', 'emaRegime', 'b1', 'b6'], how='left')
                     .merge(ta, on='regime', how='left').merge(ta_e, on='emaRegime', how='left'))
            for (fam, sd), mask in ev.items():
                if sd != side:
                    continue
                ets = f.loc[mask, 'timestamp']
                x = base[base['timestamp'].isin(ets)].copy()
                x['family'] = fam; x['side'] = side; x['symbol'] = s
                rows.append(x[['symbol', 'timestamp', 'family', 'side', 'period', 'regime', 'emaRegime', 'G1', 'APP',
                               'ctrl', 'ctrl_ema', 'take_all', 'take_all_ema']])
        print(f'  {s}', file=sys.stderr, flush=True)

    D = pd.concat(rows, ignore_index=True)
    D['week'] = D['timestamp'] // WEEK
    D['excess'] = D['G1'] - D['ctrl']
    D['excess_ema'] = D['G1'] - D['ctrl_ema']
    os.makedirs('flow_data', exist_ok=True)
    D.to_pickle('flow_data/indicator_regime_sweep.pkl')

    # sanity gate: the matched control must sit near take-all INSIDE each regime
    print('\nSANITY GATE - matched-control mean vs take-all, per side x regime (must be close):')
    for side in ('LONG', 'SHORT'):
        for r in REGIMES:
            d = D[(D.side == side) & (D.regime == r)].dropna(subset=['ctrl'])
            print(f'  {side:<6}{r:<9} ctrl {d.ctrl.mean():+.4f}  take-all {d.take_all.mean():+.4f}  (n events {len(d):,})')

    # primary: interaction
    print(f'\nPRIMARY - Delta = excess(RISING) - excess(FALLING); bar +-{BAR}R; Holm across 24')
    print(f"  {'family':<22}{'side':<6}{'nR':>6}{'nF':>6}{'exR':>8}{'exF':>8}{'Delta':>8}   95% CI (wider)        by     "
          f"{'syms':>6}{'p':>7}{'holm':>7}   verdict")
    res = []
    for fam in FAMILIES:
        for side in ('LONG', 'SHORT'):
            d = D[(D.family == fam) & (D.side == side)].dropna(subset=['excess'])
            dR, dF = d[d.regime == 'RISING'], d[d.regime == 'FALLING']
            if len(dR) < 30 or len(dF) < 30:
                res.append((fam, side, len(dR), len(dF), None)); continue
            delta = dR['excess'].mean() - dF['excess'].mean()
            (lo, hi), by = CB.wider(dR, dF, 'excess')
            k, m = sym_consistency(dR, dF, np.sign(delta))
            res.append((fam, side, len(dR), len(dF), dict(exR=dR['excess'].mean(), exF=dF['excess'].mean(), delta=delta,
                                                          lo=lo, hi=hi, by=by, k=k, m=m, p=p_two_sided_diff(dR, dF, 'excess'))))
    adj = iter(holm([r[4]['p'] for r in res if r[4] is not None]))
    for fam, side, nR, nF, r in res:
        if r is None:
            print(f'  {fam:<22}{side:<6}{nR:>6}{nF:>6}   too few events in a regime'); continue
        a = next(adj); r['holm'] = a; r['verdict'] = verdict(r['delta'], r['lo'], r['hi'], a, r['k'], r['m'])
        print(f"  {fam:<22}{side:<6}{nR:>6}{nF:>6}{r['exR']:>+8.4f}{r['exF']:>+8.4f}{r['delta']:>+8.4f}   "
              f"[{r['lo']:+.4f}, {r['hi']:+.4f}] {r['by']:<7}{r['k']:>3}/{r['m']:<3}{r['p']:>7.3f}{a:>7.3f}   {r['verdict']}")

    # secondary 1: per-regime excess (does the signal beat an equally strong bar in THAT regime), and raw net R
    print('\nSECONDARY 1 - per regime: raw net R | excess vs matched control [95% CI] half-years+ (reported only)')
    for fam in FAMILIES:
        for side in ('LONG', 'SHORT'):
            parts = []
            for r in REGIMES:
                d = D[(D.family == fam) & (D.side == side) & (D.regime == r)].dropna(subset=['excess'])
                if len(d) < 30:
                    parts.append(f'{r[:4]} n{len(d):<5} -'); continue
                (lo, hi), _ = CB.wider(d, None, 'excess'); pos, tot, _ = CB.periods_pos(d, 'excess')
                star = '*' if (d['excess'].mean() >= 0.02 and lo > 0) else ' '
                parts.append(f'{r[:4]} n{len(d):<5} raw {d.G1.mean():+.3f} ex {d.excess.mean():+.3f}[{lo:+.3f},{hi:+.3f}]{star}{pos}/{tot}')
            print(f'  {fam:<22}{side:<6}' + ' | '.join(parts))
    print('  (* = excess >= +0.02R with CI lower > 0 in that regime)')

    # secondary 2: the app's own flag
    print("\nSECONDARY 2 - emaRegime split (the app's CRYPTO REGIME flag): Delta_ema = excess(bullish) - excess(bearish)")
    for fam in FAMILIES:
        for side in ('LONG', 'SHORT'):
            d = D[(D.family == fam) & (D.side == side)].dropna(subset=['excess_ema'])
            dB, dBe = d[d.emaRegime == 'bullish'], d[d.emaRegime == 'bearish']
            if len(dB) < 30 or len(dBe) < 30:
                print(f'  {fam:<22}{side:<6} too few'); continue
            (lo, hi), by = CB.wider(dB, dBe, 'excess_ema')
            print(f"  {fam:<22}{side:<6} n {len(dB):>5}/{len(dBe):<5} ex bull {dB.excess_ema.mean():+.4f}  ex bear {dBe.excess_ema.mean():+.4f}"
                  f"  Delta {dB.excess_ema.mean() - dBe.excess_ema.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {by}"
                  f"   raw bull {dB.G1.mean():+.3f} bear {dBe.G1.mean():+.3f}")

    # secondary 3: app geometry, raw net R by regime
    print('\nSECONDARY 3 - app geometry (LONG 4 ATR / 1.5R, SHORT 2 ATR / 1.5R), raw net R by regime')
    for fam in FAMILIES:
        for side in ('LONG', 'SHORT'):
            d = D[(D.family == fam) & (D.side == side)]
            g = d.groupby('regime')['APP'].agg(['mean', 'size'])
            print(f'  {fam:<22}{side:<6}' + '  '.join(f"{r[:4]} {g.loc[r, 'mean']:+.3f} (n {int(g.loc[r, 'size']):,})"
                                                     if r in g.index else f'{r[:4]} -' for r in REGIMES))

    # power: event counts per cell for the record
    print('\nEVENT COUNTS per family x side x regime:')
    cnt = D.groupby(['family', 'side', 'regime']).size().unstack('regime').reindex(columns=REGIMES).fillna(0).astype(int)
    print(cnt.to_string())


if __name__ == '__main__':
    main()
