#!/usr/bin/env python3
"""
Rally precursors, Arm C - a rally model with the crash control and the lag control.
Pre-declared in docs/research/rally-precursors.md (committed BEFORE this ran).

LightGBM (depth 4 / 150 trees) on development daily rows, target Rally-72 (fwdReturn72H >= +15%), three
expanding folds, 14-day embargo. In the model's TOP DECILE per fold: P(rally) vs base, P(crash) vs base,
directional lift with a week-cluster CI, LONG mean 72h return net of fees, and _payoff LONG at the app's
geometry (4 ATR / 1.5R) and the convex 1 ATR / 5R on the 24 path symbols. Controls: random labels, lag-30.

Run:  python3 rally_model.py
"""
import glob, os, sys
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

from rally_precursors import build_frame, wk_boot_mean, DERIVED
from cond_direction_states import HOLDOUT_MONTHS, FEE
from edge_validation import FEATURES
from _payoff import simulate, PayoffParams
import channel_breakout_test as CB

EMBARGO = 14 * 86400
FOLD_Q = [0.40, 0.55, 0.70, 1.00]
LAG_DAYS = 30
PARAMS = dict(objective='binary', num_leaves=15, max_depth=4, learning_rate=0.05, n_estimators=150,
              min_child_samples=100, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1, n_jobs=-1)
GEOMS = {'APP LONG (4 ATR / 1.5R)': (4.0, 6.0), 'convex (1 ATR / 5R)': (1.0, 5.0)}
PATH = CB.PATH


def top_decile_stats(va, p, tag):
    k = int(len(p) * 0.1); top = np.argsort(-p)[:k]
    r, c = va['rally'].to_numpy(), va['crash'].to_numpy()
    base_gap = (r - c).mean()
    z = (r - c).astype(float)[top]
    b = wk_boot_mean(z, va['week'].to_numpy()[top])
    lift = z.mean() - base_gap; lo, hi = (np.percentile(b, [2.5, 97.5]) - base_gap) if b is not None else (np.nan, np.nan)
    net = va['fwdReturn72H'].to_numpy()[top].mean() - FEE
    print(f"      {tag:<12} top decile n {k:,}: P(rally) {r[top].mean():.4f} = {r[top].mean() / r.mean():.2f}x base   P(crash) {c[top].mean():.4f} = {c[top].mean() / max(c.mean(), 1e-9):.2f}x base"
          f"   directional lift {lift:+.4f} [{lo:+.4f}, {hi:+.4f}]   LONG net72 {net:+.3f}%")
    return dict(rally_x=r[top].mean() / r.mean(), crash_x=c[top].mean() / max(c.mean(), 1e-9), lift=lift, lo=lo, hi=hi, net=net, top_idx=va.index.to_numpy()[top])


