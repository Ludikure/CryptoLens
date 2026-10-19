#!/usr/bin/env python3
"""
Weekly direction from weekly indicators. Pre-declared in docs/research/weekly-direction.md (e3a7440) BEFORE this ran.

Two panels of weekly bars (Monday 00:00 UTC -> Sunday close): a long panel from daily exchange candles (BTC Bitstamp 2011,
ETH Coinbase 2016, XRP Bitstamp 2016) and the 24-coin hourly panel (2020 ->). States at week t's close are scored on the
sign of the next 1- and 4-week close-to-close return against the symbol x year base rate, with week-cluster (block)
bootstrap CIs, Holm across the battery, a circular-shift control for the battery maximum, White's Reality Check, and a
walk-forward model over all indicator values. Holdout (>= 2025-12-29) opened only for SUPPORTED cells.

Run:  python3 weekly_direction.py            (prints everything; cells -> flow_data/weekly_direction_cells.csv)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
import lightgbm as lgb

CH, KL = 'flow_data/ext/chain', 'vision_backfill/klines_long'
BOUNDARY = pd.Timestamp('2025-12-29')
FEE, BAR, MIN_W = 0.171, 0.05, 30
N_BOOT, N_SHIFT, N_SEEDS = 2000, 1000, 20
LONG = {'BTC': f'{CH}/bitstamp_btcusd_1d.csv', 'ETH': f'{CH}/coinbase_ethusd_1d.csv', 'XRP': f'{CH}/bitstamp_xrpusd_1d.csv'}


# ---------------------------------------------------------------- bars
def daily_from_csv(path):
    d = pd.read_csv(path); d['day'] = pd.to_datetime(d.ts, unit='s').dt.normalize()
    return d.drop_duplicates('day').sort_values('day')[['day', 'open', 'high', 'low', 'close']].reset_index(drop=True)


def daily_from_hourly(path):
    p = pd.read_csv(path).sort_values('ts').drop_duplicates('ts')
    g = p.groupby(p.ts // 86400).agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('ts', 'size'))
    g = g[g.n >= 20].reset_index()
    g['day'] = pd.to_datetime(g.ts * 86400, unit='s')
    return g[['day', 'open', 'high', 'low', 'close']].reset_index(drop=True)


def weekly(d):
    d = d.copy(); d['wk'] = d.day - pd.to_timedelta(d.day.dt.weekday, unit='D')
    w = d.groupby('wk').agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('day', 'size'), last_day=('day', 'max')).reset_index()
    return w[w.n == 7].drop(columns='n').reset_index(drop=True)


# ---------------------------------------------------------------- indicators
def ema(c, n): return c.ewm(span=n, adjust=False, min_periods=n).mean()


def rsi(c, n=14):
    dlt = c.diff(); g = dlt.clip(lower=0); l = -dlt.clip(upper=0)
    ag = g.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(); al = l.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + ag / al.replace(0, np.nan))


def adx(h, l, c, n=14):
    up, dn = h.diff(), -l.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=h.index); ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=h.index)
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr_ = tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    pdi = 100 * pdm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / atr_; ndi = 100 * ndm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / atr_
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def features(w, d):
    c = w.close
    for n in (10, 20, 30, 40): w[f'sma{n}'] = c.rolling(n).mean(); w[f'd_sma{n}'] = (c / w[f'sma{n}'] - 1) * 100
    w['rsi'] = rsi(c); w['rsi_prev'] = w['rsi'].shift(1)
    m = ema(c, 12) - ema(c, 26); s = ema(m, 9); w['mh'] = (m - s) / c * 100; w['mh_prev'] = w['mh'].shift(1); w['mh_prev2'] = w['mh'].shift(2)
    w['macd_above'] = m > s; w['macd_above_prev'] = w['macd_above'].shift(1)
    r = w.rsi; sr = (r - r.rolling(14).min()) / (r.rolling(14).max() - r.rolling(14).min()).replace(0, np.nan)
    w['K'] = sr.rolling(3).mean() * 100; w['D'] = w['K'].rolling(3).mean(); w['K_prev'] = w['K'].shift(1); w['D_prev'] = w['D'].shift(1)
    ma, sd = c.rolling(20).mean(), c.rolling(20).std(ddof=0); w['pctb'] = (c - (ma - 2 * sd)) / (4 * sd).replace(0, np.nan)
    lc = np.log(c); w['r1'] = lc.diff(); w['r4'] = lc.diff(4); w['r12'] = lc.diff(12); w['vol4'] = w['r1'].rolling(4).std()
    w['don_hi'] = w.high.shift(1).rolling(4).max(); w['don_lo'] = w.low.shift(1).rolling(4).min()
    w['don_pos'] = (c - w.don_lo) / (w.don_hi - w.don_lo).replace(0, np.nan)
    w['adx'] = adx(w.high, w.low, c)
    dr = rsi(d.close).rename('rsi_d'); w = w.merge(pd.DataFrame({'last_day': d.day, 'rsi_d': dr}), on='last_day', how='left')
    for h in (1, 4):
        w[f'fwd{h}'] = (lc.shift(-h) - lc) * 100; w[f'up{h}'] = (w[f'fwd{h}'] > 0).astype(float).where(w[f'fwd{h}'].notna())
        end = w.last_day + pd.Timedelta(days=7 * h); w[f'dev{h}'] = (end < BOUNDARY) & w[f'fwd{h}'].notna(); w[f'hold{h}'] = (end >= BOUNDARY) & w[f'fwd{h}'].notna()
    w['year'] = w.last_day.dt.year
    return w


def build(panel):
    frames = []
    items = LONG.items() if panel == 'long' else [(os.path.basename(f)[:-4].replace('USDT', ''), f) for f in sorted(glob.glob(f'{KL}/*.csv'))]
    for sym, path in items:
        d = daily_from_csv(path) if panel == 'long' else daily_from_hourly(path)
        w = features(weekly(d), d); w['symbol'] = sym; frames.append(w)
    E = pd.concat(frames, ignore_index=True)
    for h in (1, 4):
        b = E[E[f'dev{h}']].groupby(['symbol', 'year'])[f'up{h}'].mean().rename(f'base{h}')
        E = E.merge(b, on=['symbol', 'year'], how='left')
    return E


# ---------------------------------------------------------------- cells
def cells(E):
    a = {}
    for n in (10, 20, 30, 40): a[f'above SMA{n}'] = (E.close > E[f'sma{n}'], +1, 'trend'); a[f'below SMA{n}'] = (E.close < E[f'sma{n}'], -1, 'trend')
    a['SMA10 > SMA40'] = (E.sma10 > E.sma40, +1, 'trend'); a['SMA10 < SMA40'] = (E.sma10 < E.sma40, -1, 'trend')
    a['SMA10 > SMA30'] = (E.sma10 > E.sma30, +1, 'trend'); a['SMA10 < SMA30'] = (E.sma10 < E.sma30, -1, 'trend')
    for lo, hi, cl in ((0, 30, +1), (30, 40, -1), (40, 50, -1), (50, 60, +1), (60, 70, +1), (70, 101, -1)):
        a[f'RSI {lo}-{hi if hi < 101 else "100"}'] = ((E.rsi >= lo) & (E.rsi < hi), cl, 'rsi')
    a['RSI crosses above 50'] = ((E.rsi > 50) & (E.rsi_prev <= 50), +1, 'rsi'); a['RSI crosses below 50'] = ((E.rsi < 50) & (E.rsi_prev >= 50), -1, 'rsi')
    a['RSI leaves 30 upward'] = ((E.rsi > 30) & (E.rsi_prev <= 30), +1, 'rsi'); a['RSI leaves 70 downward'] = ((E.rsi < 70) & (E.rsi_prev >= 70), -1, 'rsi')
    a['MACD hist > 0'] = (E.mh > 0, +1, 'macd'); a['MACD hist < 0'] = (E.mh < 0, -1, 'macd')
    a['MACD hist rising 2w'] = ((E.mh > E.mh_prev) & (E.mh_prev > E.mh_prev2), +1, 'macd'); a['MACD hist falling 2w'] = ((E.mh < E.mh_prev) & (E.mh_prev < E.mh_prev2), -1, 'macd')
    a['MACD signal cross up'] = (E.macd_above & (E.macd_above_prev == False), +1, 'macd'); a['MACD signal cross down'] = ((~E.macd_above) & (E.macd_above_prev == True), -1, 'macd')
    xu = (E.K > E.D) & (E.K_prev <= E.D_prev); xd = (E.K < E.D) & (E.K_prev >= E.D_prev)
    a['StochRSI K/D cross up'] = (xu, +1, 'stoch'); a['StochRSI K/D cross down'] = (xd, -1, 'stoch'); a['StochRSI K < 20'] = (E.K < 20, +1, 'stoch'); a['StochRSI K > 80'] = (E.K > 80, -1, 'stoch')
    a['%B > 1'] = (E.pctb > 1, -1, 'bb'); a['%B 0.8-1'] = ((E.pctb >= 0.8) & (E.pctb <= 1), +1, 'bb'); a['%B 0-0.2'] = ((E.pctb >= 0) & (E.pctb <= 0.2), -1, 'bb'); a['%B < 0'] = (E.pctb < 0, +1, 'bb')
    a['last week up'] = (E.r1 > 0, +1, 'mom'); a['last week down'] = (E.r1 < 0, -1, 'mom'); a['4w up'] = (E.r4 > 0, +1, 'mom'); a['4w down'] = (E.r4 < 0, -1, 'mom')
    a['12w up'] = (E.r12 > 0, +1, 'mom'); a['12w down'] = (E.r12 < 0, -1, 'mom')
    a['4-week rule: breakout up'] = (E.close > E.don_hi, +1, 'mom'); a['4-week rule: breakdown'] = (E.close < E.don_lo, -1, 'mom')
    a['ADX > 25 & above SMA20'] = ((E.adx > 25) & (E.close > E.sma20), +1, 'adx'); a['ADX > 25 & below SMA20'] = ((E.adx > 25) & (E.close < E.sma20), -1, 'adx'); a['ADX < 20'] = (E.adx < 20, 0, 'adx')
    ab20, ab40, gold = E.close > E.sma20, E.close > E.sma40, E.sma10 > E.sma40
    rz = {'<40': E.rsi < 40, '40-60': (E.rsi >= 40) & (E.rsi <= 60), '>60': E.rsi > 60}
    for z, m in rz.items():
        a[f'above SMA20 & RSI {z}'] = (ab20 & m, +1, 'combo'); a[f'below SMA20 & RSI {z}'] = (~ab20 & E.sma20.notna() & m, -1, 'combo')
        a[f'SMA10>SMA40 & RSI {z}'] = (gold & m, +1, 'combo'); a[f'SMA10<SMA40 & RSI {z}'] = (~gold & E.sma40.notna() & m, -1, 'combo')
    a['above SMA40 & MACD > 0'] = (ab40 & (E.mh > 0), +1, 'combo'); a['above SMA40 & MACD < 0'] = (ab40 & (E.mh < 0), +1, 'combo')
    a['below SMA40 & MACD > 0'] = (~ab40 & E.sma40.notna() & (E.mh > 0), -1, 'combo'); a['below SMA40 & MACD < 0'] = (~ab40 & E.sma40.notna() & (E.mh < 0), -1, 'combo')
    a['above SMA20 & last week up'] = (ab20 & (E.r1 > 0), +1, 'combo'); a['above SMA20 & last week down'] = (ab20 & (E.r1 < 0), +1, 'combo')
    a['below SMA20 & last week up'] = (~ab20 & E.sma20.notna() & (E.r1 > 0), -1, 'combo'); a['below SMA20 & last week down'] = (~ab20 & E.sma20.notna() & (E.r1 < 0), -1, 'combo')
    a['above SMA40 & StochRSI cross up'] = (ab40 & xu, +1, 'combo'); a['above SMA40 & StochRSI cross down'] = (ab40 & xd, 0, 'combo')
    a['below SMA40 & StochRSI cross down'] = (~ab40 & E.sma40.notna() & xd, -1, 'combo'); a['below SMA40 & StochRSI cross up'] = (~ab40 & E.sma40.notna() & xu, 0, 'combo')
    for z, m in rz.items():
        for sg, mm, lab in ((+1, E.mh > 0, 'MACD > 0'), (-1, E.mh < 0, 'MACD < 0')):
            cl = +1 if (z == '>60' and sg > 0) or (z == '40-60' and sg > 0) else (-1 if (z == '<40' and sg < 0) or (z == '40-60' and sg < 0) else 0)
            a[f'RSI {z} & {lab}'] = (m & mm, cl, 'combo')
    a['pullback in uptrend'] = (ab40 & (E.rsi < 45) & (E.r1 < 0), +1, 'named'); a['capitulation'] = (~ab40 & E.sma40.notna() & (E.rsi < 30), +1, 'named')
    a['euphoria'] = (ab40 & (E.rsi > 75), -1, 'named'); a['bear rally'] = (~ab40 & E.sma40.notna() & (E.r4 > 0) & (E.rsi >= 50) & (E.rsi <= 60), -1, 'named')
    a['triple confirmation'] = (ab20 & (E.mh > 0) & (E.rsi >= 50) & (E.rsi <= 70), +1, 'named'); a['trend + dip'] = (gold & (E.r1 < 0), +1, 'named')
    a['weekly above SMA40 & daily RSI < 40'] = (ab40 & (E.rsi_d < 40), +1, 'named')
    return a


# ---------------------------------------------------------------- statistics
def boot(x, weeks, L=1, seed=0, n_boot=N_BOOT):
    g = pd.DataFrame({'x': np.asarray(x, float), 'w': np.asarray(weeks)}).groupby('w')['x'].agg(['sum', 'size']).sort_index()
    s, c = g['sum'].to_numpy(float), g['size'].to_numpy(float); n = len(s)
    if n < 5: return None
    rng = np.random.default_rng(seed)
    if L == 1: idx = rng.integers(0, n, size=(n_boot, n))
    else:
        nb = int(np.ceil(n / L)); st = rng.integers(0, n, size=(n_boot, nb)); idx = ((st[:, :, None] + np.arange(L)[None, None, :]).reshape(n_boot, -1)[:, :n]) % n
    return s[idx].sum(1) / np.maximum(c[idx].sum(1), 1)


def p2(x, weeks, L):
    ps = []
    for sd in range(N_SEEDS):
        b = boot(x, weeks, L, seed=sd)
        if b is None: return np.nan
        ps.append(max(2 * min((b <= 0).mean(), (b >= 0).mean()), 1 / len(b)))
    return float(np.median(ps))


def holm(ps):
    ps = np.asarray(ps, float); m = np.isfinite(ps).sum(); out = np.full(len(ps), np.nan); order = np.argsort(np.where(np.isfinite(ps), ps, np.inf)); run = 0.0
    for rank, i in enumerate(order[:m]):
        run = max(run, min(1.0, ps[i] * (m - rank))); out[i] = run
    return out


def cell_rows(E, A, panel):
    rows = []
    for name, (mask, claim, grp) in A.items():
        for h in (1, 4):
            e = E[mask.fillna(False) & E[f'dev{h}']]
            weeks = e.wk.nunique(); x = (e[f'up{h}'] - e[f'base{h}']).to_numpy()
            r = dict(panel=panel, cell=name, group=grp, claim=claim, h=h, n=len(e), weeks=weeks, share=np.nan, p_up=np.nan, base=np.nan, ex=np.nan, lo=np.nan, hi=np.nan,
                     ret_mean=np.nan, ret_med=np.nan, net=np.nan, p=np.nan)
            r['share'] = len(e) / max(E[f'dev{h}'].sum(), 1)
            if weeks >= 5 and len(e) >= 10:
                r['p_up'] = e[f'up{h}'].mean(); r['base'] = e[f'base{h}'].mean(); r['ex'] = x.mean()
                b = boot(x, e.wk, L=h); r['lo'], r['hi'] = np.percentile(b, [2.5, 97.5])
                d = claim if claim else np.sign(r['ex']); rr = d * e[f'fwd{h}']
                r['ret_mean'] = rr.mean(); r['ret_med'] = rr.median(); r['net'] = rr.mean() - FEE
                r['p'] = p2(x, e.wk, h) if weeks >= MIN_W else np.nan
            rows.append(r)
    R = pd.DataFrame(rows); R['holm'] = holm(R.p); return R


def judge(R, other):
    v = []
    for _, r in R.iterrows():
        if r.weeks < MIN_W or not np.isfinite(r.ex): v.append('INCONCLUSIVE (under-powered)' if r.n else 'n/a'); continue
        c = r.claim if r.claim else np.sign(r.ex)
        exc, lo, hi = c * r.ex, (c * r.lo if c > 0 else c * r.hi), (c * r.hi if c > 0 else c * r.lo)
        o = other[(other.cell == r.cell) & (other.h == r.h) & (other.weeks >= MIN_W)]
        same = (len(o) == 0) or bool((np.sign(o.claim.iloc[0] * o.ex.iloc[0] if o.claim.iloc[0] else o.ex.iloc[0]) > 0) if r.claim else (np.sign(o.ex.iloc[0]) == np.sign(r.ex)))
        if r.holm < 0.05 and lo > BAR and r.ret_mean > 0 and r.ret_med > 0 and r.net > 0 and same: v.append('SUPPORTED')
        elif (hi < BAR) if r.claim else (hi < BAR and lo > -BAR): v.append('NOT SUPPORTED')
        else: v.append('INCONCLUSIVE')
    R = R.copy(); R['verdict'] = v; return R


def print_panel(R, title):
    print(f'\n{title}')
    print(f"  {'cell':<38}{'cl':>3}{'h':>3}{'n':>7}{'wks':>5}{'share':>7}{'P(up)':>7}{'base':>7}{'excess':>8}{'95% CI':>18}{'mean%':>7}{'med%':>7}{'net%':>7}{'holm':>7}  verdict")
    for _, r in R.iterrows():
        if not np.isfinite(r.ex): print(f"  {r.cell:<38}{r.claim:>+3}{r.h:>3}{r.n:>7,}{r.weeks:>5}  (too few)"); continue
        print(f"  {r.cell:<38}{r.claim:>+3}{r.h:>3}{r.n:>7,}{r.weeks:>5}{r.share:>7.3f}{r.p_up:>7.3f}{r.base:>7.3f}{r.ex:>+8.3f}  [{r.lo:>+.3f}, {r.hi:>+.3f}]{r.ret_mean:>+7.2f}{r.ret_med:>+7.2f}{r.net:>+7.2f}{r.holm:>7.3f}  {r.verdict}")


def shift_control(E, A, h, judged_cells):
    """Circular shift of the states by >= 52 weeks (the same offset for every symbol within a shift, so the cross-sectional
    clustering of states survives); null of the largest |excess| across the judged cells. Run 1 used independent offsets per
    symbol, which destroyed the week clustering and made the null variance too small (23/76 and 45/80 cells 'extreme')."""
    names = [n for n in A if n in judged_cells]
    obs_max, mx, per_cell = 0.0, np.zeros(N_SHIFT), {n: 0 for n in names}
    rng = np.random.default_rng(0); sums = np.zeros((N_SHIFT, len(names))); cnts = np.zeros_like(sums); obs_s = np.zeros(len(names)); obs_c = np.zeros(len(names))
    lens = E[E[f'dev{h}']].groupby('symbol').size(); nmin = int(lens[lens >= 104].min())
    common = rng.integers(52, nmin - 52, N_SHIFT)       # ONE offset (in weeks) per shift, applied to every symbol: the cross-section of states stays aligned
    for sym, e in E[E[f'dev{h}']].groupby('symbol'):
        e = e.sort_values('wk'); y = (e[f'up{h}'] - e[f'base{h}']).to_numpy(); n = len(y)
        M = np.column_stack([A[nm][0].reindex(e.index).fillna(False).to_numpy(bool) for nm in names])
        obs_s += M.T @ y; obs_c += M.sum(0)
        offs = common % n
        for i, o in enumerate(offs):
            Ms = np.roll(M, o, axis=0); sums[i] += Ms.T @ y; cnts[i] += Ms.sum(0)
    obs = np.abs(obs_s / np.maximum(obs_c, 1)); ok = obs_c >= 30
    ex = np.abs(sums / np.maximum(cnts, 1)); ex[cnts < 30] = 0
    mx = ex.max(1); V = obs[ok].max()
    per = {nm: float((ex[:, j] >= obs[j]).mean()) for j, nm in enumerate(names) if ok[j]}
    return V, float((mx >= V).mean()), np.percentile(mx, 95), per


def wrc(E, A, R, h):
    J = R[(R.h == h) & (R.weeks >= MIN_W)]
    weeks = np.array(sorted(E[E[f'dev{h}']].wk.unique())); widx = {w: i for i, w in enumerate(weeks)}
    S = np.zeros((len(weeks), len(J))); N = np.zeros_like(S); cl = J.claim.to_numpy()
    for j, (_, r) in enumerate(J.reset_index().iterrows()):
        e = E[A[r.cell][0].fillna(False) & E[f'dev{h}']]; g = e.assign(x=e[f'up{h}'] - e[f'base{h}']).groupby('wk')['x'].agg(['sum', 'size'])
        for w_, rr in g.iterrows(): S[widx[w_], j] = rr['sum']; N[widx[w_], j] = rr['size']
    fbar = S.sum(0) / np.maximum(N.sum(0), 1)
    orient = lambda f: np.where(cl != 0, cl * f, np.abs(f))
    V = orient(fbar).max(); rng = np.random.default_rng(0); n = len(weeks); mx = np.empty(N_BOOT)
    for bi in range(N_BOOT):
        if h == 1: idx = rng.integers(0, n, n)
        else: st = rng.integers(0, n, int(np.ceil(n / 4))); idx = ((st[:, None] + np.arange(4)[None, :]).reshape(-1)[:n]) % n
        fb = S[idx].sum(0) / np.maximum(N[idx].sum(0), 1); mx[bi] = orient(fb - fbar).max()
    return V, float((mx >= V).mean()), J.cell.to_numpy()[np.argmax(orient(fbar))]


def shift_table(E, A, R, h, panel):
    """AMENDMENT after run 3 (disclosed in the note): the pre-declared symbol x year base is contaminated for persistent states —
    the state is on after the weeks that lift the year's base, so an iid random walk already shows 'above SMA -> fewer up weeks than
    the year'. Here the base is the shift null itself: P(up | state) against the distribution of P(up | state shifted by k >= 52
    weeks, one k for every symbol per shift), which keeps the state's persistence, the cross-section and the drift mix and breaks
    only the alignment. Reported per judged cell: P(up), the null mean, the claimed excess, its week-bootstrap CI (the null mean
    treated as fixed), the two-sided shift p, Holm across the panel's judged cells."""
    J = R[(R.h == h) & (R.weeks >= MIN_W)].copy(); names = J.cell.tolist()
    D = E[E[f'dev{h}']]; rng = np.random.default_rng(7)
    lens = D.groupby('symbol').size(); nmin = int(lens[lens >= 104].min()); common = rng.integers(52, nmin - 52, N_SHIFT)
    sums = np.zeros((N_SHIFT, len(names))); cnts = np.zeros_like(sums); obs_s = np.zeros(len(names)); obs_c = np.zeros(len(names))
    for sym, e in D.groupby('symbol'):
        e = e.sort_values('wk'); y = e[f'up{h}'].to_numpy(float); n = len(y)
        M = np.column_stack([A[nm][0].reindex(e.index).fillna(False).to_numpy(bool) for nm in names])
        obs_s += M.T @ y; obs_c += M.sum(0)
        for i, o in enumerate(common % n):
            Ms = np.roll(M, o, axis=0); sums[i] += Ms.T @ y; cnts[i] += Ms.sum(0)
    pu = obs_s / np.maximum(obs_c, 1); null = sums / np.maximum(cnts, 1); nm_ = null.mean(0); nsd = null.std(0)
    rows = []
    for j, (_, r) in enumerate(J.iterrows()):
        e = D[A[r.cell][0].reindex(D.index).fillna(False)]; b = boot(e[f'up{h}'].to_numpy(float) - nm_[j], e.wk, L=h)
        lo, hi = np.percentile(b, [2.5, 97.5]); c = r.claim if r.claim else np.sign(pu[j] - nm_[j])
        p = float((np.abs(null[:, j] - nm_[j]) >= abs(pu[j] - nm_[j])).mean()); p = max(p, 1 / N_SHIFT)
        rows.append(dict(cell=r.cell, claim=r.claim, weeks=r.weeks, p_up=pu[j], null=nm_[j], null_sd=nsd[j], exc=c * (pu[j] - nm_[j]), lo=(c * lo if c > 0 else c * hi), hi=(c * hi if c > 0 else c * lo),
                         ret_mean=r.ret_mean, ret_med=r.ret_med, net=r.net, p=p))
    T = pd.DataFrame(rows); T['holm'] = holm(T.p)
    v = []
    for _, t in T.iterrows():
        if t.holm < 0.05 and t.lo > BAR and t.ret_mean > 0 and t.ret_med > 0 and t.net > 0: v.append('SUPPORTED')
        elif t.hi < BAR: v.append('NOT SUPPORTED')
        else: v.append('INCONCLUSIVE')
    T['verdict'] = v
    print(f"\n  AMENDED (shift-null base), {panel} {h}w — {len(T)} judged cells, {N_SHIFT} shifts")
    print(f"  {'cell':<38}{'cl':>3}{'wks':>5}{'P(up)':>7}{'null':>7}{'nullsd':>7}{'excess':>8}{'95% CI':>18}{'p':>7}{'holm':>7}  verdict")
    for _, t in T.sort_values('exc', ascending=False).iterrows():
        print(f"  {t.cell:<38}{t.claim:>+3}{t.weeks:>5}{t.p_up:>7.3f}{t.null:>7.3f}{t.null_sd:>7.3f}{t.exc:>+8.3f}  [{t.lo:>+.3f}, {t.hi:>+.3f}]{t.p:>7.3f}{t.holm:>7.3f}  {t.verdict}")
    print('  verdicts: ' + ', '.join(f'{k} {v}' for k, v in T.verdict.value_counts().items()) + f";  cells with shift p < 0.05: {(T.p < 0.05).sum()} (expected {0.05 * len(T):.1f}); min Holm {T.holm.min():.3f}")
    T['panel'] = panel; T['h'] = h
    return T


