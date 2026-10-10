#!/usr/bin/env python3
"""Exchange-flow direction test. Pre-declared: docs/research/exchange-flow-direction.md (commit b8edc84).

Do days of unusually large net BTC OUTflow from exchanges (Coin Metrics community, daily) predict the next
7-14 days? Return arm on daily closes (2017-10 -> 2026-06); payoff arm through `_payoff.simulate` with
entry at the 04:00 UTC bar AFTER the flow publishes, momentum-matched control as in cred_signals.py;
shuffle, lag/leak, day-of-week and regime diagnostics; unseen tail 2026-06-12 -> 2026-09-11.

Run from ml-training/:  python3 exchange_flow_test.py
"""
import sqlite3, sys
import numpy as np
import pandas as pd
from _payoff import simulate, PayoffParams
import channel_breakout_test as CB
from flow_direction_test import holm

LV = CB.LV
Z = 1.2816                      # normal 10th percentile
STOP, TP, FEE = 2.0, 6.0, 0.171 # standard trade 2 ATR / 3R
HOLDS = (168, 72)               # primary 7d, secondary 72h
MIN_EV_PERIOD = 5               # AMENDMENT (before results): MIN_PERIOD_N=40 rows/period is unreachable
                                # with ~18 events per half-year on one symbol; 5 events/period, as arm A.
DB = '../marketscope-worker/marketscope.db'
FLOWS, FEAT = 'exchange_flows_btc.csv', 'csv_exports_v14/BTCUSDT.csv'
PATH, EXT = 'vision_backfill/klines_long/BTCUSDT.csv', 'vision_backfill/box_ext_1h.csv'
DAY = 86400
rng = np.random.default_rng(2026)


def load_flows():
    cm = pd.read_csv(FLOWS, parse_dates=['time'])
    cm['date'] = cm['time'].dt.tz_localize(None).dt.normalize()
    cm['net_pct'] = (cm['FlowInExNtv'] - cm['FlowOutExNtv']) / cm['SplyExNtv'] * 100
    m = cm['net_pct'].rolling(90, min_periods=60).mean(); sd = cm['net_pct'].rolling(90, min_periods=60).std()
    cm['z'] = (cm['net_pct'] - m) / sd
    cm['pct365'] = cm['net_pct'].rolling(365, min_periods=250).apply(lambda s: (s[:-1] < s[-1]).mean(), raw=True)
    cm['status'] = cm.get('FlowInExNtv-status', pd.Series(['']*len(cm)))
    return cm[['date', 'net_pct', 'z', 'pct365']]


def block_boot_diff(y, flag, n=3000, blk=30):
    """Circular block bootstrap of a daily series; mean(y|flag) - mean(y|~flag) per draw."""
    y = np.asarray(y, float); flag = np.asarray(flag, bool); L = len(y); nb = int(np.ceil(L / blk)); out = []
    for _ in range(n):
        st = rng.integers(0, L, nb); idx = ((st[:, None] + np.arange(blk)[None, :]).ravel() % L)[:L]
        f, yy = flag[idx], y[idx]
        if f.sum() < 5 or (~f).sum() < 5:
            continue
        out.append(yy[f].mean() - yy[~f].mean())
    return np.percentile(out, [2.5, 97.5])


def diff(y, flag):
    return float(y[flag].mean() - y[~flag].mean())


