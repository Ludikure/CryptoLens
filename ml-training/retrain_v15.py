"""v15 crypto retrain test — pre-declared in docs/research/ml-v15-retrain-2026-12.md.

  python3 retrain_v15.py verify   # the Python port of ml-predict.ts must reproduce drift-auc.ts
  python3 retrain_v15.py run      # I vs C (and C0) on the held-out window H, ship rule, staging

Nothing here copies a model into the worker or the app. A passing candidate is staged in
models_v15/ only.
"""
import os, sys, json, math
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

MODE = sys.argv[1] if len(sys.argv) > 1 else 'verify'
assert MODE in ('verify', 'run'), 'usage: retrain_v15.py verify|run'
sys.argv = [sys.argv[0], 'crypto']           # calibrate_v14 parses argv at import
import calibrate_v14 as c14                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INCUMBENT = os.path.join(c14.REPO, 'marketscope-worker', 'src', 'ml-model-crypto.json')
TAIL2 = os.path.join(HERE, 'csv_exports_v15_tail2')
V15 = os.path.join(HERE, 'csv_exports_v15')
STAGING = os.path.join(HERE, 'models_v15')
ts = lambda s: int(pd.Timestamp(s, tz='UTC').timestamp())
H_FROM, H_TO = ts('2026-10-01'), ts('2026-12-05')
C_CUTOFF, C0_CUTOFF = ts('2026-09-29'), ts('2026-06-30')
BAR, TOP_TOL, DRAWS, SEED = 0.005, 0.005, 2000, 7


def load(dirpath):
    c14.TRAIN_DIR = dirpath
    return c14.load_data()


# ---- Python port of marketscope-worker/src/ml-predict.ts (mlPredict) ----
def predict(model, df, calibrated):
    X = {f: np.nan_to_num(df[f].to_numpy(dtype=float), nan=0.0) if f in df.columns else np.zeros(len(df))
         for f in {n['split'] for t in model['trees'] for n in _nodes(t) if 'split' in n}}
    bs = model.get('base_score', 0.5)
    s = np.full(len(df), math.log(bs / (1 - bs)))
    for t in model['trees']:
        _ev(t, X, np.arange(len(df)), s)
    p = 1 / (1 + np.exp(-s))
    if not calibrated:
        return p
    cal = model['calibration']; x, y = np.array(cal['x']), np.array(cal['y'])
    out = np.interp(p, x, y)                 # same as ml-predict.ts calibrate(): linear, clamped ends
    return np.clip(out, 0, 0.85)


def _nodes(t):
    yield t
    for c in t.get('children', []):
        yield from _nodes(c)


def _ev(node, X, idx, s):
    if len(idx) == 0:
        return
    if 'leaf' in node:
        s[idx] += node['leaf']; return
    kids = {c['nodeid']: c for c in node.get('children', [])}
    if 'split' not in node or node.get('split_condition') is None:
        return
    go = X[node['split']][idx] < node['split_condition']
    if node['yes'] in kids: _ev(kids[node['yes']], X, idx[go], s)
    if node['no'] in kids: _ev(kids[node['no']], X, idx[~go], s)


def window(df, a, b):
    return df[(df.timestamp >= a) & (df.timestamp < b)].reset_index(drop=True)


def auc(y, p):
    return roc_auc_score(y, p) if 0 < y.sum() < len(y) else float('nan')


