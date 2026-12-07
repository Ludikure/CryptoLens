# Whale exchange flows from the public chain — FEASIBILITY (step 1 of 2)

> **2026-12-07: the BigQuery dataset `whale_flows` has been DELETED** (the user wants zero cloud cost). The flattened copies of every table are local in `ml-training/flow_data/ext/whale/local/` (`flat_*.csv.gz`) and `cache/`, and the whole pipeline runs from them. Re-extracting would scan ~400 GB.

**Status: feasibility only, 2026-12-07. No price data was read at any point** — no returns, no price joins,
no "does it work" look. The Coin Metrics file used for coverage was fetched with the flow columns only.
Step 2 (a pre-declared test of whether these events predict BTC) has not been written.

Related: [[exchange-flow-direction]] (Coin Metrics DAILY aggregate flows — inconclusive),
[[exchange-flow-mechanism]] (closed as a lead), [[flow-positioning-direction]], [[edge-methodology]],
[[rejected-hypotheses]].

## The question

Can the public Bitcoin blockchain tell us, to the hour, when large holders move a lot of BTC into or out of
exchanges, per exchange, at >= 100 / 500 / 1,000 BTC — using only labels knowable at the time? The daily
Coin Metrics aggregate has been tested; the per-event, sub-daily, size-filtered, per-exchange version never
has.

## Verdict (short)

**Buildable, with three limits that a test must be designed around, not around which it can be tuned.**

1. **Coverage is partial and falling.** Our large-transfer inflows are 33% of Coin Metrics' inflow volume
   over 2020-26 (>= 100 BTC events), falling from 45-57% in 2021-22 to 19% in 2026. **Coinbase — the largest
   US venue and the custodian of most spot-ETF coins — publishes no addresses and is absent from every public
   list**, so its flows (and all ETF flows) are invisible. Daily correlation with Coin Metrics: 0.56 inflows,
   0.55 outflows (levels), 0.45 / 0.44 day-on-day, **0.23 for net flow**. The labelled addresses hold
   1.72 M BTC today, 71% of Coin Metrics' 2.44 M exchange supply (different wallet sets: ours has Robinhood,
   lacks Coinbase).
2. **Point in time is a different series.** Of full-history inflows >= 100 BTC, 57% are recognisable at the
   block, 84% within 24 h, 11.5% never (point-in-time rules); for Kraken only 24% at the block. Of
   point-in-time outflows >= 100 BTC, **22% are later shown to be the exchange's own change** (the change
   trap) and 5% are deposits into another exchange.
3. **Per-transaction size is the wrong unit.** Whales split: Galaxy Digital's 2025-07-25 sale arrived as
   71 deposits of 200-400 BTC in 4.5 hours (19,189 BTC; 17,475 of it from one sender cluster) and produced
   **zero** >= 1,000 BTC events. Events must be aggregated by sender cluster x hour.

With those handled, the testable set is roughly **1,900 point-in-time inflow episodes >= 1,000 BTC
(sender-cluster x exchange x hour aggregates, senders recently paid by an exchange removed) into the nine
large labelled exchanges, on 890 days / 309 weeks** — but 79% of them fall in 2020-22, and 2024-26
contribute 80-100 a year. See "Viability" at the end.

## What was built

| step | script | output |
|---|---|---|
| BigQuery wrapper: dry-run every query, budget check, `--maximum_bytes_billed`, ledger | `ml-training/whale_bq.py` | `flow_data/ext/whale/bq_ledger.csv` |
| The one expensive pass: every tx since 2020-01 moving >= 99 BTC in total | `ml-training/whale_extract.py` | BigQuery `whale_flows.extract_*` (9 tables) |
| Free download (tabledata.list, no query bytes) | `ml-training/whale_download.py` | `flow_data/ext/whale/local/flat_*.csv.gz` |
| Numpy caches | `ml-training/whale_prep.py` | `flow_data/ext/whale/cache/` |
| Seed labels from public sources | `ml-training/whale_labels.py` | `labels_seed.csv` |
| Expansion + point-in-time labels (chronological passes) | `ml-training/whale_flows.py` | `cache/lab_*.npy`, `tau_pit.npy`, `entities.csv` |
| Events, hourly series, full vs PIT | `ml-training/whale_events.py` | `events_full.csv.gz`, `events_pit.csv.gz`, `hourly_events.csv.gz`, `daily_totals.csv`, `events_summary.json` |
| Coin Metrics coverage | `ml-training/whale_coverage.py` | `coverage_summary.json` |
| Extra statistics (delay by exchange, concentration, ETF) | `ml-training/whale_stats.py` | `stats_summary.json` |
| Full vs PIT set comparison | `ml-training/whale_pit_compare.py` | `pit_compare.json` |
| Episode counts (cluster x hour aggregates) | `ml-training/whale_episodes.py` | `episodes_summary.json` |
| Independent check against WalletExplorer | `ml-training/whale_we_check.py`, `whale_we_counterparty.py` | `we_check_summary.json`, `we_event_sample.csv`, `we_counterparty_summary.json` |
| Current balances of labelled addresses | `ml-training/whale_balances.py` | `balances_summary.json` |

