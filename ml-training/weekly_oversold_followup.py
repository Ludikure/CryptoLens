#!/usr/bin/env python3
"""
Weekly RSI < 30 follow-up. Pre-declared in docs/research/weekly-oversold-followup.md (b1c9ebf) BEFORE this ran.
Arm X: oversold entries held to 10 cycle-keeping exits (parent machinery, parent verdict rule).
Arm D: $100/week saver - plain DCA vs saving cash and deploying it all on weekly oversold, start-year grid, shifted-deployment control.

Run:  python3 weekly_oversold_followup.py
"""
import glob, os
import numpy as np
import pandas as pd
import weekly_holding_systems as WH
from weekly_direction import LONG, KL, BOUNDARY, daily_from_csv, daily_from_hourly, weekly, rsi

WARM = 50          # entries only once the parent's warm-up window has started (A1: no carry-in positions, the parent's M3 defect)
N_SHIFT, MIN_SHIFT_W = 2000, 26


# ---------------------------------------------------------------- arm X
def exit_rule(entryE, kind, par):
    def f(w):
        c = w.close.to_numpy(float); r = rsi(w.close).to_numpy()
        sma = w.close.rolling(par if kind == 'sma' else 20).mean().to_numpy()
        s = np.zeros(len(c)); cur = 0.0; peak = armed = hi = 0; age = 0
        for i in range(len(c)):
            if cur == 1:
                age += 1; peak = max(peak, c[i])
                if kind == 'sma' and c[i] > sma[i]: armed = 1
                if kind == 'rsi' and r[i] > 80: hi = 1
                ex = ((kind == 'trail' and c[i] <= (1 - par) * peak) or (kind == 'sma' and armed and c[i] < sma[i])
                      or (kind == 'rsi' and hi and r[i] < par) or (kind == 'time' and age >= par))
                if ex: cur = 0.0
            elif i >= WARM and r[i] < entryE:
                cur, peak, armed, hi, age = 1.0, c[i], 0, 0, 0
            s[i] = cur
        return s
    return f


EXITS = [('trail', .30, 'trail 30%'), ('trail', .40, 'trail 40%'), ('trail', .50, 'trail 50%'),
         ('sma', 20, '<SMA20 armed'), ('sma', 40, '<SMA40 armed'), ('sma', 50, '<SMA50 armed'),
         ('rsi', 70, 'RSI>80 then <70'), ('rsi', 60, 'RSI>80 then <60'), ('time', 104, 'hold 104w'), ('time', 156, 'hold 156w')]


def x_rules(w):
    return pd.DataFrame({f'RSI<{E} {lab}': exit_rule(E, k, p)(w) for E in (30, 35) for k, p, lab in EXITS}, index=w.last_day)


# ---------------------------------------------------------------- arm D
def weekly_exec(d):
    """weekly bars with the RSI at the Sunday close and the execution price = next daily close."""
    w = weekly(d); w['rsi'] = rsi(w.close)
    px = d.set_index('day').close
    w['px'] = px.reindex(w.last_day + pd.Timedelta(days=1)).to_numpy()
    w = w[(w.last_day + pd.Timedelta(days=1)) < BOUNDARY].dropna(subset=['px']).reset_index(drop=True)
    return w, float(px[px.index < BOUNDARY].iloc[-1])


def terminal(dep, px, final, pile_share=1.0, fee=WH.FEE):
    """$100/week; pile_share of it saved and deployed in weeks with dep=True; the rest bought every week."""
    n = len(px); dca = (1 - pile_share) * 100
    units = (dca * (1 - fee) / px).sum()
    idx = np.flatnonzero(dep)
    cash = pile_share * 100 * n
    if len(idx):
        cum = pile_share * 100 * (idx + 1); piles = np.diff(np.concatenate([[0], cum]))
        units += (piles * (1 - fee) / px[idx]).sum(); cash -= cum[-1]
    return units * final + cash


