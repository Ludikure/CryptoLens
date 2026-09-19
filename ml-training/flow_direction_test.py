#!/usr/bin/env python3
"""
Do spot flow and derivatives positioning predict BTC direction at 4h / 24h / 72h?

Pre-declared in docs/research/flow-positioning-direction.md (committed BEFORE this ran). Every
threshold, model setting and pass rule below is fixed there. Data: flow_backfill.py.

Run:  python3 flow_direction_test.py            (development only: Layers A, B, H5, C-on-dev)
      python3 flow_direction_test.py --holdout  (adds the ONE holdout evaluation)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'flow_data')
BAR_MS = 300_000
HOURS = [4, 24, 72]
T0 = pd.Timestamp('2022-11-10', tz='UTC')
WARM_H = 90 * 24
DEV_END = pd.Timestamp('2025-09-01', tz='UTC')      # holdout starts here
FOLDS = [('2023-11-01', '2024-05-01'), ('2024-05-01', '2024-11-01'),
         ('2024-11-01', '2025-05-01'), ('2025-05-01', '2025-09-01')]
Z30, Z90 = 30 * 24, 90 * 24
N_BOOT = 2000
RNG = np.random.default_rng(20260919)
HOLDOUT = '--holdout' in sys.argv


# ═════════════════════════════════════════════════════════════════════════════
# 5-minute panel
# ═════════════════════════════════════════════════════════════════════════════
def cat(pattern, **kw):
    fs = sorted(glob.glob(pattern))
    return pd.concat([pd.read_csv(f, **kw) for f in fs], ignore_index=True)


def panel(t0=None, drop=()):
    """`t0` moves the start (pre-sample test); `drop` blanks venues ('by', 'ok') to measure venue substitution."""
    t0 = T0 if t0 is None else t0
    spot = cat(f'{FD}/binance_spot/*.csv').drop_duplicates('ts').set_index('ts').sort_index()
    perp = cat(f'{FD}/binance_perp/*.csv').drop_duplicates('ts').set_index('ts').sort_index()
    by = cat(f'{FD}/bybit_spot/*.csv').groupby('ts')[['buy', 'sell']].sum()
    ok = cat(f'{FD}/okx_spot/*.csv').groupby('ts')[['buy', 'sell']].sum()
    t_first, t_last = int((t0 - pd.Timestamp(0, tz='UTC')) // pd.Timedelta('1ms')), int(spot.index.max())
    idx = np.arange(t_first, t_last + BAR_MS, BAR_MS)
    P = pd.DataFrame(index=idx)
    P['close'] = spot['close'].reindex(idx)
    P['vol_bn'] = spot['volume'].reindex(idx)
    P['buy_bn'] = spot['taker_buy'].reindex(idx)
    P['sell_bn'] = (spot['volume'] - spot['taker_buy']).reindex(idx)
    P['buy_by'] = by['buy'].reindex(idx); P['sell_by'] = by['sell'].reindex(idx)
    P['buy_ok'] = ok['buy'].reindex(idx); P['sell_ok'] = ok['sell'].reindex(idx)
    P['pbuy'] = perp['taker_buy'].reindex(idx)
    P['psell'] = (perp['volume'] - perp['taker_buy']).reindex(idx)
    P['pclose'] = perp['close'].reindex(idx)
    for v in drop:
        P[f'buy_{v}'] = np.nan; P[f'sell_{v}'] = np.nan

    # OI in BTC. Snapshot at create_time T is used from T + 5m on (one-bar availability lag).
    cols = ['create_time', 'symbol', 'oi', 'oi_usd', 'c1', 'c2', 'c3', 'c4']
    m1 = pd.read_csv(os.path.join(HERE, 'vision_backfill/metrics/BTCUSDT.csv'), header=None, names=cols)
    m2 = cat(f'{FD}/binance_metr/*.csv')
    m2.columns = cols
    m = pd.concat([m1, m2]).drop_duplicates('create_time')
    # unit-safe: a Timedelta division, never astype('int64') (pandas may hold ms, not ns — the
    # fomc_surprise_test.py defect)
    m['ts'] = (pd.to_datetime(m['create_time'], utc=True) - pd.Timestamp(0, tz='UTC')) // pd.Timedelta('1ms')
    m = m.sort_values('ts')
    # 346 snapshots since 2022-10 report OI = 0 (mostly 2024-07-10..15): feed dropouts, not flat OI.
    # Dropped, so the last valid snapshot carries forward; with them gone no 5m change exceeds 10%.
    m = m[m['oi'].astype(float) > 0]
    avail = (m['ts'] + BAR_MS).to_numpy()
    P['oi'] = pd.Series(m['oi'].astype(float).to_numpy(), index=avail).reindex(idx, method='ffill')

    f = cat(f'{FD}/binance_fund/*.csv').sort_values('calc_time')
    f['r8'] = f['last_funding_rate'].astype(float) * 8 / f['funding_interval_hours'].astype(float)
    P['fund'] = pd.Series(f['r8'].to_numpy(), index=f['calc_time'].to_numpy()).reindex(idx, method='ffill')
    # Settlement timestamps sit a few ms past the boundary (39% are off the 5m grid by 1-2 ms), so
    # an exact-match lookup silently dropped those payments. Snap each to the bar it falls in.
    settle_bar = f['calc_time'].to_numpy() - f['calc_time'].to_numpy() % BAR_MS
    P['fund_settle'] = (pd.Series(f['last_funding_rate'].astype(float).to_numpy(), index=settle_bar)
                        .groupby(level=0).sum().reindex(idx, fill_value=0.0))   # rate charged at that bar
    return P


# ═════════════════════════════════════════════════════════════════════════════
# hourly features — every input uses only bars CLOSED at t
# ═════════════════════════════════════════════════════════════════════════════
def csum(x):
    return np.concatenate([[0.0], np.nancumsum(np.nan_to_num(x, nan=0.0))])


def wsum(cs, j, n):
    """Sum of bars j-n+1..j (inclusive) from a prefix-sum array."""
    lo = np.clip(j - n + 1, 0, None)
    return cs[j + 1] - cs[lo]


def trailing_z(x, n, min_n):
    s = pd.Series(x)
    mu = s.shift(1).rolling(n, min_periods=min_n).mean()
    sd = s.shift(1).rolling(n, min_periods=min_n).std()
    return ((s - mu) / sd).to_numpy()


def features(P, start=None):
    close = P['close'].to_numpy()
    lr = np.diff(np.log(close), prepend=np.nan)
    ts = P.index.to_numpy()
    # prediction times: the close of each bar opening at HH:55 → t = HH:00
    j = np.where((ts + BAR_MS) % 3_600_000 == 0)[0]
    j = j[(j >= 2016 + 12 * 72) & (j + 1 + 12 * 72 < len(close))]
    F = pd.DataFrame({'j': j})
    F['t'] = pd.to_datetime(ts[j] + BAR_MS, unit='ms', utc=True)
    n = lambda h: 12 * h
    for h in (1, 4, 24, 72):
        F[f'r{h}h'] = np.log(close[j] / close[j - n(h)])
    sq = csum(lr ** 2)
    F['rv24'] = np.sqrt(wsum(sq, j, 288))
    F['rv7d'] = np.sqrt(wsum(sq, j, 2016))
    F['rv_ratio'] = F['rv24'] / (F['rv7d'] / np.sqrt(7))
    per_bar = F['rv7d'] / np.sqrt(2016)
    vol24 = wsum(csum(P['vol_bn'].to_numpy()), j, 288)
    F['vol_z'] = trailing_z(np.log(vol24), Z30, Z30 * 2 // 3)

    buys = {'bn': 'buy_bn', 'by': 'buy_by', 'ok': 'buy_ok'}
    cs = {k: (csum(P[v].to_numpy()), csum(P[v.replace('buy', 'sell')].to_numpy())) for k, v in buys.items()}
    for h in (1, 4, 24):
        b = sum(wsum(cs[k][0], j, n(h)) for k in cs); s = sum(wsum(cs[k][1], j, n(h)) for k in cs)
        F[f'simb{h}'] = (b - s) / (b + s)
        F[f'simb{h}_z'] = trailing_z(F[f'simb{h}'].to_numpy(), Z30, Z30 * 2 // 3)
    br = np.zeros(len(j))
    for k in cs:
        b4, s4 = wsum(cs[k][0], j, 48), wsum(cs[k][1], j, 48)
        with np.errstate(invalid='ignore', divide='ignore'):
            z = trailing_z((b4 - s4) / (b4 + s4), Z30, Z30 * 2 // 3)
        br += np.sign(np.nan_to_num(z))
    F['breadth'] = br / 3
    pb, ps = csum(P['pbuy'].to_numpy()), csum(P['psell'].to_numpy())
    for h in (1, 4, 24):
        b, s = wsum(pb, j, n(h)), wsum(ps, j, n(h))
        F[f'pimb{h}'] = (b - s) / (b + s)
        F[f'pimb{h}_z'] = trailing_z(F[f'pimb{h}'].to_numpy(), Z30, Z30 * 2 // 3)
    oi = P['oi'].to_numpy()
    for h in (1, 4, 24):
        F[f'doi{h}_z'] = trailing_z(np.log(oi[j] / oi[j - n(h)]), Z30, Z30 * 2 // 3)
    F['fund'] = P['fund'].to_numpy()[j]
    F['fund_z'] = trailing_z(F['fund'].to_numpy(), Z90, Z90 * 2 // 3)

    # outcomes: execution at the close of bar j+1 (t + 5m)
    for H in HOURS:
        e = close[j + 1]; x = close[j + 1 + n(H)]
        F[f'ret{H}'] = np.log(x / e)
        F[f'y{H}'] = F[f'ret{H}'] / (per_bar * np.sqrt(n(H)))
        F[f'up{H}'] = (F[f'ret{H}'] > 0).astype(int)
        F[f'sig{H}'] = per_bar * np.sqrt(n(H))
    F['movez4'] = F['r4h'] / (per_bar * np.sqrt(48))
    F['trend'] = (F['r72h'].abs() / (per_bar * np.sqrt(864)) >= 1).astype(int)
    F['hivol'] = (F['rv7d'] > pd.Series(F['rv7d']).shift(1).rolling(180 * 24, min_periods=90 * 24).median()).astype(int)
    F = F[F['t'] >= (T0 if start is None else start) + pd.Timedelta(hours=WARM_H)].reset_index(drop=True)
    return F


SETS = {
    'B':    ['r1h', 'r4h', 'r24h', 'r72h', 'rv24', 'rv7d', 'rv_ratio', 'vol_z'],
    'F1':   ['simb1_z', 'simb4_z', 'simb24_z', 'breadth'],
    'F2':   ['pimb1_z', 'pimb4_z', 'pimb24_z'],
    'F3':   ['doi1_z', 'doi4_z', 'doi24_z'],
    'F4':   ['fund', 'fund_z'],
}
CANDS = {'B+F1': ['B', 'F1'], 'B+F2': ['B', 'F2'], 'B+F3': ['B', 'F3'], 'B+F4': ['B', 'F4'],
         'C': ['B', 'F1', 'F2', 'F3', 'F4']}


def cols(names):
    return [c for k in names for c in SETS[k]]


# ═════════════════════════════════════════════════════════════════════════════
# stats helpers
# ═════════════════════════════════════════════════════════════════════════════
def block_boot_mean(x, block, n=N_BOOT):
    """Moving-block bootstrap distribution of the mean of an hourly series."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    L = len(x); nb = int(np.ceil(L / block))
    starts = RNG.integers(0, max(1, L - block + 1), size=(n, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n, -1)[:, :L]
    return x[idx].mean(1)


def holm(pvals):
    p = np.asarray(pvals, float); order = np.argsort(p); m = len(p)
    adj = np.empty(m); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * p[i])); adj[i] = run
    return adj


