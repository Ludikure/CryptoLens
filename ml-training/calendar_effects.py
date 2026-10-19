#!/usr/bin/env python3
"""G7 - calendar effects with real n: Deribit and CME expiry days, the 24h before expiry ("max pain pin"), turn of month,
NYSE holidays. Pre-declared in docs/research/canon-remainder.md (ba10911). Self-contained (hourly -> daily, midnight UTC)."""
import os, calendar
import numpy as np
import pandas as pd
from rally_precursors import wk_boot_mean, wk_boot_diff

PATH = 'vision_backfill/klines_long'
BOUNDARY = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp())
NYSE_HOL = """2020-01-01 2020-01-20 2020-02-17 2020-04-10 2020-05-25 2020-07-03 2020-09-07 2020-11-26 2020-12-25
2021-01-01 2021-01-18 2021-02-15 2021-04-02 2021-05-31 2021-07-05 2021-09-06 2021-11-25 2021-12-24
2022-01-17 2022-02-21 2022-04-15 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-03-29 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28 2024-12-25
2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-11-27 2025-12-25""".split()


def hourly(sym):
    p = pd.read_csv(f'{PATH}/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True); return p


def last_friday(y, m):
    d = calendar.monthrange(y, m)[1]
    for day in range(d, d - 7, -1):
        if dt_wd(y, m, day) == 4: return pd.Timestamp(y, m, day, tz='UTC')


def dt_wd(y, m, d): return pd.Timestamp(y, m, d).weekday()


def ci_mean(x, w):
    b = wk_boot_mean(np.asarray(x, float), np.asarray(w)); return (np.nan, np.nan) if b is None else tuple(np.percentile(b, [2.5, 97.5]))


def ratio_ci(xa, wa, xb, wb, B=5000, seed=0):
    """CI on mean(a)/mean(b) with clusters resampled jointly (both arms share the month/week keys)."""
    keys = np.array(sorted(set(wa) | set(wb)))
    def sums(x, w):
        g = pd.DataFrame({'x': x, 'w': w}).groupby('w')['x'].agg(['sum', 'size']).reindex(keys).fillna(0.0); return g['sum'].to_numpy(), g['size'].to_numpy()
    sa, na = sums(xa, wa); sb, nb = sums(xb, wb); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(B, len(keys)))
    ra = sa[idx].sum(1) / np.maximum(na[idx].sum(1), 1); rb = sb[idx].sum(1) / np.maximum(nb[idx].sum(1), 1)
    r = ra / np.where(rb == 0, np.nan, rb); return tuple(np.nanpercentile(r, [2.5, 97.5]))


def event_table(name, ev_days, rows, ctrl_days):
    """rows: daily frame with columns ret, absret, date, weekday, month. Event vs control (same weekday) with month clusters."""
    e = rows[rows.date.isin(ev_days)]; c = rows[rows.date.isin(ctrl_days)]
    if len(e) < 10: print(f"  {name:<34} n {len(e):>4}  (too few)"); return None
    rat = e.absret.mean() / c.absret.mean(); rlo, rhi = ratio_ci(e.absret, e.month, c.absret, c.month)
    pup = (e.ret > 0).mean(); plo, phi = ci_mean((e.ret > 0).astype(float), e.month); base = (c.ret > 0).mean()
    mlo, mhi = ci_mean(e.ret, e.month)
    size_v = 'SIZE' if (rlo > 1.2 or rhi < 0.8) else ''
    dir_v = 'DIRECTION' if (plo > 0.55 or phi < 0.45) else ''
    print(f"  {name:<34} n {len(e):>4} ({e.month.nunique():>3} mo)  |ret| {e.absret.mean():.2f}% vs {c.absret.mean():.2f}% ratio {rat:.2f} [{rlo:.2f}, {rhi:.2f}]  "
          f"P(up) {pup:.3f} [{plo:.3f}, {phi:.3f}] base {base:.3f}  mean ret {e.ret.mean():+.2f}% [{mlo:+.2f}, {mhi:+.2f}]  {size_v} {dir_v}")
    return dict(name=name, n=len(e), ratio=rat, rlo=rlo, rhi=rhi, pup=pup, plo=plo, phi=phi, mean=e.ret.mean())


