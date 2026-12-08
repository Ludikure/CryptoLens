"""v16: does historical order-book depth add information to the crypto model? And what does the taker
fix change? Pre-declared in docs/research/ml-v16-depth-taker.md — read that first; nothing here may
change after the commit that declares it without an amendment there.

    python3 retrain_v16.py selftest   # mechanics only: depth replaced by Gaussian noise (reveals nothing)
    python3 retrain_v16.py run        # the pre-declared test

Data: csv_exports_v16/ (taker ratio from 4h futures klines, derivativesCombined clamped ±3 as serving
does) and flow_data/ext/bookdepth/ (bookdepth_backfill.py). Depth joins LAGGED: a row whose decision
falls on UTC day D (decision = bar open + 4h) reads the depth file of day D − 2.
"""
import glob, hashlib, json, os, sys
import numpy as np
import pandas as pd

MODE = sys.argv[1] if len(sys.argv) > 1 else 'selftest'
sys.argv = sys.argv[:1] + ['verify']      # retrain_v15 asserts its own mode, then sets 'crypto' for calibrate_v14
import retrain_v15 as r15                      # noqa: E402  (evaluator port, verify(), fit, as_json, auc)
import calibrate_v14 as c14                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
V16 = os.path.join(HERE, 'csv_exports_v16')
V15 = os.path.join(HERE, 'csv_exports_v15')
DEPTH_DIR = os.path.join(HERE, 'flow_data', 'ext', 'bookdepth')
STAGING = os.path.join(HERE, 'models_v16')
ts = r15.ts
DEPTH = ['bdDepth1', 'bdDepth5', 'bdImb1', 'bdImb5', 'bdDepthChg']
FOLDS = [('2024-07-01', '2025-04-01'), ('2025-04-01', '2026-01-01'), ('2026-01-01', '2026-09-29')]
PURGE_S = 8 * 86400                            # v14's 48-bar purge, in days
BAR, DRAWS, SEED = 0.005, 2000, 11
H_FROM, H_TO, H_CUT = r15.H_FROM, r15.H_TO, r15.C_CUTOFF
FULL_TO = r15.H_TO                             # rows with complete labels


def depth_table(noise=False):
    parts = []
    for f in sorted(glob.glob(os.path.join(DEPTH_DIR, '*.csv'))):
        d = pd.read_csv(f, parse_dates=['date'])
        d = d[d['missing'] == 0].copy()
        d['symbol'] = os.path.basename(f)[:-4]
        parts.append(d)
    d = pd.concat(parts).sort_values(['symbol', 'date']).reset_index(drop=True)
    d['bdDepth1'] = np.log10(d.b1 + d.a1)
    d['bdDepth5'] = np.log10(d.b5 + d.a5)
    d['bdImb1'], d['bdImb5'] = d.imb1, d.imb5
    prior = d.groupby('symbol')['bdDepth1'].transform(lambda s: s.shift(1).rolling(30, min_periods=20).median())
    d['bdDepthChg'] = d.bdDepth1 - prior
    if noise:                                  # selftest: same shape, no information
        rng = np.random.default_rng(0)
        for c in DEPTH:
            d[c] = rng.normal(size=len(d))
    return d[['symbol', 'date'] + DEPTH]


def attach_depth(data, dt):
    dec = pd.to_datetime(data['timestamp'] + 4 * 3600, unit='s').dt.normalize()
    key = pd.DataFrame({'symbol': data['symbol'].values, 'date': (dec - pd.Timedelta(days=2)).values})
    m = key.merge(dt, on=['symbol', 'date'], how='left')
    out = data.copy()
    for c in DEPTH:
        out[c] = m[c].values                   # NaN where no file; fit() and serving both read it as 0
    return out


def fit_json(train, feats):
    m = r15.fit(train, feats)
    return m, r15.as_json(m, feats)


def fold_scores(data, feats_list, label):
    """Train each feature set on rows < fold start − purge, score the fold. Returns per-fold y, days, preds."""
    out = []
    for a, b in FOLDS:
        tr = data[data.timestamp < ts(a) - PURGE_S]
        te = r15.window(data, ts(a), ts(b))
        ps = [r15.predict(fit_json(tr, f)[1], te, calibrated=False) for f in feats_list]
        out.append((te.goodR.to_numpy(), te.date.astype(str).to_numpy(), ps))
        print(f'  [{label}] fold {a} → {b}: train {len(tr)}, test {len(te)} rows, {te.date.nunique()} days', flush=True)
    return out


def boot_delta(folds, i, j, rng):
    """Mean over folds of AUC(j) − AUC(i); day-cluster bootstrap within each fold, folds drawn together."""
    by = [{d: np.flatnonzero(days == d) for d in np.unique(days)} for _, days, _ in folds]
    out = np.empty(DRAWS)
    for k in range(DRAWS):
        ds = []
        for (y, days, ps), g in zip(folds, by):
            keys = list(g); idx = np.concatenate([g[d] for d in rng.choice(keys, len(keys))])
            ds.append(r15.auc(y[idx], ps[j][idx]) - r15.auc(y[idx], ps[i][idx]))
        out[k] = np.mean(ds)
    return out