def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def spearman(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


# ═════════════════════════════════════════════════════════════════════════════
# Layer A
# ═════════════════════════════════════════════════════════════════════════════
def fit_predict(tr, te, feats, H):
    Xtr = tr[feats].to_numpy(float); Xte = te[feats].to_numpy(float)
    mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1
    Xtr = (Xtr - mu) / sd; Xte = (Xte - mu) / sd
    lg = LogisticRegression(C=1.0, max_iter=2000).fit(Xtr, tr[f'up{H}'])
    rg = Ridge(alpha=1.0).fit(Xtr, tr[f'y{H}'])
    return lg.predict_proba(Xte)[:, 1], rg.predict(Xte)


def purge(tr, start, H):
    return tr[tr['t'] + pd.Timedelta(hours=H, minutes=5) < start]


def usable(F, feats, H):
    return F.dropna(subset=feats + [f'y{H}', f'up{H}'])


def layer_a(F):
    out, oof = {}, {}
    for H in HOURS:
        allf = cols(CANDS['C'])
        D = usable(F[F['t'] < DEV_END], allf, H)
        preds = {k: [] for k in ['B'] + list(CANDS)}
        for (a, b) in FOLDS:
            a, b = pd.Timestamp(a, tz='UTC'), pd.Timestamp(b, tz='UTC')
            te = D[(D['t'] >= a) & (D['t'] < b)]
            te = te[te['t'] + pd.Timedelta(hours=H, minutes=5) < DEV_END]
            tr = purge(D[D['t'] < a], a, H)
            for k in preds:
                feats = cols(['B']) if k == 'B' else cols(CANDS[k])
                p, r = fit_predict(tr, te, feats, H)
                preds[k].append(pd.DataFrame({'t': te['t'].to_numpy(), 'p': p, 'r': r, 'up': te[f'up{H}'].to_numpy(),
                                              'y': te[f'y{H}'].to_numpy(), 'fold': FOLDS.index((str(a.date()), str(b.date())))}))
        preds = {k: pd.concat(v, ignore_index=True) for k, v in preds.items()}
        oof[H] = preds
        base = preds['B']
        for k in CANDS:
            c = preds[k]
            d = logloss(c['p'], c['up']) - logloss(base['p'], base['up'])
            boot = block_boot_mean(d, max(48, 2 * H))
            pos = sum(1 for f in range(4) if d[c['fold'] == f].mean() < 0)
            out[(k, H)] = dict(dll=d.mean(), p=(boot >= 0).mean(), folds=pos,
                               dbrier=((c['p'] - c['up']) ** 2 - (base['p'] - base['up']) ** 2).mean(),
                               ic=spearman(c['r'], c['y']), ic_b=spearman(base['r'], base['y']),
                               dr2=(((base['y'] - base['r']) ** 2).mean() - ((c['y'] - c['r']) ** 2).mean()) / (c['y'] ** 2).mean(),
                               acc=((c['p'] > .5) == (c['up'] == 1)).mean(), acc_b=((base['p'] > .5) == (base['up'] == 1)).mean(),
                               n=len(c), neff=len(c) / H)
    keys = list(out)
    adj = holm([out[k]['p'] for k in keys])
    for k, a in zip(keys, adj):
        out[k]['p_holm'] = a
        out[k]['pass'] = (out[k]['dll'] < 0) and out[k]['folds'] >= 3 and a < 0.05
    return out, oof


# ═════════════════════════════════════════════════════════════════════════════
# Layer B
# ═════════════════════════════════════════════════════════════════════════════
def onsets(F, thr, sign):
    z = F['movez4'].to_numpy()
    hit = (z >= thr) if sign > 0 else (z <= thr)
    prev = pd.Series(hit).shift(1).rolling(24, min_periods=1).max().fillna(0).astype(bool).to_numpy()
    return F[hit & ~prev]


def hyp_sets(F, u):
    """(event set, treated mask, comparison mask, predicted sign) with flow threshold u."""
    rise, dec, sharp = onsets(F, 1.0, +1), onsets(F, -1.0, -1), onsets(F, -1.5, -1)
    out = {}
    out['H1'] = (rise, (rise['simb4_z'] >= u) & (rise['breadth'] >= 1 / 3), rise['simb4_z'] < 0, +1)
    out['H2'] = (rise, (rise['doi4_z'] >= u) & (rise['fund_z'] >= u) & (rise['simb4_z'] < 0), rise['simb4_z'] >= u, -1)
    fad = (sharp['simb1'] + sharp['pimb1']) > (sharp['simb4'] + sharp['pimb4'])
    t3 = (sharp['doi4_z'] <= -u) & fad
    out['H3'] = (sharp, t3, ~t3, +1)
    t4 = (dec['simb24_z'] <= -u) & (dec['doi4_z'] >= u)
    out['H4'] = (dec, t4, ~t4, -1)
    return out


def contrast(ev, tr, cm, H, sign, weeks_boot=True):
    e = ev[(tr | cm)].copy()
    e['flag'] = tr[(tr | cm)].astype(float).to_numpy()
    e = e.dropna(subset=[f'y{H}', 'movez4', 'rv_ratio'])
    if e['flag'].sum() < 5 or (1 - e['flag']).sum() < 5:
        return None
    X = np.column_stack([np.ones(len(e)), e['flag'], e['movez4'], e['rv_ratio']])
    y = e[f'y{H}'].to_numpy()
    beta = np.linalg.lstsq(X, y, rcond=None)[0][1]
    down = (e.loc[e['flag'] == 1, f'y{H}'] <= -1).mean() - (e.loc[e['flag'] == 0, f'y{H}'] <= -1).mean()
    wk = (e['t'].dt.tz_convert(None).dt.to_period('W')).astype(str).to_numpy()
    uw = np.unique(wk); gi = {w: np.where(wk == w)[0] for w in uw}
    bs = []
    for _ in range(N_BOOT):
        pick = np.concatenate([gi[w] for w in RNG.choice(uw, len(uw))])
        Xb, yb = X[pick], y[pick]
        if Xb[:, 1].sum() < 2 or (1 - Xb[:, 1]).sum() < 2:
            continue
        bs.append(np.linalg.lstsq(Xb, yb, rcond=None)[0][1])
    bs = np.array(bs)
    p = (bs * sign <= 0).mean()
    return dict(beta=beta, down=down, p=p, n_t=int(e['flag'].sum()), n_c=int((1 - e['flag']).sum()),
                lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5))