All data paths are under `ml-training/flow_data/ext/whale/` (gitignored; checked with `git check-ignore`).

### Why ">= 99 BTC total output"

It catches every transaction with an output >= 100 BTC **and** every transaction that *spends* >= 100 BTC
(a sweep of a large deposit, a consolidation), since outputs = inputs - fee. It reads only `outputs.value`,
which the SELECT reads anyway, so the filter costs no bytes. Inputs are kept in full (aggregated by address),
because the sender side decides the classification; outputs >= 0.1 BTC are kept with their position, smaller
ones as a count and a sum.

## BigQuery ledger (budget 500 GB; nothing billed in December before this run)

Every query was dry-run first; runs carried `--maximum_bytes_billed`.

| query | dry run GB | billed GB | cumulative GB |
|---|---:|---:|---:|
| latest-block check (blocks view, 4 months) | 0.024 | 0.010 | 0.01 |
| pilot extract, 2021-06 | 3.249 | 3.021 | 3.03 |
| extract 2020 | 42.625 | 42.389 | 45.42 |
| extract 2021-01..05 | 19.485 | 19.249 | 64.67 |
| extract 2021-07..12 | 20.850 | 20.614 | 85.28 |
| extract 2022 | 43.486 | 43.250 | 128.53 |
| extract 2023 | 63.715 | 63.479 | 192.01 |
| extract 2024 | 73.735 | 73.498 | 265.51 |
| extract 2025 | 64.341 | 64.105 | 329.61 |
| extract 2026 (to 2026-12-07 17:23 UTC) | 66.090 | 66.090 | 395.70 |
| counts on own extract | 1.415 | 1.416 | 397.12 |
| flatten txs / inputs / outputs / address dictionary (own extract) | 3.363 | 3.365 | **400.48** |

**Total billed: 400.48 GB.** A design trap found by dry-running: `ARRAY_LENGTH(t.inputs)` reads every input
sub-field including scripts (8.6 GB for one month against 0.3 GB for `input_count`); with it the full extract
would have been 1,337 GB. Balance queries over the full UTXO history were not affordable and were not run.

**Extract:** 3,674,413 transactions in 9 tables, 1.86 GB (`whale_flows.extract_2020` … `extract_2026`,
location US), plus four flattened tables (1.77 GB) — 3.6 GB of storage, about $0.07/month; the flat tables
can be deleted. 14.3 M input rows, 10.7 M kept outputs, 9,995,537 distinct addresses. Downloaded for free
through tabledata.list (8 workers, ~6 minutes).

## Sources and seed address counts

| source | what it is | BTC addresses |
|---|---|---:|
| `okx_por` | OKX proof-of-reserves CSV (signed "I am an OKX address"), snapshots 2026-06-19 and 2026-11-01, `static.okx.com/cdn/okx/por/chain/` | 6,724 |
| `binance_por` | Binance PoR address API (`www.binance.com/bapi/apex/v1/public/apex/market/por/address`); `createTime` = date added | 106 |
| `bybit_por` | Bybit monthly PoR CSV (`api2.bybit.com/common-static/por/bybit_por_YYYYMM.csv`), 2025-07 → 2026-12 (earlier months not served) | 26 |
| `htx_por` | HTX (Huobi) PoR CSV, every commit of `github.com/huobiapi/Tool-Node.js-VerifyAddress` (2022-12 → 2026-11) | 16 |
| `bitstamp_wt` | Bitstamp wallet-transparency API (`www.bitstamp.net/api/v2/wallet_transparency/`) | 482 |
| `defillama` | DefiLlama-Adapters CEX address book, commit `e46fdf7`, parsed as text (comments stripped). Secondary: compiled from exchange PoR pages and submissions | 1,734 |
| `bitwise_etf` | Bitwise BITB "Bitcoin Holding Addresses", bitbetf.com via 4 Wayback snapshots (2024-02 → 2025-07); category ETF custody, not exchange | 123 |
| **unique** | | **9,036** |

