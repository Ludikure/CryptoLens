"""Clean-room core: data, indicators, simulator, pool, statistics."""
import sqlite3, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

DB = 'file:/Volumes/External/CryptoLens/marketscope-worker/marketscope.db?mode=ro'
ETF = set("SPY QQQ IWM XLE XLF XLK XLV GLD TLT DIA XLY XLP XLI XLU XLC HYG VXX".split())
DEV_END = pd.Timestamp('2025-12-28 23:59:59')
HOLD_START = pd.Timestamp('2025-12-29'); HOLD_END = pd.Timestamp('2026-06-11 23:59:59')
WIDE_START = pd.Timestamp('2019-01-02')
LONG_FIRST = pd.Timestamp('2009-05-26 23:59:59')
R1_EDGES = np.array([-np.inf, 0, .5, 1, 1.5, 2, 3, np.inf]); R6_EDGES = np.array([-np.inf, -2, 0, 2, 4, 6, np.inf])
COST = 0.0005
WARM = 30

def panels():
    c = sqlite3.connect(DB, uri=True)
    d = pd.read_sql("select symbol, min(timestamp) a from candles where interval='1d' group by symbol", c)
    d['a'] = pd.to_datetime(d.a, unit='ms')
    d = d[~d.symbol.str.endswith('USDT') & ~d.symbol.isin(ETF)]
    L = sorted(d.symbol[d.a <= LONG_FIRST]); W = sorted(d.symbol[(d.a > LONG_FIRST) & (d.a <= WIDE_START + pd.Timedelta(hours=23))])
    return L, W

def load(sym, end=DEV_END):
    c = sqlite3.connect(DB, uri=True)
    x = pd.read_sql("select timestamp,open,high,low,close from candles where interval='1d' and symbol=? and timestamp<=? order by timestamp",
                    c, params=(sym, int(end.value // 10**6)))
    x['date'] = pd.to_datetime(x.timestamp, unit='ms').dt.normalize()
    return x

def wilder_atr(h, l, c, n=14):
    tr = np.empty_like(c); tr[0] = h[0] - l[0]
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - c[:-1]), abs(l[1:] - c[:-1])))
    a = np.full_like(c, np.nan)
    if len(c) < n: return a
    a[n-1] = tr[:n].mean()
    for i in range(n, len(c)): a[i] = (a[i-1]*(n-1) + tr[i]) / n
    return a

def ema(c, n=20):
    e = np.full_like(c, np.nan); al = 2/(n+1)
    e[n-1] = c[:n].mean()
    for i in range(n, len(c)): e[i] = e[i-1] + al*(c[i]-e[i-1])
    return e

class Sym:
    def __init__(self, sym, panel, end=DEV_END):
        x = load(sym, end)
        self.sym, self.panel = sym, panel
        self.o, self.h, self.l, self.c = (x[k].to_numpy(float) for k in ('open','high','low','close'))
        self.date = x.date.to_numpy(); self.n = len(self.c)
        self.atr = wilder_atr(self.h, self.l, self.c)
        self.ema20 = ema(self.c, 20)
        c, a = self.c, self.atr
        self.r1 = np.full(self.n, np.nan); self.r6 = np.full(self.n, np.nan)
        self.r1[1:] = (c[1:] - c[:-1]) / a[1:]; self.r6[6:] = (c[6:] - c[:-6]) / a[6:]
        dt = pd.DatetimeIndex(self.date)
        self.hy = np.asarray(dt.year * 10 + np.where(dt.month <= 6, 1, 2))
        iso = dt.isocalendar(); self.week = (iso.year.to_numpy().astype(int) * 100 + iso.week.to_numpy().astype(int))
        start = WIDE_START if panel == 'wide' else pd.Timestamp('1900-01-01')
        self.sig_ok = (np.arange(self.n) >= WARM) & (a > 0) & np.asarray(dt >= start)

def simulate(S, idx, side, N):
    """Vectorised. idx: signal indices (int array), side +1/-1 scalar or array. Returns R (nan if not enough bars)."""
    idx = np.asarray(idx, int); side = np.broadcast_to(np.asarray(side, float), idx.shape)
    R = np.full(idx.shape, np.nan)
    ok = (idx + N <= S.n - 1) & (idx >= 0)
    if not ok.any(): return R
    t = idx[ok]; sd = side[ok]
    E = S.o[t+1]; risk = 2*S.atr[t]; stop = E - sd*risk; tgt = E + sd*3*risk
    w = t[:, None] + 1 + np.arange(N)[None, :]
    lo, hi, op = S.l[w], S.h[w], S.o[w]
    L = sd[:, None] > 0
    sh = np.where(L, lo <= stop[:, None], hi >= stop[:, None])
    th = np.where(L, hi >= tgt[:, None], lo <= tgt[:, None])
    fs = np.where(sh.any(1), sh.argmax(1), N); ft = np.where(th.any(1), th.argmax(1), N)
    ar = np.arange(len(t))
    opf = op[ar, np.minimum(fs, N-1)]
    stopfill = np.where(sd > 0, np.minimum(opf, stop), np.maximum(opf, stop))
    exitp = np.where((fs < N) & (fs <= ft), stopfill, np.where(ft < N, tgt, S.c[t+N]))
    R[ok] = sd*(exitp - E)/risk - COST*E/risk
    return R