def layer_b(F, lo_t, hi_t, u=1.0):
    D = F[(F['t'] >= lo_t) & (F['t'] < hi_t)]
    res = {}
    for name, (ev, tr, cm, sign) in hyp_sets(D, u).items():
        for H in HOURS:
            ok = ev[f'y{H}'].notna() & (ev['t'] + pd.Timedelta(hours=H, minutes=5) < hi_t)
            c = contrast(ev[ok], tr[ok], cm[ok], H, sign)
            if c is None:
                res[(name, H)] = None; continue
            folds = 0
            for (a, b) in FOLDS:
                a, b = pd.Timestamp(a, tz='UTC'), pd.Timestamp(b, tz='UTC')
                m = ok & (ev['t'] >= a) & (ev['t'] < b)
                e = ev[m]; t_ = tr[m]; c_ = cm[m]
                if (t_.sum() >= 2) and (c_.sum() >= 2):
                    X = np.column_stack([np.ones(int((t_ | c_).sum())), t_[(t_ | c_)].astype(float), e[(t_ | c_)]['movez4'], e[(t_ | c_)]['rv_ratio']])
                    b_ = np.linalg.lstsq(X, e[(t_ | c_)][f'y{H}'].to_numpy(), rcond=None)[0][1]
                    folds += int(b_ * sign > 0)
            c['folds'] = folds; c['sign'] = sign
            res[(name, H)] = c
    return res