Per entity (seeds listed / found in the extract): OKX 6,902 / 4,162; Bitstamp 482 / 274; Bitkub 241 / 109;
BitMEX 230 / 205; OSL 218; KuCoin 162 / 160; Binance 117 / 110; Bybit 29 / 25; Gate 27 / 21; HTX 19 / 13;
Deribit 17 / 16; Kraken 16 / 16 (DefiLlama only); Crypto.com 8 / 8; Gemini 4 / 4; Bitfinex 3 / 3; Robinhood
3 / 3; ~60 small exchanges with 1-37 each; non-exchange spot-check entities (Mt. Gox trustee 79, US
government seizures 10, El Salvador 1). Seeds found in the extract: 5,532.

**Not available from any public, no-login source:** Coinbase (exchange, Prime, Custody), Gemini beyond 4
addresses, Kraken's own list (Kraken's PoR is a Merkle audit with no addresses), Upbit, Bithumb. Coinbase's
cbBTC reserve JSON returned 403 to a script and was not pursued. WalletExplorer's terms were checked
(walletexplorer.com/info and /api: free JSON API, no key, "no limits… put a bigger delay when the server
returns an error"); it was used only for validation, gently, and it began refusing connections near the end
of the counterparty step, which was stopped there.

## Label expansion — what worked, what had to be thrown out

All rules run as a **chronological pass** over the 3.67 M transactions, so every label carries the time it
first became knowable from the chain (`tau`). CoinJoin-like transactions are excluded from common-input
linking: 22,846 (9,425 with >= 3 equal outputs from >= 3 input addresses; 13,771 Wasabi-2-like with >= 30
inputs and >= 30 outputs).

- **Common-input ownership (CIOH)** from the seeds labels **1,469,137 addresses** (point-in-time final),
  with **zero** cases of one transaction spending inputs of two different exchanges. Validated against
  WalletExplorer's whole-chain clustering: random CIOH samples of our Kraken cluster are in WE's
  "Kraken.com" wallet 59/60, Binance 60/60 "Binance.com", HTX 60/60 "Huobi.com-2". **The 948 k-address
  Kraken cluster hangs on a single DefiLlama seed** (`bc1qcds58…`); the other 15 Kraken seeds are
  singleton cold wallets — WE independently confirms the cluster, but it is one point of failure.
- **Sweep rule** (deposit addresses): a transaction whose inputs carry no label and whose outputs all go to
  ONE exchange's internal wallets (a seed wallet, or a labelled address that has been an input of a >= 3-output
  transaction), allowing one never-seen change output of the inputs' script type and dust, makes its inputs
  that exchange's deposit addresses. Customers deposit to deposit addresses, not to internal wallets, so
  value sent to an internal wallet is the exchange moving its own coins. Guard: the input never paid a
  non-exchange address before. **Labels from this rule are terminal** — they never merge clusters.
  Point-in-time: 16,789 sweeps, 73,216 deposit-only labels; full history adds 27,602. Total exchange labels
  (full): **1,569,744, of which 105,263 deposit addresses.**