def arm_a(df, flag, label, full=True):
    """df: daily frame with f7, f14, dow, sma200, close. flag: event indicator (bool Series)."""
    flag = flag.fillna(False).to_numpy(bool)
    out = {}
    print(f"\n  [{label}] events {flag.sum()} of {len(df)} days ({flag.mean()*100:.1f}%)")
    for h in (7, 14):
        y = df[f'f{h}'].to_numpy(float); ok = np.isfinite(y)
        d = diff(y[ok], flag[ok]); lo, hi = block_boot_diff(y[ok], flag[ok])
        out[h] = (d, lo, hi)
        print(f"    {h:2d}d: event {y[ok][flag[ok]].mean()*100:+.2f}%  rest {y[ok][~flag[ok]].mean()*100:+.2f}%  "
              f"diff {d*100:+.2f}pp  block-boot CI [{lo*100:+.2f}, {hi*100:+.2f}]  P(up|event) {(y[ok][flag[ok]]>0).mean()*100:.0f}%")
    if not full:
        return out
    # half-year consistency at 7d
    y = df['f7']; per = CB.half_year(df['ts'].to_numpy()); pos = tot = 0; det = []
    for p in sorted(set(per)):
        m = (per == p) & np.isfinite(y.to_numpy()); fe = flag & m
        if fe.sum() < MIN_EV_PERIOD:
            continue
        g = y[fe].mean() - y[m & ~flag].mean(); tot += 1; pos += g > 0; det.append(f"{p}:{g*100:+.1f}")
    out['periods'] = (pos, tot)
    print(f"    half-years (7d, >= {MIN_EV_PERIOD} events): {pos}/{tot} positive   " + ' '.join(det))
    # C3 day-of-week weighted
    ws, ds = [], []
    for k in range(7):
        m = (df['dow'].to_numpy() == k) & np.isfinite(df['f7'].to_numpy()); fe = flag & m
        if fe.sum() < 3: continue
        ds.append(df['f7'][fe].mean() - df['f7'][m & ~flag].mean()); ws.append(fe.sum())
    out['dow'] = float(np.average(ds, weights=ws))
    print(f"    C3 day-of-week-matched 7d diff: {out['dow']*100:+.2f}pp")
    # C4 regime
    for lab, m in (('above 200D', df['close'] > df['sma200']), ('below 200D', df['close'] <= df['sma200'])):
        m = m.to_numpy() & np.isfinite(df['f7'].to_numpy()); fe = flag & m
        print(f"    C4 {lab}: event n={fe.sum()} {df['f7'][fe].mean()*100:+.2f}%  rest {df['f7'][m & ~flag].mean()*100:+.2f}%  diff {(df['f7'][fe].mean()-df['f7'][m & ~flag].mean())*100:+.2f}pp")
    # C1 shuffle band
    y = df['f7'].to_numpy(float); ok = np.isfinite(y); vals = []
    for _ in range(300):
        k = int(rng.integers(60, 400)); fl = np.roll(flag, k); vals.append(diff(y[ok], fl[ok]))
    lo, hi = np.percentile(vals, [2.5, 97.5]); out['shuffle'] = (lo, hi)
    print(f"    C1 shuffle band (7d diff, 300 circular shifts): [{lo*100:+.2f}, {hi*100:+.2f}]pp  observed {out[7][0]*100:+.2f} -> {'OUTSIDE' if out[7][0] < lo or out[7][0] > hi else 'inside'}")
    return out


def week_ci(d, col, n=2000, seed=0):
    g = d.groupby('week')[col].agg(['sum', 'size']); s, c = g['sum'].to_numpy(), g['size'].to_numpy()
    if len(s) < 5: return (np.nan, np.nan), np.nan
    idx = np.random.default_rng(seed).integers(0, len(s), size=(n, len(s)))
    m = s[idx].sum(1) / np.maximum(c[idx].sum(1), 1)
    return (float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))), float((m <= 0).mean())


def periods_pos_ev(d, col):
    pos = tot = 0; det = []
    for p in sorted(d['period'].unique()):
        x = d[d['period'] == p]
        if len(x) < MIN_EV_PERIOD: continue
        g = x[col].mean(); tot += 1; pos += g > 0; det.append(f"{p}:{g:+.3f}")
    return pos, tot, det


