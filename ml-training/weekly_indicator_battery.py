#!/usr/bin/env python3
"""
Weekly indicator battery as long/cash holding systems: momentum, channels, Supertrend, Ichimoku, SAR, DMI, Aroon, HMA/KAMA,
TRIX, Coppock, KST, Heikin-Ashi, band breakouts, OBV/VWMA, volatility targeting (arm A), oscillator mean reversion (arm B),
BTC valuation rules (arm C). Judged on exposure-matched timing alpha, circular-shift random timing, halving-cycle windows
and the falling 24-coin panel. Pre-declared in docs/research/weekly-indicator-holding-battery.md (e182d3a) BEFORE this ran.

Run:  python3 weekly_indicator_battery.py [fee_per_side_pct]      (default 0.0855)
"""
import glob, os, sys
import numpy as np
import pandas as pd
from weekly_direction import LONG, KL, CH, BOUNDARY, rsi, ema
from trend_systems_holding import wrc, stats
from weekly_holding_systems import daily_positions, trades, holm

FEE = (float(sys.argv[1]) if len(sys.argv) > 1 else 0.0855) / 100
N_SHIFT, MIN_SHIFT_D, MIN_TRADES, WARM = 2000, 182, 5, 80
CYCLES = [pd.Timestamp(x) for x in ('2016-07-09', '2020-05-11', '2024-04-20')]
REF = 'REF close>SMA40'
FRACTIONAL = ('A15 vol target 60%', 'A15 vol target x close>SMA40')


# ---------------------------------------------------------------- bars (with volume)
def daily_csv(path):
    d = pd.read_csv(path); d['day'] = pd.to_datetime(d.ts, unit='s').dt.normalize()
    return d.drop_duplicates('day').sort_values('day')[['day', 'open', 'high', 'low', 'close', 'volume']].reset_index(drop=True)


def daily_hourly(path):
    p = pd.read_csv(path).sort_values('ts').drop_duplicates('ts')
    g = p.groupby(p.ts // 86400).agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), volume=('volume', 'sum'), n=('ts', 'size'))
    g = g[g.n >= 20].reset_index(); g['day'] = pd.to_datetime(g.ts * 86400, unit='s')
    return g[['day', 'open', 'high', 'low', 'close', 'volume']].reset_index(drop=True)


def weekly_v(d):
    d = d.copy(); d['wk'] = d.day - pd.to_timedelta(d.day.dt.weekday, unit='D')
    w = d.groupby('wk').agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), volume=('volume', 'sum'),
                            n=('day', 'size'), last_day=('day', 'max')).reset_index()
    return w[w.n == 7].drop(columns='n').reset_index(drop=True)


# ---------------------------------------------------------------- indicators
def hyst(entry, exit_):
    entry = np.asarray(entry, bool); exit_ = np.asarray(exit_, bool)
    s = np.zeros(len(entry)); cur = 0.0
    for i in range(len(entry)):
        if cur == 0 and i >= WARM and entry[i]: cur = 1.0
        elif cur == 1 and exit_[i]: cur = 0.0
        s[i] = cur
    return s


def watr(h, l, c, n):
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def wma(x, n):
    wts = np.arange(1, n + 1, dtype=float)
    return x.rolling(n).apply(lambda a: (a * wts).sum() / wts.sum(), raw=True)


def supertrend(h, l, c, n, m):
    a = watr(h, l, c, n).to_numpy(); H, L, C = h.to_numpy(), l.to_numpy(), c.to_numpy()
    hl2 = (H + L) / 2; ub, lb = hl2 + m * a, hl2 - m * a
    fu, fl = ub.copy(), lb.copy(); up = np.zeros(len(C), bool); st = False
    for i in range(1, len(C)):
        if np.isnan(a[i]) or np.isnan(a[i - 1]): continue
        fu[i] = ub[i] if (ub[i] < fu[i - 1] or C[i - 1] > fu[i - 1]) else fu[i - 1]
        fl[i] = lb[i] if (lb[i] > fl[i - 1] or C[i - 1] < fl[i - 1]) else fl[i - 1]
        if not st and C[i] > fu[i - 1]: st = True
        elif st and C[i] < fl[i - 1]: st = False
        up[i] = st
    return up