- **Thrown out, with numbers** (a transaction spending inputs of two different exchanges is the tell):
  - *Peel-chain rule, loose* (any unlabelled output of an exchange transaction that later spends into a
    >= 10-output batch is that exchange's hot wallet) together with deposit labels that merge clusters:
    209,382 chain unions and **36,559 transactions spending two exchanges' inputs** (Binance–Bitfinex
    14,095, Binance–OKX 7,461, Bitfinex–Gemini 2,033 …). Another exchange's deposit address that receives a
    withdrawal and is then spent inside that exchange's payout batch looks exactly like a peel chain.
  - *Peel-chain rule, strict* (only never-seen, same-script-type, largest outputs): still 891-1,339 conflict
    transactions, and with merging deposit labels it **relabelled the 932 k-address Kraken cluster as OKX**
    (1.52 M "OKX" addresses). Off.
  - *Deposit labels that merge clusters*, peel chain off: 498 conflict transactions, traced to addresses that
    receive withdrawals from several exchanges and deposit into others (market-maker / OTC behaviour): once
    called one exchange's deposit address they were merged with everything they touched. Fixed by making
    deposit labels terminal (0 conflicts since).
  - *30-day freshness guard* on sweep inputs, and no change output allowed: left 27,594 transfers of >= 100
    BTC into Binance's hot wallet `1NDyJt…` in 2020-21 (27,478 of them exactly 100 BTC, with one change
    output) as "inflows" — Binance consolidating its own deposits in 100 BTC chunks. Off; with one change
    output allowed, 6,968 of them remain inflows.
- **Remaining sweep-rule error, measured:** 7 of 60 sampled HTX deposit labels sit in WE's
  "CoinPayments.net" wallet (a payment processor), i.e. ~12% false deposit calls there; other exchanges'
  deposit samples are unnamed in WE (WE names few post-2016 services) and cannot be checked this way.

## Events

Definitions (`whale_events.py`): an **inflow** is a transaction whose inputs carry no exchange label sending
value to exchange E (one event per transaction and exchange, amount = sum to E); an **outflow** is an
exchange-labelled transaction paying an address with no exchange label (one event per output). E→E is
internal (removed); E1→E2 is cross-exchange (reported, not counted). Government, Mt. Gox and ETF-custody
labels count as non-exchange counterparties. **Full history**: final labels, stamped at the block.
**Point in time (PIT)**: an address's label counts from its `tau`; an outflow is stamped at the block with
labels known then; an inflow is stamped at r = max(block, tau of its exchange outputs), provided its inputs
are still not known exchange addresses at r.

### Counts per year (events; 2026 = to 2026-12-07)

| mode | dir | thr BTC | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | total |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | in | 100 | 14,683 | 16,731 | 13,193 | 9,606 | 11,801 | 10,792 | 5,713 | 82,519 |
| full | in | 500 | 1,521 | 1,978 | 2,316 | 578 | 740 | 611 | 518 | 8,262 |
| full | in | 1,000 | 539 | 862 | 1,247 | 246 | 239 | 223 | 149 | 3,505 |
| full | out | 100 | 19,318 | 22,344 | 16,254 | 10,533 | 16,057 | 14,237 | 6,894 | 105,637 |
| full | out | 500 | 1,686 | 2,561 | 2,964 | 739 | 975 | 742 | 526 | 10,193 |
| full | out | 1,000 | 436 | 1,027 | 1,432 | 138 | 251 | 292 | 171 | 3,747 |
| PIT | in | 100 | 13,654 | 12,295 | 10,591 | 7,918 | 21,982 | 11,230 | 5,802 | 83,472 |
| PIT | in | 500 | 1,430 | 1,667 | 1,792 | 499 | 1,239 | 646 | 536 | 7,809 |
| PIT | in | 1,000 | 507 | 700 | 926 | 227 | 482 | 250 | 151 | 3,243 |
| PIT | out | 100 | 20,429 | 15,075 | 12,671 | 7,331 | 23,294 | 19,939 | 7,079 | 105,818 |
| PIT | out | 500 | 2,001 | 2,085 | 2,399 | 622 | 1,238 | 1,121 | 579 | 10,045 |
| PIT | out | 1,000 | 632 | 708 | 1,102 | 182 | 395 | 458 | 198 | 3,675 |

Per exchange (full, >= 100 BTC, inflows / outflows over 2020-26): Binance 27,125 / 25,661; Kraken 25,864 /
40,196; OKX 6,977 / 9,012; Gemini 6,745 / 8,857; HTX 4,962 / 7,550; Bitfinex 3,373 / 3,818; Bybit 1,830 /
2,004; Deribit 988; Bitstamp 629; Crypto.com 566 / 2,650. HTX falls from 2,282 inflows in 2020 to 3 in 2026 —
its published list covers almost none of its current wallets.

