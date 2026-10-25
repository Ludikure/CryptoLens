#!/usr/bin/env python3
"""
Weekly trend rules out of domain: 132 long-history instruments (indices, stocks, funds, futures, FX both ways), rules fixed
from the crypto tests. Pre-declared in docs/research/weekly-trend-out-of-domain.md (5533f68) BEFORE this ran.

Run:  python3 weekly_trend_ood.py [fee_per_side_pct]      (default 0.05)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from weekly_direction import rsi, ema
from weekly_indicator_battery import wma

FEE = (float(sys.argv[1]) if len(sys.argv) > 1 else 0.05) / 100
D, WARM, N_SHIFT = 'flow_data/ext/longhist', 60, 2000
GROUPS = ['index', 'stock', 'fund', 'future', 'fx']
RULES = ['R1 close>HMA20', 'R2 close>SMA40', 'R3 close>EMA20', 'R4 RSI>50', 'R5 Coppock rising', 'R6 ROC13>0', 'R7 ROC52>0', 'R8 RSI<30 -> >70']


def load():
    out = []
    for f in sorted(glob.glob(f'{D}/*__*.csv')):
        g, s = os.path.basename(f)[:-4].split('__')
        d = pd.read_csv(f, parse_dates=['day']).drop_duplicates('day').sort_values('day').reset_index(drop=True)
        d = d[d.close > 0].reset_index(drop=True)
        out.append((g, s, d))
        if g == 'fx':
            inv = d.copy(); inv[['open', 'high', 'low', 'close']] = 1.0 / d[['open', 'high', 'low', 'close']].to_numpy()
            out.append((g, s + '_inv', inv))
    return out


def weekly(d):
    d = d.copy(); d['wk'] = d.day - pd.to_timedelta(d.day.dt.weekday, unit='D')
    w = d.groupby('wk').agg(close=('close', 'last'), n=('day', 'size'), last_day=('day', 'max')).reset_index()
    w = w[w.n >= 3].reset_index(drop=True)
    if len(w) and w.last_day.iloc[-1] == d.day.iloc[-1] and d.day.iloc[-1].weekday() < 4: w = w.iloc[:-1]
    return w


def hyst(entry, exit_):
    s = np.zeros(len(entry)); cur = 0.0
    for i in range(len(entry)):
        if cur == 0 and i >= WARM and entry[i]: cur = 1.0
        elif cur == 1 and exit_[i]: cur = 0.0
        s[i] = cur
    return s


def rules(w):
    c = w.close; f = lambda x: np.asarray(x, bool).astype(float)
    r = rsi(c); roc = lambda n: (c / c.shift(n) - 1) * 100
    cop = wma(roc(14) + roc(11), 10)
    with np.errstate(invalid='ignore'):
        S = {RULES[0]: f(c > wma(2 * wma(c, 10) - wma(c, 20), 4)), RULES[1]: f(c > c.rolling(40).mean()), RULES[2]: f(c > ema(c, 20)),
             RULES[3]: f(r > 50), RULES[4]: f(cop > cop.shift(1)), RULES[5]: f(c > c.shift(13)), RULES[6]: f(c > c.shift(52)),
             RULES[7]: hyst((r < 30).to_numpy(), (r > 70).to_numpy())}
    return pd.DataFrame(S, index=w.last_day)


def evaluate(g, s, d, rng):
    r = np.log(d.close).diff().fillna(0).to_numpy(); days = d.day.to_numpy()
    yrs = (d.day.iloc[-1] - d.day.iloc[0]).days / 365.25; ann = len(d) / yrs
    if r[1:].std() * np.sqrt(ann) < 0.02: return None, 'peg'
    w = weekly(d)
    if len(w) < WARM + 260: return None, 'short'
    W = rules(w)
    P = W.reindex(pd.DatetimeIndex(days)).ffill().fillna(0.0).shift(2).fillna(0.0)
    start = int(np.searchsorted(days, w.last_day.iloc[WARM].to_datetime64())) + 2
    rd = r[start:]; dd = pd.DatetimeIndex(days[start:]); n = len(rd)
    dec = (dd.year // 10) * 10
    cum = np.exp(np.cumsum(rd)); bh_dd = (cum / np.maximum.accumulate(cum) - 1).min()
    rows = []
    for name in RULES:
        pos = P[name].to_numpy()[start:]
        net = pos * rd - np.abs(np.diff(pos, prepend=0)) * FEE
        e = pos.mean(); x = net - e * rd
        cn = np.exp(np.cumsum(net)); mdd = (cn / np.maximum.accumulate(cn) - 1).min()
        real = net.sum(); mn = int(ann / 2)
        offs = rng.integers(mn, n - mn, N_SHIFT)
        null = np.array([(np.roll(pos, k) * rd).sum() - np.abs(np.diff(np.roll(pos, k), prepend=0)).sum() * FEE for k in offs])
        row = dict(group=g, sym=s, rule=name, start=str(dd[0].date()), years=n / ann, exposure=e, switches=int(np.abs(np.diff(pos)).sum() / 2),
                   cagr=np.exp(net.sum() * ann / n) - 1, bh_cagr=np.exp(rd.sum() * ann / n) - 1, maxdd=mdd, bh_dd=bh_dd,
                   alpha=x.mean() * ann, pct=float((null < real).mean() + 0.5 * (null == real).mean()))
        for dc in np.unique(dec):
            m = dec == dc
            if m.sum() >= 5 * ann: row[f'd{dc}'] = x[m].mean() * ann
        rows.append(row)
    return pd.DataFrame(rows), None


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY TREND RULES OUT OF DOMAIN. long/cash, weekly signal -> next close, fee {FEE*100:.3f}%/side, warm-up {WARM} weeks')
    R, skipped = [], []
    for g, s, d in load():
        X, why = evaluate(g, s, d, rng)
        if X is None: skipped.append(f'{s} ({why})')
        else: R.append(X)
    A = pd.concat(R)
    print(f'series evaluated {A.sym.nunique()}; skipped: {", ".join(skipped) or "none"}')
    print(A.groupby('group').agg(series=('sym', 'nunique'), med_years=('years', 'median'), first=('start', 'min')).to_string())
    for name in RULES:
        S = A[A.rule == name]
        print(f'\n== {name}')
        print(f"   {'group':<8}{'n':>4}{'med alpha':>10}{'alpha>0':>8}{'rand>50':>8}{'med CAGR':>9}{'med B&H':>8}{'med DD':>7}{'B&H DD':>7}{'expo':>6}{'sw/yr':>6}")
        for grp in GROUPS + ['ALL']:
            T = S if grp == 'ALL' else S[S.group == grp]
            print(f"   {grp:<8}{len(T):>4}{T.alpha.median():>+10.2%}{(T.alpha > 0).mean():>8.0%}{(T.pct > 0.5).mean():>8.0%}{T.cagr.median():>+9.1%}{T.bh_cagr.median():>+8.1%}"
                  f"{T.maxdd.median():>7.0%}{T.bh_dd.median():>7.0%}{T.exposure.median():>6.0%}{(T.switches / T.years).median():>6.1f}")
    dcols = sorted([c for c in A.columns if c.startswith('d1') or c.startswith('d2')])
    print('\n== S&P 500 (^GSPC) timing alpha by decade')
    G = A[A.sym == 'GSPC'].set_index('rule')
    print(f"   {'rule':<20}" + ''.join(f'{c[1:]:>8}' for c in dcols) + f"{'all':>8}{'rand%':>7}")
    for name in RULES:
        print(f"   {name:<20}" + ''.join(f"{G.loc[name, c]:>+8.1%}" if pd.notna(G.loc[name, c]) else '      --' for c in dcols) + f"{G.loc[name, 'alpha']:>+8.1%}{G.loc[name, 'pct']*100:>7.1f}")
    print('\n== all instruments: share with timing alpha > 0, by decade (n series)')
    for name in RULES:
        S = A[A.rule == name]
        print(f"   {name:<20}" + ''.join(f"{(S[c].dropna() > 0).mean():>6.0%}({S[c].notna().sum():>3})" if S[c].notna().sum() >= 5 else '        --  ' for c in dcols))
    print('\n== R1 minus R2 timing alpha, median per group (does the fast rule beat the slow one?)')
    Pv = A.pivot_table(index=['group', 'sym'], columns='rule', values='alpha')
    for grp in GROUPS:
        dlt = (Pv.loc[grp][RULES[0]] - Pv.loc[grp][RULES[1]])
        print(f"   {grp:<8} {dlt.median()*100:>+6.2f} pp   R1 ahead on {(dlt > 0).mean():.0%}")
    print('\n== VERDICTS (pre-declared)')
    for name in RULES[:2]:
        S = A[A.rule == name]
        gpos = sum(S[S.group == grp].alpha.median() > 0 for grp in GROUPS)
        above = (S.pct > 0.5).mean()
        spx = [G.loc[name, c] for c in dcols if pd.notna(G.loc[name, c])]
        spx_pos = sum(v > 0 for v in spx)
        if gpos >= 4 and above >= 0.6 and spx_pos >= 6: v = 'GENERALISES'
        elif (5 - gpos) >= 3 or above < 0.5: v = 'DOES NOT GENERALISE'
        else: v = 'PARTIAL'
        print(f"   {name:<18} groups with median alpha > 0: {gpos}/5   instruments above random median: {above:.0%}   S&P decades positive: {spx_pos}/{len(spx)}  -> {v}")
    tag = f'{FEE*100:.3f}'.replace('.', 'p')
    A.to_csv(f'flow_data/weekly_trend_ood_{tag}.csv', index=False)


if __name__ == '__main__':
    main()