def psar(h, l, af0=0.02, afmax=0.2):
    H, L = h.to_numpy(), l.to_numpy(); n = len(H); up = np.zeros(n, bool)
    tr, af, ep, s = True, af0, H[0], L[0]
    for i in range(1, n):
        s = s + af * (ep - s)
        if tr:
            s = min(s, L[i - 1], L[i - 2] if i > 1 else L[i - 1])
            if L[i] < s: tr, s, ep, af = False, ep, L[i], af0
            elif H[i] > ep: ep, af = H[i], min(af + af0, afmax)
        else:
            s = max(s, H[i - 1], H[i - 2] if i > 1 else H[i - 1])
            if H[i] > s: tr, s, ep, af = True, ep, H[i], af0
            elif L[i] < ep: ep, af = L[i], min(af + af0, afmax)
        up[i] = tr
    return up


def dmi(h, l, c, n=14):
    up, dn = h.diff(), -l.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=h.index); ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=h.index)
    a = watr(h, l, c, n)
    pdi = 100 * pdm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / a; ndi = 100 * ndm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / a
    adx = (100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return pdi, ndi, adx


def kama(c, n=10, fast=2, slow=30):
    C = c.to_numpy(float); k = np.full(len(C), np.nan)
    fs, ss = 2 / (fast + 1), 2 / (slow + 1)
    for i in range(n, len(C)):
        vol = np.abs(np.diff(C[i - n:i + 1])).sum(); er = abs(C[i] - C[i - n]) / vol if vol > 0 else 0
        sc = (er * (fs - ss) + ss) ** 2
        k[i] = C[i] if np.isnan(k[i - 1]) else k[i - 1] + sc * (C[i] - k[i - 1])
    return k


def b(x): return np.asarray(x, dtype=bool).astype(float)


def rules_ab(w, d):
    o, h, l, c, v = w.open, w.high, w.low, w.close, w.volume
    S = {}
    sma40 = c.rolling(40).mean()
    S[REF] = b(c > sma40)
    for n in (13, 26, 52): S[f'A1 ROC{n}>0'] = b(c > c.shift(n))
    for n, m in ((20, 10), (52, 26)):
        S[f'A2 Donchian {n}/{m}'] = hyst(c > h.rolling(n).max().shift(1), c < l.rolling(m).min().shift(1))
    for m in (3, 2): S[f'A3 Supertrend 10x{m}'] = b(supertrend(h, l, c, 10, m))
    ten = (h.rolling(9).max() + l.rolling(9).min()) / 2; kij = (h.rolling(26).max() + l.rolling(26).min()) / 2
    sa = ((ten + kij) / 2).shift(26); sb = ((h.rolling(52).max() + l.rolling(52).min()) / 2).shift(26)
    S['A4 Ichimoku above cloud'] = b(c > np.maximum(sa, sb)); S['A4 Ichimoku Tenkan>Kijun'] = b(ten > kij)
    S['A5 Parabolic SAR'] = b(psar(h, l))
    pdi, ndi, adx = dmi(h, l, c); S['A6 +DI>-DI'] = b(pdi > ndi); S['A6 +DI>-DI & ADX>20'] = b((pdi > ndi) & (adx > 20))
    hi_age = h.rolling(26).apply(lambda a: 25 - np.argmax(a), raw=True); lo_age = l.rolling(26).apply(lambda a: 25 - np.argmin(a), raw=True)
    S['A7 Aroon25 up>down'] = b(lo_age > hi_age)
    hma = wma(2 * wma(c, 10) - wma(c, 20), 4); S['A8 close>HMA20'] = b(c > hma)
    S['A8 close>KAMA'] = b(c.to_numpy() > kama(c))
    e3 = ema(ema(ema(c, 15), 15), 15); S['A9 TRIX15>0'] = b(e3 > e3.shift(1))
    roc = lambda n: (c / c.shift(n) - 1) * 100
    cop = wma(roc(14) + roc(11), 10); S['A10 Coppock>0'] = b(cop > 0); S['A10 Coppock rising'] = b(cop > cop.shift(1))
    kst = roc(10).rolling(10).mean() + 2 * roc(15).rolling(10).mean() + 3 * roc(20).rolling(10).mean() + 4 * roc(30).rolling(15).mean()
    S['A11 KST>signal'] = b(kst > kst.rolling(9).mean())
    hc = ((o + h + l + c) / 4).to_numpy(); ho = np.empty(len(hc)); ho[0] = (o.iloc[0] + c.iloc[0]) / 2
    for i in range(1, len(hc)): ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    S['A12 Heikin-Ashi green'] = b(hc > ho)
    mid = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=0)
    S['A13 Bollinger breakout'] = hyst(c > mid + 2 * sd, c < mid)
    km = ema(c, 20); S['A13 Keltner breakout'] = hyst(c > km + 2 * watr(h, l, c, 10), c < km)
    obv = (np.sign(c.diff()).fillna(0) * v).cumsum(); S['A14 OBV>SMA20'] = b(obv > obv.rolling(20).mean())
    S['A14 close>VWMA20'] = b(c > (c * v).rolling(20).sum() / v.rolling(20).sum())
    dv = np.log(d.set_index('day').close).diff().rolling(84).std() * np.sqrt(365)
    vol = dv.reindex(w.last_day).to_numpy()
    vt = np.where(np.isnan(vol), 0.0, np.minimum(1.0, 0.6 / vol))
    S['A15 vol target 60%'] = vt; S['A15 vol target x close>SMA40'] = vt * b(c > sma40)
    # arm B
    K = 100 * (c - l.rolling(14).min()) / (h.rolling(14).max() - l.rolling(14).min())
    S['B Stoch<20 -> >80'] = hyst(K < 20, K > 80)
    tp = (h + l + c) / 3; md = tp.rolling(20).apply(lambda a: np.abs(a - a.mean()).mean(), raw=True)
    cci = (tp - tp.rolling(20).mean()) / (0.015 * md); S['B CCI<-100 -> >100'] = hyst(cci < -100, cci > 100)
    pb = (c - (mid - 2 * sd)) / (4 * sd); S['B %B<0 -> >1'] = hyst(pb < 0, pb > 1)
    r = rsi(c); sr = (r - r.rolling(14).min()) / (r.rolling(14).max() - r.rolling(14).min())
    S['B StochRSI<0.2 -> >0.8'] = hyst(sr < 0.2, sr > 0.8)
    return pd.DataFrame(S, index=w.last_day)