def main():
    hdr = pd.read_csv('csv_exports_v14/BTCUSDT.csv', nrows=0).columns
    prod = [c for c in FEATURES if c in hdr and not c.startswith(('fwd', 'trade'))]
    F = build_frame(extra=prod)
    feats = list(dict.fromkeys(prod + DERIVED))
    daily = F[F['utc_hour'] == 0].sort_values(['symbol', 'timestamp']).reset_index(drop=True)
    # lag-30 feature matrix: the same symbol's daily row 30 rows earlier, only when that row is 28-32 days back
    lag = daily.groupby('symbol')[feats].shift(LAG_DAYS)
    lag_ts = daily.groupby('symbol')['timestamp'].shift(LAG_DAYS)
    ok_lag = ((daily['timestamp'] - lag_ts).abs() - LAG_DAYS * 86400).abs() <= 2 * 86400
    lag[~ok_lag] = np.nan
    daily = daily.join(lag.add_prefix('lag_'))
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    dev = daily[(daily['timestamp'] < boundary) & daily['fwdReturn72H'].notna()].reset_index(drop=True)
    hold = daily[(daily['timestamp'] >= boundary) & daily['fwdReturn72H'].notna()].reset_index(drop=True)
    print(f'RALLY PRECURSORS - Arm C, rally model. {len(feats)} features; dev daily rows {len(dev):,} (P(rally) {dev.rally.mean():.4f}, P(crash) {dev.crash.mean():.4f}); holdout {len(hold):,}')
    qs = np.quantile(dev['timestamp'], FOLD_Q)
    lagf = ['lag_' + c for c in feats]
    fold_stats, top_rows = [], []
    for i in range(3):
        tr = dev[dev['timestamp'] < qs[i] - EMBARGO]
        va = dev[(dev['timestamp'] >= qs[i]) & (dev['timestamp'] < qs[i + 1])]
        y = tr['rally'].to_numpy()
        m = lgb.LGBMClassifier(**PARAMS).fit(tr[feats].fillna(0), y)
        p = m.predict_proba(va[feats].fillna(0))[:, 1]
        auc = roc_auc_score(va['rally'], p)
        auc_c = roc_auc_score(va['crash'], p)                                   # does the SAME score rank crashes?
        rnd = lgb.LGBMClassifier(**PARAMS).fit(tr[feats].fillna(0), np.random.default_rng(i).permutation(y))
        auc_rnd = roc_auc_score(va['rally'], rnd.predict_proba(va[feats].fillna(0))[:, 1])
        trl, val = tr[tr[lagf].notna().any(axis=1)], va[va[lagf].notna().any(axis=1)]
        ml = lgb.LGBMClassifier(**PARAMS).fit(trl[lagf].fillna(0), trl['rally'])
        pl = ml.predict_proba(val[lagf].fillna(0))[:, 1]
        auc_lag = roc_auc_score(val['rally'], pl)
        print(f"\n  fold {i + 1}: train {len(tr):,} val {len(va):,} ({pd.to_datetime(qs[i], unit='s').date()} -> {pd.to_datetime(qs[i + 1], unit='s').date()})"
              f"  AUC rally {auc:.3f} | same score vs CRASH {auc_c:.3f} | random-label {auc_rnd:.3f} | lag-30 {auc_lag:.3f} (val {len(val):,})")
        s = top_decile_stats(va, p, 'model'); s['auc'] = auc; s['auc_lag'] = auc_lag; s['auc_rnd'] = auc_rnd
        sl = top_decile_stats(val, pl, 'lag-30')
        s['lag_rally_x'] = sl['rally_x']; s['lag_lift'] = sl['lift']
        fold_stats.append(s)
        top_rows.append(va.loc[s['top_idx'], ['symbol', 'timestamp', 'price', 'atrPercent', 'period', 'week']])
    S = pd.DataFrame(fold_stats)
    print('\n  BAR, development: top decile P(rally) >= 2x base in EVERY fold; directional lift CI > 0 in EVERY fold; LONG net72 > 0')
    print(f"    rally x base by fold {S.rally_x.round(2).tolist()}  crash x base {S.crash_x.round(2).tolist()}  lift lower CI {S.lo.round(4).tolist()}  LONG net72 {S.net.round(3).tolist()}%")
    print(f"    lag-30 rally x base {S.lag_rally_x.round(2).tolist()}  AUC {S.auc.round(3).tolist()} vs lag {S.auc_lag.round(3).tolist()} (drop {(S.auc - S.auc_lag).round(3).tolist()})  random-label AUC {S.auc_rnd.round(3).tolist()}")
    passed = bool((S.rally_x >= 2).all() and (S.lo > 0).all() and (S.net > 0).all())
    print(f"    development bar: {'PASS' if passed else 'FAIL'}")

    # _payoff LONG on the top-decile bars, 24 path symbols, out-of-fold
    TOP = pd.concat(top_rows, ignore_index=True)
    syms = sorted({os.path.basename(x)[:-4] for x in glob.glob(f'{PATH}/*.csv')} & set(TOP.symbol))
    print(f"\n  _payoff LONG at market on the top-decile bars (out-of-fold, {len(syms)} path symbols), 72h, net of {FEE}%")
    rows = []
    for s in syms:
        p_ = pd.read_csv(f'{PATH}/{s}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        b = CB.to_4h(p_)
        allrows = dev[dev.symbol == s][['timestamp', 'price', 'atrPercent', 'period', 'week']]
        mm = allrows.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
        good = set(mm.loc[(mm['close'] - mm['price']).abs() / mm['price'] <= 0.01, 'timestamp'])
        f = allrows[allrows.timestamp.isin(good)].reset_index(drop=True)
        if len(f) < 50:
            continue
        ev_ts = set(TOP[TOP.symbol == s].timestamp)
        for g, (st, tp) in GEOMS.items():
            o, _ = simulate(f[['timestamp', 'price', 'atrPercent']], p_, symbol=s, depth_atr=0.0, side='LONG', anchor='bar_close',
                            entry_mode='market', params=PayoffParams(wait_h=0, hold_h=72, stop_atr=st, tp_atr=tp, fee_pct=FEE))
            o = o.merge(f[['timestamp', 'period', 'week']], on='timestamp'); o['symbol'] = s; o['geom'] = g
            o['is_top'] = o.timestamp.isin(ev_ts)
            rows.append(o[['symbol', 'timestamp', 'period', 'week', 'geom', 'is_top', 'oppR']])
        print(f'  {s}', file=sys.stderr, flush=True)
    D = pd.concat(rows, ignore_index=True)
    for g in GEOMS:
        d = D[D.geom == g]; e = d[d.is_top]
        (lo, hi), by = CB.wider(e, None, 'oppR'); pos, tot, _ = CB.periods_pos(e, 'oppR')
        print(f"    {g:<26} n {len(e):>5,}  net R {e.oppR.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {by}  half-yrs+ {pos}/{tot}  win {(e.oppR > 0).mean():.3f}"
              f"   take-all LONG on the same daily rows {d.oppR.mean():+.4f} (n {len(d):,})")

    if passed:
        print('\n  HOLDOUT (opened once): fit on all development, top decile of the holdout')
        m = lgb.LGBMClassifier(**PARAMS).fit(dev[feats].fillna(0), dev['rally'])
        p = m.predict_proba(hold[feats].fillna(0))[:, 1]
        print(f"    AUC rally {roc_auc_score(hold['rally'], p):.3f}")
        top_decile_stats(hold, p, 'holdout')
    else:
        print('\n  holdout not opened (development bar failed).')
    os.makedirs('flow_data', exist_ok=True)
    D[D.is_top].to_pickle('flow_data/rally_model_payoff.pkl')


if __name__ == '__main__':
    main()
