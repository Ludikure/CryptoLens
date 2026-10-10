#!/usr/bin/env python3
"""Exchange-flow mechanism test + ETH replication. Pre-declared: docs/research/exchange-flow-mechanism.md (947d84f).

Test 1 (BTC, ETH): among 24h-decline days (r6 <= -1 ATR at the decision row), does heavier exchange inflow
(z, day t) mean a smaller 7-day bounce? Primary = partial Spearman(z, f7 | r6, r1), week-cluster CI.
Test 2 (ETH): the parent test's arms A and B (exchange_flow_test.py) run unchanged on ETH.

Run from ml-training/:  python3 exchange_flow_mechanism.py
"""
import sqlite3
import numpy as np
import pandas as pd
from numpy.linalg import lstsq
from _payoff import simulate, PayoffParams
import channel_breakout_test as CB
import exchange_flow_test as T
from flow_direction_test import holm

Z, DAY, DECLINE = T.Z, T.DAY, -1.0
rng = np.random.default_rng(947)


def load_flows(path):
    cm = pd.read_csv(path, parse_dates=['time'])
    cm['date'] = cm['time'].dt.tz_localize(None).dt.normalize()
    cm['net_pct'] = (cm['FlowInExNtv'] - cm['FlowOutExNtv']) / cm['SplyExNtv'] * 100
    m = cm['net_pct'].rolling(90, min_periods=60).mean(); sd = cm['net_pct'].rolling(90, min_periods=60).std()
    cm['z'] = (cm['net_pct'] - m) / sd
    cm['pct365'] = cm['net_pct'].rolling(365, min_periods=250).apply(lambda s: (s[:-1] < s[-1]).mean(), raw=True)
    cm['dec_ts'] = (cm['date'] + pd.Timedelta(days=1)).astype('int64') // 10**9
    return cm[['date', 'net_pct', 'z', 'pct365', 'dec_ts']]


def build_dec(sym, fl):
    """Decision rows (00:00 UTC 4H row per day) with momentum, period, the four _payoff sims, z and f7."""
    f = pd.read_csv(f'csv_exports_v14/{sym}.csv', low_memory=False, usecols=['timestamp', 'price', 'atrPercent'])
    t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
    f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
    p = pd.read_csv(f'vision_backfill/klines_long/{sym}.csv').sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    b = CB.to_4h(p)
    m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
    good = set(m.loc[(m['close'] - m['price']).abs() / m['price'] <= 0.01, 'timestamp'])
    f = f[f['timestamp'].isin(good)].reset_index(drop=True)
    dec = f[f['timestamp'] % DAY == 0].reset_index(drop=True)
    mom = CB.momentum_frame(sym, b)
    dec = dec.merge(mom[['timestamp', 'r1', 'r6']], on='timestamp', how='left')
    dec['period'] = CB.half_year(dec['timestamp'].to_numpy()); dec['week'] = dec['timestamp'] // CB.WEEK_S
    prov = None
    for side in ('LONG', 'SHORT'):
        for hold in T.HOLDS:
            o, prov = simulate(dec, p, symbol=sym, depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                               params=PayoffParams(wait_h=0, hold_h=hold, stop_atr=T.STOP, tp_atr=T.TP, fee_pct=T.FEE))
            dec = dec.merge(o[['timestamp', 'oppR']].rename(columns={'oppR': f'R_{side}_{hold}'}), on='timestamp', how='left')
    fwd = dec[['timestamp', 'price']].rename(columns={'timestamp': 't7', 'price': 'p7'}); dec['t7'] = dec['timestamp'] + 7 * DAY
    dec = dec.merge(fwd, on='t7', how='left'); dec['f7'] = np.log(dec['p7'] / dec['price'])
    dec = dec.merge(fl[['dec_ts', 'z']].rename(columns={'dec_ts': 'timestamp'}), on='timestamp', how='left')
    print(f"  {sym}: decision rows {len(dec)} ({pd.to_datetime(dec['timestamp'].min(), unit='s').date()} -> "
          f"{pd.to_datetime(dec['timestamp'].max(), unit='s').date()}), dropped gap {prov.dropped_gap_in_window} horizon {prov.dropped_short_horizon}")
    return dec


