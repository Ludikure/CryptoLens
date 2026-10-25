#!/usr/bin/env python3
"""
Weekly RSI buy-below-E / sell-above-X grid (42 cells) on the 152 long-history series, with a grid-level max-statistic
null, plus the same grid on crypto (descriptive). Pre-declared in docs/research/weekly-rsi-threshold-grid.md (75db3a5).

Run:  python3 weekly_rsi_grid.py
"""
import glob, os
import numpy as np
import pandas as pd
from weekly_direction import rsi, LONG, KL, BOUNDARY, daily_from_csv, daily_from_hourly, weekly as weekly_crypto
from weekly_trend_ood import load, weekly as weekly_ood, WARM, GROUPS

FEES = (0.0005, 0.0025)
ES, XS = (20, 25, 30, 35, 40, 45), (50, 55, 60, 65, 70, 75, 80)
CELLS = [(e, x) for e in ES for x in XS]
N_REP = 1000
U = np.random.default_rng(0).uniform(0.1, 0.9, N_REP)


def hyst(entry, exit_):
    s = np.zeros(len(entry)); cur = 0.0
    for i in range(len(entry)):
        if cur == 0 and i >= WARM and entry[i]: cur = 1.0
        elif cur == 1 and exit_[i]: cur = 0.0
        s[i] = cur
    return s


def trades(pos, r):
    out = []; n = len(pos); i = 0
    while i < n:
        if pos[i] == 1 and (i == 0 or pos[i - 1] == 0):
            j = i
            while j + 1 < n and pos[j + 1] == 1: j += 1
            out.append((np.expm1(r[i:j + 1].sum() - 2 * FEES[0]), j - i + 1, j == n - 1))
            i = j + 1
        else: i += 1
    return out


def evaluate(d, w, ann):
    """d: daily (day, close); w: weekly (last_day, close). Returns per-cell rows and the placebo alpha matrix."""
    r = np.log(d.close.to_numpy(float)); r = np.diff(r, prepend=r[0]); days = d.day.to_numpy()
    rs = rsi(w.close).to_numpy()
    start = int(np.searchsorted(days, w.last_day.iloc[WARM].to_datetime64())) + 2
    rd = r[start:]; n = len(rd); mn = int(ann / 2)
    R = np.fft.rfft(rd); ks = np.arange(mn, n - mn); kp = np.round(U * n).astype(int)
    rows, plac = [], np.zeros((len(CELLS), N_REP))
    for ci, (E, X) in enumerate(CELLS):
        with np.errstate(invalid='ignore'):
            Wp = pd.Series(hyst(rs < E, rs > X), index=w.last_day)
        pos = Wp.reindex(pd.DatetimeIndex(days)).ffill().fillna(0.0).shift(2).fillna(0.0).to_numpy()[start:]
        e = pos.mean(); sw = np.abs(np.diff(pos, prepend=0)).sum()
        c = np.fft.irfft(np.conj(np.fft.rfft(pos)) * R, n)          # c[k] = sum(roll(pos, k) * rd)
        base = lambda f: (c - sw * f - e * rd.sum()) / n * ann        # timing alpha of every shift
        a5, a25 = base(FEES[0]), base(FEES[1])
        null = a5[ks]
        tr = trades(pos, rd); done = [t for t in tr if not t[2]]; op = [t for t in tr if t[2]]
        rows.append(dict(E=E, X=X, alpha=a5[0], alpha25=a25[0], pct=float((null < a5[0]).mean() + 0.5 * (null == a5[0]).mean()),
                         exposure=e, entries=len(tr), done=len(done), wins=sum(t[0] > 0 for t in done),
                         weeks=np.median([t[1] for t in done]) / ann * 52 if done else np.nan,
                         open_ret=op[0][0] if op else np.nan, years=n / ann))
        plac[ci] = a5[kp % n]
    return rows, plac


def ood():
    rows, P, meta = [], [], []
    for g, s, d in load():
        yrs = (d.day.iloc[-1] - d.day.iloc[0]).days / 365.25; ann = len(d) / yrs
        if np.diff(np.log(d.close)).std() * np.sqrt(ann) < 0.02: continue
        w = weekly_ood(d)
        if len(w) < WARM + 260: continue
        rr, pl = evaluate(d, w, ann)
        for x in rr: x.update(group=g, sym=s)
        rows += rr; P.append(pl); meta.append(g)
    return pd.DataFrame(rows), np.array(P), np.array(meta)


def crypto():
    rows = []
    src = [(s, daily_from_csv(p), 'long') for s, p in LONG.items()]
    src += [(os.path.basename(f)[:-4].replace('USDT', ''), daily_from_hourly(f), 'panel') for f in sorted(glob.glob(f'{KL}/*.csv'))]
    for s, d, grp in src:
        d = d[d.day < BOUNDARY].reset_index(drop=True); w = weekly_crypto(d)
        if len(w) < WARM + 52: continue
        rr, _ = evaluate(d[['day', 'close']], w, 365.0)
        for x in rr: x.update(group=grp, sym=s)
        rows += rr
    return pd.DataFrame(rows)