def top_decile(y, p):
    return y[np.argsort(p, kind='stable')[-max(1, len(p) // 10):]].mean()


def months(df):
    return pd.to_datetime(df.timestamp, unit='s').dt.strftime('%Y-%m').to_numpy()


def verify():
    inc = json.load(open(INCUMBENT))
    d = window(load(TAIL2), ts('2026-07-06'), ts('2026-12-05'))
    p = predict(inc, d, calibrated=True)
    y = d.goodR.to_numpy()
    want = {'all': 0.635, '2026-07': 0.681, '2026-08': 0.690, '2026-09': 0.654,
            '2026-10': 0.624, '2026-11': 0.572, '2026-12': 0.530}
    got = {'all': auc(y, p)}
    mo = months(d)
    for m in sorted(set(mo)):
        k = mo == m; got[m] = auc(y[k], p[k])
    ok = True
    for k, v in want.items():
        g = got.get(k, float('nan')); good = abs(round(g, 3) - v) <= 0.001
        ok &= good
        print(f'  {k:8s} drift-auc {v:.3f}  port {g:.4f}  {"OK" if good else "MISMATCH"}')
    print(f'rows {len(d)}; evaluator {"VERIFIED" if ok else "FAILED"}')
    return ok


def fit(train, feats):
    m = c14.PROD_FN()
    m.fit(train[feats].fillna(0), train['goodR'], sample_weight=c14.weights(train['timestamp'].values))
    return m


def as_json(m, feats, calib=None, n=0):
    out = {'features': feats, 'trees': c14.extract_trees(m, True, feats), 'base_score': 0.5,
           'version': 15, 'market': 'crypto', 'engine': 'lightgbm', 'n_features': len(feats),
           'n_trees': 150, 'n_samples': int(n), 'model_type': 'classifier', 'target': 'goodR'}
    if calib:
        x, y, floor = calib
        out['calibration'] = {'x': x, 'y': y, 'cap': c14.CAP, 'floor': floor, 'method': 'isotonic'}
    return out


def boot(y, ps, days, rng):
    """Day-cluster bootstrap of AUC for each model on the same draws."""
    ud = np.unique(days); by = {d: np.flatnonzero(days == d) for d in ud}
    out = np.empty((DRAWS, len(ps)))
    for b in range(DRAWS):
        idx = np.concatenate([by[d] for d in rng.choice(ud, len(ud))])
        out[b] = [auc(y[idx], p[idx]) for p in ps]
    return out


def run():
    assert verify(), 'evaluator did not reproduce drift-auc.ts; stopping'
    feats = c14.FEATURES
    data = load(V15)
    H = window(data, H_FROM, H_TO)
    train_c = data[data.timestamp < C_CUTOFF]; train_c0 = data[data.timestamp < C0_CUTOFF]
    print(f'\nH: {len(H)} rows, {H.symbol.nunique()} symbols, {len(np.unique(H.date))} days, base {H.goodR.mean():.3f}')
    print(f'C trains on {len(train_c)} rows (< 2026-09-29); C0 on {len(train_c0)} (< 2026-06-30)')

    inc = json.load(open(INCUMBENT))
    mC, mC0 = fit(train_c, feats), fit(train_c0, feats)
    jC, jC0 = as_json(mC, feats), as_json(mC0, feats)
    pI = predict(inc, H, calibrated=False)
    pC = predict(jC, H, calibrated=False); pC0 = predict(jC0, H, calibrated=False)
    native = mC.predict_proba(H[feats].fillna(0))[:, 1]
    diff = np.abs(native - pC)
    print(f'C export check: JSON vs LightGBM native, max |Δp| {diff.max():.2e}, rows > 1e-6: {(diff > 1e-6).mean():.2%}')

    y = H.goodR.to_numpy(); days = H.date.astype(str).to_numpy()
    a = {k: auc(y, p) for k, p in (('I', pI), ('C0', pC0), ('C', pC))}
    t = {k: top_decile(y, p) for k, p in (('I', pI), ('C0', pC0), ('C', pC))}
    B = boot(y, [pI, pC0, pC], days, np.random.default_rng(SEED))
    ci = lambda v: (np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5))
    dCI, dC0I, dCC0 = B[:, 2] - B[:, 0], B[:, 1] - B[:, 0], B[:, 2] - B[:, 1]
    print('\n== H (2026-10-01 → 2026-12-05) ==')
    for k in ('I', 'C0', 'C'):
        print(f'  {k:3s} AUC {a[k]:.4f}  top-decile precision {t[k]:.3f}')
    d = a['C'] - a['I']; lo, hi = ci(dCI)
    print(f'  ΔAUC C − I  {d:+.4f}  [{lo:+.4f}, {hi:+.4f}]   (PRIMARY)')
    print(f'  ΔAUC C0 − I {a["C0"] - a["I"]:+.4f}  [{ci(dC0I)[0]:+.4f}, {ci(dC0I)[1]:+.4f}]')
    print(f'  ΔAUC C − C0 {a["C"] - a["C0"]:+.4f}  [{ci(dCC0)[0]:+.4f}, {ci(dCC0)[1]:+.4f}]')
    mo = months(H)
    for m in sorted(set(mo)):
        k = mo == m
        print(f'  {m}  n {k.sum():5d}  I {auc(y[k], pI[k]):.4f}  C0 {auc(y[k], pC0[k]):.4f}  C {auc(y[k], pC[k]):.4f}')

    passed = d >= BAR and lo > 0 and t['C'] >= t['I'] - TOP_TOL
    print(f'\nSHIP RULE: ΔAUC {d:+.4f} ≥ +{BAR} {"✔" if d >= BAR else "✘"} · CI lower {lo:+.4f} > 0 '
          f'{"✔" if lo > 0 else "✘"} · top-decile {t["C"]:.3f} ≥ {t["I"] - TOP_TOL:.3f} '
          f'{"✔" if t["C"] >= t["I"] - TOP_TOL else "✘"}  →  {"PASS" if passed else "FAIL"}')

    print('\n== Full-data refit (all rows with complete labels, < 2026-12-05) — walk-forward folds ==')
    full = data[data.timestamp < H_TO].reset_index(drop=True)
    rows, oof_p, oof_y = c14.wf_run(full, feats, c14.PROD_FN)
    print('  ' + c14.fmt(rows) + '   (v14 at ship: 0.672 / 0.670 / 0.678)')
    if not passed:
        print('  not staged: the ship rule failed; v14 stays')
        return
    calib = c14.fit_calibration(oof_p, oof_y)
    c14.reliability(oof_p, oof_y, calib[0], np.array(calib[1]), calib[2])
    final = fit(full, feats)
    out = as_json(final, feats, calib, len(full))
    out['description'] = (f'v15 crypto (LGB d4 t150 × FULL) — goodR=fwdMaxFavR>=1.5, {len(full)} bars, '
                          f'clean regen 2020-01 → 2026-12 (docs/research/ml-v15-retrain-2026-12.md)')
    os.makedirs(STAGING, exist_ok=True)
    path = os.path.join(STAGING, 'ml-model-crypto.json')
    json.dump(out, open(path, 'w'))
    print(f'  staged {path} — NOT copied into the worker or the app')


if __name__ == '__main__':
    verify() if MODE == 'verify' else run()
