#!/usr/bin/env python3
"""
Single-rule holdout / forward test: weekly close > Hull MA 20, long/cash. Pre-declared in docs/research/weekly-hma20-holdout.md
(3808caa) BEFORE the holdout was scored. Re-run whenever the price files are extended; rule and criteria never change.

Run:  python3 weekly_hma20_holdout.py
"""
import glob, os
import numpy as np
import pandas as pd
from weekly_direction import LONG, KL, BOUNDARY
from trend_systems_holding import stats
from weekly_holding_systems import daily_positions, trades
from weekly_indicator_battery import daily_csv, daily_hourly, weekly_v, wma

FEE, N_SHIFT, MIN_SHIFT_D = 0.0855 / 100, 2000, 28


def hma_rule(w):
    c = w.close
    return pd.DataFrame({'HMA20': (c > wma(2 * wma(c, 10) - wma(c, 20), 4)).astype(float).to_numpy()}, index=w.last_day)


def score(sym, d, rng):
    w = weekly_v(d)
    w = w[w.last_day <= d.day.max()]
    P = daily_positions(d, hma_rule(w))
    r = np.log(d.close).diff().fillna(0).to_numpy(); days = d.day.to_numpy(); c = d.close.to_numpy()
    last_week_end = w.last_day.iloc[-1]
    m = (days >= BOUNDARY) & (days <= last_week_end + pd.Timedelta(days=1))
    if m.sum() < 120: return None
    pos = P['HMA20'].to_numpy()[m]; rd = r[m]
    net = pos * rd - np.abs(np.diff(pos, prepend=0)) * FEE
    e = pos.mean(); alpha = (net - e * rd).mean() * 365
    real = net.sum()
    offs = rng.integers(MIN_SHIFT_D, len(pos) - MIN_SHIFT_D, N_SHIFT)
    null = np.array([(np.roll(pos, k) * rd).sum() - np.abs(np.diff(np.roll(pos, k), prepend=0)).sum() * FEE for k in offs])
    pct = float((null < real).mean() + 0.5 * (null == real).mean())
    s, b = stats(net) if pos.any() else (0.0, 0.0, np.nan, 0.0), stats(rd)
    tr = trades(pos, rd, days[m], c[m])
    return dict(asset=sym, to=str(pd.Timestamp(days[m][-1]).date()), days=int(m.sum()), cagr=s[0], bh_cagr=b[0], dd=s[3], bh_dd=b[3],
                exposure=e, trades=len(tr), alpha=alpha, pct=pct, ret=np.expm1(net.sum()), bh_ret=np.expm1(rd.sum()), tr=tr)


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY close > HMA20, HOLDOUT from {BOUNDARY.date()}. long/cash, next daily close, fee {FEE*100:.4f}%/side')
    L = [score(s, daily_csv(p), rng) for s, p in LONG.items()]
    print(f"\n   {'asset':<6}{'to':>11}{'return':>9}{'B&H':>9}{'maxDD':>7}{'B&H DD':>8}{'expo':>6}{'trd':>4}{'alpha/yr':>10}{'rand%':>7}")
    for x in L:
        print(f"   {x['asset']:<6}{x['to']:>11}{x['ret']:>+9.1%}{x['bh_ret']:>+9.1%}{x['dd']:>7.0%}{x['bh_dd']:>8.0%}{x['exposure']:>6.0%}{x['trades']:>4d}{x['alpha']:>+10.1%}{x['pct']*100:>7.1f}")
    for x in L:
        print(f"   {x['asset']} trades: " + '; '.join(f"{str(t['entry'])[:10]} {t['px_in']:,.4g} -> {str(t['exit'])[:10]} {t['px_out']:,.4g} {t['ret']:+.1%}{'' if t['done'] else ' (open)'}" for t in x['tr']))
    pan = []
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        x = score(os.path.basename(f)[:-4].replace('USDT', ''), daily_hourly(f), rng)
        if x is not None: pan.append(x)
    P = pd.DataFrame(pan)
    print(f"\n== PANEL ({len(P)} coins, to {P.to.max()}): median return {P.ret.median():+.1%} vs B&H {P.bh_ret.median():+.1%}; "
          f"median timing alpha {P.alpha.median():+.1%}; coins alpha > 0 {(P.alpha > 0).mean():.0%}; "
          f"maxDD smaller than B&H on {(P.dd > P.bh_dd).mean():.0%}; median random pct {P.pct.median()*100:.1f}")
    for _, x in P.sort_values('alpha', ascending=False).iterrows():
        print(f"   {x.asset:<6}{x.ret:>+9.1%}{x.bh_ret:>+9.1%}{x.dd:>7.0%}{x.bh_dd:>8.0%}{x.exposure:>6.0%}{x.trades:>4d}{x.alpha:>+10.1%}{x.pct*100:>7.1f}")
    longpos = sum(x['alpha'] > 0 for x in L); btc = L[0]['alpha']
    if longpos >= 2 and P.alpha.median() > 0 and (P.alpha > 0).mean() >= 0.6: v = 'CONFIRMED'
    elif btc < 0 and P.alpha.median() < 0: v = 'FAILED'
    else: v = 'MIXED'
    print(f"\n== VERDICT (pre-declared): long assets alpha > 0: {longpos}/3; panel median alpha {P.alpha.median():+.1%}; panel share > 0 {(P.alpha > 0).mean():.0%}  -> {v}")


if __name__ == '__main__':
    main()