**Hourly series:** `hourly_events.csv.gz` (462,566 rows: hour, mode, direction, threshold, exchange or ALL,
count, BTC). **Independence:** at >= 100 BTC the events form 8-20 continuous "episodes" (gap > 24 h) over seven
years — they are a background, not events. At >= 1,000 BTC: 3,505 full inflows on 2,761 distinct hours and
1,246 days; distinct sender clusters 2,509, top-10 share 14%.

**Episodes (PIT, aggregated by counterparty cluster x exchange x hour, threshold on the aggregate):**

| | episodes | days | weeks | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| in, all exchanges, >= 1,000 | 3,414 | 1,291 | 353 | 522 | 728 | 955 | 222 | 541 | 275 | 171 |
| in, nine major (not Kraken), >= 1,000 | 2,621 | 1,074 | 324 | 499 | 701 | 913 | 186 | 130 | 90 | 102 |
| out, nine major, >= 1,000 | 3,267 | 1,135 | 329 | 874 | 857 | 1,071 | 126 | 128 | 112 | 99 |
| in, nine major, >= 5,000 | 259 | 156 | 107 | 15 | 54 | 150 | 19 | 7 | 5 | 9 |
| **in, nine major, no recent-exchange-paid sender, >= 1,000** | **1,869** | **890** | **309** | 325 | 448 | 700 | 132 | 100 | 78 | 86 |
| in, nine major, no recent-exchange-paid sender, >= 5,000 | 194 | 126 | 85 | 9 | 41 | 113 | 13 | 6 | 3 | 9 |

"Nine major" = Binance, OKX, Bybit, Bitfinex, HTX, Gemini, Deribit, Crypto.com, Bitstamp. "No
recent-exchange-paid sender" drops inflows whose sender any labelled exchange paid in the previous 7 days
(point-in-time labels). The cluster key uses full-history CIOH components, so the aggregation itself carries
a little look-ahead.

## Full history vs point in time

| | >= 100 BTC | >= 1,000 BTC |
|---|---|---|
| full inflows also PIT inflows (at some time) | 87.5% | 77.8% |
| full inflows recognisable **at the block** | 56.5% | 52.5% |
| … within 1 h / 24 h / 7 d | 75% / 84% / 86% | 72% / 84% / 87% |
| median delay when late | 3.7 h | 1.7 h |
| never a PIT inflow | 11.5% (9,486) | 22% (777) |
| PIT outflows later shown to be the exchange's own change (change trap) | **21.6%** (22,885) | — |
| PIT outflows later shown to be deposits into another exchange | 4.9% (5,200) | — |
| full outflows that were PIT outflows | 73.5% | 69.1% |

By exchange (>= 100 BTC inflows recognisable at the block / within 24 h): Crypto.com 97% / 98%; Binance 93% /
98% (static, reused deposit addresses); Deribit 93% / 98%; Gemini 75% / 89%; HTX 61% / 87%; OKX 55% / 90%;
Bitfinex 45% / 96%; Bitstamp 76% / 79%; **Kraken 24% / 60%, 5,413 never** — Kraken's deposit addresses join
its cluster only when Kraken later co-spends them, sometimes years later (the Mt. Gox example below: 14
months).

The change trap at PIT can be guessed: "the output address has never been seen before" flags 94% of the
change but with 46% precision; adding "same script type as the exchange's inputs" or "largest output"
makes it worse (precision 24-30%, recall 5-14%). There is no clean point-in-time fix; a test must either
accept ~22% false outflows or use inflows only.

## Coverage against Coin Metrics (FlowInExNtv / FlowOutExNtv, 2020-01-01 → 2026-12-06)

| series | corr daily level | corr log | corr 7-day | corr day-on-day | share of CM volume |
|---|---:|---:|---:|---:|---:|
| full inflows, all extract rows | 0.587 | 0.738 | 0.646 | 0.474 | 37.3% |
| full inflows >= 100 | 0.562 | 0.684 | 0.621 | 0.451 | 33.3% |
| full inflows >= 1,000 | 0.393 | 0.404 | 0.449 | 0.300 | 12.5% |
| PIT inflows >= 100 | 0.194 | 0.663 | 0.373 | 0.102 | 32.1% |
| full outflows, all extract rows | 0.619 | 0.770 | 0.746 | 0.495 | 54.0% |
| full outflows >= 100 | 0.553 | 0.706 | 0.659 | 0.442 | 41.1% |
| full outflows >= 1,000 | 0.354 | 0.391 | 0.433 | 0.280 | 12.9% |
| PIT outflows >= 100 | 0.606 | 0.669 | 0.702 | 0.521 | 43.0% |
| net flow (in − out), full / PIT | 0.235 / 0.052 | | 0.221 / 0.125 | | |