def partial_rho(d):
    rk = d[['z', 'f7', 'r6', 'r1']].rank().to_numpy(float)
    X = np.c_[np.ones(len(rk)), rk[:, 2], rk[:, 3]]
    rz = rk[:, 0] - X @ lstsq(X, rk[:, 0], rcond=None)[0]; rf = rk[:, 1] - X @ lstsq(X, rk[:, 1], rcond=None)[0]
    return float(np.corrcoef(rz, rf)[0, 1])


def week_boot(d, fn, n=2000):
    wk = d['week'].to_numpy(); keys = np.unique(wk); groups = {k: d[wk == k] for k in keys}; out = []
    for _ in range(n):
        pick = rng.choice(keys, len(keys)); x = pd.concat([groups[k] for k in pick], ignore_index=True)
        try: out.append(fn(x))
        except Exception: pass
    return np.percentile(out, [2.5, 97.5])


def mechanism(dec, coin):
    S = dec.dropna(subset=['r1', 'r6', 'z', 'f7']).copy()
    decl, nond = S[S['r6'] <= DECLINE], S[S['r6'] > DECLINE]
    rho = partial_rho(decl); lo, hi = week_boot(decl, partial_rho)
    raw = decl[['z', 'f7']].corr('spearman').iloc[0, 1]
    pos = tot = 0; det = []
    for p in sorted(decl['period'].unique()):
        x = decl[decl['period'] == p]
        if len(x) < 20: continue
        r = partial_rho(x); tot += 1; pos += r < 0; det.append(f"{p}:{r:+.2f}")
    rho_n = partial_rho(nond); lo_n, hi_n = week_boot(nond, partial_rho)
    tail = decl[decl['z'] >= Z]; rest = decl[decl['z'] < Z]
    ex = tail['R_SHORT_168'].mean() - rest['R_SHORT_168'].mean()
    (elo, ehi), _ = T.week_ci(tail.assign(excess=tail['R_SHORT_168'] - rest['R_SHORT_168'].mean()), 'excess')
    ok = rho <= -0.10 and hi < 0 and tot > 0 and pos / tot >= 0.7
    v = 'PASS' if ok else ('FAIL' if lo > -0.10 else 'inconclusive')
    print(f"\n  TEST 1 [{coin}] decline days (r6 <= {DECLINE} ATR): n={len(decl)} of {len(S)} ({len(decl)/len(S)*100:.0f}%), mean f7 {decl['f7'].mean()*100:+.2f}% vs non-decline {nond['f7'].mean()*100:+.2f}%")
    print(f"    partial Spearman(z, f7 | r6, r1) = {rho:+.3f}  week-cluster CI [{lo:+.3f}, {hi:+.3f}]   raw Spearman {raw:+.3f}   half-years negative {pos}/{tot}  -> {v}")
    print(f"    periods: " + ' '.join(det))
    print(f"    control, NON-decline days: partial rho {rho_n:+.3f} [{lo_n:+.3f}, {hi_n:+.3f}]  (n={len(nond)})")
    print(f"    tail within declines (z >= {Z}): n={len(tail)}  f7 {tail['f7'].mean()*100:+.2f}% vs other declines {rest['f7'].mean()*100:+.2f}%  "
          f"SHORT 168h R {tail['R_SHORT_168'].mean():+.3f} vs {rest['R_SHORT_168'].mean():+.3f}  excess {ex:+.3f} [{elo:+.3f}, {ehi:+.3f}]")
    for q in (0.5, 1.0, 1.5, 2.0):
        d_ = S[S['r6'] <= -q]; print(f"    sensitivity (reported): decline <= -{q} ATR  n={len(d_)}  partial rho {partial_rho(d_):+.3f}")
    return dict(rho=rho, lo=lo, hi=hi, pos=pos, tot=tot, v=v)