def main():
    print('G7 - CALENDAR EFFECTS. development < 2025-12-29; event days vs the same weekday on other weeks; clusters = months')
    syms = sorted(f[:-4] for f in os.listdir(PATH) if f.endswith('.csv'))
    out = []
    # per-coin daily frames (midnight UTC) and the 24h-from-08:00 / 15:00 frames for BTC/ETH
    D = {}
    for s in syms:
        p = hourly(s); day = p['ts'] // 86400
        d = p.assign(day=day).groupby('day').agg(open=('open', 'first'), close=('close', 'last'), n=('ts', 'size')).reset_index()
        d = d[(d.n >= 20)]; d['ret'] = (d.close / d.open - 1) * 100; d['absret'] = d.ret.abs()
        d['date'] = pd.to_datetime(d.day * 86400, unit='s').dt.normalize(); d['weekday'] = d.date.dt.weekday; d['month'] = d.date.dt.year * 12 + d.date.dt.month
        d = d[d.day * 86400 < BOUNDARY]; D[s] = d
    months = sorted({(y, m) for s in ('BTCUSDT',) for y, m in zip(D[s].date.dt.year, D[s].date.dt.month)})
    lf = [last_friday(y, m) for y, m in months]
    lf_dates = set(pd.Timestamp(t.date()) for t in lf)
    fridays = {s: set(D[s][D[s].weekday == 4].date) for s in ('BTCUSDT', 'ETHUSDT')}
    quarterly = set(t for t in lf_dates if t.month in (3, 6, 9, 12))
    hol = set(pd.to_datetime(NYSE_HOL)); hol_wd = {h for h in hol if h.weekday() < 5}
    for s in ('BTCUSDT', 'ETHUSDT'):
        d = D[s]; weekdays = set(d[d.weekday < 5].date)
        print(f"\n== {s}")
        out.append(event_table('expiry Friday (Deribit/CME day)', lf_dates, d, fridays[s] - lf_dates))
        out.append(event_table('quarterly expiry Friday', quarterly, d, fridays[s] - lf_dates))
        out.append(event_table('day BEFORE expiry (Thu, "pin")', {t - pd.Timedelta(days=1) for t in lf_dates}, d, set(d[d.weekday == 3].date) - {t - pd.Timedelta(days=1) for t in lf_dates}))
        out.append(event_table('Monday after expiry', {t + pd.Timedelta(days=3) for t in lf_dates}, d, set(d[d.weekday == 0].date) - {t + pd.Timedelta(days=3) for t in lf_dates}))
        out.append(event_table('NYSE holiday (weekday)', hol_wd, d, weekdays - hol_wd))
        # 24h from the expiry hour itself (08:00 UTC Deribit, 15:00 UTC CME) vs the same hour on other Fridays
        p = hourly(s); p['dt'] = pd.to_datetime(p.ts, unit='s'); p = p[p.ts < BOUNDARY]
        c = p.set_index('ts')['close']
        for hr, lab in ((8, 'Deribit 08:00 -> +24h'), (15, 'CME 15:00 -> +24h')):
            rows = []
            for t in c.index[(p.dt.dt.weekday == 4).to_numpy() & (p.dt.dt.hour == hr).to_numpy()]:
                if t + 86400 in c.index and t - 86400 in c.index:
                    rows.append(dict(date=pd.Timestamp(t, unit='s').normalize(), ret=(c[t + 86400] / c[t] - 1) * 100, pre=(c[t] / c[t - 86400] - 1) * 100))
            r = pd.DataFrame(rows); r['absret'] = r.ret.abs(); r['month'] = r.date.dt.year * 12 + r.date.dt.month; r['abspre'] = r.pre.abs()
            e = r[r.date.isin(lf_dates)]; k = r[~r.date.isin(lf_dates)]
            rat = e.absret.mean() / k.absret.mean(); rlo, rhi = ratio_ci(e.absret, e.month, k.absret, k.month)
            prat = e.abspre.mean() / k.abspre.mean(); plo_, phi_ = ratio_ci(e.abspre, e.month, k.abspre, k.month)
            pup = (e.ret > 0).mean(); plo, phi = ci_mean((e.ret > 0).astype(float), e.month)
            print(f"  {lab:<34} n {len(e):>4}  |ret| after {e.absret.mean():.2f}% vs {k.absret.mean():.2f}% ratio {rat:.2f} [{rlo:.2f}, {rhi:.2f}]  |ret| 24h BEFORE ratio {prat:.2f} [{plo_:.2f}, {phi_:.2f}]  P(up after) {pup:.3f} [{plo:.3f}, {phi:.3f}]")
    # turn of month on all 24 coins (pooled; clusters = months)
    print('\n== turn of month, 24 coins pooled (last calendar day + first two), vs all other days')
    A = pd.concat([d.assign(symbol=s) for s, d in D.items()], ignore_index=True)
    dim = A.date.dt.days_in_month; A['tom'] = (A.date.dt.day == dim) | (A.date.dt.day <= 2)
    e = A[A.tom]; k = A[~A.tom]
    rat = e.absret.mean() / k.absret.mean(); rlo, rhi = ratio_ci(e.absret, e.month, k.absret, k.month)
    b = wk_boot_diff(e.ret.to_numpy(), e.month.to_numpy(), k.ret.to_numpy(), k.month.to_numpy()); dlo, dhi = np.percentile(b, [2.5, 97.5])
    pup = (e.ret > 0).mean(); plo, phi = ci_mean((e.ret > 0).astype(float), e.month)
    print(f"  n {len(e):,} coin-days ({e.month.nunique()} months)  mean ret {e.ret.mean():+.3f}% vs {k.ret.mean():+.3f}% (diff {e.ret.mean() - k.ret.mean():+.3f} [{dlo:+.3f}, {dhi:+.3f}])  |ret| ratio {rat:.2f} [{rlo:.2f}, {rhi:.2f}]  P(up) {pup:.3f} [{plo:.3f}, {phi:.3f}] vs {(k.ret > 0).mean():.3f}")
    for lab, m in (('last day', A.date.dt.day == dim), ('day 1', A.date.dt.day == 1), ('day 2', A.date.dt.day == 2)):
        e = A[m]; print(f"    {lab:<9} mean ret {e.ret.mean():+.3f}%  P(up) {(e.ret > 0).mean():.3f}  n {len(e):,}")
    e = A[A.tom & (A.symbol == 'BTCUSDT')]; k = A[~A.tom & (A.symbol == 'BTCUSDT')]
    print(f"  BTC only: mean ret {e.ret.mean():+.3f}% vs {k.ret.mean():+.3f}%  P(up) {(e.ret > 0).mean():.3f} vs {(k.ret > 0).mean():.3f}  n {len(e)}")
    os.makedirs('flow_data', exist_ok=True); pd.DataFrame([o for o in out if o]).to_csv('flow_data/g7_calendar.csv', index=False)


if __name__ == '__main__':
    main()