def rules_c(w, d):
    c = w.close; dc = d.set_index('day').close
    mayer = (dc / dc.rolling(200).mean()).reindex(w.last_day).to_numpy()
    own = pd.read_csv(f'{CH}/own_btc_daily.csv', parse_dates=['time']).set_index('time').CapMVRVCur
    mv = own.reindex(w.last_day).to_numpy()
    s200 = c.rolling(200).mean().to_numpy(); C = c.to_numpy()
    S = {'C Mayer<1 -> >2.4': hyst(mayer < 1, mayer > 2.4), 'C Mayer<0.8 -> >2.4': hyst(mayer < 0.8, mayer > 2.4),
         'C MVRV<1 -> >3.5': hyst(mv < 1, mv > 3.5), 'C MVRV<1.5 -> >3': hyst(mv < 1.5, mv > 3),
         'C <=1.1x 200wSMA -> Mayer>2.4': hyst(C <= 1.1 * s200, mayer > 2.4)}
    with np.errstate(invalid='ignore'):
        return pd.DataFrame(S, index=w.last_day)


# ---------------------------------------------------------------- evaluation
def run_asset(sym, d, rng, rules_fn, full, family_excl=(REF,)):
    w = weekly_v(d)
    with np.errstate(invalid='ignore', divide='ignore'):
        W = rules_fn(w, d)
    P = daily_positions(d, W)
    r = np.log(d.close).diff().fillna(0).to_numpy(); days = d.day.to_numpy(); c = d.close.to_numpy()
    start = int(np.searchsorted(days, w.last_day.iloc[WARM] + pd.Timedelta(days=2)))
    dev = (days < BOUNDARY); dev[:start] = False
    if dev.sum() < 365: return None, None       # A1: a panel coin with under a year after the warm-up (NEAR: 102 complete weeks) is skipped
    rd = r[dev]; dd_ = days[dev]; cd = c[dev]; bh = stats(rd)
    win = np.searchsorted(CYCLES, pd.DatetimeIndex(dd_), side='right')
    rows, X, T = [], {}, {}
    for name in W.columns:
        pos = P[name].to_numpy()[dev]
        net = pos * rd - np.abs(np.diff(pos, prepend=0)) * FEE
        e = pos.mean(); x = net - e * rd
        cagr, vol, sh, mdd = stats(net) if pos.any() else (0.0, 0.0, np.nan, 0.0)
        real = net.sum()
        offs = rng.integers(MIN_SHIFT_D, len(pos) - MIN_SHIFT_D, N_SHIFT)
        null = np.array([(np.roll(pos, k) * rd).sum() - np.abs(np.diff(np.roll(pos, k), prepend=0)).sum() * FEE for k in offs])
        pct = float((null < real).mean() + 0.5 * (null == real).mean())
        tr = trades((pos > 0).astype(float), rd, dd_, cd); done = [t for t in tr if t['done']]
        row = dict(asset=sym, rule=name, cagr=cagr, sharpe=sh, maxdd=mdd, exposure=e, trades=len(done), open=len(tr) - len(done),
                   alpha=x.mean() * 365, pct=pct, p=1 - pct)
        for wi in range(4):
            m = win == wi; row[f'a_w{wi}'] = x[m].mean() * 365 if m.sum() > 60 else np.nan
        rows.append(row); X[name] = x; T[name] = tr
    R = pd.DataFrame(rows); fam = ~R.rule.isin(family_excl)
    R['p_holm'] = np.nan; R.loc[fam, 'p_holm'] = holm(R.loc[fam, 'p'].to_numpy())
    R['bh_cagr'], R['bh_sharpe'], R['bh_dd'] = bh[0], bh[2], bh[3]
    R['wrc_p'] = wrc(np.array([X[n] for n in R.rule[fam]]).T)[1] if full else np.nan
    R['from'] = str(pd.Timestamp(dd_[0]).date())
    return R, T