def arm_d(sym, d, starts, rng, E_list=(30, 35, 40)):
    w, final = weekly_exec(d); rows = []
    for y in starts:
        W = w[w.last_day >= pd.Timestamp(f'{y}-01-01')]
        if len(W) < 52: continue
        px = W.px.to_numpy(); n = len(px)
        d0 = terminal(np.zeros(n, bool), px, final, 0.0)
        for E in E_list:
            dep = (W.rsi < E).to_numpy()
            for share, nm in ((1.0, f'D1 RSI<{E}'), (0.5, f'D2 half RSI<{E}')):
                if nm.startswith('D2') and E != 30: continue
                t = terminal(dep, px, final, share)
                if dep.any():
                    offs = rng.integers(MIN_SHIFT_W, max(n - MIN_SHIFT_W, MIN_SHIFT_W + 1), N_SHIFT)
                    null = np.array([terminal(np.roll(dep, k), px, final, share) for k in offs])
                    pct = (null < t).mean() + 0.5 * (null == t).mean()
                else: pct = np.nan
                idx = np.flatnonzero(dep); cost = np.nan
                if share == 1.0 and len(idx):
                    piles = np.diff(np.concatenate([[0], 100 * (idx + 1)])); cost = (piles.sum() / (piles / px[idx]).sum()) / (n / (1 / px).sum())
                rows.append(dict(asset=sym, cost_vs_dca=cost, start=y, rule=nm, weeks=n, deploy_weeks=int(dep.sum()), ratio=t / d0, pct=pct,
                                 contributed=100 * n, d0=d0, wealth=t, idle_cash=100 * share * (n - (np.flatnonzero(dep)[-1] + 1 if dep.any() else 0))))
    return pd.DataFrame(rows)