def simulate_ref(S, t, side, N):
    if t + N > S.n - 1: return np.nan
    E = S.o[t+1]; risk = 2*S.atr[t]; stop = E - side*risk; tgt = E + side*3*risk
    for j in range(t+1, t+N+1):
        o, h, l = S.o[j], S.h[j], S.l[j]
        if side > 0:
            if l <= stop: return (min(o, stop) - E)/risk - COST*E/risk
            if h >= tgt: return (tgt - E)/risk - COST*E/risk
        else:
            if h >= stop: return -(max(o, stop) - E)/risk - COST*E/risk
            if l <= tgt: return -(tgt - E)/risk - COST*E/risk
    return side*(S.c[t+N] - E)/risk - COST*E/risk

def fwd(S, idx, H):
    idx = np.asarray(idx, int); f = np.full(idx.shape, np.nan); ok = idx + H <= S.n - 1
    f[ok] = S.c[idx[ok]+H]/S.c[idx[ok]] - 1; return f

def ultimate(S, idx, side, cap=250):
    """Ultimate high/low move from the signal close (closing basis, 20% reversal, cap sessions, truncated at data end)."""
    idx = np.asarray(idx, int); out = np.full(idx.shape, np.nan)
    pad = np.concatenate([S.c, np.full(cap, np.nan)])
    W = swv(pad, cap + 1)  # W[t] = c[t..t+cap]
    for sd in (1, -1):
        m = (np.broadcast_to(side, idx.shape) == sd) & (idx < S.n - 1)
        if not m.any(): continue
        t = idx[m]; win = W[t]  # col0 = signal close
        x = np.where(np.isnan(win), (-np.inf if sd > 0 else np.inf), win)
        run = np.maximum.accumulate(x, 1) if sd > 0 else np.minimum.accumulate(x, 1)
        rev = (win <= 0.8*run) if sd > 0 else (win >= 1.2*run)
        rev[:, 0] = False
        first = np.where(rev.any(1), rev.argmax(1), cap)
        ext = run[np.arange(len(t)), first]
        out[m] = ext/win[:, 0] - 1 if sd > 0 else 1 - ext/win[:, 0]
    return out

def mbin(r, side):
    return np.digitize(side*r, R1_EDGES[1:-1]), None

def build_pool(syms, holds=(5, 20), Hs=(1, 5, 10, 20), a1=True):
    rows = []
    for S in syms:
        t = np.nonzero(S.sig_ok)[0]
        f = {H: fwd(S, t, H) for H in Hs}
        for sd in (1, -1):
            d = dict(sym=S.sym, t=t, side=sd, hy=S.hy[t], week=S.week[t],
                     r1b=np.digitize(sd*S.r1[t], R1_EDGES[1:-1]), r6b=np.digitize(sd*S.r6[t], R6_EDGES[1:-1]))
            for N in holds: d[f'R{N}'] = simulate(S, t, sd, N)
            for H in Hs: d[f'c{H}'] = np.where(np.isnan(f[H]), np.nan, (np.sign(f[H]) == sd).astype(float))
            if a1: d['ult'] = ultimate(S, t, sd)
            rows.append(pd.DataFrame(d))
    return pd.concat(rows, ignore_index=True)

# ---------- statistics ----------
def week_arrays(weeks, vals):
    u, inv = np.unique(weeks, return_inverse=True)
    s = np.bincount(inv, weights=vals, minlength=len(u)); n = np.bincount(inv, minlength=len(u)).astype(float)
    return u, s, n

def boot_means(weeks, vals, B, seed):
    u, s, n = week_arrays(weeks, vals); W = len(u)
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for b0 in range(0, B, 500):
        k = min(500, B - b0); ix = rng.integers(0, W, (k, W))
        out[b0:b0+k] = s[ix].sum(1)/n[ix].sum(1)
    return out

def ci(weeks, vals, B=2000, seed=1):
    m = boot_means(weeks, vals, B, seed); return np.percentile(m, 2.5), np.percentile(m, 97.5)

def pval(weeks, vals, seeds=20, B=1000):
    return float(np.median([np.mean(boot_means(weeks, vals, B, 100+s) <= 0) for s in range(seeds)]))

def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r)*p[i]); adj[i] = min(1, run)
    return adj

def wrc(ev, cells, B=2000, seed=7):
    """ev: events df with cell, week, exR. White's RC: max cell mean exR, weeks resampled jointly."""
    e = ev[ev.cell.isin(cells)]
    weeks = np.unique(e.week); W = len(weeks); wi = {w: i for i, w in enumerate(weeks)}
    C = len(cells); S = np.zeros((C, W)); Nn = np.zeros((C, W))
    for ci_, cname in enumerate(cells):
        x = e[e.cell == cname]; ix = x.week.map(wi).to_numpy()
        np.add.at(S[ci_], ix, x.exR.to_numpy()); np.add.at(Nn[ci_], ix, 1)
    full = S.sum(1)/Nn.sum(1); obs = full.max()
    rng = np.random.default_rng(seed); mx = np.empty(B)
    for b in range(B):
        cnt = np.bincount(rng.integers(0, W, W), minlength=W).astype(float)
        with np.errstate(invalid='ignore', divide='ignore'):
            m = (S @ cnt)/(Nn @ cnt) - full
        mx[b] = np.nanmax(m)
    return float(np.mean(mx >= obs)), float(obs)