def arm_b(dec, events_ts, side, hold, label):
    """dec: decision-row frame (one 00:00-UTC 4H row per day) with oppR_{side}_{hold}, r1, r6, period.
    events_ts: set of decision timestamps that are events. Momentum-matched control from NON-event rows."""
    sg = 1 if side == 'LONG' else -1
    col = f'R_{side}_{hold}'
    S = dec.dropna(subset=['r1', 'r6', col]).copy()
    S['b1'] = np.digitize(sg * S['r1'], CB.R1_EDGES[1:-1]); S['b6'] = np.digitize(sg * S['r6'], CB.R6_EDGES[1:-1])
    S['ev'] = S['timestamp'].isin(events_ts)
    cell = S[~S['ev']].groupby(['period', 'b1', 'b6'])[col].agg(['mean', 'size']).reset_index()
    cell = cell[cell['size'] >= 5].rename(columns={'mean': 'ctrl'})
    e = S[S['ev']].merge(cell[['period', 'b1', 'b6', 'ctrl']], on=['period', 'b1', 'b6'], how='left')
    e = e.dropna(subset=['ctrl']); e['excess'] = e[col] - e['ctrl']; e['week'] = e['timestamp'] // CB.WEEK_S
    (lo, hi), p = week_ci(e, 'excess'); pos, tot, det = periods_pos_ev(e, 'excess')
    ta = S[col].mean()
    # C1 shuffle: roll the event indicator over the decision-row sequence
    ev_arr = S['ev'].to_numpy(); vals = []
    for _ in range(300):
        k = int(rng.integers(60, 400)); fl = np.roll(ev_arr, k)
        c2 = S[~fl].groupby(['period', 'b1', 'b6'])[col].agg(['mean', 'size']).reset_index()
        c2 = c2[c2['size'] >= 5].rename(columns={'mean': 'ctrl'})
        x = S[fl].merge(c2[['period', 'b1', 'b6', 'ctrl']], on=['period', 'b1', 'b6'], how='inner')
        if len(x) >= 20: vals.append((x[col] - x['ctrl']).mean())
    slo, shi = np.percentile(vals, [2.5, 97.5])
    r = dict(n=len(e), net=e[col].mean(), ctrl=e['ctrl'].mean(), ta=ta, ex=e['excess'].mean(), lo=lo, hi=hi, p=p,
             pos=pos, tot=tot, slo=slo, shi=shi, det=det, winrate=(e[col] > 0).mean())
    print(f"  [{label}] {side} hold {hold}h: n={r['n']}  net {r['net']:+.4f}R  ctrl {r['ctrl']:+.4f}  take-all {ta:+.4f}  "
          f"excess {r['ex']:+.4f} [{lo:+.4f}, {hi:+.4f}] week-cluster  p1 {p:.3f}  half-years {pos}/{tot}  "
          f"shuffle band [{slo:+.4f}, {shi:+.4f}] -> {'OUTSIDE' if r['ex'] < slo or r['ex'] > shi else 'inside'}")
    print(f"      periods: " + ' '.join(det))
    return r