def replication_eth(fl, dec):
    con = sqlite3.connect(T.DB)
    d = pd.read_sql("select timestamp,close from candles where symbol='ETHUSDT' and interval='1d' order by timestamp", con)
    d['ts'] = d['timestamp'] // 1000; d['date'] = pd.to_datetime(d['ts'], unit='s')
    df = d.merge(fl, on='date', how='inner').reset_index(drop=True); lc = np.log(df['close'])
    df['f7'] = lc.shift(-8) - lc.shift(-1); df['f14'] = lc.shift(-15) - lc.shift(-1)
    df['dow'] = df['date'].dt.dayofweek; df['sma200'] = df['close'].rolling(200).mean()
    df = df.dropna(subset=['z']).reset_index(drop=True)
    print(f"\n  TEST 2 — ETH, ARM A daily returns {df['date'].min().date()} -> {df['date'].max().date()}, n={len(df)}")
    A1 = T.arm_a(df, df['z'] <= -Z, 'ETH H1 OUTFLOW z<=-1.28'); A2 = T.arm_a(df, df['z'] >= Z, 'ETH H2 INFLOW z>=+1.28')
    print("\n  C2 lag / leak (ETH H1, 7d diff):")
    for k, lab in ((3, 't-3'), (2, 't-2'), (1, 't-1'), (0, 't  '), (-1, 't+1')):
        fk = (df['z'].shift(k) <= -Z).fillna(False).to_numpy(bool); y = df['f7'].to_numpy(float); ok = np.isfinite(y)
        print(f"    {lab}: {T.diff(y[ok], fk[ok])*100:+.2f}pp")
    ev1 = set(fl.loc[fl['z'] <= -Z, 'dec_ts']); ev2 = set(fl.loc[fl['z'] >= Z, 'dec_ts'])
    print(f"\n  TEST 2 — ETH, ARM B (_payoff, 2 ATR / 3R, fee {T.FEE}%)")
    R = {'H1': T.arm_b(dec, ev1, 'LONG', 168, 'ETH H1 OUTFLOW -> LONG'), 'H2': T.arm_b(dec, ev2, 'SHORT', 168, 'ETH H2 INFLOW -> SHORT')}
    T.arm_b(dec, ev1, 'LONG', 72, 'ETH secondary H1 72h'); T.arm_b(dec, ev2, 'SHORT', 72, 'ETH secondary H2 72h')
    print("  mirrors (reported only):"); T.arm_b(dec, ev1, 'SHORT', 168, 'ETH outflow -> SHORT'); T.arm_b(dec, ev2, 'LONG', 168, 'ETH inflow -> LONG')
    adj = holm([R['H1']['p'], R['H2']['p']])
    for key, a, A in (('H1', adj[0], A1), ('H2', adj[1], A2)):
        r = R[key]; a7 = A[7]
        sup = (r['ex'] >= 0.02 and r['lo'] > 0 and r['tot'] > 0 and r['pos'] / r['tot'] >= 0.7 and a < 0.05
               and (a7[1] > 0 or a7[2] < 0) and (r['ex'] < r['slo'] or r['ex'] > r['shi']))
        r['v'] = 'SUPPORTED' if sup else ('NOT SUPPORTED' if r['hi'] < 0.02 else 'INCONCLUSIVE'); r['holm'] = a
        print(f"  ETH {key} (parent rule): excess {r['ex']:+.4f}R [{r['lo']:+.4f},{r['hi']:+.4f}] half-years {r['pos']}/{r['tot']} Holm {a:.3f} -> {r['v']}")
    return R


def main():
    fb, fe = load_flows('exchange_flows_btc.csv'), load_flows('exchange_flows_eth.csv')
    print("building decision rows")
    db, de = build_dec('BTCUSDT', fb), build_dec('ETHUSDT', fe)
    m_btc = mechanism(db, 'BTC'); m_eth = mechanism(de, 'ETH')
    R = replication_eth(fe, de)
    h2 = R['H2']
    if m_btc['v'] == 'PASS' and m_eth['v'] == 'PASS' and h2['ex'] > 0 and h2['lo'] > 0: v = 'SUPPORTED'
    elif m_eth['v'] == 'FAIL' or h2['hi'] < 0.02: v = 'NOT SUPPORTED'
    else: v = 'INCONCLUSIVE'
    print(f"\nCOMBINED VERDICT (pre-declared): Test 1 BTC {m_btc['v']} ({m_btc['rho']:+.3f} [{m_btc['lo']:+.3f},{m_btc['hi']:+.3f}], {m_btc['pos']}/{m_btc['tot']})  "
          f"ETH {m_eth['v']} ({m_eth['rho']:+.3f} [{m_eth['lo']:+.3f},{m_eth['hi']:+.3f}], {m_eth['pos']}/{m_eth['tot']})  "
          f"ETH H2 excess {h2['ex']:+.3f} [{h2['lo']:+.3f},{h2['hi']:+.3f}]  ->  {v}")


if __name__ == '__main__':
    main()