# ═════════════════════════════════════════════════════════════════════════════
# Layer C
# ═════════════════════════════════════════════════════════════════════════════
def trade(P, t_idx_j, prob, lo=0.48, hi=0.52, fee=0.0007, slip=0.0002):
    """Hourly tranche rule on the perp. Returns an hourly P&L series (net) and diagnostics."""
    sig = np.where(prob > hi, 1.0, np.where(prob < lo, -1.0, 0.0))
    pos = pd.Series(sig).rolling(24, min_periods=1).mean().to_numpy()
    px = P['pclose'].to_numpy()
    fs = P['fund_settle'].to_numpy()
    j = t_idx_j
    ex = j + 1                                              # executed at the close of the next bar
    gross = np.zeros(len(j)); fund = np.zeros(len(j))
    for k in range(len(j) - 1):
        a, b = ex[k], ex[k + 1]
        gross[k] = pos[k] * (px[b] / px[a] - 1)
        fund[k] = -pos[k] * fs[a + 1:b + 1].sum()        # longs pay positive funding
    turn = np.abs(np.diff(pos, prepend=0.0))
    cost = turn * (fee + slip)
    net = gross + fund - cost
    return net, dict(exposure=np.abs(pos).mean(), turnover_yr=turn.sum() / len(j) * 24 * 365,
                     gross_yr=gross.mean() * 24 * 365, fund_yr=fund.mean() * 24 * 365, cost_yr=cost.mean() * 24 * 365)