Share of CM inflow volume by year (full, >= 100): 2020 30%, 2021 45%, 2022 57%, 2023 23%, 2024 25%,
2025 25%, 2026 19%. Our outflow share is higher than our inflow share (41% vs 33%), which is the change trap
and unlabelled internal hops showing up as extra outflows. PIT inflows correlate poorly at the daily level
(0.19) because late recognition moves volume to the day the deposit address is first swept.

**BTC held by labelled addresses:** 1.72 M BTC now, 71% of Coin Metrics' 2.44 M exchange supply (see the balance section).

## Spot checks against publicly reported transfers

| reported transfer | in our series? |
|---|---|
| Mt. Gox → Kraken, 48,641 BTC, 2024-07-16 (Arkham; Kraken confirmed receipt) | **Yes, full history**: tx `ef538385…bb35`, 08:12 UTC, 48,641.24 BTC to `3JQieEzc…`, Kraken inflow. **Not point in time**: `3JQie…` joins the Kraken cluster only on 2025-09-26, 14 months later |
| Mt. Gox → Bitstamp, "$130 M" via wallet `1MzhW…`, 2024-07-24 (CoinDesk/Arkham) | **Yes**, Bitstamp, same hour: Mt. Gox → `1MzhWA9s…` 2,869 BTC at 06:16 UTC; `1MzhW` then paid 1,979 BTC (= $130 M) to a Bitstamp address and 890 BTC to Bitstamp's own published wallet `3DgJ7MPG…` at 06:24. Our sweep rule calls `1MzhW` a Bitstamp deposit address, so the event is the 06:16 transfer of 2,869 BTC (PIT: recognised the same day). Same pattern on 2024-07-23 (`1JKMSShP…`, 2,871 BTC) |
| Mt. Gox → Bitstamp, ~1,265 BTC, 2024-08-21 (The Block) | **Yes, full history**: tx `742bcd11…`, 08:49 UTC, 1,264.70 BTC, Bitstamp. **PIT**: recognised 2025-08-29 |
| US government (Silk Road) → Coinbase Prime, 10,000 BTC, 2024-08-14 (Arkham) | **No.** In the extract (tx `a224c165…`, 15:38 UTC, 10,000 BTC to `33JEEid2…`, then 9,448.92 BTC to `3MqUP6G1…` at 16:05) but Coinbase is unlabelled, so no event. This is the Coinbase blind spot |
| Galaxy Digital selling a 2011-era whale's coins, ~10,000 BTC to Binance, OKX, Bybit on 2025-07-25 (Lookonchain; ~30,000 BTC per Arkham) | **Yes, direction / exchanges / hours**: 71 deposits of 200-400 BTC between 01:55 and 06:19 UTC, 19,189 BTC (17,475 from one sender cluster): Binance 7,076, Bybit 4,370, OKX 4,128, Bitstamp 2,725, Gemini 577, Kraken 314. **Zero >= 1,000 BTC events** — only cluster-hour aggregation sees it. PIT: Binance / OKX / Bitstamp at the block, Bybit 4-8 h late |

## ETF custody (2024 onward)

