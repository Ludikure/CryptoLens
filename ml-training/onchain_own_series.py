#!/usr/bin/env python3
"""
Own on-chain series for G10 (hash rate, realized cap, MVRV), computed from public chain data instead of
Coin Metrics community data (CC BY-NC 4.0, which a sold book cannot use).

  hash rate   : mempool.space /api/v1/mining/hashrate/all (daily average hash rate derived from block headers)
  prices      : Bitstamp daily close 2011-08-18 -> (public OHLC API), Coinbase Exchange daily 2015-07-20 -> (cross-check)
  realized cap: BigQuery public dataset bigquery-public-data.crypto_bitcoin — every output valued at the Bitstamp
                close of the day it was created, added on that day and removed on the day it is spent (SQL written by
                `sql`, run by `bq query`, result = daily deltas). Outputs created before the first Bitstamp print are
                valued at 0 (stated convention; they are <0.01% of today's realized cap).

  python3 onchain_own_series.py sql     -> flow_data/ext/chain/realized_cap.sql (prices inlined, paste-able)
  python3 onchain_own_series.py build   -> flow_data/ext/chain/own_btc_daily.csv  (time, HashRate[TH/s], CapMVRVCur, PriceUSD,
                                           SplyCur, CapRealUSD, CapMrktCurUSD) + comparison against cm_btc_daily.csv
"""
import json, sys, os
import numpy as np
import pandas as pd

D = 'flow_data/ext/chain'
FIRST_PX = pd.Timestamp('2011-08-18')


def prices():
    b = pd.read_csv(f'{D}/bitstamp_btcusd_1d.csv'); b['day'] = pd.to_datetime(b.ts, unit='s').dt.normalize()
    b = b.drop_duplicates('day').set_index('day').sort_index()
    c = pd.read_csv(f'{D}/coinbase_btcusd_1d.csv'); c['day'] = pd.to_datetime(c.ts, unit='s').dt.normalize()
    c = c.drop_duplicates('day').set_index('day').sort_index()
    idx = pd.date_range(b.index.min(), max(b.index.max(), c.index.max()), freq='D')
    px = b['close'].reindex(idx).ffill()           # Bitstamp is the valuation price for the whole history
    return px, c['close'].reindex(idx)


def cmd_sql():
    px, _ = prices()
    rows = ',\n'.join(f"STRUCT(DATE '{d.date()}' AS day, {v:.4f} AS close)" for d, v in px.items() if np.isfinite(v))
    sql = f"""-- Realized cap, daily deltas. Every output is valued at the Bitstamp daily close of the day it was created
-- (0 before {FIRST_PX.date()}); +value on the creation day, -value on the day it is spent. Cumulative sums in Python
-- give supply (BTC) and realized cap (USD) per day. Public chain data; no licence attaches.
WITH px AS (
  SELECT * FROM UNNEST([
{rows}
  ])
),
o AS (
  SELECT transaction_hash, `index`, CAST(value AS FLOAT64) AS value, DATE(block_timestamp) AS cday
  FROM `bigquery-public-data.crypto_bitcoin.outputs`
),
s AS (
  SELECT spent_transaction_hash AS transaction_hash, spent_output_index AS `index`, DATE(block_timestamp) AS sday
  FROM `bigquery-public-data.crypto_bitcoin.inputs`
  WHERE spent_transaction_hash IS NOT NULL
),
j AS (
  SELECT o.cday, s.sday, o.value, IFNULL(p.close, 0.0) AS p0
  FROM o LEFT JOIN s USING (transaction_hash, `index`)
  LEFT JOIN px p ON p.day = o.cday
),
ev AS (
  SELECT cday AS day, SUM(value) AS d_sat, SUM(value * p0) AS d_usd_sat FROM j GROUP BY day
  UNION ALL
  SELECT sday AS day, -SUM(value) AS d_sat, -SUM(value * p0) AS d_usd_sat FROM j WHERE sday IS NOT NULL GROUP BY day
)
SELECT day, SUM(d_sat) / 1e8 AS d_supply_btc, SUM(d_usd_sat) / 1e8 AS d_realized_usd
FROM ev GROUP BY day ORDER BY day
"""
    open(f'{D}/realized_cap.sql', 'w').write(sql)
    print(f'wrote {D}/realized_cap.sql ({len(sql) / 1024:.0f} KB, {px.notna().sum()} price days)')