def main():
    fl = load_flows()
    print(f"flows: {fl['date'].min().date()} -> {fl['date'].max().date()}, z defined from {fl.dropna(subset=['z'])['date'].min().date()}")

    # ── ARM A: daily returns on the D1 snapshot ───────────────────────────────────────────────
    con = sqlite3.connect(DB)
    d = pd.read_sql("select timestamp,close from candles where symbol='BTCUSDT' and interval='1d' order by timestamp", con)
    d['ts'] = d['timestamp'] // 1000; d['date'] = pd.to_datetime(d['ts'], unit='s')
    df = d.merge(fl, on='date', how='inner').reset_index(drop=True)
    lc = np.log(df['close'])
    df['f7'] = lc.shift(-8) - lc.shift(-1); df['f14'] = lc.shift(-15) - lc.shift(-1)   # close(t+1) -> close(t+1+h)
    df['dow'] = df['date'].dt.dayofweek; df['sma200'] = df['close'].rolling(200).mean()
    df = df.dropna(subset=['z']).reset_index(drop=True)
    print(f"\nARM A — daily returns, {df['date'].min().date()} -> {df['date'].max().date()}, n={len(df)}")
    A1 = arm_a(df, df['z'] <= -Z, 'H1 OUTFLOW z<=-1.28')
    A2 = arm_a(df, df['z'] >= Z, 'H2 INFLOW z>=+1.28')
    arm_a(df, df['pct365'] <= 0.10, 'robustness: trailing-365d rank <= 10%', full=False)
    print("\n  C2 lag / leak diagnostic (H1, 7d diff): signal from day t-k; t+1 is the FUTURE flow (untradable)")
    for k, lab in ((3, 't-3'), (2, 't-2'), (1, 't-1'), (0, 't  '), (-1, 't+1')):
        fl_k = (df['z'].shift(k) <= -Z).fillna(False).to_numpy(bool); y = df['f7'].to_numpy(float); ok = np.isfinite(y)
        print(f"    {lab}: diff {diff(y[ok], fl_k[ok])*100:+.2f}pp  (n={fl_k[ok].sum()})")
    df.to_csv('/dev/null')

    # ── ARM B: payoff through _payoff on 4H features + hourly path ────────────────────────────
    f = pd.read_csv(FEAT, low_memory=False, usecols=['timestamp', 'price', 'atrPercent'])
    t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
    f = f.drop_duplicates('timestamp').sort_values('timestamp').reset_index(drop=True)
    p = pd.read_csv(PATH).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    b = CB.to_4h(p)
    m = f.merge(b[['ts', 'close']], left_on='timestamp', right_on='ts')
    good = set(m.loc[(m['close'] - m['price']).abs() / m['price'] <= 0.01, 'timestamp'])
    f = f[f['timestamp'].isin(good)].reset_index(drop=True)
    dec = f[f['timestamp'] % DAY == 0].reset_index(drop=True)          # the 00:00 UTC row = decision bar
    mom = CB.momentum_frame('BTCUSDT', b)
    dec = dec.merge(mom[['timestamp', 'r1', 'r6']], on='timestamp', how='left')
    dec['period'] = CB.half_year(dec['timestamp'].to_numpy())
    for side in ('LONG', 'SHORT'):
        for hold in HOLDS:
            o, prov = simulate(dec, p, symbol='BTCUSDT', depth_atr=0.0, side=side, anchor='bar_close', entry_mode='market',
                               params=PayoffParams(wait_h=0, hold_h=hold, stop_atr=STOP, tp_atr=TP, fee_pct=FEE))
            dec = dec.merge(o[['timestamp', 'oppR']].rename(columns={'oppR': f'R_{side}_{hold}'}), on='timestamp', how='left')
    print(f"\nARM B — _payoff {prov.module_version} anchor=bar_close market entry at the 04:00 UTC bar, 2 ATR / 3R, fee {FEE}%; "
          f"decision rows {len(dec)} ({pd.to_datetime(dec['timestamp'].min(), unit='s').date()} -> {pd.to_datetime(dec['timestamp'].max(), unit='s').date()}), "
          f"dropped: gap {prov.dropped_gap_in_window} horizon {prov.dropped_short_horizon}")
    # flow day t -> decision row (t+1) 00:00 UTC
    fl['dec_ts'] = (fl['date'] + pd.Timedelta(days=1)).astype('int64') // 10**9
    ev1 = set(fl.loc[fl['z'] <= -Z, 'dec_ts']); ev2 = set(fl.loc[fl['z'] >= Z, 'dec_ts'])
    R = {}
    R['H1'] = arm_b(dec, ev1, 'LONG', 168, 'H1 OUTFLOW -> LONG')
    R['H2'] = arm_b(dec, ev2, 'SHORT', 168, 'H2 INFLOW -> SHORT')
    arm_b(dec, ev1, 'LONG', 72, 'secondary H1 72h'); arm_b(dec, ev2, 'SHORT', 72, 'secondary H2 72h')
    print("  reference, the mirror trades (reported only):")
    arm_b(dec, ev1, 'SHORT', 168, 'outflow -> SHORT'); arm_b(dec, ev2, 'LONG', 168, 'inflow -> LONG')
    adj = holm([R['H1']['p'], R['H2']['p']])
    print("\nVERDICT (pre-declared rule)")
    for (k, r), a, A in (('H1', R['H1']), adj[0], A1), (('H2', R['H2']), adj[1], A2):
        pass
    for key, a, A in (('H1', adj[0], A1), ('H2', adj[1], A2)):
        r = R[key]; a7 = A[7]
        sup = (r['ex'] >= 0.02 and r['lo'] > 0 and r['tot'] > 0 and r['pos'] / r['tot'] >= 0.7 and a < 0.05
               and (a7[1] > 0 or a7[2] < 0) and (r['ex'] < r['slo'] or r['ex'] > r['shi']))
        v = 'SUPPORTED' if sup else ('NOT SUPPORTED' if r['hi'] < 0.02 else 'INCONCLUSIVE')
        print(f"  {key}: excess {r['ex']:+.4f}R CI [{r['lo']:+.4f},{r['hi']:+.4f}]  half-years {r['pos']}/{r['tot']}  Holm p {a:.3f}  "
              f"arm A 7d {a7[0]*100:+.2f}pp CI [{a7[1]*100:+.2f},{a7[2]*100:+.2f}]  -> {v}")

    # ── UNSEEN TAIL 2026-06-12 -> 2026-09-11 from the hourly path (v14 features end 2026-06) ───
    ext = pd.read_csv(EXT); ext = ext[ext['symbol'] == 'BTCUSDT'].drop(columns='symbol')
    full = pd.concat([p, ext[~ext['ts'].isin(p['ts'])]], ignore_index=True).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    b2 = CB.to_4h(full)
    atr = LV.atr_series(b2['high'].to_numpy(float), b2['low'].to_numpy(float), b2['close'].to_numpy(float))
    fx = pd.DataFrame({'timestamp': b2['ts'], 'price': b2['close'], 'atrPercent': atr / b2['close'].to_numpy(float) * 100})
    chk = fx.merge(f, on='timestamp', suffixes=('_d', '_v14')); ratio = (chk['atrPercent_d'] / chk['atrPercent_v14'])
    print(f"\nUNSEEN TAIL — derived 4H ATR vs v14 atrPercent on {len(chk)} overlapping rows: median ratio {ratio.median():.3f}, IQR [{ratio.quantile(.25):.3f}, {ratio.quantile(.75):.3f}]")
    t0 = int(pd.Timestamp('2026-06-12').timestamp()); t1 = int(pd.Timestamp('2026-09-12').timestamp())
    dx = fx[(fx['timestamp'] % DAY == 0) & (fx['timestamp'] >= t0) & (fx['timestamp'] < t1)].reset_index(drop=True)
    o, prov = simulate(dx, full, symbol='BTCUSDT', depth_atr=0.0, side='LONG', anchor='bar_close', entry_mode='market',
                       params=PayoffParams(wait_h=0, hold_h=168, stop_atr=STOP, tp_atr=TP, fee_pct=FEE))
    o['ev'] = o['timestamp'].isin(ev1)
    e, r_ = o[o['ev']], o[~o['ev']]
    print(f"  tail decision rows {len(o)}, events {len(e)}: event net {e['oppR'].mean():+.3f}R (wins {(e['oppR']>0).sum()}/{len(e)})  rest {r_['oppR'].mean():+.3f}R  "
          f"(no verdict weight)")
    dd = full[full['ts'] % DAY == DAY - 3600][['ts', 'close']].copy(); dd['ts'] = dd['ts'] - (DAY - 3600)  # 23:00 bar close = day close
    dd['date'] = pd.to_datetime(dd['ts'], unit='s'); dd = dd.merge(fl, on='date', how='inner').sort_values('ts').reset_index(drop=True)
    lc = np.log(dd['close']); dd['f7'] = lc.shift(-8) - lc.shift(-1); dd['f14'] = lc.shift(-15) - lc.shift(-1)
    dd = dd[(dd['ts'] >= t0 - DAY) & (dd['ts'] < t1)]
    arm_a(dd.assign(dow=dd['date'].dt.dayofweek, sma200=np.nan), dd['z'] <= -Z, 'tail, return arm', full=False)


if __name__ == '__main__':
    main()