def run(selftest=False):
    assert r15.verify(), 'evaluator did not reproduce drift-auc.ts; stopping'
    base = c14.FEATURES
    feats_d = base + DEPTH
    dt = depth_table(noise=selftest)
    data = attach_depth(r15.load(V15 if selftest else V16), dt)
    cov = {c: data.loc[data.timestamp >= ts('2023-01-03'), c].notna().mean() for c in DEPTH}
    print('depth coverage on 2023+ rows: ' + ', '.join(f'{k} {v:.1%}' for k, v in cov.items()))

    print(f"\n== PRIMARY: walk-forward, D (110 + 5 depth) vs B (110), {'v15 data + NOISE depth' if selftest else 'v16 data'} ==")
    F = fold_scores(data, [base, feats_d], 'B,D')
    per = [r15.auc(y, ps[1]) - r15.auc(y, ps[0]) for y, _, ps in F]
    for (a, b), (y, _, ps), dlt in zip(FOLDS, F, per):
        print(f'  {a} → {b}  B {r15.auc(y, ps[0]):.4f}  D {r15.auc(y, ps[1]):.4f}  Δ {dlt:+.4f}  '
              f'top-decile B {r15.top_decile(y, ps[0]):.3f} D {r15.top_decile(y, ps[1]):.3f}')
    Bd = boot_delta(F, 0, 1, np.random.default_rng(SEED))
    mean = float(np.mean(per)); lo, hi = np.nanpercentile(Bd, [2.5, 97.5]); pos = sum(x > 0 for x in per)
    informative = mean >= BAR and lo > 0 and pos >= 2
    print(f'  mean ΔAUC D − B {mean:+.4f}  [{lo:+.4f}, {hi:+.4f}], folds positive {pos}/3')
    print(f'  RULE: mean ≥ +{BAR} {"✔" if mean >= BAR else "✘"} · CI lower > 0 {"✔" if lo > 0 else "✘"} · '
          f'≥ 2/3 folds {"✔" if pos >= 2 else "✘"}  →  {"INFORMATIVE" if informative else "NOT INFORMATIVE"}')

    full_d = data[data.timestamp < FULL_TO].reset_index(drop=True)
    m_full = r15.fit(full_d, feats_d)
    sp = pd.Series(m_full.booster_.feature_importance('split'), index=feats_d)
    print(f'  depth share of D splits (full refit): {sp[DEPTH].sum() / sp.sum():.1%}  ' +
          ', '.join(f'{c} {int(sp[c])}' for c in DEPTH))

    if not selftest:
        print('\n== REPORTED: the taker/clamp fix, B on v16 vs B_old on v15 data, same folds ==')
        old = r15.load(V15)
        Fo = fold_scores(old, [base], 'B_old')
        for (a, b), (y, _, ps), (yo, _, po) in zip(FOLDS, F, Fo):
            print(f'  {a} → {b}  B_old {r15.auc(yo, po[0]):.4f}  B {r15.auc(y, ps[0]):.4f}  Δ {r15.auc(y, ps[0]) - r15.auc(yo, po[0]):+.4f}')
        lr = np.log(data.loc[data.timestamp >= ts('2022-01-01'), 'takerRatioRaw'].clip(lower=1e-6))
        print(f'  takerRatioRaw sd(log) on 2022+ rows: {lr.std():.3f}')

    print('\n== REPORTED (window already seen in the v15 test): H 2026-10-01 → 12-05, trained < 2026-09-29 ==')
    H = r15.window(data, H_FROM, H_TO); tr = data[data.timestamp < H_CUT]
    inc = json.load(open(r15.INCUMBENT))
    pI = r15.predict(inc, H, calibrated=False)
    pB = r15.predict(fit_json(tr, base)[1], H, calibrated=False)
    pD = r15.predict(fit_json(tr, feats_d)[1], H, calibrated=False)
    y = H.goodR.to_numpy()
    print(f'  I {r15.auc(y, pI):.4f}  B {r15.auc(y, pB):.4f}  D {r15.auc(y, pD):.4f}  (D − I {r15.auc(y, pD) - r15.auc(y, pI):+.4f})')

    if selftest or not informative:
        print('\nnot staged' + (' (selftest)' if selftest else ': depth is NOT INFORMATIVE; nothing goes forward'))
        return
    print('\n== Staging D_full and B_full for the forward confirmation (2026-12-08 → 2027-02-28) ==')
    os.makedirs(STAGING, exist_ok=True)
    for name, feats in (('D', feats_d), ('B', base)):
        rows, oof_p, oof_y = c14.wf_run(full_d, feats, c14.PROD_FN)
        calib = c14.fit_calibration(oof_p, oof_y)
        m = r15.fit(full_d, feats)
        js = r15.as_json(m, feats, calib, len(full_d)); js['version'] = 16
        js['description'] = f'v16 {name}_full — {len(feats)} features, rows < 2026-12-05 (docs/research/ml-v16-depth-taker.md)'
        path = os.path.join(STAGING, f'ml-model-crypto-{name}.json')
        json.dump(js, open(path, 'w'))
        print(f'  {name}_full WF {c14.fmt(rows)}  → {path}  sha256 {hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]}')
    print('  NOT copied into the worker or the app')


if __name__ == '__main__':
    run(selftest=(MODE != 'run'))