def perf(net, t):
    ann = net.mean() * 24 * 365; vol = net.std() * np.sqrt(24 * 365)
    eq = np.cumsum(net); dd = (eq - np.maximum.accumulate(eq)).min()
    # .to_numpy() on both: a Series key aligns on INDEX, and t's index is 0..n, not the timestamps
    daily = pd.Series(net).groupby(t.dt.floor('D').to_numpy()).sum()
    return dict(ann=ann, vol=vol, sharpe=ann / vol if vol > 0 else np.nan, mdd=dd, worst_day=daily.min())


# ═════════════════════════════════════════════════════════════════════════════
def main():
    P = panel()
    miss = {c: float(P[c].isna().mean()) for c in ['close', 'buy_by', 'buy_ok', 'pbuy', 'oi', 'fund']}
    print(f"5m panel {len(P):,} bars  {pd.to_datetime(P.index[0], unit='ms')} → {pd.to_datetime(P.index[-1], unit='ms')}")
    print("  missing share: " + "  ".join(f"{k} {v:.2%}" for k, v in miss.items()))
    F = features(P)
    dev = F[F['t'] < DEV_END]
    print(f"hourly rows {len(F):,} (dev {len(dev):,}, holdout {len(F) - len(dev):,}); first {F['t'].iloc[0]}")

    # ── Layer B event counts, BEFORE any contrast ──
    print("\nLayer B event counts (development):")
    for name, (ev, tr, cm, s) in hyp_sets(dev, 1.0).items():
        print(f"  {name}: onsets {len(ev):,}  treated {int(tr.sum())}  comparison {int(cm.sum())}")

    # ── Layer A ──
    A, oof = layer_a(F)
    print(f"\n{'='*112}\nLAYER A — out-of-fold (4 dev folds), Δ vs baseline B. Primary: Δlog-loss (negative = better)\n{'='*112}")
    print(f"  {'set':<6}{'H':>4}{'Δlogloss':>11}{'p':>8}{'p_holm':>8}{'folds<0':>9}{'ΔBrier':>10}{'IC':>8}{'IC_B':>7}{'ΔR²':>9}{'acc':>7}{'acc_B':>7}{'n_eff':>7}  verdict")
    for (k, H), r in A.items():
        print(f"  {k:<6}{H:>4}{r['dll']:>+11.5f}{r['p']:>8.3f}{r['p_holm']:>8.3f}{r['folds']:>7}/4{r['dbrier']:>+10.5f}"
              f"{r['ic']:>+8.3f}{r['ic_b']:>+7.3f}{r['dr2']:>+9.4f}{r['acc']:>7.3f}{r['acc_b']:>7.3f}{r['neff']:>7.0f}  {'PASS' if r['pass'] else '-'}")

    # ── Layer B ──
    B = layer_b(F, F['t'].iloc[0], DEV_END)
    ps = {k: v['p'] for k, v in B.items() if v is not None}
    adj = dict(zip(ps, holm(list(ps.values()))))
    print(f"\n{'='*112}\nLAYER B — onset contrasts (flag coefficient on vol-scaled forward return, controlling move z + rv ratio)\n{'='*112}")
    print(f"  {'hyp':<5}{'H':>4}{'β':>9}{'95% CI':>20}{'p':>8}{'p_holm':>8}{'folds':>7}{'Δdownside':>11}{'n_t':>6}{'n_c':>6}  verdict")
    Bpass = []
    for k, v in B.items():
        if v is None:
            print(f"  {k[0]:<5}{k[1]:>4}   too few events"); continue
        ok_ = adj[k] < 0.05 and v['folds'] >= 3 and v['beta'] * v['sign'] > 0
        rob = []
        if ok_:
            for u in (0.5, 1.5):
                r2 = layer_b(F, F['t'].iloc[0], DEV_END, u).get(k)
                rob.append(r2 is not None and r2['beta'] * v['sign'] > 0)
            ok_ = all(rob)
        if ok_:
            Bpass.append(k)
        print(f"  {k[0]:<5}{k[1]:>4}{v['beta']:>+9.3f}  [{v['lo']:+.3f}, {v['hi']:+.3f}]{v['p']:>8.3f}{adj[k]:>8.3f}{v['folds']:>5}/4"
              f"{v['down']:>+11.3f}{v['n_t']:>6}{v['n_c']:>6}  {'PASS' if ok_ else '-'}")

    H5 = h5(F)

    # ── Layer C on development (out-of-fold) — informational ──
    print(f"\n{'='*112}\nLAYER C on development (out-of-fold P(up,24h)) — informational; the verdict is holdout-only\n{'='*112}")
    Fd = F.set_index('t')
    for k in ('B', 'C'):
        o = oof[24][k].sort_values('t')
        jj = Fd.loc[o['t'], 'j'].to_numpy()
        net, d = trade(P, jj, o['p'].to_numpy())
        pf = perf(net, o['t'].reset_index(drop=True))
        print(f"  {k:<3} ann {pf['ann']:+.2%}  vol {pf['vol']:.2%}  Sharpe {pf['sharpe']:+.2f}  maxDD {pf['mdd']:+.2%}  "
              f"exposure {d['exposure']:.2f}  gross {d['gross_yr']:+.2%}  funding {d['fund_yr']:+.2%}  costs {-d['cost_yr']:+.2%}")

    if not HOLDOUT:
        print("\n(holdout NOT evaluated — run with --holdout once the development verdicts are committed)")
        return
    holdout(F, P, A, Bpass, H5)