def grid(A, val, fmt):
    T = A.pivot_table(index='E', columns='X', values=val, aggfunc='median' if fmt != 'share' else (lambda z: (z > 0.5).mean())).reindex(index=ES, columns=XS)
    print(f"   {'E \\ X':>6}" + ''.join(f'{x:>8}' for x in XS))
    for e in ES:
        print(f"   {'<' + str(e):>6}" + ''.join('      --' if pd.isna(T.loc[e, x]) else (f'{T.loc[e, x]:>+8.2%}' if fmt == 'pct' else f'{T.loc[e, x]:>8.0%}') for x in XS))


def main():
    A, P, meta = ood()
    print(f'WEEKLY RSI GRID. buy RSI<E, sell RSI>X, weekly signal -> next close, fee {FEES[0]*100:.2f}%/side, warm-up {WARM}w')
    print(f'series {A.sym.nunique()}  ' + '  '.join(f"{g} {A[A.group == g].sym.nunique()}" for g in GROUPS))
    print('\n== ALL SERIES: median timing alpha per year'); grid(A, 'alpha', 'pct')
    print('\n== ALL SERIES: share above their random-timing median'); grid(A, 'pct', 'share')
    for g in GROUPS:
        print(f'\n== {g}: median timing alpha'); grid(A[A.group == g], 'alpha', 'pct')
    print('\n== ALL SERIES at 0.25%/side: median timing alpha'); grid(A, 'alpha25', 'pct')
    # grid-level null for the max of the all-series median
    real = A.groupby(['E', 'X']).alpha.median().reindex(pd.MultiIndex.from_tuples(CELLS)).to_numpy()
    rep_max = np.median(P, axis=0).max(axis=0)          # P: series x cell x rep
    best = int(np.argmax(real)); gp = float((rep_max >= real[best]).mean())
    print(f'\n== GRID CONTROL: best cell RSI<{CELLS[best][0]} -> >{CELLS[best][1]}  median alpha {real[best]:+.2%}; '
          f'replicate max median {np.median(rep_max):+.2%} (95th {np.quantile(rep_max, 0.95):+.2%}); grid p {gp:.3f}')
    # trades
    print('\n== TRADES (all series pooled): completed, win rate, median weeks held; open-at-end trades and their median return')
    print(f"   {'cell':<14}{'entries':>8}{'done':>6}{'win':>6}{'weeks':>7}{'open':>6}{'open med':>9}{'open<0':>7}")
    for (E, X), T in A.groupby(['E', 'X']):
        o = T.open_ret.dropna()
        print(f"   {'<' + str(E) + ' -> >' + str(X):<14}{T.entries.sum():>8}{T.done.sum():>6}{T.wins.sum() / max(T.done.sum(), 1):>6.0%}"
              f"{T.weeks.median():>7.0f}{len(o):>6}{o.median() if len(o) else np.nan:>+9.0%}{(o < 0).mean() if len(o) else np.nan:>7.0%}")
    # verdicts
    print('\n== VERDICTS (pre-declared)')
    gpos = {c: sum(A[(A.group == g) & (A.E == c[0]) & (A.X == c[1])].alpha.median() > 0 for g in GROUPS) for c in CELLS}
    for ci, c in enumerate(CELLS):
        T = A[(A.E == c[0]) & (A.X == c[1])]
        above = (T.pct > 0.5).mean()
        ns = sum(T[T.group == g].alpha.median() > 0 for g in GROUPS if g != 'stock')
        g25 = sum(T[T.group == g].alpha25.median() > 0 for g in GROUPS)
        nb = [(c[0] + de, c[1] + dx) for de, dx in ((-5, 0), (5, 0), (0, -5), (0, 5)) if (c[0] + de, c[1] + dx) in gpos]
        plat = sum(gpos[b] >= 4 for b in nb) >= len(nb) / 2
        ok = [gpos[c] >= 4, above >= 0.6, ci == best and gp < 0.05, ns >= 3, g25 >= 3, plat]
        v = 'WORKS OUT OF DOMAIN' if all(ok) else 'NOT SUPPORTED' if (5 - gpos[c]) >= 3 or above < 0.5 else 'INCONCLUSIVE'
        print(f"   RSI<{c[0]} -> >{c[1]:<3} groups+ {gpos[c]}/5  above {above:>4.0%}  ex-stock {ns}/4  @0.25% {g25}/5  plateau {'y' if plat else 'n'}  -> {v}")
    A.to_csv('flow_data/weekly_rsi_grid_ood.csv', index=False)
    C = crypto(); C.to_csv('flow_data/weekly_rsi_grid_crypto.csv', index=False)
    print('\n== CRYPTO (descriptive, development window < 2025-12-29)')
    for s in ('BTC', 'ETH', 'XRP'):
        T = C[(C.group == 'long') & (C.sym == s)]
        print(f'\n   {s}: timing alpha per year / random percentile / entries')
        print(f"   {'E \\ X':>6}" + ''.join(f'{x:>17}' for x in XS))
        for e in ES:
            print(f"   {'<' + str(e):>6}" + ''.join(f"{t.alpha:>+7.1%} {t.pct*100:>4.0f} {t.entries:>3d}" for _, t in T[T.E == e].sort_values('X').iterrows()))
    print('\n   24-COIN PANEL: median timing alpha (coins with an entry)')
    grid(C[(C.group == 'panel') & (C.entries > 0)], 'alpha', 'pct')


if __name__ == '__main__':
    main()