FEATS = ['d_sma10', 'd_sma20', 'd_sma30', 'd_sma40', 'rsi', 'mh', 'pctb', 'K', 'D', 'r1', 'r4', 'r12', 'vol4', 'adx', 'don_pos', 'rsi_d']


def model_arm(E, panel):
    print(f'\n  MODEL ARM ({panel}): walk-forward logistic regression and LightGBM on {len(FEATS)} weekly indicator values; 3 expanding folds, 4-week embargo')
    for h in (1, 4):
        dev = E[E[f'dev{h}']].dropna(subset=FEATS + [f'up{h}']).sort_values('wk'); wks = np.array(sorted(dev.wk.unique()))
        qs = [wks[min(int(q * len(wks)), len(wks) - 1)] for q in (0.40, 0.55, 0.70)] + [wks[-1] + pd.Timedelta(days=7)]
        out = []
        for i in range(3):
            tr = dev[dev.wk < qs[i] - pd.Timedelta(weeks=4)]; va = dev[(dev.wk >= qs[i]) & (dev.wk < qs[i + 1])]
            ytr, yva = tr[f'up{h}'].to_numpy(int), va[f'up{h}'].to_numpy(int); base = yva.mean()
            res = {'fold': i + 1, 'train': len(tr), 'val': len(va), 'base': base}
            for lab, mdl in (('LR', make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))),
                             ('LGBM', lgb.LGBMClassifier(objective='binary', num_leaves=4, max_depth=2, n_estimators=100, learning_rate=0.05, min_child_samples=50, subsample=0.8, subsample_freq=1, verbose=-1))):
                p = mdl.fit(tr[FEATS], ytr).predict_proba(va[FEATS])[:, 1]; auc = roc_auc_score(yva, p)
                k = max(int(len(p) * 0.1), 5); top = np.argsort(-p)[:k]; bot = np.argsort(p)[:k]
                bt = boot(yva[top] - base, va.wk.to_numpy()[top], L=h); bb = boot(base - yva[bot], va.wk.to_numpy()[bot], L=h)
                ps = mdl.fit(tr[FEATS], np.random.default_rng(i).permutation(ytr)).predict_proba(va[FEATS])[:, 1]
                res[lab] = dict(auc=auc, top=yva[top].mean() - base, top_lo=np.percentile(bt, 2.5) if bt is not None else np.nan, bot=base - yva[bot].mean(), bot_lo=np.percentile(bb, 2.5) if bb is not None else np.nan, auc_shuf=roc_auc_score(yva, ps))
            out.append(res)
        print(f"    target up-{h}w")
        for r in out:
            print(f"      fold {r['fold']}: train {r['train']:,} val {r['val']:,} base {r['base']:.3f} | " + ' | '.join(
                f"{lab} AUC {r[lab]['auc']:.3f} (shuffled {r[lab]['auc_shuf']:.3f}) top-decile excess {r[lab]['top']:+.3f} [lo {r[lab]['top_lo']:+.3f}] bottom-decile {r[lab]['bot']:+.3f} [lo {r[lab]['bot_lo']:+.3f}]" for lab in ('LR', 'LGBM')))
        for lab in ('LR', 'LGBM'):
            ok = all(r[lab]['auc'] > 0.55 for r in out) and all(r[lab]['top_lo'] > 0 for r in out)
            print(f"      {lab} bar (AUC > 0.55 and top-decile lower CI > 0 in all three folds): {'PASS' if ok else 'FAIL'}")