def regime_key(e):
    return e['trend'].astype(int) * 2 + e['hivol'].astype(int)       # 0 side/lo 1 side/hi 2 trend/lo 3 trend/hi


def h5(F):
    """Pre-declared H5: for each fold, choose the regimes whose TRAINING-period contrast has the
    predicted sign; measure the contrast on the fold's events restricted to them; pool out-of-fold.
    Adopted only if the restricted OOF contrast beats the unrestricted one in the predicted direction
    AND passes Holm (12 tests) at 0.05."""
    dev = F[F['t'] < DEV_END]
    rows = {}
    for name, (ev, tr, cm, sign) in hyp_sets(dev, 1.0).items():
        for H in HOURS:
            okm = ev[f'y{H}'].notna() & (ev['t'] + pd.Timedelta(hours=H, minutes=5) < DEV_END)
            ev_, tr_, cm_ = ev[okm], tr[okm], cm[okm]
            keep_r, keep_u = [], []
            chosen_last = None
            for (a, b) in FOLDS:
                a, b = pd.Timestamp(a, tz='UTC'), pd.Timestamp(b, tz='UTC')
                trn = ev_['t'] < a - pd.Timedelta(hours=H, minutes=5)
                chosen = []
                for g in range(4):
                    m = trn & (regime_key(ev_) == g)
                    c = contrast(ev_[m], tr_[m], cm_[m], H, sign) if m.sum() else None
                    if c is not None and c['beta'] * sign > 0:
                        chosen.append(g)
                chosen_last = chosen
                inf = (ev_['t'] >= a) & (ev_['t'] < b)
                keep_u.append(inf)
                keep_r.append(inf & regime_key(ev_).isin(chosen))
            # The regimes the HOLDOUT uses are chosen on ALL development events (not the last fold's
            # training window), per the pre-declaration: "estimated on development folds only".
            chosen_all = []
            for g in range(4):
                m = regime_key(ev_) == g
                c = contrast(ev_[m], tr_[m], cm_[m], H, sign) if m.sum() else None
                if c is not None and c['beta'] * sign > 0:
                    chosen_all.append(g)
            chosen_last = chosen_all
            U = np.logical_or.reduce(keep_u); R = np.logical_or.reduce(keep_r)
            cu = contrast(ev_[U], tr_[U], cm_[U], H, sign)
            cr = contrast(ev_[R], tr_[R], cm_[R], H, sign) if R.sum() else None
            rows[(name, H)] = dict(u=cu, r=cr, chosen=chosen_last)
    ps = {k: v['r']['p'] for k, v in rows.items() if v['r'] is not None}
    adj = dict(zip(ps, holm(list(ps.values())))) if ps else {}
    print(f"\n{'='*112}\nH5 — regime rules chosen on training data, scored out-of-fold (development)\n{'='*112}")
    names = ['side/lo', 'side/hi', 'trend/lo', 'trend/hi']
    adopted = []
    for k, v in rows.items():
        u, r = v['u'], v['r']
        if r is None or u is None:
            print(f"  {k[0]} {k[1]:>2}h  too few events"); continue
        ok = r['beta'] * r_sign(k) > u['beta'] * r_sign(k) and adj[k] < 0.05 and r['beta'] * r_sign(k) > 0
        if ok:
            adopted.append((k, v['chosen']))
        print(f"  {k[0]} {k[1]:>2}h  unrestricted β {u['beta']:+.3f} (n {u['n_t']}) | restricted β {r['beta']:+.3f} (n {r['n_t']}) "
              f"p {r['p']:.3f} holm {adj[k]:.3f}  holdout regimes {[names[g] for g in v['chosen']]}  {'ADOPT' if ok else '-'}")
    return adopted