def main():
    rng = np.random.default_rng(0)
    print(f'WEEKLY OVERSOLD FOLLOW-UP. fee {WH.FEE*100:.4f}%/side, development < {BOUNDARY.date()}')
    # ---- arm X
    WH.weekly_rules = x_rules
    XL, TR = [], {}
    for sym, path in LONG.items():
        R, T, P, d = WH.run_asset(sym, daily_from_csv(path), rng, do_wrc=True); XL.append(R); TR[sym] = T
    pan = [WH.run_asset(os.path.basename(f)[:-4].replace('USDT', ''), daily_from_hourly(f), rng, do_wrc=False)[0] for f in sorted(glob.glob(f'{KL}/*.csv'))]
    PN = pd.concat(pan); X = pd.concat(XL)
    S = PN[(PN.trades + PN.open) > 0].groupby('rule').agg(coins=('asset', 'size'), above=('pct', lambda x: (x > 0.5).mean()), med_dsh=('d_sharpe', 'median'))
    for sym in LONG:
        R = X[X.asset == sym]
        print(f"\n== ARM X {sym} from {R['from'].iloc[0]}  B&H CAGR {R.bh_cagr.iloc[0]:+.1%} Sharpe {R.bh_sharpe.iloc[0]:.2f} maxDD {R.bh_dd.iloc[0]:.0%}  WRC p {R.wrc_p.iloc[0]:.3f}")
        print(f"   {'rule':<28}{'CAGR':>8}{'Sharpe':>7}{'dSh':>6}{'maxDD':>7}{'expo':>6}{'trd':>4}{'win':>5}{'rand%':>7}{'Holm':>6}")
        for _, x in R.sort_values('pct', ascending=False).iterrows():
            print(f"   {x.rule:<28}{x.cagr:>+8.1%}{x.sharpe:>7.2f}{x.d_sharpe:>+6.2f}{x.maxdd:>7.0%}{x.exposure:>6.0%}{x.trades:>3d}{'+' if x.open else ' '}{x.win:>5.0%}{x.pct*100:>7.1f}{x.p_holm:>6.2f}")
    print('\n== ARM X BTC trades (RSI<30 entries)')
    for _, _, lab in EXITS:
        nm = f'RSI<30 {lab}'; print(f'   {nm}')
        for t in TR['BTC'][nm]:
            print(f"     {str(t['entry'])[:10]} @ {t['px_in']:>9,.2f} -> {str(t['exit'])[:10]} @ {t['px_out']:>9,.2f} {t['days']:>5d}d {t['ret']:>+9.1%}{'' if t['done'] else '  (open at dev end)'}")
    print('\n== ARM X panel (2020 ->): share of coins above random median, median dSharpe')
    for nm, x in S.sort_values('above', ascending=False).iterrows():
        print(f"   {nm:<28} coins {x.coins:>2.0f} above {x.above:>5.0%} median dSharpe {x.med_dsh:>+5.2f}")
    print('\n== ARM X VERDICTS (parent rule)')
    B = X[X.asset == 'BTC'].set_index('rule')
    for nm, b in B.iterrows():
        rep = all(X[(X.asset == a) & (X.rule == nm)].pct.iloc[0] > 0.5 for a in ('ETH', 'XRP')) and nm in S.index and S.loc[nm, 'above'] >= 0.6
        if b.p_holm < 0.05 and b.d_sharpe >= 0.2 and b.trades >= WH.MIN_TRADES and rep and b.wrc_p < 0.05: v = 'SUPPORTED'
        elif b.pct < 0.5 or (b.d_sharpe < 0 and (nm not in S.index or S.loc[nm, 'above'] < 0.5)): v = 'NOT SUPPORTED'
        else: v = 'INCONCLUSIVE' + (f' (only {b.trades} trades)' if b.trades < WH.MIN_TRADES else '')
        print(f"   {nm:<28} rand {b.pct*100:5.1f}%  Holm {b.p_holm:.2f}  dSharpe {b.d_sharpe:+.2f}  trades {b.trades:>2d}  rep {'yes' if rep else 'no '} -> {v}")
    # ---- arm D
    D = [arm_d('BTC', daily_from_csv(LONG['BTC']), range(2013, 2024), rng),
         arm_d('ETH', daily_from_csv(LONG['ETH']), range(2017, 2024), rng),
         arm_d('XRP', daily_from_csv(LONG['XRP']), range(2017, 2024), rng)]
    for f in sorted(glob.glob(f'{KL}/*.csv')):
        # A2: panel coins tagged 'p:' so the panel's BTC/ETH/XRP rows do not merge into the long-panel tables
        D.append(arm_d('p:' + os.path.basename(f)[:-4].replace('USDT', ''), daily_from_hourly(f), [2021], rng, E_list=(30,)))
    D = pd.concat(D, ignore_index=True)
    print('\n== ARM D: $100/week, terminal wealth / plain DCA (D0), at the last development close; rand% = percentile vs shifted deployment weeks')
    for sym in ('BTC', 'ETH', 'XRP'):
        Z = D[D.asset == sym]
        print(f'\n   {sym}' + ''.join(f'{y:>9d}' for y in sorted(Z.start.unique())) + '   beats D0')
        for nm in Z.rule.unique():
            z = Z[Z.rule == nm].sort_values('start')
            print(f"   {nm:<15}" + ''.join(f'{v:>9.2f}' for v in z.ratio) + f"   {(z.ratio > 1).mean():>5.0%}")
            print(f"   {'  rand%':<15}" + ''.join(f'{v*100:>9.0f}' if v == v else f"{'-':>9}" for v in z.pct))
            print(f"   {'  deploy wks':<15}" + ''.join(f'{v:>9d}' for v in z.deploy_weeks))
        zc = Z[Z.rule == 'D1 RSI<30'].sort_values('start')
        print(f"   {'D1<30 cost/DCA':<15}" + ''.join(f'{v:>9.2f}' if v == v else f"{'-':>9}" for v in zc.cost_vs_dca) + '   (post-hoc descriptive: avg price paid per coin vs DCA)')
        print(f"   {'D1<30 idle %':<15}" + ''.join(f'{a/b:>9.0%}' for a, b in zip(zc.idle_cash, zc.contributed)))
        z0 = Z[Z.rule == Z.rule.iloc[0]].sort_values('start')
        print(f"   {'D0 wealth/paid':<15}" + ''.join(f'{a/b:>9.1f}' for a, b in zip(z0.d0, z0.contributed)))
    P = D[D.asset.str.startswith('p:') & (D.start == 2021)]
    for nm in P.rule.unique():
        z = P[P.rule == nm]
        print(f"\n   PANEL start 2021, {nm}: coins {len(z)}, beats D0 on {(z.ratio > 1).mean():.0%}, median ratio {z.ratio.median():.2f}, coins deploying {(z.deploy_weeks > 0).mean():.0%}, median rand% {z.pct.median()*100:.0f}")
    b = D[(D.asset == 'BTC') & (D.rule == 'D1 RSI<30')]
    share = (b.ratio > 1).mean(); medp = b.pct.median()
    e = D[(D.asset == 'ETH') & (D.rule == 'D1 RSI<30')].ratio.gt(1).mean(); xr = D[(D.asset == 'XRP') & (D.rule == 'D1 RSI<30')].ratio.gt(1).mean()
    pn = P[P.rule == 'D1 RSI<30'].ratio.gt(1).mean()
    v = ('SUPPORTED' if share >= .8 and medp >= .95 and e > .5 and xr > .5 and pn >= .6 else 'NOT SUPPORTED' if share < .5 else 'INCONCLUSIVE')
    print(f"\n== ARM D VERDICT D1 RSI<30: BTC beats D0 in {share:.0%} of start years, median rand% {medp*100:.0f}, ETH {e:.0%}, XRP {xr:.0%}, panel {pn:.0%} -> {v}")
    pd.concat([X, PN]).to_csv('flow_data/weekly_oversold_X.csv', index=False); D.to_csv('flow_data/weekly_oversold_D.csv', index=False)


if __name__ == '__main__':
    main()
