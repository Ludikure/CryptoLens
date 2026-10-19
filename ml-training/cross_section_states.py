#!/usr/bin/env python3
"""G9 - breadth (77 coins), dominance, Coinbase premium, Kimchi premium -> direction states. Pre-declared in
docs/research/canon-remainder.md (ba10911)."""
import glob, os
import numpy as np
import pandas as pd
from rally_precursors import wk_boot_mean

FEAT = 'csv_exports_v14'; PATH = 'vision_backfill/klines_long'
BOUNDARY = int(pd.Timestamp('2025-12-29', tz='UTC').timestamp()); WEEK = 7 * 86400; FEE = 0.171


def ci(x, w):
    b = wk_boot_mean(np.asarray(x, float), np.asarray(w)); return (np.nan, np.nan) if b is None else tuple(np.percentile(b, [2.5, 97.5]))


def state_table(df, state_col, fwd_cols, title, min_n=50):
    """df: rows with state, week, half, and forward returns. P(up) by state vs the half-year base; net in the leaning direction."""
    print(f"\n  {title}")
    print(f"  {'state':<22}{'n':>7}{'wks':>5}  " + '  '.join(f"{'P(up) ' + c:>12} {'CI':<16}{'vs base':>8}" for c in fwd_cols))
    rows = []
    for st, g in df.groupby(state_col):
        if len(g) < min_n: continue
        line = f"  {str(st):<22}{len(g):>7}{g.week.nunique():>5}  "
        for c in fwd_cols:
            gg = g.dropna(subset=[c]); up = (gg[c] > 0).astype(float); lo, hi = ci(up, gg.week)
            base = df.dropna(subset=[c]).groupby('half')[c].apply(lambda x: (x > 0).mean()); ex = up.mean() - gg['half'].map(base).mean()
            line += f"{up.mean():>12.3f} [{lo:.3f}, {hi:.3f}]{ex:>+8.3f}  "
            rows.append(dict(table=title, state=st, horizon=c, n=len(gg), p=up.mean(), lo=lo, hi=hi, ex=ex, net_up=gg[c].mean() * 100 - FEE, med=gg[c].median() * 100))
        print(line)
    return rows


