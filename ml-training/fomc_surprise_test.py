#!/usr/bin/env python3
"""
Do Fed rate SURPRISES move BTC — how much, and which way?

Pre-declared in docs/research/fomc-surprise-btc.md (committed BEFORE this ran).
Surprises: SF Fed USMPD (fomc_usmpd_events.csv). Price: Binance 1h (vision_backfill), extended
from the box archive (vision_backfill/box_ext_1h.csv).

Run:  python3 fomc_surprise_test.py
"""
import numpy as np
import pandas as pd

EV = 'fomc_usmpd_events.csv'
VISION = 'vision_backfill/klines_long/{}.csv'
EXT = 'vision_backfill/box_ext_1h.csv'
WINDOWS = [2, 4, 24]          # hours; W2 primary
BASE_DAYS = 28
N_PERM = 10_000
N_BOOT = 10_000


def hourly(sym):
    v = pd.read_csv(VISION.format(sym))[['ts', 'open', 'high', 'low', 'close']]
    e = pd.read_csv(EXT)
    e = e[(e['symbol'] == sym) & (e['ts'] > v['ts'].max())][['ts', 'open', 'high', 'low', 'close']]
    h = pd.concat([v, e]).drop_duplicates('ts').sort_values('ts').set_index('ts')
    return h


def window(h, t0, hours):
    """Bars [t0, t0+hours) — requires every hour present, else None."""
    idx = np.arange(t0, t0 + hours * 3600, 3600)
    if not np.isin(idx, h.index).all():
        return None
    w = h.loc[idx]
    o = w['open'].iloc[0]
    return (w['high'].max() - w['low'].min()) / o, w['close'].iloc[-1] / o - 1


def perm_slope(x, y, rng, n=N_PERM):
    x = np.asarray(x, float); y = np.asarray(y, float)
    b = np.polyfit(x, y, 1)[0]
    null = np.array([np.polyfit(rng.permutation(x), y, 1)[0] for _ in range(n)])
    p = (np.sum(np.abs(null) >= abs(b)) + 1) / (n + 1)
    r = np.corrcoef(x, y)[0, 1]
    return b, r, p