**Not separable from public information, except for one fund for one period.** Bitwise (BITB) published its
holding addresses on bitbetf.com from January 2024 (still listed in a July 2025 snapshot) and later replaced
the list with daily third-party attestation;
four Wayback snapshots give 123 addresses (120 appear in the extract). They received 113 k / 138 k / 117 k BTC
in 2024 / 2025 / 2026 in the extract (mostly reshuffling among the fund's own addresses), from 140 sender
clusters, all unlabelled (Coinbase Prime / Custody) except one transaction from an address our sweep rule had
called a Kraken deposit address (likely a false call). BlackRock, Fidelity, Grayscale, ARK and the others
publish no addresses; third-party attributions (Arkham) need a login. The daily ETF net creations published by
issuers are public, but only as aggregates. **In this series ETF flows do not appear at all**, because
Coinbase is unlabelled — which removes the ETF confusion and, with it, the largest US exchange.

## Independent check (WalletExplorer, sampled)

Counterparties of sampled events (largest input for inflows, recipient for outflows) against WE's own
whole-chain clustering and names:

| sample | same WE wallet as the exchange side (internal we missed) | counterparty named by WE | unnamed |
|---|---:|---:|---:|
| inflows >= 100 (400) | 2 | 2 (Kraken.com, CoinJoinMess) | 396 |
| inflows >= 1,000 (200) | 2 | 1 (Bitstamp.net) | 197 |
| outflows >= 100 (400) | 13 | 6 (Bitstamp.net 4, Poloniex, HaoBTC) | 381 |
| outflows >= 1,000 (200) | 11 | 0 | 189 |

So 0.5-5.5% of events are provably internal by a second clustering. "Unnamed" is not "whale": WE names almost
no post-2016 service. Size of the counterparty's WE wallet (total transactions), for 94 sampled inflows
>= 1,000 BTC: median 88 transactions; 49% have <= 20 (holder-like); 18% have >= 1,000 and 13% >= 10,000
(services: exchanges, custodians, OTC desks). Outflows: only 16 measured before WE started refusing
connections — not reported as a result. (`whale_we_counterparty.py` caches every response and can be resumed
later at a slower rate; `we_counterparty_summary.json` was written from the cached 71 wallets.)

## Pitfalls found

1. **Partial labelling of an exchange creates flows in both directions.** Any internal wallet we do not
   know turns the exchange's own movements into an inflow and an outflow (the Binance 100 BTC chunks above;
   6,968 still counted). **21.7% of full-history inflows >= 100 BTC (17.2% at >= 1,000) come from a sender
   that the SAME exchange paid within the previous 7 days** — internal hops through an unlabelled address,
   or customers' round trips; 16.8% (5.8%) from a sender another labelled exchange paid within 7 days.
   Only 61.5% (76.9%) have neither. This is point-in-time computable and should be a pre-declared filter.
2. **Change outputs** (above): 22% of PIT outflows >= 100 BTC.
3. **Deposit addresses are recognisable only after the sweep**, and at Kraken often only after a later
   co-spend; Binance's static deposit addresses are the opposite (93% at the block once seen).
4. **Proof-of-reserve lists are snapshots of current wallets.** HTX's list covers almost nothing of its
   2020-22 activity; OKX's list includes thousands of dust deposit addresses (treated as deposits, not
   wallets). Coverage therefore changes with time for reasons unrelated to flows.
5. **One seed can carry a million labels** (the Kraken cluster). A wrong seed would silently relabel a
   cluster; the peel-chain rule showed how easily that happens.
6. **Services look like whales.** A large share of "whale" counterparties are services (>= 18% of sampled
   >= 1,000 BTC inflows by WE wallet size; the unlabelled Coinbase is the largest).
7. **Thresholds per transaction miss split deposits** (Galaxy) and count batched consolidations.
8. **Seed provenance:** DefiLlama is secondary and commit-pinned; a few regex-extracted strings in its file
   are not valid addresses (see the balance step).

## Viability of a pre-declared test (my judgement)

**Viable only as a narrow test, and the coverage limits must be stated as part of its claim.**

- **Use point-in-time labels only.** Full-history labels move 11-22% of large inflows and 25-30% of large
  outflows; a test on them would use information that arrived up to two years later.
- **Inflows, not net flow.** Outflows carry the ~22% change trap with no point-in-time fix, and net flow
  correlates 0.05 (PIT) with Coin Metrics.
- **Unit: counterparty-cluster x exchange x hour, aggregated, >= 1,000 BTC** (>= 5,000 as a secondary arm).
  Stamp at the PIT recognition time, not the block.
- **Exchanges: the nine major ones with fast recognition; exclude Kraken** (24% at the block) — or analyse it
  separately as a delayed signal.
