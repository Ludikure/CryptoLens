#!/usr/bin/env python3
"""
Conditional direction search, Arm 3 - a clean direction model, by confidence.
Pre-declared in docs/research/conditional-direction-search.md.

LightGBM (the production depth-4 / 150-tree class) on development daily rows (00:00 UTC bar), target
UP at 24h and at 72h, 3 expanding walk-forward folds with a 14-day embargo. Reported: AUC per fold,
accuracy by CONFIDENCE decile (|p - 0.5|) per fold, and accuracy inside each Arm 1 state that passed
development. Bar: a decile with >= 55% accuracy in every fold. If one passes, the model is fit on all
development rows and that decile is read ONCE on the holdout.

Run:  python3 cond_direction_model.py
"""
import os, sys
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

from cond_direction_states import load, build_states, HOLDOUT_MONTHS, FEE
from edge_validation import FEATURES

EMBARGO = 14 * 86400
FOLD_Q = [0.40, 0.55, 0.70, 1.00]
TARGETS = {'24h': 'fwdReturn24H', '72h': 'fwdReturn72H'}
PARAMS = dict(objective='binary', num_leaves=15, max_depth=4, learning_rate=0.05, n_estimators=150,
              min_child_samples=100, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1, n_jobs=-1)
ACC_BAR = 0.55


def main():
    hdr = pd.read_csv('csv_exports_v14/BTCUSDT.csv', nrows=0).columns
    feats = [c for c in FEATURES if c in hdr and not c.startswith(('fwd', 'trade'))]
    F = load(extra=[c for c in feats] + ['fwdReturn72H'])
    daily = F[F['utc_hour'] == 0].reset_index(drop=True)
    boundary = F['timestamp'].max() - HOLDOUT_MONTHS * 30.44 * 86400
    dev = daily[daily['timestamp'] < boundary].reset_index(drop=True)
    hold = daily[daily['timestamp'] >= boundary].reset_index(drop=True)
    for c in ('r1', 'r6', 'streak'):
        if c not in feats:
            feats.append(c)
    meta = pd.read_pickle('flow_data/cond_direction_states_meta.pkl') if os.path.exists('flow_data/cond_direction_states_meta.pkl') else {'selected': []}
    S_dev = build_states(dev)
    print(f'CONDITIONAL DIRECTION SEARCH - Arm 3, clean direction model by confidence')
    print(f'  {len(feats)} features, dev daily rows {len(dev):,}, holdout {len(hold):,}; Arm 1 survivors: {meta["selected"]}')
    qs = np.quantile(dev['timestamp'], FOLD_Q)
    passes = {}
    for t, col in TARGETS.items():
        y_all = (dev[col] > 0).astype(int)
        print(f'\n  TARGET up@{t}  (dev base rate {y_all.mean():.3f})')
        dec_acc = []
        for i in range(3):
            tr = dev[(dev['timestamp'] < qs[i] - EMBARGO) & dev[col].notna()]
            va = dev[(dev['timestamp'] >= qs[i]) & (dev['timestamp'] < qs[i + 1]) & dev[col].notna()]
            m = lgb.LGBMClassifier(**PARAMS).fit(tr[feats].fillna(0), (tr[col] > 0).astype(int))
            p = m.predict_proba(va[feats].fillna(0))[:, 1]
            yv = (va[col] > 0).to_numpy()
            auc = roc_auc_score(yv, p)
            conf = np.abs(p - 0.5); side = p >= 0.5; correct = side == yv
            dec = pd.qcut(conf, 10, labels=False, duplicates='drop')
            acc_by_dec = pd.Series(correct).groupby(dec).mean()
            dec_acc.append(acc_by_dec)
            top = dec == dec.max()
            print(f"    fold {i + 1}: train {len(tr):>7,} val {len(va):>6,} ({pd.to_datetime(qs[i], unit='s').date()} -> {pd.to_datetime(qs[i + 1], unit='s').date()})"
                  f"  AUC {auc:.3f}  acc all {correct.mean():.3f}  acc top-confidence decile {correct[top].mean():.3f} (P(up) in it {yv[top].mean():.3f}, mean p {p[top].mean():.3f})"
                  f"  net top decile {np.mean(np.where(side[top], 1, -1) * va[col].to_numpy()[top]) - FEE:+.3f}%")
            # accuracy inside the Arm 1 survivors, this fold
            for name, h in meta['selected']:
                if h != t:
                    continue
                mask = S_dev[name][0][va.index.to_numpy()]
                if mask.sum() >= 20:
                    print(f"      inside {name} ({mask.sum()} rows): model acc {correct[mask].mean():.3f}, model says DOWN on {(~side[mask]).mean():.1%}, "
                          f"state's own rule (DOWN) acc {(~yv[mask]).mean():.3f}")
        tab = pd.concat(dec_acc, axis=1); tab.columns = ['fold1', 'fold2', 'fold3']
        tab['min'] = tab.min(1)
        print('    accuracy by confidence decile (0 = least confident):\n' + tab.round(3).to_string())
        passes[t] = [int(d) for d, r in tab.iterrows() if r['min'] >= ACC_BAR]
        print(f"    deciles >= {ACC_BAR} in EVERY fold: {passes[t] or 'none'}")

    for t, decs in passes.items():
        if not decs:
            continue
        col = TARGETS[t]
        tr = dev[dev[col].notna()]; m = lgb.LGBMClassifier(**PARAMS).fit(tr[feats].fillna(0), (tr[col] > 0).astype(int))
        hv = hold[hold[col].notna()]; p = m.predict_proba(hv[feats].fillna(0))[:, 1]
        conf = np.abs(p - 0.5); yv = (hv[col] > 0).to_numpy(); correct = (p >= 0.5) == yv
        edges = np.quantile(np.abs(m.predict_proba(tr[feats].fillna(0))[:, 1] - 0.5), np.linspace(0, 1, 11))
        dec = np.clip(np.searchsorted(edges, conf, side='right') - 1, 0, 9)
        for d in decs:
            mk = dec == d
            print(f"  HOLDOUT (once) up@{t} decile {d}: n {mk.sum()}  acc {correct[mk].mean():.3f}  (holdout base P(up) {yv.mean():.3f})")


if __name__ == '__main__':
    main()