def cmd_build():
    px, cb = prices()
    h = json.load(open(f'{D}/hashrate_all.json'))['hashrates']
    hr = pd.DataFrame(h); hr['day'] = pd.to_datetime(hr.timestamp, unit='s').dt.normalize()
    hr = hr.drop_duplicates('day').set_index('day')['avgHashrate'].astype(float) / 1e12          # H/s -> TH/s (Coin Metrics' unit)
    rc = pd.read_csv(f'{D}/realized_daily.csv'); rc['day'] = pd.to_datetime(rc.day)
    rc = rc.set_index('day').sort_index()
    idx = pd.date_range(min(hr.index.min(), rc.index.min()), max(px.index.max(), rc.index.max()), freq='D')
    out = pd.DataFrame(index=idx)
    out['HashRate'] = hr.reindex(idx)
    out['SplyCur'] = rc.d_supply_btc.reindex(idx).fillna(0).cumsum()
    out['CapRealUSD'] = rc.d_realized_usd.reindex(idx).fillna(0).cumsum()
    out['PriceUSD'] = px.reindex(idx)
    out['CapMrktCurUSD'] = out.SplyCur * out.PriceUSD
    out['CapMVRVCur'] = out.CapMrktCurUSD / out.CapRealUSD.where(out.CapRealUSD > 0)
    out.loc[out.index > rc.index.max(), ['SplyCur', 'CapRealUSD', 'CapMrktCurUSD', 'CapMVRVCur']] = np.nan   # beyond the chain snapshot
    out.index.name = 'time'
    out.reset_index().to_csv(f'{D}/own_btc_daily.csv', index=False)
    print(f"wrote {D}/own_btc_daily.csv: {idx.min().date()} -> {idx.max().date()}; realized cap through {rc.index.max().date()}")
    print(f"  latest: supply {out.SplyCur.dropna().iloc[-1]:,.0f} BTC, realized cap ${out.CapRealUSD.dropna().iloc[-1] / 1e9:,.1f}B, MVRV {out.CapMVRVCur.dropna().iloc[-1]:.3f}")
    pre = rc[rc.index < FIRST_PX]; print(f"  outputs created before {FIRST_PX.date()} and never spent: {pre.d_supply_btc.sum():,.0f} BTC net — valued at 0 (would be < ${pre.d_supply_btc.sum() * 11 / 1e6:,.0f}M at the first Bitstamp print)")
    # comparison against Coin Metrics
    cm = pd.read_csv('flow_data/ext/cm_btc_daily.csv'); cm['time'] = pd.to_datetime(cm.time, utc=True).dt.tz_localize(None)
    cm = cm.set_index('time')
    for c in ('HashRate', 'CapMVRVCur', 'PriceUSD'): cm[c] = pd.to_numeric(cm[c], errors='coerce')
    both = out.join(cm, rsuffix='_cm', how='inner').dropna(subset=['CapMVRVCur', 'CapMVRVCur_cm'])
    print(f"\n  vs Coin Metrics on {len(both):,} overlapping days ({both.index.min().date()} -> {both.index.max().date()}):")
    for a, b_, lab in (('HashRate', 'HashRate_cm', 'hash rate'), ('PriceUSD', 'PriceUSD_cm', 'price'), ('CapMVRVCur', 'CapMVRVCur_cm', 'MVRV')):
        x, y = both[a], both[b_]; r = np.corrcoef(np.log(x), np.log(y))[0, 1]; ratio = (x / y)
        print(f"    {lab:<10} log-corr {r:.4f}   ratio own/CM median {ratio.median():.4f}  [5%, 95%] [{ratio.quantile(.05):.4f}, {ratio.quantile(.95):.4f}]")
    cbx = cb.reindex(both.index); ok = cbx.notna()
    print(f"    Bitstamp vs Coinbase close, same days: median |diff| {((both.PriceUSD[ok] / cbx[ok] - 1).abs().median() * 100):.3f}%")
    for thr, lab in ((1.0, '<1'), (3.0, '>3')):
        m_own = both.CapMVRVCur < thr if thr == 1 else both.CapMVRVCur > thr
        m_cm = both.CapMVRVCur_cm < thr if thr == 1 else both.CapMVRVCur_cm > thr
        agree = (m_own == m_cm).mean()
        print(f"    MVRV {lab}: own {int(m_own.sum())} days, CM {int(m_cm.sum())} days, day-level agreement {agree:.4f}")


if __name__ == '__main__':
    {'sql': cmd_sql, 'build': cmd_build}[sys.argv[1]]()