- **Drop counterparties that are services**: senders paid by the same exchange within 7 days (hops; 17% of
  >= 1,000 BTC inflows), senders paid by another labelled exchange within 7 days (6%), and clusters above a
  pre-declared size/activity bound, all computed point in time.
- **Sample size and power.** With the filters, 1,869 inflow episodes on 890 days / 309 weeks for 2020-26
  (1,473 of them in 2020-22; 78-132 a year since 2023); at >= 5,000 BTC, 194 episodes on 85 weeks. Per
  [[edge-methodology]], power must be computed from weeks, not episodes. The composition drift (falling
  coverage, HTX vanishing, Coinbase absent) makes a regime split (2020-22 vs 2023-26) mandatory, and the
  second half alone is thin (~400 episodes).
- **Holdout:** keep 2026 (or the last 12 months) unopened; this feasibility did not look at prices at all,
  so the whole period is still unseen for the price question.
- **What it can never test:** Coinbase / ETF flows, and anything below the 99 BTC per-transaction extract
  floor.

## Balances (BTC held now by labelled addresses vs Coin Metrics SplyExNtv)

`whale_balances.py`, blockchain.info `balance` endpoint (100 addresses per request, 10 s apart), 2026-12-07:
every seed except OKX's dust deposit addresses (OKX's own snapshot puts those at 601 BTC in total), plus the
1,000 non-seed labelled addresses that received the most in the last 180 days.

| | BTC |
|---|---:|
| exchange seeds | 1,624,720 |
| + 1,000 most active expanded addresses | **1,717,435** |
| Coin Metrics SplyExNtv, 2026-12-06 | 2,435,596 |
| ratio | **71%** (65% without Robinhood's 140,853, a broker) |

By exchange: Binance 721,654; Bitfinex 195,521; OKX 182,588 (+601 dust); Robinhood 140,853; Bybit 76,104;
Gemini 69,939; Deribit 46,853; Bitstamp 45,138; Crypto.com 38,642; Kraken 30,714 (a floor — its holdings are
spread over a 948 k-address cluster that was only sampled); Bitget 27,735; Gate 27,324. Non-exchange: US
government (Silk Road) 69,370; Bitwise BITB 32,334. The two vendors' sets are not nested — ours includes
Robinhood and lacks Coinbase — so the ratio says the label set holds a supply of the right order, not that it
covers 71% of the same wallets. Three DefiLlama strings matched the address pattern but are not valid
addresses (truncated in the source); they never appear on chain.

## Sources for the spot checks and the ETF section

- Mt. Gox → Kraken: [The Block, 2024-07-16](https://www.theblock.co/post/305546/mt-gox-movements-3-billion-usd),
  [The Block, Kraken confirms](https://www.theblock.co/amp/post/305608/mt-gox-creditors-say-kraken-received-bitcoin-from-trustee-payouts-anticipated-in-7-14-days)
- Mt. Gox → Bitstamp via `1MzhW…`: [CoinDesk, 2024-07-24](https://coindesk.com/business/2024/07/24/mt-gox-moves-3b-bitcoin-to-new-wallet-130m-to-bitstamp-exchange)
- Mt. Gox → Bitstamp, 2024-08-21: [The Block](https://www.theblock.co/post/312351/mt-gox-transfers-75-million-bitcoin-bitstamp)
- US government → Coinbase Prime, 2024-08-14: [The Block / Arkham](https://www.theblock.co/post/311214/nearly-600-million-in-seized-silk-road-bitcoin-sent-to-coinbase-wallet-arkham)
- Galaxy Digital, 2025-07-25: [The Block](https://www.theblock.co/news/markets/2025-07-25-whale-sells-billions-bitcoin-galaxy-364271),
  [crypto.news (Lookonchain figures)](https://crypto.news/bitcoin-reclaims-116k-despite-3-5b-galaxy-digital-dump/)
- Bitwise BITB addresses: [CoinDesk, 2024-01-24](https://www.coindesk.com/markets/2024/01/24/bitwise-becomes-first-spot-bitcoin-etf-provider-to-provide-wallet-address);
  replacement by attestation: [Yahoo Finance](https://finance.yahoo.com/news/bitwise-adds-proof-reserves-bitcoin-153855900.html)
- WalletExplorer API terms: walletexplorer.com/info and walletexplorer.com/api (read 2026-12-07)