def table(R, title):
    print(f"\n== {title}  from {R['from'].iloc[0]}  B&H CAGR {R.bh_cagr.iloc[0]:+.1%}  Sharpe {R.bh_sharpe.iloc[0]:.2f}  maxDD {R.bh_dd.iloc[0]:.0%}   WRC p (timing alpha) {R.wrc_p.iloc[0]:.3f}")
    print(f"   {'rule':<34}{'CAGR':>8}{'Sharpe':>7}{'maxDD':>7}{'expo':>6}{'trd':>4}{'alpha/yr':>9}{'rand%':>7}{'Holm':>6}  cycle windows (alpha/yr)")
    for _, x in R.sort_values('alpha', ascending=False).iterrows():
        cw = ' '.join(f"{x[f'a_w{i}']:>+6.0%}" if pd.notna(x[f'a_w{i}']) else '    --' for i in range(4))
        hl = f"{x.p_holm:>6.2f}" if pd.notna(x.p_holm) else '   ref'
        print(f"   {x.rule:<34}{x.cagr:>+8.1%}{x.sharpe:>7.2f}{x.maxdd:>7.0%}{x.exposure:>6.0%}{x.trades:>3d}{'+' if x.open else ' '}{x.alpha:>+9.1%}{x.pct*100:>7.1f}{hl}  {cw}")


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY INDICATOR BATTERY. long/cash, weekly signal -> next daily close, fee {FEE*100:.4f}%/side, warm-up {WARM} weeks, development < {BOUNDARY.date()}')
    print('timing alpha = annualised mean of (net - exposure x coin return)')
    out, TR = [], {}
    for sym, path in LONG.items():
        d = daily_csv(path); R, T = run_asset(sym, d, rng, rules_ab, True); out.append(R); TR[sym] = T
        table(R, f'{sym} arms A+B')
    L = pd.concat(out)
    dB = daily_csv(LONG['BTC']); RC, TC = run_asset('BTC', dB, rng, rules_c, True, family_excl=())
    table(RC, 'BTC arm C (valuation; ceiling INCONCLUSIVE)')
    print('   trades:')
    for nm, tr in TC.items():
        print(f'     {nm}: ' + '; '.join(f"{str(t['entry'])[:10]} {t['px_in']:,.0f} -> {str(t['exit'])[:10]} {t['px_out']:,.0f} {t['ret']:+.0%}{'' if t['done'] else ' (open)'}" for t in tr))
    pan = []
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        sym = os.path.basename(f)[:-4].replace('USDT', '')
        R, _ = run_asset('p:' + sym, daily_hourly(f), rng, rules_ab, False)
        if R is None: print(f'   (skipped {sym}: under a year of data after the warm-up)'); continue
        pan.append(R)
    PN = pd.concat(pan); bhp = PN.groupby('asset').bh_cagr.first()
    print(f"\n== 24-COIN PANEL from {PN['from'].min()} (per-coin starts after the warm-up): B&H median CAGR {bhp.median():+.1%}, B&H < 0 on {(bhp < 0).sum()} of {len(bhp)}")
    act = PN[(PN.exposure > 0)]
    S = act.groupby('rule').agg(coins=('asset', 'size'), alpha_pos=('alpha', lambda v: (v > 0).mean()), med_alpha=('alpha', 'median'),
                                med_cagr=('cagr', 'median'), pos_cagr=('cagr', lambda v: (v > 0).mean()), above=('pct', lambda v: (v > 0.5).mean()))
    print(f"   {'rule':<34}{'coins':>6}{'alpha>0':>8}{'med alpha':>10}{'med CAGR':>9}{'CAGR>0':>7}{'rand>50':>8}")
    for nm, x in S.sort_values('med_alpha', ascending=False).iterrows():
        print(f"   {nm:<34}{x.coins:>6.0f}{x.alpha_pos:>8.0%}{x.med_alpha:>+10.1%}{x.med_cagr:>+9.1%}{x.pos_cagr:>7.0%}{x.above:>8.0%}")
    B = L[L.asset == 'BTC'].set_index('rule')
    print(f"\n== BEATS THE SIMPLE MA? (timing alpha above {REF} on BTC AND in the panel median)  ref BTC {B.loc[REF,'alpha']:+.1%}, panel {S.loc[REF,'med_alpha']:+.1%}")
    for nm in B.index:
        if nm == REF: continue
        db = B.loc[nm, 'alpha'] - B.loc[REF, 'alpha']; dp = (S.loc[nm, 'med_alpha'] - S.loc[REF, 'med_alpha']) if nm in S.index else np.nan
        print(f"   {nm:<34} BTC {db*100:>+6.1f} pp   panel {dp*100:>+6.1f} pp{'   BEATS' if db > 0 and dp > 0 else ''}")
    print('\n== VERDICTS (pre-declared rule; arms A+B family of 30)')
    for nm, x in B.iterrows():
        if nm == REF: continue
        cyc = sum(1 for i in range(4) if x[f'a_w{i}'] > 0)
        rep = all(L[(L.asset == a) & (L.rule == nm)].pct.iloc[0] > 0.5 for a in ('ETH', 'XRP')) and nm in S.index and S.loc[nm, 'alpha_pos'] >= 0.6
        tok = x.trades >= MIN_TRADES or nm in FRACTIONAL
        if x.p_holm < 0.05 and x.alpha > 0 and x.wrc_p < 0.05 and tok and cyc >= 3 and rep: v = 'SUPPORTED (holdout to open)'
        elif x.pct < 0.5 or (x.alpha < 0 and (nm not in S.index or S.loc[nm, 'med_alpha'] <= 0)): v = 'NOT SUPPORTED'
        else: v = 'INCONCLUSIVE'
        print(f"   {nm:<34} rand {x.pct*100:5.1f}%  Holm {x.p_holm:.2f}  alpha {x.alpha:+6.1%}  WRC {x.wrc_p:.2f}  trades {x.trades:>2d}  cycles+ {cyc}/4  ETH/XRP/panel {'yes' if rep else 'no '}  -> {v}")
    for nm, x in RC.set_index('rule').iterrows():
        print(f"   {nm:<34} rand {x.pct*100:5.1f}%  Holm {x.p_holm:.2f}  alpha {x.alpha:+6.1%}  WRC {x.wrc_p:.2f}  trades {x.trades:>2d}  -> {'NOT SUPPORTED' if x.pct < 0.5 or x.alpha < 0 else 'INCONCLUSIVE (one asset, by construction)'}")
    tag = f'{FEE*100:.4f}'.replace('.', 'p')
    pd.concat([L, RC, PN]).to_csv(f'flow_data/weekly_battery_{tag}.csv', index=False)


if __name__ == '__main__':
    main()