def main():
    out = []
    # ── breadth from the 77-symbol 4H exports (daily closes at the 20:00 bar) ──
    closes = {}
    for fp in sorted(glob.glob(f'{FEAT}/*.csv')):
        f = pd.read_csv(fp, usecols=['timestamp', 'price']); t = f['timestamp'].to_numpy(np.int64); f['timestamp'] = (t // 1000) if t[0] > 1e12 else t
        f = f.drop_duplicates('timestamp'); d = f[(f.timestamp // 3600) % 24 == 20]; closes[os.path.basename(fp)[:-4]] = pd.Series(d['price'].to_numpy(), index=(d['timestamp'].to_numpy() // 86400) * 86400 + 86400)
    C = pd.DataFrame(closes).sort_index(); C.index = C.index.astype(np.int64)
    C = C[C.index >= int(pd.Timestamp('2020-01-01', tz='UTC').timestamp())]
    alts = [s for s in C.columns if s != 'BTCUSDT']
    above50 = (C > C.rolling(50, min_periods=45).mean()); pct50 = above50[alts].sum(axis=1) / above50[alts].notna().sum(axis=1)
    R = np.log(C).diff(); ad = (R[alts] > 0).sum(axis=1) / R[alts].notna().sum(axis=1)
    alt_idx = R[alts].mean(axis=1).fillna(0).cumsum()
    df = pd.DataFrame({'ts': C.index, 'pct50': pct50.to_numpy(), 'ad': ad.to_numpy()})
    for k in (1, 3, 7):
        df[f'btc{k}d'] = (np.log(C['BTCUSDT']).shift(-k) - np.log(C['BTCUSDT'])).to_numpy(); df[f'alt{k}d'] = (alt_idx.shift(-k) - alt_idx).to_numpy()
    df['week'] = df.ts // WEEK; df['half'] = pd.to_datetime(df.ts, unit='s').dt.year * 2 + (pd.to_datetime(df.ts, unit='s').dt.month >= 7)
    dev = df[(df.ts < BOUNDARY) & df.pct50.notna()].copy()
    dev['q50'] = pd.qcut(dev.pct50, 5, labels=['Q1 <20%ile', 'Q2', 'Q3', 'Q4', 'Q5 broadest'])
    dev['qad'] = pd.qcut(dev.ad, 5, labels=['AD Q1 (most down)', 'AD Q2', 'AD Q3', 'AD Q4', 'AD Q5 (most up)'])
    print(f'G9 - CROSS-SECTIONAL STATES. breadth on {len(alts)} alts, {len(dev):,} development days, {dev.week.nunique()} weeks')
    out += state_table(dev, 'q50', ['btc1d', 'btc3d', 'btc7d'], '% of alts above their 50-day SMA (quintiles) -> BTC')
    out += state_table(dev, 'q50', ['alt1d', 'alt3d', 'alt7d'], '% of alts above their 50-day SMA (quintiles) -> alt index')
    out += state_table(dev, 'qad', ['btc1d', 'alt1d', 'alt3d'], 'alt advance/decline over 24h (quintiles) -> BTC and alt index')
    # breadth thrust: from < 30% to > 50% within 10 days
    thrust = (dev.pct50 > 0.5) & (dev.pct50.rolling(10).min() < 0.3) & ~((dev.pct50.shift(1) > 0.5) & (dev.pct50.shift(1).rolling(10).min() < 0.3))
    th = dev[thrust]
    print(f"\n  breadth THRUST (<30% -> >50% within 10 days): n {len(th)} events;  alt index 7d after: mean {th.alt7d.mean() * 100:+.2f}% median {th.alt7d.median() * 100:+.2f}% P(up) {(th.alt7d > 0).mean():.2f};  BTC 7d mean {th.btc7d.mean() * 100:+.2f}%  (reported, not judged)")
    # dominance: ETH/BTC 20d slope sign; BTC 30d return minus alt index 30d
    ethbtc = np.log(C['ETHUSDT']) - np.log(C['BTCUSDT']); dev['ethbtc_slope'] = np.where((ethbtc - ethbtc.shift(20)).reindex(dev.ts.values if False else C.index).to_numpy()[:len(C)][dev.index] > 0, 'ETH/BTC rising 20d', 'ETH/BTC falling 20d')
    dom = (np.log(C['BTCUSDT']).diff(30) - alt_idx.diff(30))
    dev['dom'] = pd.qcut(dom.to_numpy()[dev.index], 3, labels=['BTC lagging alts 30d', 'mid', 'BTC leading alts 30d'])
    out += state_table(dev, 'ethbtc_slope', ['alt3d', 'alt7d'], 'ETH/BTC 20-day slope -> alt index')
    out += state_table(dev, 'dom', ['alt3d', 'alt7d', 'btc7d'], 'BTC 30d return minus alt-index 30d (terciles) -> alt index and BTC')
    # ── Coinbase premium (hourly) ──
    bn = pd.read_csv(f'{PATH}/BTCUSDT.csv').drop_duplicates('ts').set_index('ts')['close']
    cb = pd.read_csv('flow_data/ext/coinbase_btcusd_1h.csv').drop_duplicates('ts').set_index('ts')['close']
    H = pd.DataFrame({'bn': bn, 'cb': cb}).dropna(); H['prem'] = H.cb / H.bn - 1
    H['z'] = (H.prem - H.prem.rolling(720, min_periods=300).mean()) / H.prem.rolling(720, min_periods=300).std()
    for k, nm in ((1, 'f1h'), (4, 'f4h'), (24, 'f24h')): H[nm] = np.log(H.bn).shift(-k) - np.log(H.bn)
    H['ts'] = H.index; H['week'] = H.ts // WEEK; H['half'] = pd.to_datetime(H.ts, unit='s').dt.year * 2 + (pd.to_datetime(H.ts, unit='s').dt.month >= 7)
    Hd = H[(H.ts < BOUNDARY) & H.z.notna()].copy(); Hd['dec'] = pd.qcut(Hd.z, 10, labels=[f'D{i}' for i in range(1, 11)])
    print(f"\n  Coinbase premium: {len(Hd):,} hours; premium mean {Hd.prem.mean() * 1e4:+.1f} bp, sd {Hd.prem.std() * 1e4:.1f} bp; by year mean bp: " + ', '.join(f"{y}: {g.prem.mean() * 1e4:+.1f}" for y, g in Hd.groupby(pd.to_datetime(Hd.ts, unit='s').dt.year)))
    out += state_table(Hd, 'dec', ['f1h', 'f4h', 'f24h'], 'Coinbase premium z-score deciles (30-day) -> BTC', min_n=200)
    # ── Kimchi premium via KRW-USDT (2024-06 ->) ──
    try:
        ub = pd.read_csv('flow_data/ext/upbit_KRW-BTC_1h.csv'); ut = pd.read_csv('flow_data/ext/upbit_KRW-USDT_1h.csv')
        # FIX (A1, labelled): pandas parses these strings at ms/us resolution, so astype('int64')//1e9 was off by 1e3-1e6 -> empty join. Use total_seconds.
        ub['ts'] = (pd.to_datetime(ub.utc) - pd.Timestamp('1970-01-01')).dt.total_seconds().astype(np.int64); ut['ts'] = (pd.to_datetime(ut.utc) - pd.Timestamp('1970-01-01')).dt.total_seconds().astype(np.int64)
        K = pd.DataFrame({'kb': ub.drop_duplicates('ts').set_index('ts')['close'], 'ku': ut.drop_duplicates('ts').set_index('ts')['close'], 'bn': bn}).dropna()
        K['prem'] = (K.kb / K.ku) / K.bn - 1; K['ts'] = K.index; K['week'] = K.ts // WEEK; K['half'] = pd.to_datetime(K.ts, unit='s').dt.year * 2 + (pd.to_datetime(K.ts, unit='s').dt.month >= 7)
        for k, nm in ((1, 'f1h'), (4, 'f4h'), (24, 'f24h')): K[nm] = np.log(K.bn).shift(-k) - np.log(K.bn)
        K['z'] = (K.prem - K.prem.rolling(720, min_periods=300).mean()) / K.prem.rolling(720, min_periods=300).std()
        Kd = K[(K.ts < BOUNDARY) & K.z.notna()].copy(); Kd['dec'] = pd.qcut(Kd.z, 10, labels=[f'D{i}' for i in range(1, 11)])
        print(f"\n  Kimchi premium (KRW-BTC / KRW-USDT vs Binance), {pd.to_datetime(Kd.ts.min(), unit='s').date()} -> {pd.to_datetime(Kd.ts.max(), unit='s').date()}: {len(Kd):,} hours; mean {Kd.prem.mean() * 100:+.2f}%, sd {Kd.prem.std() * 100:.2f}%, min {Kd.prem.min() * 100:+.1f}%, max {Kd.prem.max() * 100:+.1f}%")
        out += state_table(Kd, 'dec', ['f1h', 'f4h', 'f24h'], 'Kimchi premium z-score deciles (30-day) -> BTC (2024-06 -> 2025-12 only)', min_n=200)
        # implied KRW/USD from KRW-BTC vs Binance for the long history: raw ratio summary by year (descriptive)
        kb_full = ub.drop_duplicates('ts').set_index('ts')['close']; ratio = (kb_full / bn).dropna()
        yr = pd.to_datetime(ratio.index, unit='s').year; print('  KRW-BTC / BTCUSDT (implied KRW per USDT incl. premium) yearly median: ' + ', '.join(f"{y}: {g.median():.0f}" for y, g in ratio.groupby(yr)))
    except Exception as e:
        print(f'  Kimchi arm not run: {e}')
    O = pd.DataFrame(out)
    def verdict(r):
        if (r.lo > 0.55 and r.net_up > 0 and r.med > 0) or (r.hi < 0.45 and -r.net_up - 2 * FEE > 0 and r.med < 0): return 'SUPPORTED'
        if r.lo >= 0.45 and r.hi <= 0.55: return 'NOT SUPPORTED'
        return 'INCONCLUSIVE'
    O['verdict'] = O.apply(verdict, axis=1)
    print(f"\n  {len(O)} state x horizon cells; verdicts {O.verdict.value_counts().to_dict()}; |excess vs base| max {O.ex.abs().max():.3f} ({O.loc[O.ex.abs().idxmax(), 'table'][:40]} / {O.loc[O.ex.abs().idxmax(), 'state']} / {O.loc[O.ex.abs().idxmax(), 'horizon']})")
    print('  holdout not opened.' if 'SUPPORTED' not in O.verdict.values else '  HOLDOUT would open (see note).')
    O.to_csv('flow_data/g9_states.csv', index=False)


if __name__ == '__main__':
    main()