def r_sign(k):
    return {'H1': 1, 'H2': -1, 'H3': 1, 'H4': -1}[k[0]]


def holdout(F, P, A, Bpass, H5):
    print(f"\n{'#'*112}\nHOLDOUT {DEV_END.date()} → {F['t'].iloc[-1].date()} — evaluated once\n{'#'*112}")
    carried = [k for k, r in A.items() if r['pass']]
    print(f"  Layer A sets carried from development: {carried or 'none'}")
    rows = {}
    for H in HOURS:
        allf = cols(CANDS['C'])
        D = usable(F, allf, H)
        tr = purge(D[D['t'] < DEV_END], DEV_END, H)
        te = D[D['t'] >= DEV_END]
        pb, rb = fit_predict(tr, te, cols(['B']), H)
        for k in CANDS:
            pc, rc = fit_predict(tr, te, cols(CANDS[k]), H)
            d = logloss(pc, te[f'up{H}'].to_numpy()) - logloss(pb, te[f'up{H}'].to_numpy())
            boot = block_boot_mean(d, max(48, 2 * H))
            rows[(k, H)] = dict(dll=d.mean(), p=(boot >= 0).mean(), ic=spearman(rc, te[f'y{H}'].to_numpy()),
                                ic_b=spearman(rb, te[f'y{H}'].to_numpy()),
                                carried=(k, H) in carried)
        if H == 24:
            probs24 = {'B': pb, 'C': fit_predict(tr, te, cols(CANDS['C']), 24)[0], 't': te['t'], 'j': te['j'].to_numpy()}
    car = [k for k in rows if rows[k]['carried']]
    adj = dict(zip(car, holm([rows[k]['p'] for k in car]))) if car else {}
    print(f"  {'set':<6}{'H':>4}{'Δlogloss':>11}{'p':>8}{'IC':>8}{'IC_B':>7}  status")
    for k, r in rows.items():
        st = ('CARRIED: ' + ('PASS' if r['dll'] < 0 and adj[k] < 0.05 else 'FAIL')) if r['carried'] else 'descriptive only (not carried)'
        print(f"  {k[0]:<6}{k[1]:>4}{r['dll']:>+11.5f}{r['p']:>8.3f}{r['ic']:>+8.3f}{r['ic_b']:>+7.3f}  {st}")

    print(f"\n  Layer B contrasts carried from development: {Bpass or 'none'}")
    HB = layer_b(F, DEV_END, F['t'].iloc[-1] + pd.Timedelta(hours=1))
    for k, v in HB.items():
        if v is None:
            print(f"  {k[0]} {k[1]}h: too few events"); continue
        st = ('CARRIED: ' + ('PASS' if v['beta'] * v['sign'] > 0 and v['p'] < 0.05 else 'FAIL')) if k in Bpass else 'descriptive only'
        print(f"  {k[0]} {k[1]:>2}h  β {v['beta']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}] p {v['p']:.3f}  n {v['n_t']}/{v['n_c']}  {st}")

    print(f"\n  H5 rules adopted on development: {H5 or 'none'}")
    for (k, chosen) in H5:
        name, H = k
        ev, tr, cm, sign = hyp_sets(F[F['t'] >= DEV_END], 1.0)[name]
        m = ev[f'y{H}'].notna() & regime_key(ev).isin(chosen)
        c = contrast(ev[m], tr[m], cm[m], H, sign)
        print(f"  {name} {H}h restricted to {chosen}: " + ('too few events' if c is None else
              f"β {c['beta']:+.3f} p {c['p']:.3f} n {c['n_t']}/{c['n_c']}  {'PASS' if c['beta'] * sign > 0 and c['p'] < 0.05 else 'FAIL'}"))

    # Layer C
    t = probs24['t'].reset_index(drop=True)
    netB, dB = trade(P, probs24['j'], probs24['B'])
    netC, dC = trade(P, probs24['j'], probs24['C'])
    pB, pC = perf(netB, t), perf(netC, t)
    scale = pC['vol'] / pB['vol'] if pB['vol'] > 0 else 1.0
    diff = netC - netB * scale
    boot = block_boot_mean(diff, 168)
    q = pd.Series(diff).groupby(t.dt.tz_convert(None).dt.to_period('Q').to_numpy()).sum()
    daily = pd.Series(netC).groupby(t.dt.floor('D').to_numpy()).sum()
    trimmed = daily.sort_values().iloc[:int(len(daily) * 0.95)].sum()
    print(f"    quarterly C − B (matched vol): " + "  ".join(f"{k}: {v:+.2%}" for k, v in q.items()))
    print(f"\n  LAYER C (holdout, 24h rule)")
    for k, pf, d in (('B', pB, dB), ('C', pC, dC)):
        print(f"    {k}: ann {pf['ann']:+.2%} vol {pf['vol']:.2%} Sharpe {pf['sharpe']:+.2f} maxDD {pf['mdd']:+.2%} worst day {pf['worst_day']:+.2%} "
              f"exposure {d['exposure']:.2f} turnover/yr {d['turnover_yr']:.0f} gross {d['gross_yr']:+.2%} funding {d['fund_yr']:+.2%} costs {-d['cost_yr']:+.2%}")
    dann = diff.mean() * 24 * 365
    ok = dann >= 0.05 and (boot <= 0).mean() < 0.05 and (q > 0).sum() >= 3 and trimmed > 0 and pC['ann'] > 0
    print(f"    C − B at matched vol: {dann:+.2%}/yr  p {(boot <= 0).mean():.3f}  quarters>0 {(q > 0).sum()}/{len(q)}  "
          f"C without best 5% days {trimmed:+.2%}  -> {'PASS' if ok else 'FAIL'}")


if __name__ == '__main__':
    main()