def main():
    panels = {p: build(p) for p in ('long', 'cross')}
    for p, E in panels.items():
        d1 = E[E.dev1]
        print(f"PANEL {p}: {E.symbol.nunique()} symbols, {len(E):,} symbol-weeks, {E.wk.nunique()} distinct weeks {E.wk.min().date()} -> {E.wk.max().date()}; development weeks (1w) {d1.wk.nunique()}, holdout rows {int(E.hold1.sum())}")
        print('  P(up 1w) by symbol on development: ' + ', '.join(f"{s} {g.up1.mean():.3f} ({g.wk.nunique()} wks)" for s, g in d1.groupby('symbol')) if p == 'long' else f"  P(up 1w) pooled {d1.up1.mean():.3f}, P(up 4w) {E[E.dev4].up4.mean():.3f}")
    A = {p: cells(E) for p, E in panels.items()}
    R = {p: cell_rows(panels[p], A[p], p) for p in panels}
    R = {p: judge(R[p], R['cross' if p == 'long' else 'long']) for p in panels}
    for p in panels:
        print_panel(R[p], f"=== {p.upper()} PANEL — {len(A[p])} cells x 2 horizons, Holm across {R[p].p.notna().sum()} judged tests ===")
        print('  verdicts: ' + ', '.join(f'{k} {v}' for k, v in R[p].verdict.value_counts().items()))
        for h in (1, 4):
            judged = set(R[p][(R[p].h == h) & (R[p].weeks >= MIN_W)].cell)
            V, pv, q95, per = shift_control(panels[p], A[p], h, judged)
            worst = sorted(per.items(), key=lambda kv: kv[1])[:3]
            print(f"  circular-shift control, {h}w: observed max |excess| {V:+.3f} vs shift 95th pct {q95:.3f}, p {pv:.3f}; cells below their own 5% shift band: {sum(v < 0.05 for v in per.values())}/{len(per)} (expected {0.05 * len(per):.1f}); most extreme {worst}")
            W, pw, top = wrc(panels[p], A[p], R[p], h)
            print(f"  White's Reality Check, {h}w: max claimed excess {W:+.3f} ('{top}'), p {pw:.3f}")
        model_arm(panels[p], p)
    AM = pd.concat([shift_table(panels[p], A[p], R[p], h, p) for p in panels for h in (1, 4)], ignore_index=True)
    AM.to_csv('flow_data/weekly_direction_amended.csv', index=False)
    ALL = pd.concat(R.values(), ignore_index=True); os.makedirs('flow_data', exist_ok=True); ALL.to_csv('flow_data/weekly_direction_cells.csv', index=False)
    sup = ALL[ALL.verdict == 'SUPPORTED']
    print(f"\n  SUPPORTED under the pre-declared base: {len(sup)}; under the amended shift-null base: {(AM.verdict == 'SUPPORTED').sum()}")
    if len(sup):
        print('\n  HOLDOUT (opened once, SUPPORTED cells only):')
        for _, r in sup.iterrows():
            E = panels[r.panel]; e = E[A[r.panel][r.cell][0].fillna(False) & E[f'hold{r.h}']]
            print(f"    {r.panel} {r.cell} {r.h}w: n {len(e)}, weeks {e.wk.nunique()}, P(up) {e[f'up{r.h}'].mean():.3f} vs holdout base {E[E[f'hold{r.h}']][f'up{r.h}'].mean():.3f}, mean ret {(r.claim or np.sign(r.ex)) * e[f'fwd{r.h}'].mean():+.2f}%")
    else:
        print('\n  holdout not opened: no SUPPORTED cell.')


if __name__ == '__main__':
    main()