def boot_mean(x, rng, n=N_BOOT):
    x = np.asarray(x, float)
    m = rng.choice(x, (n, len(x))).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ev = pd.read_csv(EV, parse_dates=['date_time_et'])
    ev = ev[ev['Date'] >= '2020-01-01'].copy()
    # .timestamp(), not astype('int64'): the datetime unit is not guaranteed to be ns (it is ms here)
    ev['t_utc'] = (ev['date_time_et'].dt.tz_localize('America/New_York').dt.tz_convert('UTC')
                   .dt.floor('h').map(lambda x: int(x.timestamp())))
    ev = ev.rename(columns={'PC_y': 'PC_surp'})
    # days to exclude from baselines: every FOMC statement or minutes day (UTC dates)
    usmpd_min = pd.read_csv(EV)['Date']
    bad_days = set(pd.to_datetime(usmpd_min).dt.strftime('%Y-%m-%d'))
    try:
        mins = pd.read_csv('fomc_usmpd_minutes_dates.csv')['Date']
        bad_days |= set(mins)
    except FileNotFoundError:
        pass

    rng = np.random.default_rng(7)
    for sym in ('BTCUSDT', 'ETHUSDT'):
        h = hourly(sym)
        rows = []
        for e in ev.itertuples():
            rec = {'Date': e.Date, 'sched': e.Unscheduled == 0, 'ME': e.ME, 'SP500': e.SP500}
            ok = True
            for W in WINDOWS:
                got = window(h, int(e.t_utc), W)
                if got is None:
                    ok = False; break
                rng_e, ret_e = got
                base_r, base_ret = [], []
                for k in range(1, BASE_DAYS + 1):
                    tb = int(e.t_utc) - k * 86400
                    if pd.to_datetime(tb, unit='s').strftime('%Y-%m-%d') in bad_days:
                        continue
                    g = window(h, tb, W)
                    if g is not None:
                        base_r.append(g[0]); base_ret.append(g[1])
                if len(base_r) < 14:
                    ok = False; break
                rec[f'ratio{W}'] = rng_e / np.median(base_r)
                rec[f'zret{W}'] = ret_e / np.std(base_ret, ddof=1)
                rec[f'ret{W}'] = ret_e
            if ok:
                rows.append(rec)
        d = pd.DataFrame(rows)
        s = d[d['sched']]
        print(f"\n{'='*96}\n{sym}: {len(s)} scheduled FOMC meetings 2020-01 → 2026-09 "
              f"({len(d) - len(s)} unscheduled reported separately)\n{'='*96}")

        if sym == 'BTCUSDT':
            b, r, p = perm_slope(s['ME'], s['SP500'], rng)
            print(f"POSITIVE CONTROL  S&P 500 window return on ME: slope {b:+.2f} %/pp  r {r:+.2f}  "
                  f"perm p {p:.4f}  -> {'PASS' if b < 0 and p < 0.05 else 'FAIL - do not read BTC'}")

        print(f"\n  {'window':<8}{'median ratio':>13}{'mean log ratio [95% CI]':>32}{'Q1':>6}   "
              f"{'Q1b slope on |ME| (r, p)':<30}{'Q2 slope zret on ME (r, p)':<30}")
        for W in WINDOWS:
            lr = np.log(s[f'ratio{W}'])
            m, lo, hi = boot_mean(lr, rng)
            q1 = 'YES' if lo > 0 else 'no'
            b1, r1, p1 = perm_slope(s['ME'].abs(), lr, rng)
            b2, r2, p2 = perm_slope(s['ME'], s[f'zret{W}'], rng)
            tag = ' (PRIMARY)' if W == 2 else ''
            print(f"  W{W:<7}{s[f'ratio{W}'].median():>12.2f}x   {m:+.3f} [{lo:+.3f}, {hi:+.3f}]"
                  f" ({np.exp(m):.2f}x){q1:>6}   {b1:+7.2f} (r {r1:+.2f}, p {p1:.3f})"
                  f"{'':<5}{b2:+7.2f} (r {r2:+.2f}, p {p2:.3f}){tag}")
        # the biggest surprises, as they happened
        s2 = s.assign(absME=s['ME'].abs()).sort_values('absME', ascending=False).head(10)
        print(f"\n  ten largest scheduled surprises (ME > 0 = hawkish):")
        print(f"  {'date':<12}{'ME':>8}{'S&P %':>8}{f'{sym[:3]} 2h %':>10}{'2h range x':>11}{f'{sym[:3]} 24h %':>11}")
        for x in s2.itertuples():
            print(f"  {x.Date:<12}{x.ME:>+8.3f}{x.SP500:>+8.2f}{x.ret2*100:>+10.2f}{x.ratio2:>11.2f}{x.ret24*100:>+11.2f}")
        # hawkish vs dovish halves, descriptive
        haw = s[s['ME'] > 0.02]; dov = s[s['ME'] < -0.02]
        print(f"\n  descriptive: |ME| > 2bp — hawkish n {len(haw)}: mean 2h {haw['ret2'].mean()*100:+.2f}%, "
              f"24h {haw['ret24'].mean()*100:+.2f}% · dovish n {len(dov)}: mean 2h {dov['ret2'].mean()*100:+.2f}%, "
              f"24h {dov['ret24'].mean()*100:+.2f}%")
        u = d[~d['sched']]
        if len(u):
            print(f"  unscheduled ({len(u)}): " + "  ".join(
                f"{x.Date} ME {x.ME:+.3f} 2h {x.ret2*100:+.1f}% range {x.ratio2:.1f}x" for x in u.itertuples()))


if __name__ == '__main__':
    main()
