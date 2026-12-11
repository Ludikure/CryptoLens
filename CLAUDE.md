# CLAUDE.md — MarketScope (CryptoLens)

## Project Overview

MarketScope is an iOS app for multi-timeframe technical analysis of crypto and stock markets. It computes indicators locally, fetches market data from multiple providers, and sends it to Claude/Gemini AI for analysis with trade setups.

- **Bundle ID:** `com.ludikure.CryptoLens`
- **App Store name:** MarketScope
- **Version:** 1.2 (build 23)
- **Deployment target:** iOS 17.0
- **Xcode:** 16.0
- **Project generator:** XcodeGen (`project.yml`)
- **Xcode project:** `MarketScope.xcodeproj` (not `CryptoLens.xcodeproj`)

## Research Vault (`docs/research/`)

The empirical "why" layer — backtest findings, EV measurements, model decisions, and the
**rejected-hypotheses graveyard** — lives in `docs/research/` as linked markdown (start at
`docs/research/README.md`; openable as an Obsidian vault). **This doc (CLAUDE.md) is the
current-state operational reference; the vault is the deep archive + reasoning.** Before
re-proposing an experiment, check `docs/research/rejected-hypotheses.md`. When a research
finding changes, update the relevant note *and* the one-line summary here. Key entry points:
`edge-methodology`, `edge-direction-primitive`, `edge-crypto-direction-model`,
`edge-stock-direction-rejected`, `live-validation`, `ml-model-versions`, `ml-additive-heads`,
`strategy-targets-bands`, `rejected-hypotheses`.

## Build & Run

```bash
# Build (must specify project — two .xcodeproj exist)
xcodebuild -project MarketScope.xcodeproj -scheme MarketScope -destination 'generic/platform=iOS' build

# Generate project from project.yml (if changed — required after adding/removing files)
xcodegen generate

# Build + install on simulator
xcodebuild -project MarketScope.xcodeproj -scheme MarketScope -destination 'platform=iOS Simulator,id=<DEVICE_ID>' install DSTROOT=/tmp/MarketScope.dst && xcrun simctl install <DEVICE_ID> /tmp/MarketScope.dst/Applications/MarketScope.app
```

No tests exist. No package manager dependencies (no SPM, CocoaPods, or Carthage).

## Architecture

### Swift App (`CryptoLens/`)

```
App/            → CryptoLensApp.swift (entry), ContentView.swift (4-tab layout)
Services/       → Network services, data stores, push notifications, outcome tracking
Views/          → SwiftUI views (charts, indicators, alerts, settings, outcome dashboard)
Models/         → Data models (Candle, AnalysisResult, TradeSetup, TradeOutcome, etc.)
Indicators/     → Technical indicator computation (RSI, MACD, Bollinger, ADX series, etc.)
Analysis/       → Price action & positioning analyzers
ML/             → ML model JSONs + native tree evaluator (MLScoring.swift)
Utils/          → Constants, formatters, helpers, ViewHelpers (shared UI functions), MarketHours
Resources/      → Assets.xcassets, earnings_history.json, dark_pool_history.json
```

### Cloudflare Worker (`marketscope-worker/`)

TypeScript worker that proxies API calls, handles auth, push notifications (APNs), and alert checking via cron. Deployed to `marketscope-proxy.ludikure.workers.dev`. Cron runs every minute. Single file `src/index.ts` (~2,600 lines) holds the router, the cron orchestrator, and all endpoint handlers. Tests in `test/` exercise feature parity vs the iOS BacktestEngine at 1e-7 tolerance.

#### Endpoint inventory

Auth gate at `index.ts:158` routes through D1 validation for every endpoint EXCEPT the public ones listed below. All requests must carry `X-App-ID: marketscope-ios` regardless. POST body size capped at `MAX_BODY_BYTES` except `/history`.

| Path | Method | Auth | Purpose |
|---|---|---|---|
| `/` `/health` | GET | none | Liveness + remote diagnostics: `build` (GIT_SHA), `providers` (key presence), `liquidations` collector state, and since 2026-09-01 `snapshots.{oi,depth}` freshness of the two cron-written snapshot series (newest BTCUSDT row; `healthy` = under 45 min). `?probe=finnhub` / `?probe=liquidations` run live diagnostics on the box |
| `/register` | POST | X-App-ID only (IP rate-limited 3/24h) | Issue auth token for a new device; idempotent for existing device_id with valid token |
| `/pending-setups` | POST/GET | required | Register conditional setups for entry-zone touch monitoring |
| `/watchlist` | POST | required | Set symbols to monitor + ML thresholds (symbols are sanitized + uppercased) |
| `/analyze` | POST | required (60/min rate-limited) | Proxy AI provider call (Claude/Gemini/DeepSeek) with allowlist enforcement |
| `/outcomes` | POST/PUT/GET | required | Trade outcome capture, update closed-trade, fetch device history (optional symbol/model_version/prompt_version filters) |
| `/tracked-setups` | GET | required | Full per-device server-resolved setup/FLAT lifecycle rows (2026-07-09 cutover) — the iOS dashboard's data source. Registered by `/full-analysis`, resolved by the cron (`outcome-tracking.ts`) |
| `/liquidations` | GET | required | Per-symbol observed forced-liquidation aggregates + recent events (box websocket collector, 2026-07-10). Sampled feed — lower bounds |
| `/scores` | GET | required | Per-device score history (ML probability time series) |
| `/notifications` | GET | required | Per-device push notification log |
| `/performance` | GET | required | Per-symbol win/loss aggregate stats |
| `/ml-predict?symbol=…` | GET | required | Read ML prediction from `ml_preds:all` KV (5-min TTL, written by cron). Returns `{symbol, probability, probabilityH72, features, timestamp, isCrypto}` |
| `/notify-debug` `?symbol=…` | GET | required | Why no notification fired. Serves the cron's OWN recorded gate decisions (`notify_debug:all` KV, 15-min TTL) plus per-device gates (push token, watchlist, `notif_claims`, `autorun` guard). `blockedBy` names the FIRST closed gate; null = all open |
| `/auto-analysis?symbol=…` | GET | required | Cached result of a server-side auto-run (`autoanalysis:<symbol>` KV, 1h TTL, written by `runAutoAnalysis`). Same shape as `/full-analysis` + `at`; 404 when nothing cached. Read-only (no claim/delete) — iOS tracks consumption locally in `autoanalysis_seen_<SYM>` |
| `/ml-models/version` | GET | required | Model JSON metadata (version, features, trees, uploaded date) |
| `/history` | GET/POST | required; POST additionally requires `ADMIN_AUTH_TOKEN_SHA256` (5/5min rate-limit) | D1 candle archive read / upload from app backtest |
| `/macro` | GET | required | FRED economic data proxy |
| `/yahoo/quote` `/yahoo/summary` `/yahoo/options` | GET | required (cached 60s–10min) | Yahoo Finance proxy |
| `/tiingo/candles` | GET | required (cached 10min) | Tiingo stock candles |
| `/twelvedata/candles` `/twelvedata/quote` | GET | required (cached 10min) | TwelveData stock candles + quotes |
| `/alphavantage/intraday` | GET | required | AlphaVantage historical 1H fallback |
| `/finnhub/market-status` `/finnhub/*` | GET | required (cached 60s–1h) | Finnhub proxy (market status, analyst recs, earnings, news) |
| `/bls/actuals` | GET | none (public) | Today's released US actuals keyed by exact calendar title, each checked to be the month that release reports on (`src/econ-actuals.ts`: BLS for CPI/PPI/jobs, Census for retail sales). Since 2026-10-15 the same actuals are attached inside `fetchEconomicEvents`, so the prompt sees them too |
| `/derivatives` | GET | none (public) | Binance derivatives proxy (cached 5min) |
| `/spot` | GET | none (public) | Spot price (cached 60s) |
| `/candles/crypto` | GET | none (public) | Crypto candles (variable TTL) |
| `/sentiment` | GET | none (public) | Fear & Greed proxy (cached 10min) |
| `/darkpool?symbol=…` | GET | none (IP rate-limited 60/min) | FINRA dark pool ratio + Z-score |
| `/direction-accuracy` | GET | required | Live forward track record of the dual-gate direction model (universe-wide, not per-device). Overall accuracy + by-confidence-band + recent graded signals + pending count. Reads `direction_signals` D1 |
| `/ml-calibration` | GET | required | Live calibration of the ML *quality* model: realized goodR rate by predicted-probability bucket. Drift detector. Reads `ml_calibration` D1. `?market=crypto\|stock` filters to one model AND returns `curve` — the fitted live mapping (2026-08-21 PAV refit) the gates actually apply. Since 2026-10-11 `resolved` counts graded rows only (it was `COUNT(*)`), plus `retired` (rows that can never grade) and `newestGradedAt` — if that is over 7 days old every gate is serving RAW, by design |
| `/cron-health` | GET | none (public) | Dead-man's-switch: returns **503** when the cron heartbeat is stale (>10 min), 200 otherwise. Point an external uptime monitor here. Reads `cron:heartbeat` KV |
| `/basis` | GET | required | Cash-and-carry monitor (2026-08-23): live Coinbase dated nano-futures basis vs spot, annualized, net of fees, with liquidity gating and the margin-call buffer. **READ-ONLY — public market data, no orders, no trade-enabled credentials.** `?fee=` overrides the per-side assumption (default **0.0007** = the user's measured Coinbase Advanced 2 derivatives taker, futures legs only — the COVERED form against BTC already held; buying the spot leg costs 0.250%/side at the same tier). See `docs/research/funding-carry.md` |
| `/debug/features` | GET | required | Read `debug:<sym>_features` KV for parity investigation |
| `/debug/backfill-derivatives` | POST | required (X-App-ID gated) | One-off derivatives backfill from Binance to D1 |

**Cron-only operations (no endpoint):**
- `checkAllDeviceScores` (orchestrator) → `computeSymbolPredictions` (symbol pass, writes `ml_preds:all` etc.) → `processDeviceNotifications` (per-device gating + APNs)
- `archiveShortInterest` (daily FINRA pull → `short_interest_history` D1)
- `cleanupStaleDevices` (daily, 30-day inactivity sweep)
- `dedupe_old_setups` (in pending-setup loop)

#### D1 schema reference

Migrations under `marketscope-worker/migrations/*.sql`. **Note:** Some columns and the `pending_setups` table were added out-of-band (via `wrangler d1 execute`) and aren't in any migration file — flagged below. A fresh D1 created from `migrations/*.sql` alone would fail.

| Table | Created | Columns | Indexes |
|---|---|---|---|
| `devices` | 001 | device_id PK, push_token, auth_token, platform, created_at, last_seen | (primary key) |
| `alerts` | 001 | id PK, device_id FK, symbol, target_price, condition, note, triggered, triggered_at, created_at | `idx_alerts_device(device_id, triggered)` |
| `watchlist` | 001 | device_id+symbol PK, crypto_threshold, stock_threshold | (composite PK) |
| `score_history` | 001 | id PK, device_id FK, symbol, timestamp, daily_score, four_h_score, ml_probability, bias, notification_sent | `idx_scores_device_symbol(device_id, symbol, timestamp DESC)` |
| `trade_outcomes` | 001 + 003 + OOB | id PK, device_id FK, symbol, direction, entry_price, stop_loss, tp1, tp2, ml_probability, daily_score, four_h_score, conviction, opened_at, closed_at, outcome, pnl_percent, notes, model_version (003), **prompt_version (OOB — no migration)** | `idx_outcomes_device(device_id, opened_at DESC)`, `idx_outcomes_model(device_id, symbol, model_version)` (003), `idx_outcomes_prompt(device_id, prompt_version)` (006) |
| `notifications` | 001 | id PK, device_id FK, symbol, type, ml_probability, score, direction, sent_at | `idx_notif_device(device_id, sent_at DESC)` |
| `candles` | 001 | symbol+interval+timestamp PK, open, high, low, close, volume | `idx_candles_lookup(symbol, interval, timestamp DESC)` |
| `derivatives_history` | 001 + 002 + OOB | symbol+timestamp PK, funding_rate, open_interest, long_percent, taker_ratio, top_trader_long_pct (002), taker_buy_vol (002), taker_sell_vol (002), mark_price (002), index_price (002), basis_pct (002), **large_buy_vol (OOB)**, **large_sell_vol (OOB)**, **large_buy_count (OOB)**, **large_sell_count (OOB)** | `idx_deriv_lookup(symbol, timestamp DESC)` |
| `short_interest_history` | 004 | symbol+date PK, short_volume, total_volume, short_ratio, short_zscore | `idx_short_lookup(symbol, date DESC)` |
| `notif_claims` | 005 | push_token+symbol PK, expires_at | `idx_notif_claims_expires(expires_at)` |
| `pending_setups` | OOB (lazy `CREATE IF NOT EXISTS` at `index.ts:219`) | id PK, device_id, symbol, direction, entry, atr, ml_at_registration, expires_at, registered_at, notified | `idx_pending_setups_symbol`, `idx_pending_setups_device` (both lazy) |
| `tracked_setups` | OOB (lazy `ensureTrackedSetupsTable`, `outcome-tracking.ts`) | id TEXT PK (uuid), device_id, symbol, is_crypto, kind ('setup'\|'flat'), direction, entry/stop_loss/tp1/tp2, reasoning, price_at_setup, atr, ml_at_registration, conviction, model_version, prompt_version, archetype, setup_type, state, terminal, entry_hit(+_at), stop_hit, tp1_hit, tp2_hit, breakeven_activated, partial_taken, max_favorable, max_adverse, outcome, invalid_reason, flat_reason, false_flat, price_after, pending_expires_at, registered_at, resolved_at, last_checked_at, outcome_row_id, processed_through, realized_r | `idx_tracked_open(terminal, symbol)`, `idx_tracked_device(device_id, registered_at DESC)` |
| `direction_signals` | OOB (lazy `CREATE IF NOT EXISTS`, `ensureDirectionSignalsTable`) | id PK, symbol, fired_at, entry_price, ml_win, p_up, predicted_dir, model_version, is_crypto, resolve_at, resolved, exit_price, fwd_return, actual_dir, correct | `idx_dirsig_unresolved(resolved, resolve_at)`, `idx_dirsig_symbol(symbol, fired_at DESC)` (both lazy) |
| `liquidations` | OOB (lazy, `server/liquidations.ts`) | id PK, symbol, ts (ms), side ('long'\|'short' — the LIQUIDATED side), price, qty, notional | `idx_liq_symbol(symbol, ts DESC)`, `idx_liq_ts(ts)` |
| `oi_snapshots` | OOB (lazy CREATE in the cron, since 2026-06-03) | symbol+timestamp PK, open_interest, mark_price, funding_rate, long_percent, basis_pct — dense ~20-min snapshots for the future homemade liquidation heatmap | `idx_oi_snap(symbol, timestamp DESC)` |
| `depth_snapshots` | OOB (lazy CREATE in the cron, since 2026-07-10) | symbol+timestamp PK, mid, best_bid/ask, bid/ask USD depth within ±0.5/1/2% of mid, per-side actual span pct (truncation self-describing) — ~20-min cadence, crypto only | `idx_depth_snap(symbol, timestamp DESC)` |
| `ml_calibration` | OOB (lazy `CREATE IF NOT EXISTS`, `ensureCalibrationTable`) | id PK, symbol, is_crypto, logged_at, entry_price, atr_price, predicted_prob, resolve_at, resolved, fav_r, good_r | `idx_cal_unresolved(resolved, resolve_at)`, `idx_cal_symbol(symbol)` (both lazy) |

**Schema drift items** (low-severity, but flagged): `trade_outcomes.prompt_version`, four `derivatives_history.large_*` columns, and the entire `pending_setups` table aren't in any migration file. Consolidation to a `006_schema_drift.sql` is in the postponed-work doc.

#### KV blob inventory (`env.ALERTS` namespace)

Single Cloudflare KV namespace. All blobs JSON-encoded except where noted. TTLs are seconds.

| Key pattern | TTL | Written by | Read by | Content |
|---|---|---|---|---|
| `ml_preds:all` | 300 (5 min) | cron `computeSymbolPredictions` | `/ml-predict` endpoint | `{symbol: {symbol, probability, probabilityH72, features, timestamp, isCrypto}}` for all archive symbols |
| `ml_snapshots` | 86400 (24 h) | cron | cron next-tick | Per-symbol prev-bar values for rate-of-change deltas (dRsi/dAdx/hRsi etc.) |
| `prev_oi:all` | 86400 | cron | cron | Per-symbol last-bar OI for delta computation |
| `deriv_archive:all` | 14400 (4 h) | cron | cron | Per-symbol last derivatives-archive timestamp (D1 write gate) |
| `candles:all:1d` `:4h` `:1h` | 300 | cron (only on miss) | cron | Per-symbol candle arrays for cron reuse across ticks |
| `darkpool:latest` | (no TTL — daily refresh) | `archiveShortInterest` | `/darkpool` endpoint | FINRA dark pool ratios + Z-scores per symbol |
| `short_arch:last_date` | (no TTL) | `archiveShortInterest` | `archiveShortInterest` | Daily dedupe gate |
| `cleanup:last_date` | 86400 × 2 | `cleanupStaleDevices` | `cleanupStaleDevices` | Daily dedupe gate |
| `debug:<sym>_features` | 3600 (1 h) | cron (BTC/ETH/TSLA/NVDA only) | `/debug/features` | Features dict + mlProbability for parity investigation |
| `auth:<deviceId>` | 86400 × 90 (90 d) | `/register` | auth gate (D1 fallback) | Legacy KV auth token (D1 is primary; this is the fallback) |
| `device:<deviceId>` | (no TTL — legacy) | (legacy `/register`) | `getPushToken` (fallback) | Legacy device blob with push token |
| `watchlist:<deviceId>` | 86400 × 30 | `/watchlist` | cron device pass | Per-device watchlist + ML thresholds (cron reads from KV during migration) |
| `reg-ip:<ip>` | 86400 | `checkRateLimit` (in `/register`) | `checkRateLimit` | IP-based registration rate limit counter (3/24h) |
| `global:<deviceId>` | 60 | auth gate `checkRateLimit` | auth gate | Per-device global rate limit (60/min) |
| `analyze:<deviceId>` | 60 | `/analyze` | `/analyze` | Per-device AI proxy rate limit |
| `history-upload:<deviceId>` | 300 | `/history` POST | `/history` POST | Per-device candle upload rate limit (5/5min) |
| `darkpool-ip:<ip>` | 60 | `/darkpool` | `/darkpool` | Per-IP dark pool rate limit (60/min) |
| `yahoo:*` `tiingo:*` `twelvedata:*` `finnhub:*` `alphavantage:*` | 60–3600 | various provider proxies | same | Upstream API response caches |

The cron writes are batched to avoid KV write amplification: pre-2026-05 the cron wrote 4-5 blobs per symbol per minute (~76 × 5 × 60 = 22,800 KV writes/hour). Now batched per-cron blobs: 5 blobs total per minute regardless of symbol count.

#### Auth flow

1. **First launch:** iOS generates a `device_id` UUID, stores in UserDefaults under key `device_id`.
2. **Registration:** iOS calls `POST /register` with `X-App-ID: marketscope-ios`, `X-Device-ID: <uuid>`, and optionally `deviceToken` body for APNs. Worker writes `(device_id, push_token, auth_token)` row to D1 + KV mirror, returns `{authToken}`.
3. **Token storage:** iOS stores `authToken` in Keychain under `worker_auth_token`.
4. **Subsequent requests:** `PushService.addAuthHeaders(_:)` (`nonisolated` for thread-safety — see Concurrency Model section) adds three headers: `X-App-ID`, `X-Device-ID`, `X-Auth-Token`. Worker auth gate at `index.ts:158` validates the token against D1 (with KV fallback for legacy migration). Constant-time comparison via `timingSafeEqual()`.
5. **401 handling:** `AlertsStore.syncFromServer` and `PushService.syncAlerts` both treat a 401 response as a signal to call `PushService.handleAuthFailure()` — which clears the auth token, generates a NEW `device_id`, and re-registers. The old D1 row stays as an orphan; `cleanupStaleDevices` daily cron prunes them after 30 days inactivity.
6. **Cooldowns and gates** (notification + analyze + global rate-limit) are keyed by `push_token` rather than `device_id` for the notification path — iOS rotates `device_id` on auth recovery but the underlying physical device's APNs token stays stable, so push_token-keyed cooldowns correctly dedupe across rotated rows.

### Key Patterns

- **`AnalysisService`** (`@MainActor`, `ObservableObject`) is the central coordinator. Owns all network services, publishes results. Hooks into `OutcomeTracker` on each refresh.
- **`YahooFinanceService`** is an **actor** (not a class) — all calls require `await`.
- **`AlertsStore`** and **`FavoritesStore`** are `@MainActor` — all mutations must happen on main thread. `AlertsStore` has `processPendingBackgroundAlerts()` for bridging background-triggered alerts.
- **`Constants.customStocks`** and its accessors (`stock(for:)`, `asset(for:)`) are `@MainActor`.
- **Symbol selection** is unified in `AnalysisService.switchToSymbol()` — both `ContentView` and `FavoritePillsView` delegate to it. It handles cancellation of in-flight requests.
- **Indicator computation** happens in `IndicatorEngine.computeAll()` — pure functions, no side effects. Includes full MACD/ADX/volume ratio series for chart sub-panels. **In-progress candle is dropped at the top of `computeAll`** (if `last.time + interval > now`) so live price ticks don't mutate indicators between refreshes. Same logic mirrored in `marketscope-worker/src/index.ts` via `dropInProgress()`. **Chart candles are trimmed to last 50** in `computeAll` — use `fullDailyCandles` (returned from `fetchAndCompute`) for ML features, not `tf1.candles`.
- **`AnalysisHistoryStore`** serializes all disk I/O on a dedicated `DispatchQueue`.
- **`OutcomeTracker`** is a READ-ONLY display store since the 2026-07-09 cutover: the box registers every setup/FLAT at analysis time and resolves them on its per-minute cron (`marketscope-worker/src/outcome-tracking.ts`); iOS pulls `GET /tracked-setups` via `refresh()` and caches a snapshot in `~/Library/Caches/trade_outcomes/server_*.json` (legacy per-symbol archives merge in as terminal history). `refresh()` also publishes the rows into the `@MainActor` `TrackedSetupsSnapshot.shared`, which `WatchLevels.build` consults so the chart overlays drop a setup's Entry/Stop/TP lines once the server closes that row (matched by geometry; no match = still drawn).
- **Cache:** `AnalysisService` caches results per-symbol in memory (`resultsBySymbol`) and on disk (`~/Library/Caches/analyses/`). `loadCache` is `nonisolated` to avoid blocking main thread.

### Pre-Computed Flags (Swift → LLM)

The app pre-computes authoritative flags passed to the LLM in the `PRE-COMPUTED FLAGS` section of the user prompt. The LLM must not override these:

- **Regime**: TRENDING/RANGING/TRANSITIONING from ADX + MA alignment + BB squeeze. Staleness tracked via UserDefaults.
- **Bias Alignment**: Daily/4H/1H bias labels with counter-trend pullback detection.
- **Kill Conditions**: divergence_against_bias, counter_move_volume_exceeds, funding_supports_counter, macro_event_within_4h. Duration tracked in candles. Kills-clearing flags (divergence_weakening, volume_normalizing).
- **Macro Risk**: IMMINENT/NEARBY/UPCOMING/ON_HORIZON with conviction caps. **Since 2026-09-19 also IMMINENT for 4h AFTER an FOMC announcement** (`recentFomcAnnouncement`, `FOMC_POST_EVENT_HOURS` in `prompt.ts`; FOMC statement / Federal Funds Rate / projections / press conference — not minutes, not other releases), per `docs/research/fomc-surprise-btc.md`. The calendar feed is cached process-wide (15 min, honours Retry-After, last good copy on failure) — before that, FairEconomy's IP rate limit returned [] and silently disabled the guard.
- **Tagged Levels**: S/R, VWAP, POC/VAH/VAL with IN_PLAY/NEARBY/DISTANT proximity and ATR distance.
- **Structure Levels** (2026-05-29; strength tags neutralized 2026-05-31): 4H swing levels within 2× ATR of price, tagged with direction (RES above / SUP below), neutral `tested_Nx` count, and `FLIP` (appeared as both a recent swing high AND low). The former WORN_Nx_distrust / FRESH_1x_strongest_reaction / FLIP_ROLE-stronger *strength* tags were dropped after `ml-training/level_validation.py` (58k retests) showed test-count and flip do **not** predict hold-vs-break; the `entry_at_worn_level_4+_tests` conviction downgrade was removed too. The "levels are validated locations (+4.3pp vs random lines)" claim is **RETRACTED (2026-09-19, `docs/research/level-chart-lines.md`)**: its control kept only the <2% of random lines not near any past swing; against a random price at the same distance, swing levels hold −1.3pp (crypto) / −0.7pp (stock). The levels are no better than arbitrary prices; the prompt's use of them is flagged, not yet changed. Full finding: `docs/research/strategy-levels.md`. Target-selection still weights by test count (`AnalysisPrompt.swift:2156`) — flagged for a target-specific test.
- **Sector Strength** (stocks, 2026-05-29): `XLK OUTPERFORMING vs SPY (+1.8%) → risk-on tailwind` when relativeStrength1d + outperformingSector are set.
- **Insider Cluster** (stocks, 2026-05-29): `N buys in 30d from K officers ($X.XM total) — fundamental buy signal` when 3+ buys from 3+ distinct names (or 5+ sells from 4+ names for distribution signal).
- **Earnings Proximity** (stocks, 2026-05-29): Hard-wired into the Conviction Envelope, not advisory. 0–2d → moderateBlock (cap LOW = no trade); 3–7d → highBlock (cap MODERATE); 8–14d → downgrade tier (LLM applies).
- **Active Trade State** (continuous values, 2026-05-29): Replaces the older INTRA_24H/IN_PROFIT/UNDERWATER/FLAT buckets. Emits elapsed hours, PnL in R units, peak excursion R, TP1 % reached, ML delta from registration, milestone flags (T+24h crossed, TP1 hit, partial taken, BE-stop active), and a concrete `Action:` line keyed on actual R thresholds (≤ -0.7R → cut, ≥ +0.5R → trail to BE, etc.).
- **STOCH_CROSS** (2026-05-30, treatment-prompt-active = always since A/B collapse): Daily + 4H Stochastic RSI crossover direction ("bullish" / "bearish" / "none"). Co-equal direction primitive with bias alignment per the direction_primitive_sweep backtest. Four rules: (a) Stoch + bias agree → high-conviction, (b) Stoch + bias contradict → flag tension, cap MODERATE unless structural evidence supports bias, (c) bias MIXED + Stoch decisive + ML≥65 → Stoch overrides auto-FLAT (catalyst-driven case), (d) Stoch 'none' both TFs → bias drives. Backtest basis: dStoch + ML≥65 captured +0.190R EV on stocks (vs +0.079R bias-alone) and +0.998R on crypto top-10.
- **LONG_CONFIRMATION** (2026-05-30, stocks only): relStrengthVsSpy ≥ 1 AND dRsiDelta ≥ 1. PASS → unrestricted LONG; PARTIAL → cap LOW; FAIL → no LONG trade. Backtest: lifts aligned_bullish + ML EV from +0.122R to +0.171R, rescues stocks fold-5 (current bull) from −0.069R to +0.067R. Crypto has neither field — gate inactive (returns "n/a").
- **BB_EXTREME** (2026-05-30): When dBBPercentB ≤ 0.1 or ≥ 0.9, prompt emits explicit "DO NOT short this — fading band touches LOSES money (-0.052R EV)". Treat as continuation, not fade.
- **MACRO_CONTEXT** (2026-05-30): Labeled DXY / SPY / VIX state pulled from crossAsset + stockSentiment. Surfaces direction-relevant macro signals the LLM previously had to infer from raw numbers.
- **CRYPTO REGIME** (2026-05-30, crypto only): survivorship + leverage tail-risk overlay computed from the analyzed symbol's daily EMA200. BEARISH (price < 200D EMA AND 200D sloping down over last 20 daily bars) → caps LONG conviction at MODERATE + halve size, SHORTs unaffected; also adds `crypto_bear_regime_LONG_cap_MODERATE_halve_size` to the envelope downgrade list. WEAK (below 200D, slope not yet down) → one-line "LONGs need extra confirmation". Rationale: `edge_revalidate.py` showed the ML edge stays +EV in 2022-bear folds, but only on symbols that survived — the dataset has no delisted tokens, so a real leveraged bear is an unmodeled tail risk. Advisory + envelope downgrade, not a hard FLAT (the historical edge is real).
- **Conviction envelope treatment gates** (2026-05-30): aligned_bearish SHORTs gated by `isStock && ML≥70 && STOCH_CROSS bearish && regime TRENDING` (stock SHORTs lose in every backtest regime; crypto SHORTs are best cell, unrestricted). TRANSITIONING regime + aligned_bullish + ML≥65 + LONG_CONFIRMATION PASS → removes continuation-count + ML<70 highBlocks so HIGH conviction can fire.
- **Candle Close Timestamps**: Next 4H and Daily close times.

### Data Flow

1. User selects symbol → `switchToSymbol()` → `selectSymbol()` → `refreshIndicators()`
2. `refreshIndicators` fetches candles from Binance (crypto) or Yahoo/TwelveData/Tiingo (stocks)
3. Candles → `IndicatorEngine.computeAll()` → `IndicatorResult` per timeframe
4. Results assembled into `AnalysisResult` with enrichment (sentiment, fundamentals, derivatives)
5. AI analysis: `runFullAnalysis()` builds prompt from indicators → Claude/Gemini → markdown + trade setups
6. Post-analysis: setups registered with `OutcomeTracker`, FLAT outcomes tracked
7. Each refresh: `OutcomeTracker.trackSetupOutcomes()` and `trackFlatOutcomes()` check prices

### Chart Rendering (LWC v5, 2026-07-08)

The price chart is **TradingView Lightweight Charts v5.2** in a persistent `WKWebView` (`ChartWebViewStore.shared`, one instance for the app lifetime; `Resources/chart/chart.html` + vendored `lightweight-charts.standalone.production.js`). **v5 native panes**: ONE chart hosts the main pane + each enabled indicator sub-pane (RSI/MACD/Stoch/ADX), all sharing one time scale — no per-pane chart instances, no range-sync layer (that was the v4 multi-pane jank). Pane separators are native + draggable.

**Gestures are handled INSIDE the page** (no UIKit recognizers, no Swift→JS per-touch bridge — Swift only disables WebKit's interfering double-tap/long-press recognizers and drives the ⟲ reset):
- One finger on bars → free 2D pan, native LWC (`horzTouchDrag` + `vertTouchDrag`; a capture-phase touchstart flips the price scale to manual so vertical pan engages, and a bare TAP restores autoscale on release)
- Two fingers → time zoom, custom DOM pinch (Euclidean spread, `PINCH_AMP` amplification; LWC's native pinch is OFF — it had a slow startup threshold)
- One finger on the price axis → price zoom via the `#priceGrip` DOM strip → `IPriceScaleApi.get/setVisibleRange` (v5 API, ≥5.0.7; anchored on last close — LWC's touch layer doesn't drive the price axis)
- Time-axis drag → native LWC axis scaling; ⟲ reset chip → `nativeReset()`

A unified touch-state machine in chart.html owns gesture bookkeeping with staleness failsafes (eaten touchend from tab switches can't wedge data updates, the pinch, the grip, or autoscale). Data pushes are deferred while a finger is down and flushed on release. `ChartGesturesUITests` pixel-diffs every gesture with real synthesized touches on the simulator.

### Market Data Providers

| Provider | Used For | Actor/Class |
|----------|----------|-------------|
| Binance | Crypto candles, derivatives, spot pressure | `BinanceService` (class) |
| Yahoo Finance | Stock candles, quotes, fundamentals, options, DXY | `YahooFinanceService` (actor) |
| TwelveData | Stock 4H/1H candles (fallback) | `TwelveDataProvider` (class) |
| Tiingo | Stock candles (fallback) | `TiingoProvider` (class) |
| CoinGecko | Crypto sentiment, Fear & Greed | `CoinGeckoService` (class) |
| Finnhub | Market status, analyst recs, earnings | `FinnhubProvider` (class) |
| FRED (via worker) | Macro data (rates, yields) | `MacroDataService` (@MainActor) |
| FairEconomy | Economic calendar (client-side) | `EconomicCalendarService` (class) |
| FINRA | Dark pool short sale volume (daily) | `DarkPoolData` (enum, bundled) + worker cron |

### Navigation

Tabs in `ContentView`: Now (verdict-first landing), Chart, Market, Record. **The Alerts tab and the entire price-alert feature were removed 2026-08-24** — unused since creation. Symbol-scoped tabs share one chrome via `symbolScopedTab`; Record opts out.

## System Prompt Architecture

The AI system prompt (`AnalysisPrompt.swift`) is momentum-based with ML directional quality as a gate. Old architecture (LABEL AUTHORITY, Rule 1/2/3, anti-gaming, score conviction gate) was removed — linear score is now diagnostic only. Steps:

1. **Step 1 — Regime**: Pre-computed label (TRENDING/RANGING/TRANSITIONING), authoritative
2. **Step 2 — Playbook**: Per-regime trading rules
3. **Step 3 — Directional thesis**: LLM reads raw candles/indicators across timeframes and forms its own thesis. Direction predictability is **market-specific** (measured 2026-05-30, `ml-training/direction_accuracy*.py`): for **stocks**, next-bar direction is essentially random absent structural evidence (~50% on 235K stock bars), so continuation and reversal carry equal evidentiary burden. For **crypto at high ML it is NOT random** — holdout directional accuracy at ML_WIN ≥ 70% is ~76% (daily Stoch cross alone) / ~79% (bias∪Stoch) / **~94% (bias AND daily Stoch agree)** vs a balanced ~52% base rate. This survives the 2022-bear fold (not trend-following) and a momentum-lag test (dStoch[T] 76% → [T-1] 64% → [T-2] 58% → shuffled-null 50% — real persistence, not leakage). Mechanism: crypto is momentum-driven, and high ML selects big-move bars where a fresh Stoch cross is a directional initiator. So the prompt now lets the LLM commit to crypto direction with HIGH conviction when ML_WIN ≥ 70% and momentum aligns; stocks (and crypto conflict/low-ML) keep the equal-burden structural workflow. Caveats: surviving-symbol universe; net-24h direction (live, after stops/funding, lower).
4. **ML Quality Filter**: `ML_WIN` is a direction-agnostic calibrated probability. `>=60%` favorable, `50–59%` marginal, `<50%` no trade.
5. **Kill Condition Gate**: Pre-computed kill conditions block setup construction if ANY_KILLED=true.
6. **Step 4 — Trade Setup**: Level + Signal + Risk. Conviction HIGH/MODERATE/LOW based on evidence quality + ML_WIN.

Output includes: Market Regime, Key Levels, Bias (with evidence + ML_WIN value), Trade Setup table, Risk Factors (max 3 bullets), Next Decision Point, JSON block.

Economic events split into RECENTLY RELEASED (with actuals, beat/miss) and UPCOMING sections.

## Secrets & API Keys

- **No API keys in the codebase.** All keys are proxied through the Cloudflare Worker.
- `Secrets.xcconfig` exists but contains empty values and is gitignored.
- Worker secrets are set via `wrangler secret put`.
- DXY fetched from Yahoo Finance (`DX-Y.NYB`) via worker with User-Agent header.

## Concurrency Model

- `AnalysisService`, `AlertsStore`, `FavoritesStore`, `MacroDataService`, `ConnectionStatus`, `NetworkMonitor` are all `@MainActor`.
- `YahooFinanceService` is an `actor`.
- Other services (`BinanceService`, `CoinGeckoService`, etc.) are plain classes with no mutable shared state — safe because they're only accessed from `@MainActor` `AnalysisService`.
- `PushService` is an `@MainActor` `enum`. All state (`deviceId`, `authToken`, `isAuthenticating`) is serialized through MainActor. `addAuthHeaders` is `nonisolated` and inlines the keychain key string to avoid actor isolation issues.
- `NavigationCoordinator` is `@MainActor`.
- `OutcomeTracker` and `AnalysisHistoryStore` use dedicated `DispatchQueue`s for disk I/O.
- Use `.task { }` instead of `.onAppear { Task { } }` for async work in views (auto-cancels on disappear).
- Use iOS 17 `onChange` form: `.onChange(of: value) { }` (zero-parameter) or `.onChange(of: value) { old, new in }`.
- `AnalysisPrompt.promptVersion` is a `@TaskLocal` (see A/B Testing Infrastructure section). Bound around `provider.analyze()` in `AnalysisService` so concurrent symbol analyses each see their own A/B bucket without races.

## ML Scoring Pipeline

### Overview

`goodR = fwdMaxFavR >= 1.5` — probability of a ≥1.5 ATR favorable move within the forward window. **The label is direction-aware** (`computeFwdMaxFavRDirectional`, BacktestEngine.swift:1022-1026): bias-aligned bars score the excursion in the bias direction, neutral / conflict bars the max of both. (Documented as "direction-agnostic" until 2026-10-11, when the live grader was found scoring max-of-both for every row.) **That window is counted in BARS, not hours, and the two markets differ by 5× (measured 2026-08-26, plan step 4.4):** 6 bars is exactly **24h on crypto** but a median of **120h (5 days) on stocks**, because a stock 4H bar is ET-session aggregated. The 72h persistence head is likewise 72h on crypto and **312h (13 days) on stocks**. Consequences: the stock model predicts a ~5-day excursion, and **no crypto↔stock comparison of any forward metric is valid** — which independently invalidates Part 8's cross-market replication claim. Not converted (that would change every stock label and force a retrain); `fwdSpanHours` now records the actual elapsed hours per row so the units are a fact rather than an inference. The LLM determines direction from momentum; ML answers "trade or not?"

- **Crypto model (v14, retrained 2026-07-06):** LightGBM depth=4, 150 trees — 77 symbols, 145,045 daily-downsampled bars from the full-coverage derivatives regen (`csv_exports_v14`), **WF AUC 0.674** (folds 0.672/0.670/0.678), top-decile precision 76.6%. Config challengers (d5/d6-class) and the pruned-71 feature set all failed the pre-declared ship bar → incumbent config on the FULL (110-feature) set shipped. **A v15 retrain (same config, fresh regen to 2026-09-29) failed its pre-declared bar on Oct–Dec 2026 (2026-12-08, −0.0085 AUC); v14 stays.** **Daily order-book depth as five extra features (v16) is NOT INFORMATIVE (−0.0012 AUC); training's taker ratio now comes from the 4h futures kline, which serving does not yet match.**
- **Stock model (v14, retrained 2026-07-06):** XGBoost depth=5, 100 trees — 159 symbols, 252,215 bars (`csv_exports_v14_stocks`), **WF AUC 0.686** (folds 0.678/0.687/0.693), top-decile 78.3%. d6-class challengers again beat prod in 3/3 folds (Δ+0.0042..+0.0043 — second consecutive retrain) but stayed under the +0.005 ship bar → incumbent shipped. If a third retrain repeats this, consider revising the bar.
- **Features:** 110 (111-feature serving contract minus `volScalarML`, an r=1.000 duplicate of `atrPercentile`; the worker evaluates trees by feature name, so the trimmed training list is serving-safe)
- **Target:** `goodR = fwdMaxFavR >= 1.5` (max favorable excursion in ATR multiples)
- **Training:** Walk-forward CV (3-fold expanding window), purged 48-bar gap, daily downsampled, time-decay sample weighting (last year 3x, last 2 years 2x)
- **Calibration:** Isotonic regression fit on out-of-fold predictions, capped at 0.85.
- **Serving architecture (post-Phase 5, 2026-05-04):** Worker is the **single source of truth** for displayed ML and notifications. iOS reads from `/ml-predict?symbol=…` (cron-cached, 5-min KV TTL); local `MLScoring.predict` is retained only for `BacktestEngine` (training canonical). No local fallback in production — UI shows nothing if cache is missing.
- **Inference:** Native Swift tree evaluator reads same JSON as worker (no CoreML). Worker `mlPredict()` (`marketscope-worker/src/ml-predict.ts`) uses identical tree evaluation logic. Worker↔BacktestEngine parity is asserted at 1e-7 absolute tolerance via `marketscope-worker/test/parity-vs-backtest.test.ts` (fixture ML values refreshed for v14, 2026-07-06; 425/425 total worker tests green).

### Calibrated Reliability (v14, out-of-fold on the 2026-07 full-coverage regen)

v14 crypto (145,045 bars, 50.5% baseline goodR; calibration floor 0.2498):

| Predicted Range | Crypto Actual | Samples |
|----------------|---------------|---------|
| < 30% | 23.7% | 6,356 |
| 30-50% | 39.4% | 32,656 |
| 50-60% | 55.9% | 23,153 |
| 60-70% | 64.1% | 15,189 |
| 70-85% | **75.9%** | 9,136 |

v14 stocks (252,215 bars, 57.0% baseline goodR; calibration floor 0.3193 — no bucket below 30%):

| Predicted Range | Stock Actual | Samples |
|----------------|---------------|---------|
| 30-50% | 38.9% | 63,141 |
| 50-60% | 55.0% | 11,419 |
| 60-70% | 66.5% | 31,651 |
| 70-85% | **73.8%** | 43,256 |

### Feature Groups (111 total)

| Group | Count | Source |
|-------|-------|--------|
| Daily core + momentum + vol/volume | 19 | IndicatorEngine |
| 4H core + momentum + vol/volume | 19 | IndicatorEngine |
| 1H entry | 4 | IndicatorEngine |
| Derivatives discrete | 5 | Binance fapi |
| Derivatives raw | 4 | Binance fapi (fundingRateRaw, oiChangePct, takerRatioRaw, longPctRaw) |
| Macro | 3 | VIX (Yahoo), DXY, volScalar |
| Candle patterns | 3 | Computed |
| Stock-only (OBV, A/D) | 2 | IndicatorEngine |
| Context | 2 | atrPercent (4H), atrPercentile (daily) |
| Cross-TF interactions | 3 | tfAlignment, momentumAlignment, structureAlignment |
| Temporal | 3 | dayOfWeek, barsSinceRegimeChange, regimeCode |
| Rate-of-change (6-bar) | 5 | Delta vs 6 bars ago |
| Sentiment | 2 | Fear & Greed (Alternative.me) |
| Cross-asset crypto | 2 | ETH/BTC ratio (Binance) |
| Basis | 2 | Futures premium (Binance fapi premiumIndex) — `basisPct`, `basisExtreme` |
| Volume profile | 6 | vpDistToPocATR, vpVAWidth, vpInValueArea, etc. |
| 1-bar deltas | 3 | Momentum spikes |
| Acceleration | 3 | Delta of deltas |
| Time-of-day | 2 | hourBucket (crypto sessions), isWeekend |
| Stock features | 9 | fiftyTwoWeekPct, gap analysis, relStrengthVsSpy, beta, vixLevelCode, isMarketHours |
| Earnings proximity | 1 | `earningsProximity` = exp(-daysToNearest/7) from bundled JSON |
| Dark pool | 2 | FINRA RegSHO shortVolumeRatio + 20-day Z-score |
| Derivatives interactions | 2 | oiPriceInteraction (OI×price), fundingSlope (last 4 rates) |
| Candle structure | 1 | bodyWickRatio (avg body/range over 5 bars) |
| Cross-market breadth | 4 | relStrengthVsSector, vixTermStructure, dxyMomentum, iwmSpyRatio |

### Files

| File | Purpose |
|------|---------|
| `Models/BacktestResult.swift` | `MLFeatures` struct (107 fields), `BacktestDataPoint` |
| `ML/MLScoring.swift` | Native XGBoost/LightGBM tree evaluator; used by `BacktestEngine` only (live serving goes through worker) |
| `ML/ml-model-{crypto,stock}.json` | Model JSONs (trees + embedded calibration), shared with worker |
| `Services/BacktestEngine.swift` | Backtest loop, feature extraction, CSV export, batch export, parity-fixture capture |
| `Services/AnalysisService.swift` | Live analysis pipeline; `fetchWorkerML(symbol:)` reads worker `/ml-predict` for displayed probability |
| `Services/WorkerMLService.swift` | Thin GET wrapper for `/ml-predict?symbol=…` (auth + 5s timeout + decode) |
| `Services/ParityFixture.swift` | Codable I/O snapshot used by worker parity tests |
| `Services/DarkPoolData.swift` | Loads bundled `dark_pool_history.json` for backtester lookups |
| `Services/EarningsCalendar.swift` | Stock earnings date lookup from bundled JSON |
| `Services/FearGreedService.swift` | Historical Fear & Greed from Alternative.me |
| `Resources/dark_pool_history.json` | FINRA RegSHO data, 85 symbols × 1,579 days (from `finra_dark_pool.py`) |
| `Resources/earnings_history.json` | Earnings dates for 73 stocks + 9 ETFs (from `earnings_backfill.py`) |
| `marketscope-worker/src/ml-predict.ts` | Worker `mlPredict()` evaluates tree JSONs, applies embedded calibration |
| `marketscope-worker/src/ml-model-{crypto,stock}.json` | Worker model JSONs (same files as iOS) |
| `marketscope-worker/src/scoring-full.ts` | Worker 111-feature computation (sector ETF mapping, VP from last 30 candles) |
| `marketscope-worker/test/parity-vs-backtest.test.ts` | 1e-7 fixture-driven worker↔BacktestEngine parity (`npm test`) |
| `marketscope-worker/test/fixtures/backtest-canonical/*.json` | I/O snapshots produced by `BacktestEngine` "Capture Parity Fixture" button |
| `ml-training/calibrate_v14.py` | Active training script (both markets) — `crypto\|stocks [--ship]`, challenger evaluation under the audit ship bar, staging in `models_v14/`, ship copies to worker + iOS |
| `ml-training/retrain_v15.py` | v15 retrain test (`verify` / `run`): Python port of `ml-predict.ts` (must reproduce `drift-auc.ts` first), candidate vs shipped v14 on a held-out window with a day-cluster bootstrap, stages to `models_v15/` only on PASS. 2026-12-08: FAIL. See `docs/research/ml-v15-retrain-2026-12.md` |
| `ml-training/bookdepth_backfill.py` | Binance Vision futures `bookDepth` → one row per symbol per UTC day (median bid/ask notional within ±1..5%, imbalance at 1% / 5%), 2023-01-01 onward, parsed in memory → `flow_data/ext/bookdepth/` (gitignored). PEPE reads `1000PEPEUSDT` |
| `ml-training/retrain_v16.py` | v16 test (`selftest` / `run`): v14's config with vs without five lagged depth features, three walk-forward folds, day-cluster bootstrap; reuses `retrain_v15`'s evaluator port. 2026-12-08: NOT INFORMATIVE. See `docs/research/ml-v16-depth-taker.md` |
| `ml-training/no_stop_sizing.py` | No stop + size by the trailing-year 99th-percentile adverse move vs the stop, per unit of worst-case risk (`check` / `run`), on the scanner/bot shorts and the app's envelope setups through `_payoff` — NOT SUPPORTED on the bot (+0.014 vs +0.198 RU), INCONCLUSIVE on the app. See `docs/research/no-stop-sizing.md` |
| `ml-training/calibrate_horizon.py` | 72h persistence retrain — writes worker `ml-model-{market}-h72t25.json` DIRECTLY (running it IS shipping) |
| `ml-training/train_tail_head.py` | Tail head (crypto big-move) — embeds `heads.tail` into the shipped ml-model-crypto.json; run AFTER the main --ship |
| `ml-training/calibrate_v13_stocks.py` / `calibrate_v11_crypto.py` / `calibrate_v12_stocks.py` | Predecessor scripts (kept for reference) |
| `ml-training/csv_exports_v14/` | 77-symbol crypto CSVs, full-coverage derivatives regen (2026-07-05/06). Gitignored. Canonical. |
| `ml-training/csv_exports_v14_stocks/` | 159-symbol stock CSVs, same regen. Gitignored. Canonical. |
| `ml-training/csv_exports_v11_fixed/` `csv_exports_v13/` `csv_exports_v12/` | Predecessor CSV sets (leak-fixed v11, v13/v12 stocks). Kept for reproducibility. |
| `ml-training/calibrate_v9.py` | Legacy combined crypto+stock script — name is stale (was used to bootstrap v10 crypto model) |
| `ml-training/model_comparison.py` | Hyperparameter comparison (XGBoost d3-5 × t100-200 + LightGBM) |
| `ml-training/finra_dark_pool.py` | Downloads FINRA RegSHO daily files, computes short volume Z-scores |
| `ml-training/news_backfill.py` | Reconstructs a historical policy-event list from the Fed yearly press-release archives (dates are encoded in the release URLs; listing pages only, no article bodies) |
| `ml-training/news_catalyst_test.py` | Tests whether policy-catalyst proximity predicts `goodR` — REJECTED (clean null; the apparent −10.8pp was a day-of-week artifact). See `docs/research/news-catalyst-test.md` |
| `ml-training/level_rejection_direction.py` | Tests whether a confirmed rejection at a major S/R level predicts 3-4 bar direction — REJECTED (coin flip, gross EV below Binance fees, 0-2/6 folds). Reuses `level_validation.py` detection. See graveyard |
| `ml-training/channel_breakout_test.py` | Tests the P&L of trading trendline/channel BREAKOUTS vs a same-pivot horizontal, a random slope and momentum-matched bars, through `_payoff.simulate` — REJECTED (net ≈ 0 both sides, the line loses to the swing-high break in 12/12 cells). `--amended` applies two labelled post-hoc corrections. See `docs/research/channel-breakout.md` |
| `ml-training/channel_fade_test.py` | Tests the P&L of FADING channel rails with resting limits (first fill per line, two pivot scales) vs a same-pivot horizontal, a random slope and a depth-matched random limit — REJECTED (−0.13R / −0.09R per trade, 0/13 periods, loses before fees). Uses `_payoff` 1.1.0 `entry_mode='limit'`. See `docs/research/channel-rail-fade.md` |
| `ml-training/chart_levels_test.py` | The chart's own lines (4H S/R clusters, swings, VWAP, POC/VAH/VAL — generated by the production `computeFullIndicators` via `marketscope-worker/scripts/dump-chart-levels.ts`) vs a same-distance random price — NONE is a level. See `docs/research/level-chart-lines.md` |
| `ml-training/level_control_diagnostic.py` | Runs the ORIGINAL `level_validation.py` unchanged and re-scores its events against a distance-matched control — the +4.3pp becomes −1.27pp (crypto) / −0.73pp (stock); 98.4% of the original control was filtered away |
| `ml-training/fomc_surprise_test.py` | FOMC monetary-policy SURPRISES (SF Fed USMPD, `fomc_usmpd_events.csv`) vs BTC/ETH hourly moves around the announcement — SUPPORTED: 2.8× range, hawkish → down (r −0.41 BTC 2h). See `docs/research/fomc-surprise-btc.md` |
| `ml-training/flow_backfill.py` | 5-minute BTC flow backfill: Binance spot/perp klines (taker volume), funding, OI metrics, and Bybit + OKX spot trades aggregated to 5m aggressive buy/sell → `ml-training/flow_data/` (gitignored, ~106 MB) |
| `ml-training/flow_direction_test.py` | Spot flow + positioning → BTC direction at 4/24/72h (Layers A/B/C, H1-H5, holdout 2025-09→) — REJECTED. See `docs/research/flow-positioning-direction.md` |
| `ml-training/flow_presample_test.py` | H3 / H4 leads on the unseen pre-sample 2020-10→2022-11 (venue-agreement check first) — H3 INCONCLUSIVE, leaning positive; H4 did not replicate. See `docs/research/flow-presample-h3-h4.md` |
| `ml-training/paper1_placebo.py` | Placebo audit of Bysik & Ślepaczuk 2026's cost-aware retention rule: skill-free (and vol-scaled) forecasts at matched trades/exposure, relative to B&H, plus the funding the paper omits. See `docs/research/external-paper1-audit.md` |
| `ml-training/intraday_geometry_grid.py` | 300-cell stop × target × rule grid at 1H/2H/4H ATR scale on 5-minute paths (BTC/ETH/SOL/XRP/DOGE), dev-select + one holdout look — REJECTED (net ≈ −fee in R). See `docs/research/intraday-geometry-grid.md` |
| `ml-training/break_even_test.py` | The tracker's +1R break-even / half-off rule vs holding the stop, paired on the envelope's tradable bars (`_payoff` 1.2.0 `be_trigger_r` / `be_partial`; asserts parity with 1.1.0 and with a bar-by-bar reference) — NO MATERIAL DIFFERENCE. See `docs/research/break-even-stop.md` |
| `ml-training/liq_heatmap.py` | Forward (OI-derived) liquidation heatmap vs the box's observed liquidations, with a shuffled-map control — NOT SUPPORTED (2.23x own map vs 2.05x another coin's). See `docs/research/liquidation-heatmap-forward.md` |
| `ml-training/cred_signals.py` | CryptoCred battery 1: 12 entry signals × 2 sides (SFP, CDC, flip retest, OTE, Ichimoku, RSI variants, reversal candles, trend breakouts) vs momentum-matched bars / depth-matched limits — 0/24 SUPPORTED. See `docs/research/cryptocred-battery.md` |
| `ml-training/cred_management.py` | CryptoCred battery 2: 6 management rules × 2 sides (time stop, 90% TP, interim-level BE, swing trail, close-only stop, the tracker's 6h tighten) paired vs HOLD; asserts HOLD = `_payoff` and a bar-by-bar reference — 0/12 material |
| `ml-training/cred_levels.py` | CryptoCred battery 3: 7 level-quality claims vs a same-distance random price + 4 timing facts (LTF-close break, retest precedent, stall-then-fail, equilibrium swing) — 0/7 REAL |
| `ml-training/exchange_flow_test.py` | On-chain exchange in/outflows (Coin Metrics community daily, `exchange_flows_btc.csv`) → BTC 7-14d, through `_payoff` with entry after the value publishes vs the momentum-matched control — INCONCLUSIVE both sides: outflows → LONG at zero; inflow-marked 24h declines don't bounce (+0.31R lead). See `docs/research/exchange-flow-direction.md` |
| `ml-training/exchange_flow_mechanism.py` | Follow-up: the mechanism (more inflow → less bounce) as a partial-Spearman slope across all 24h-decline days, BTC and ETH, plus the ETH replication of the tail test — flat on both coins, ETH tail +0.07R (6/13). Closed as a lead. See `docs/research/exchange-flow-mechanism.md` |
| `ml-training/indicator_regime_sweep.py` | 12 production indicator events × 2 sides vs the momentum-matched control INSIDE each BTC 90-day regime; Δ = excess(RISING) − excess(FALLING) — 24/24 INCONCLUSIVE (under-powered by design: power must be counted in weeks, not events); ≥ 0.2R regime switch excluded for the shipped primitives. See `docs/research/indicator-regime-sweep.md` |
| `ml-training/cond_direction_states.py` | Conditional direction search Arm 1: 46 mechanism-motivated states × 4h/24h/72h, Holm across 138, frozen holdout opened once — one survivor (3-ATR up bar → DOWN 57%) that is predictable and NOT tradeable (mean return +1.1% against the direction). See `docs/research/conditional-direction-search.md` |
| `ml-training/cond_direction_analogs.py` | Arm 2: k=50 nearest past rows across symbols (30 features, 14-day embargo) vs shuffled-label and base-rate controls — 52–53% at ≥0.7 agreement, never 55% |
| `ml-training/cond_direction_model.py` | Arm 3: clean LightGBM direction model, 3 walk-forward folds, accuracy by confidence decile — AUC 0.50–0.55, no decile clears 55% in every fold |
| `ml-training/cond_direction_s3_followup.py` | Artifact checks + `_payoff` SHORT on the S3 survivor: clean data, right 57% of the time, −0.10R with a 2 ATR stop — the fat right tail |
| `ml-training/rally_precursors.py` | Rally precursors Arms A/B: profile of 35 features over rally vs crash onsets (with the onset-artifact caveat) and 308 feature-decile cells scored on directional lift with Holm — 0 selected; rallies and crashes share their precursors. See `docs/research/rally-precursors.md` |
| `ml-training/rally_model.py` | Arm C: LightGBM rally detector (AUC 0.66–0.73, timely under lag-30) that ranks crashes at 0.55–0.63 with the same score; `_payoff` LONG on its top decile +0.009R |
| `ml-training/ma_cross_direction.py` | Golden/death cross (daily SMA50/200, EMA secondary) → direction at 4h/24h/72h/7d/30d vs the symbol × half-year base rate and the settled regime by age, Holm across 10 — at chance at 4h–72h leaning against the cross, the market's drift at 30d; 0 of 10 SUPPORTED. See `docs/research/ma-cross-direction.md` |
| `ml-training/gap_fill_myths.py` | G1: CME weekend gap (BTC/ETH spot proxy) vs same-size weekday moves, and 39,551 4H fair-value gaps vs a same-distance level on matched bars, plus the fade and CE-limit trades — weekend gaps revisited +10pp sooner at 72h, not more by 7d; FVG not a level; bullish-FVG limit +0.038R lead. See `docs/research/gap-fill-myths.md` |
| `ml-training/btc_alt_lead_lag.py` | G2: hourly BTC → alt cross-correlation at lags 0–24h (shuffle control), the catch-up trade after a BTC 2σ hour vs base and matched controls, the reverse — NOT SUPPORTED, lag-1 ρ −0.019, catch-up 45–47% correct. See `docs/research/btc-alt-lead-lag.md` |
| `ml-training/trend_systems_holding.py` | G3: 33 trend rules (SMA, crossovers, bands, Donchian, filters, KAMA, ER gate, regime-hold) as daily long/cash holding systems on BTC/ETH/SOL/XRP + basket with White's Reality Check across the universe — most beat B&H on Sharpe and drawdown, WRC p 0.66–0.82: NOT SUPPORTED. See `docs/research/trend-systems-holding.md` |
| `ml-training/candlestick_battery.py` | G5: 22 Nison candlestick patterns (TA-Lib-style definitions), raw and in context, 4H and daily, 111k events — direction vs base and `_payoff` vs the matched cell, Holm + WRC — 0 of 91 cells; a one-hour daily look-ahead caught in run 1. See `docs/research/candlestick-battery.md` |
| `ml-training/_canon_common.py` | Shared helpers for the 2026-10-18 batteries: 4H/daily bars from hourly (midnight days), ATR, cached take-all `_payoff` pools per symbol/side (`flow_data/pool_cache/`), matched-cell controls, week-cluster CIs, Holm, week-resampled White's Reality Check |
| `ml-training/chart_patterns_objects.py` | G4: LMW kernel-smoothed pattern detector (H&S, broadening, triangles, rectangles, doubles), Bulkowski flag, Grimes pullback template, the Anti, strong-bar streaks; breakout / retest-limit / busted trades vs matched cells — 38 cells, 0 SUPPORTED, WRC p 0.014 from small streak and rectangle cells (leads). See `docs/research/canon-remainder.md` |
| `ml-training/calendar_effects.py` | G7: Deribit / CME expiry days and the day before, NYSE holidays, turn of month — |return| ratios and P(up) with month clusters; quiet eve and holidays under the bar, nothing directional |
| `ml-training/leftovers_battery.py` | G8: 26 leftover indicator entries, floor pivots / CPR as levels vs same-distance random, variance ratios, Hurst, SADF — all at chance; pivots below random |
| `ml-training/cross_section_states.py` | G9: breadth (77 coins), dominance, Coinbase and Kimchi premium deciles → direction states; 118 cells, none past 55% |
| `ml-training/onchain_descriptive.py` | G10: hash ribbons and MVRV episodes, forward-return tables, descriptive only; `--source cm` (Coin Metrics community, CC BY-NC) or `--source own` (our series from public chain data) |
| `ml-training/onchain_own_series.py` | Builds our own BTC hash rate / realized cap / MVRV series from public data (mempool.space headers, Bitstamp + Coinbase prices, BigQuery public bitcoin dataset); `sql` writes the realized-cap query, `build` assembles and compares against Coin Metrics |
| `ml-training/tail_frequency_by_coin.py` | Descriptive: calendar weeks per year beyond ±10/20/30/50% and 3-day moves on BTC/ETH/SOL/XRP, 4H ATR%, and the 24h/72h return distribution after a 3-ATR up bar on the 77-symbol universe; the source for two book tables (`docs/research/tail-frequency-by-coin.md`) |
| `ml-training/weekly_direction.py` | Weekly direction battery: 84 indicator states and combinations × next 1 / 4 weeks on BTC/ETH/XRP since 2011 and 24 coins since 2020, shift-null and WRC controls, walk-forward model — 0 SUPPORTED; see `docs/research/weekly-direction.md` |
| `ml-training/weekly_holding_systems.py` | Weekly RSI oversold→recovered and weekly trend rules as long/cash holding systems (BTC 2012+, ETH, XRP, 24 coins) vs B&H and a circular-shift random-timing null — 0 of 30 SUPPORTED; BTC RSI<30→>70 wins 3/3 trades yet earns +15%/yr vs B&H +95%. See `docs/research/weekly-holding-systems.md` |
| `ml-training/weekly_oversold_followup.py` | Follow-up: weekly RSI<30 entries with 10 cycle-keeping exits (trail, SMA, RSI-80, time) and a $100/week saver deploying cash only on oversold vs plain DCA — exits close about half the gap to B&H (best: hold 156w, 3 trades); saving for oversold loses to DCA in 11/11 BTC start years. See `docs/research/weekly-oversold-followup.md` |
| `ml-training/weekly_rsi_ma_combos.py` | Weekly RSI + SMA/EMA combinations (AND filters, dip-in-uptrend, asymmetric in/out, cross + RSI) as holding systems, judged on exposure-matched timing alpha, random timing, halving-cycle windows and the falling 24-coin panel instead of B&H — 0 of 32 SUPPORTED; BTC trend timing alpha +16–25%/yr (WRC p 0.035) but fails Holm, XRP and the panel; RSI adds nothing to an MA rule. See `docs/research/weekly-rsi-ma-combos.md` |
| `ml-training/weekly_indicator_battery.py` | Weekly indicator battery as holding systems: 26 trend/state rules (momentum, Donchian, Supertrend, Ichimoku, SAR, DMI, Aroon, Hull/KAMA, TRIX, Coppock, KST, Heikin-Ashi, band breakouts, OBV/VWMA, vol target), 4 oscillator rules, 5 BTC valuation rules (Mayer, MVRV, 200-week) on timing alpha — 0 of 35 SUPPORTED; close > Hull MA 20 passes every replication leg (ETH, XRP, 78% of falling panel coins) and fails only Holm 0.28 / WRC 0.11. See `docs/research/weekly-indicator-holding-battery.md` |
| `ml-training/weekly_hma20_holdout.py` | Single-rule holdout / forward test of weekly close > Hull MA 20 from 2025-12-29; re-run when price data is extended (final reading 2027-12-27). Reading 1: MIXED. See `docs/research/weekly-hma20-holdout.md` |
| `ml-training/longhist_download.py` | Downloads 132 long-history instruments (Yahoo via yfinance: 23 indices incl. S&P 500 from 1927, 49 US stocks from 1962, 18 funds, 22 front-month futures; FRED: 20 FX pairs from 1971) → `flow_data/ext/longhist/` |
| `ml-training/weekly_trend_ood.py` | Weekly trend rules out of domain on those 152 series (FX both ways), rules fixed from crypto — HMA20 DOES NOT GENERALISE (1/5 groups, S&P 1/10 decades); SMA40 PARTIAL (~+1%/yr on indices and FX, drawdown −46% vs −65%). See `docs/research/weekly-trend-out-of-domain.md` |
| `ml-training/whale_*.py` | Whale exchange flows from the public chain (`whale_bq` / `whale_extract` / `whale_download` BigQuery extract into dataset `whale_flows`; `whale_labels` PoR seeds + co-spend + deposit sweeps, full-history and point-in-time; `whale_events` / `whale_episodes` / `whale_coverage` / `whale_pit_compare` / `whale_we_check` diagnostics); data in `flow_data/ext/whale/`. See `docs/research/whale-exchange-flows-feasibility.md` |
| `ml-training/whale_inflow_test.py` | Offshore exchange-hours ≥ 1,000 BTC (point-in-time) → BTC 4h/24h/72h vs momentum-matched hours, `events` / `power` / `dev` / `holdout` — INCONCLUSIVE (2020–22 −1.1%, 2023–25 +0.35%; within-week ≈ 0). See `docs/research/whale-inflow-test.md` |
| `ml-training/bounce_low_short.py` | The paper bot's short (1 ATR / 5R / 72h, `_payoff`) after a bounce off a fresh 90-day low, 24 symbols, `power` / `dev` / `holdout` — development SUPPORTED (−0.22R vs −0.00R, 24/24 coins), holdout not confirmed (+0.14R, 21 weeks) → INCONCLUSIVE. See `docs/research/bounce-low-short.md` |
| `ml-training/weekly_rsi_grid.py` | Weekly RSI buy-below-E / sell-above-X grid (E 20–45 × X 50–80, 42 cells) on the 152 long-history series with a grid-level max-statistic null, plus crypto descriptive — 0 of 42 work; all-series medians within ±0.4%/yr, grid p 0.454; FX negative in every cell; RSI < 40 → > 60 −0.25% (BTC −12%). See `docs/research/weekly-rsi-threshold-grid.md` |
| `ml-training/stock_replication.py` | Bulkowski patterns, Grimes template / Anti / streaks, Nison candlesticks incl. true-gap patterns on daily bars of 63 US stocks 2009-2025 (+68-stock replication panel), next-open entry, gap-aware stops, 0.05% cost; Bulkowski-style ultimate-move vs same-momentum day — 1 of 88 SUPPORTED (broadening bottom LONG, holdout too small); see `docs/research/stock-replication.md` |
| `ml-training/planted_signal_test.py` | Planted-signal power test of the stock pipeline: placebo false-positive rate (0-3.5%), price-level planted drifts through the real simulator and control, 88-cell placebo families — v1 understates edges ~22% and has an asymmetric direction bar. See `docs/research/planted-signal-test.md` |
| `ml-training/cleanroom_stock/` | Clean-room rebuild of the stock study from its pre-registration only (own detectors from published sources). See `docs/research/cleanroom-stock-replication.md` |
| `ml-training/verdict_v2.py` | Verdict rule v2 (δ = P − base ≥ +0.05, Holm in SUPPORTED, forward-purged control, MDE80), calibrated on planted signals and applied to both stock implementations — 0 SUPPORTED. See `docs/research/verdict-rule-v2.md` |
| `ml-training/earnings_backfill.py` | Downloads historical earnings via yfinance |

### ML in Live Predictions

iOS displays ML by reading `/ml-predict?symbol=…` from the worker (`WorkerMLService.predict`). Returns nil on cache miss (UI shows "—") — there is **no** local fallback in production. `AnalysisService.buildMLFeatures()` is still compiled but only inside `#if DEBUG` for parity-investigation feature dumps.

`BacktestEngine` is the one place still calling `MLScoring.predict` directly — it's the canonical training source whose CSV output the model is fit to.

### Worker ML Scoring (Cron)

The cron is split into a **symbol pass** (compute once per symbol, regardless of how many devices watchlist it) and a **device pass** (read predictions from a Map, apply per-device gating, send APNs). Pre-refactor (commit `4b2a3a2` and earlier) the cron iterated devices first and re-ran the entire candle/derivative/feature pipeline for each device, taking 2-3 minutes per pass and triggering concurrent runs that produced duplicate APNs. The per-symbol structure cuts work ~13× and finishes in seconds.

```
checkAllDeviceScores                                          (orchestrator)
  └─ computeSymbolPredictions(env, allSymbols)                (symbol pass)
       writes ml_pred:<symbol>, ml_snapshots, deriv archive,
       returns Map<symbol, prediction>
  └─ for each device: processDeviceNotifications(...)         (device pass)
       reads its watchlist's predictions from Map, writes
       score_history per (device, symbol), applies notify gate,
       sends APNs
```

Per-cron flow (every minute via `scheduled()` handler):
- Fetches candles (in-progress dropped via `dropInProgress()`), computes all 111 features via `scoring-full.ts`
- **Stocks:** fetches 1H candles from Yahoo (`range=6mo`), aggregates to 4H via `aggregate1HTo4H_ET` (~216 bars, above 210 threshold)
- **Crypto:** fetches 4H + 1H directly from Binance
- Fetches SPY / IWM / VIX3M / DXY / sector ETF candles (closed-bar, `dropInProgress` applied) for stock cross-asset features
- Fetches FINRA dark pool data daily, stores in KV with rolling 20-day history for Z-score
- Fetches live: VIX/DXY (Yahoo), Fear & Greed (Alternative.me), ETH/BTC (Binance), derivatives (Binance fapi)
- Rate-of-change + acceleration + funding slope from KV-persisted snapshots (single global blob, not per-device)
- Archives derivatives to D1 every 4H for future training (`deriv_archive:<symbol>` 4H KV gate)
- Writes calibrated goodR probability to `score_history.ml_probability` per (device, watchlisted symbol)
- Writes `ml_pred:<symbol>` KV blob (5-min TTL) with full features dict — read by `/ml-predict` endpoint
- ARCHIVE_CRYPTO (76 fixed crypto symbols) is processed every cron regardless of watchlist for D1 archive coverage; predictions are computed but no `score_history` row is written for non-watchlisted devices

### Notifications

| | Crypto | Stocks |
|---|---|---|
| Timing | **Real-time** (fires the cron tick a 4H close crosses up) | **Real-time** |
| Days | Every day | Every day (no weekday gate — market-closed bars just don't cross) |
| Threshold | calibrated ML level >= 65% (2026-08-21; level not edge since 2026-08-06) | calibrated ML level >= 65% |
| Direction primitive | bias-aligned OR dStochCross (union, skip conflicts) | bias-aligned OR dStochCross (union, skip conflicts) |
| Cooldown | 3.5 hours per (push_token, symbol) | 3.5 hours per (push_token, symbol) |

**Envelope precheck (2026-07-11):** an ML rising-edge alone no longer pages the user — before notifying, the symbol pass builds the REAL analysis prompt from the candles it already has and parses the Conviction Envelope's `auto_FLAT_active:` line (`envelopePrecheck` + `parseAutoFlatReasons` in `src/index.ts` — zero drift with the actual analysis by construction). If the envelope would auto-FLAT (chase into extended trend, kills, macro IMMINENT, mixed biases below the calibrated gate…), the cross is SUPPRESSED — but per the 2026-05-30 notify-window lesson it DEFERS rather than drops: the suppressed cross (KV `notif_suppressed:all`, 24h expiry) is re-checked every tick and fires the moment the envelope clears with ML still ≥ threshold; it cancels silently if ML fades below threshold first. The precheck runs without enrichment (no derivatives/stock inputs) so it can only UNDER-suppress, never over-suppress; precheck errors fail open (notify). The calibrated-ML blend is shared via `fetchMlCalibration` (extracted from `runFullAnalysisCore`). **Extended to ALL proactive push types (2026-07-11b):** one `pred.envelopeFlat` verdict per symbol per tick now also gates the risk-state transition push (COMPRESSION heads-up — skipped outright; it fires in exactly the coiled tape that auto-FLATs) and the entry-zone-reached push (skipped WITHOUT marking `notified`, so it re-checks each tick and fires when the envelope clears while price is still in the zone). The precheck therefore also runs for symbols with new HIGH risk states or live pending setups. `/health` now returns `build` (the GIT_SHA baked in via workflow build-arg → Dockerfile ENV) so a TrueNAS deploy is remotely verifiable.

**Automated analysis push (2026-07-14):** a surviving ML-cross no longer sends a bare "ML 73%" ping — it now runs the FULL LLM analysis server-side (`runAutoAnalysis` in `src/index.ts`, called `void`-detached from `processDeviceNotifications` so a 30-90s call never blocks the minute cron; the box is a persistent process so it outlives the pass) and pushes the **Bottom Line** instead, titled "setup ready" when a concrete setup came out. It also auto-registers the setups into `tracked_setups` (fully autonomous outcome tracking — no app open needed) and caches the result to KV `autoanalysis:<symbol>` (1h) for the app to pick up on open (iOS pickup = fast-follow). Scope = the device's synced watchlist (the trigger loop is `for (symbol of watchlist)`). Fixed to Sonnet 5 + extended thinking (auto-runs don't see the per-request model the app sends; the user's standing pick). Cost-bounded: the 3.5h `notif_claims` cooldown + a per-symbol `autorun:<sym>` KV guard (cooldown TTL) cap it at ~one LLM run per symbol per 3.5h. Best-effort — any failure falls back to the bare move-likelihood push so a cross is never lost.

**Real-time gate (2026-05-30):** the notification fires the instant a cross is detected (`if (!pred.crossed || !pushToken) continue` in `processDeviceNotifications`), gated only by the 3.5h cooldown (and, since 2026-07-11, the envelope precheck above). The previous fixed notify-window gate (8/12/16/20/23:30 ET crypto; 8/12/16 ET weekday stocks) silently **dropped** crosses landing off-window rather than deferring them: `mlProb` only moves on a 4H close and `crossed` is true for a single cron tick (`prevMl` = previous minute, cron runs `* * * * *`), so any 4H close outside a window was missed entirely. With crypto closing 24/7, most signals were lost. Quiet-hours is delegated to the user's iOS Focus/DND. The `computeNotifyFlags`/`NotifyFlags`/`NOTIFY_TZ` window machinery was removed.

**Direction primitive (2026-05-30):** `notificationDirection(biasAlignment, dStochCross)` in `marketscope-worker/src/index.ts`. Returns +1 (LONG), −1 (SHORT), or 0 (skip). Bars where bias and Stoch disagree are skipped. Backtest (direction_primitive_sweep, 4.4 yr): union captured 12× more total R on stocks and 1.9× on crypto top-10 vs bias-aligned-alone, with per-trade EV nearly identical. Bias-and-Stoch are largely orthogonal on stocks (53% agreement when both fire) but 88% correlated on crypto.

**Notification body format (2026-05-30):** Single-symbol notifications include the inferred direction: `"AAPL LONG — ML 73%"`. Multi-symbol notifications group by direction: `"LONG: AAPL, NVDA | SHORT: TSLA"`. Direction is derived from the union primitive.

**SymbolPrediction now carries:** `biasAlignment: string` (from worker's `computeScore` on daily + 4H candles → `biasAlignmentFromLabels`) and `dStochCross: number` (from `features.dStochCross`). Both inlined helpers live in `marketscope-worker/src/index.ts`.

Cooldown is keyed by `push_token`, not `device_id` — iOS rotates `device_id` on auth recovery (creates a new D1 row pointing at the same physical device's APNs token), and a `device_id`-keyed cooldown would let both rows fire the same notification. Switching to `push_token` makes the cooldown share across rotated rows.

### Backtest & Training

- `BacktestEngine` runs walk-forward eval on historical candles
- Fetches from D1 archive first, falls back to Binance/Yahoo/TwelveData
- Crypto clamped to Jan 2020 start (derivatives coverage)
- Exports CSV with all 111 features + forward returns + trade outcomes
- Batch export: separate "Crypto Only" / "Stocks Only" buttons
- 1-second delay between stock symbols to avoid rate limiting
- Stock daily features (`gapPercent`, `gapFilled`, `gapDirectionAligned`, `relStrengthVsSpy`, `relStrengthVsSector`, `iwmSpyRatio`, `beta`, `fiftyTwoWeekPct`, `distToFiftyTwoHigh`) read from a **post-drop** daily slice (`dailySliceForFeatures`) — pre-fix these used `dailyCandles[dailyIdx-1]` which pointed at today's in-progress bar, leaking intraday data into training that live cron (which drops in-progress) could never reproduce. Live cross-asset slices (`spyClosed`, `iwmClosed`, `sectorClosed`) are also `dropInProgress`-applied.
- Active training: `ml-training/calibrate_v14.py crypto|stocks` reads `csv_exports_v14/` (77-symbol crypto) + `csv_exports_v14_stocks/` (159 stocks), both from the 2026-07-05/06 full-coverage derivatives regen via the Node-CLI runner `marketscope-worker/scripts/runBacktest.ts`; the iOS BacktestEngine path is no longer used for production CSV generation.

### Backtester Symbols

- **Crypto (76):** 56 pre-2021 (BTC, ETH, BCH, XRP, LTC, TRX, ETC, LINK, XLM, ADA, XMR, DASH, ZEC, XTZ, BNB, ATOM, ONT, IOTA, BAT, VET, NEO, QTUM, IOST, THETA, ALGO, ZIL, KNC, ZRX, COMP, DOGE, KAVA, BAND, RLC, SNX, DOT, YFI, CRV, TRB, RUNE, SUSHI, EGLD, SOL, ICX, STORJ, UNI, AVAX, ENJ, KSM, NEAR, AAVE, FIL, RSR, BEL, AXS, SKL, GRT) + 20 post-2021 (SAND, MANA, HBAR, MATIC, ICP, DYDX, GALA, IMX, GMT, APE, INJ, LDO, APT, ARB, SUI, PENDLE, SEI, TIA, JUP, PEPE)
- **Stocks (159, expanded from 85):** Mega-cap tech (AAPL, TSLA, MSFT, NVDA, GOOGL, META, AMZN, CRM, NFLX, AMD, ORCL, ADBE, INTC, CSCO) + Software/SaaS (NOW, INTU, CRWD, PANW, FTNT, SNOW, DDOG, NET, ZS, WDAY, TEAM, MDB) + Semis (AVGO, QCOM, MU, AMAT, LRCX, MRVL, TXN, KLAC, ON, MCHP) + Growth (PLTR, ROKU, SHOP, SNAP, COIN, RBLX) + Meme (BYND, GME) + Internet/travel (UBER, ABNB, BKNG, DASH, PYPL, SPOT, F, GM) + Financials (JPM, GS, MS, BAC, WFC, BLK, SCHW, AXP, C, COF, USB, PNC, CME, ICE, AIG) + Healthcare (UNH, LLY, ABBV, JNJ, PFE, MRK, TMO, AMGN, BMY, ABT, MDT, DHR, ISRG, BSX, SYK, CVS, ELV) + Biotech (REGN, VRTX, GILD, BIIB) + Consumer (HD, MA, V, DIS, NKE, SBUX, MCD, WMT, COST, LOW, TGT, TJX, CMG, MAR, HLT, MGM) + Cyclicals (CAT, DE, BA, HON, MMM, GE, EMR, ETN, ITW, PH) + Energy (XOM, OXY, FANG, CVX, SLB, COP, EOG, PSX, VLO) + Defense (LMT, RTX, GD, NOC) + Transport (UNP, FDX, DAL) + Telecom (T, VZ, CMCSA, TMUS, CHTR) + REITs (SPG, O, AMT, EQIX, PLD, CCI, PSA) + ETFs (SPY, QQQ, IWM, XLE, XLF, XLK, XLV, GLD, TLT, DIA, XLY, XLP, XLI, XLU, XLC, HYG, VXX). SQ excluded (Yahoo ticker change), X excluded (acquisition).

### Worker/iOS Feature Parity

**Status (2026-05-04): 345/345 tests passing at 1e-7 absolute tolerance.** Three fixtures (BTC, ETH, TSLA), every feature individually asserted. `cd marketscope-worker && npm test` runs the suite; `predeploy` hook on `npx wrangler deploy` runs it too so a failing parity blocks deploy.

Generation: iOS BacktestView → "Capture Parity Fixture" (DEBUG only) → copies the JSON from sim's `Documents/ml_exports/fixtures/` → user moves to `marketscope-worker/test/fixtures/backtest-canonical/`. Fixtures contain candle slices, derivatives signals, prev snapshots (with 7-bar history windows), `evalTimestampMs`, and the expected feature dict + ML probability.

Fixes landed during the parity push (commits `2ead207`, `e0f6ea1`, `5fe608d`, `732c154`, `c13be74`):
- Worker EMA seed corrected (was `values[0]`, now SMA of first `period` to match iOS `MovingAverages.computeEMA`)
- MACD trail-aligned across the two EMAs and the signal line
- BB squeeze: 120-bar lookback × 0.5 threshold (was 20-bar × 0.75)
- VP features use the 4H reference price (worker was using daily close)
- d/h/eEmaCross + d/hAboveVwap recomputed in `computeAllFeatures` against 4H close (matches `BacktestEngine` MLFeatures lines 576/607/646/603/643)
- RSI divergence ported from iOS `RSIDivergence.detect` peak/trough analysis (worker had a naive slope check)
- 7-bar Hist windows in `PreviousSnapshot` (`dRsiHist7`, `hRsiHist7`, …) so `*Delta = current - hist[0]` matches BacktestEngine `current - history[count-7]`
- `barsSinceRegimeChange` increments via `prevSnapshot.prevRegimeCode` + `prevBarsSinceRegimeChange`
- `fundingSlope` appends current `fundingRateRaw` to prev hist before regression (matches iOS BE lines 895-896)
- Daily VWAP, AboveVwap, and EmaCross all reference 4H close
- BacktestEngine fixture-capture off-by-one fix (snapshotted post-update history → was producing `prevSnapshot.hRsi == current_rsi`)
- Lookahead fix on stock daily features (gap/relStrength/beta/52week now use post-drop daily slices — see `Backtest & Training` section)
- Worker temporal features (`hourBucket`, `isWeekend`, `dayOfWeek`, `earningsProximity`) use the fixture's `evalTimestampMs` instead of `Date.now()` so tests reproduce iOS canonical at the bar boundary

### Model Comparison Results

Crypto LGB d4 t150, stocks XGB d5 t100 (deeper/more-trees showed diminishing returns; d4 = d5 accuracy). Carried from v10 selection into v11/v13. **Full reliability tables, the "own-data vs fresh-data" accuracy trap, and parity details: `docs/research/ml-model-versions.md`.**

## UI Enhancements (2026-04-25)

- **Setup overlay on chart**: Entry (cyan), SL (red), TP1/TP2 (green) lines drawn on candlestick chart
- **Analysis summary card**: Compact direction/entry/SL/TP/ML card above AI markdown
- **ML Win badges**: Each favorite pill shows ML probability percentage
- **Active trade banner**: Unrealized PnL and distance to TP1 for tracked trades
- **Symbol swipe**: Horizontal swipe on price header switches favorite symbols
- **Win/loss streak**: `5W 2L` indicator below candle momentum pills
- **Regime badge**: TRENDING/RANGING/TRANSITIONING capsule on price header
- **Event countdown**: Live countdown timer to next high-impact economic event

## Outcome Feedback Loop (server-side since 2026-07-09)

The FULL setup lifecycle runs on the box (`marketscope-worker/src/outcome-tracking.ts`): `/full-analysis` registers every parsed setup (or the FLAT decision) into `tracked_setups` at analysis time, and the cron's `resolveTrackedSetups` pass advances them every ~5 min against 15m crypto klines / 1h stock candles (entry touch, +1R break-even, completed-candle cursor with conservative same-bar stop precedence, 12h pending expiry with simplified re-eval, 7d untriggered prune, FLAT graded at +24h `|move| > 1.5%`). Counted terminals (tp2_win/tp1_win/partial_be/loss ONLY) are inserted into `trade_outcomes` — outcomes resolve whether or not the app is ever opened. `TRACKED_MODEL_VERSION` / `TRACKED_PROMPT_VERSION` in outcome-tracking.ts are the version registry of record.

The LLM prompt includes recent resolved trade outcomes for the current symbol (if >= 3 exist matching the worker's model_version filter — IN(10,11,12,14) crypto / IN(12,13,14) stock as of v14), and reads Active Trade State from its own `tracked_setups` (body.activeSetups is a legacy-app fallback only). LLM instructed to calibrate confidence based on patterns.

## A/B Testing Infrastructure (2026-05-29; collapsed 2026-05-30)

Setups are bucketed at registration time into `baseline` or `treatment` prompt versions. The bucket is deterministic on `(deviceId, day)` via UTF-8 byte parity, so a single user's day isn't split mid-session but different days re-randomize. Honors the `experiments_enabled` UserDefault (default ON) — toggling OFF in Settings always returns baseline.

**A/B collapse (2026-05-30):** Both constants now equal `"2026-05-30-stoch-direction"`. MarketScope has a single user (the developer); n=1 cannot generate statistical power. The collapse also resolved an asymmetric-UX problem: the worker notification gate change to bias-OR-Stoch union (same date) fed Stoch-routed notifications to baseline users whose prompt had no STOCH_CROSS block — those analyses dead-ended at "biases_MIXED auto-FLAT → NO SETUP". Collapsing means every analysis runs the consolidated treatment prompt (which understands Stoch as a co-equal direction primitive). All historical `prompt_version` tags on resolved outcomes remain — only new outcomes get the consolidated version. To restart A/B testing if user count grows, bump `treatmentPromptVersion` to a new tag while leaving `baselinePromptVersion` at `"2026-05-30-stoch-direction"`.

- **Bucket assignment**: `OutcomeTracker.assignedPromptVersion(deviceId:date:)` still routes via UTF-8 byte parity, but both branches now return the same string post-collapse.
- **Plumbing**: `AnalysisService` computes the assigned version once per analysis run, then wraps `provider.analyze()` with `AnalysisPrompt.$promptVersion.withValue(...)` (TaskLocal) so the prompt-build sees the same bucket the resulting `TrackedSetup` gets stamped with. Prompt and outcome stay in sync — no risk of prompting under one bucket and recording under another.
- **Per-version stats**: `OutcomeTracker.versionStats(lookbackDays:)` slices the existing tracked-setup archive by `promptVersion` (no separate storage). Returns `[String: VersionStats]` with counted/resolved/wins/losses/winRate/avgRR per version. After collapse, the dashboard shows historical versions (legacy, 2026-05-09-multihorizon, 2026-05-29-experiment) as closed cohorts plus growing 2026-05-30-stoch-direction.
- **Dashboard**: `OutcomeDashboardView` "A/B: Prompt Version (30d)" section still renders; useful for comparing the consolidated current prompt against the closed historical cohorts.
- **Active treatment behavior (now active for everyone)**: see "Direction Primitive Architecture" section for the full list of treatment-conditional code blocks (all `isTreatment` checks now evaluate true).

## Historical Analysis Sharing (2026-05-04)

`AnalysisHistoryView` → tap a row → `HistoryDetailView` shows the snapshot. Toolbar's right side has a `ShareLink` (`square.and.arrow.up`) that exports plain text mirroring the live-screen share format: symbol/timestamp, price-then/now (with delta if currentPrice is available), bias snapshot, trade setup if any, and the full Claude/Gemini markdown.

## Target Selection System

Three-layer quality scoring for TP1/TP2 selection (replaced naive "nearest 3 levels"):
- **Layer 1**: Hard R:R/ATR band constraints (TP1 1.0-2.5, TP2 1.8-4.0)
- **Layer 2**: Quality scoring (1.5×strength + rrFit + clearance + freshness)
- **Layer 3**: ATR fallback with snap-to-nearest-level
- Level confluence: levels within 0.3 ATR merged into reinforcing clusters
- Weighted clearance: obstacles penalized by their strength
- Counter-trend: tighter bands (TP1 0.8-1.5, TP2 1.3-2.5) when 4H opposes daily

### Crypto Runner Widening (2026-05-30)

Within the tighter-band (`isWideBand`) path, the TP2 runner is now market-aware: **crypto** uses ideal 3.0 ATR (band 2.0–3.5, R:R cap 1.75), **stocks** stay at ideal 2.5 ATR (band 2.0–3.0). Justification: `ml-training/composite_band_backtest.py` models the actual execution (50% off at TP1, stop trails to break-even, runner to TP2) on the clean multi-fold WF (incl. 2022 bear). Once TP1 books and the stop is at BE the runner is downside-free, so a wider TP2 only adds upside — crypto blended EV climbs +1.29R→+1.37R going 2.5→3.0 ATR (+1.42R at 3.5; knee ~3.0–3.5). Stocks gain only +0.007R from the same widening and carry overnight gap risk through the BE stop, so they're left at 2.5. The ATR-fallback TP2 multiple matches (crypto wideBand 3.0×, else 2.5×). `isCrypto` = `symbol` ends in `USDT`.

### Band-Default Inversion (A/B treatment, 2026-05-29)

Per-symbol EV analysis on `csv_exports_v11/` + `csv_exports_v13/` (n=237) showed 86% of symbols see ≥ +0.01 R/trade gain from the tighter DOGE-style bands (TP1 1.5 / TP2 2.5 / stop 2.0 ATR) over the historical wide defaults (TP1 2.0 / TP2 4.0). Inversion lives in the treatment A/B bucket only — baseline keeps the previous behavior so the archive stays comparable.

- `useTighterBands(symbol:)` in `AnalysisPrompt.swift` is the single switch:
  - Baseline bucket: tighter only for `wideBandSymbols` (DOGEUSDT). Preserves the pre-A/B archive's behavior.
  - Treatment bucket: tighter by default; `trendingSymbols` whitelist (~17) opt back to wide.
- `trendingSymbols` (whitelist that keeps wide defaults under treatment): GLD, COIN, PFE, GME, CAT, JUPUSDT, INTC, MU, HBARUSDT, NEOUSDT, ENJUSDT, CMG, TIAUSDT, TEAM, XLC, SNAP, ON, NVDA. Edge values from the EV analysis are inline in the doc-comment.
- Both buckets and the whitelist apply only outside counter-trend setups — counter-trend keeps its own dedicated band block.

## Counter-Trend Reversal Setup

Re-validated CLEAN 2026-07-06 (`ml-training/mixed_flat_test.py`, v14 regen — the original 73-86% numbers were leak-era): non-aligned bars (daily/4H conflict or neutral) carry ~2× the goodR rate of aligned bars — crypto 61/59% vs 33/30%, stocks 70/71% vs 39/35%; flat across trend age. Direction stays a coin flip in every state (P(up24) 48-53%). Prompt allows counter-trend reversal when ML_WIN >= 70%, with tighter targets (TP1 1.0 ATR, TP2 2.0 ATR) and MODERATE conviction cap. Since 2026-07-06 the Conviction Envelope's `biases_MIXED` auto-FLAT is ML-gated (fires only when ML < 70) so this playbook is actually reachable — see the 2026-07-06 decision entry.

## Direction Primitive Architecture (2026-05-30)

The system uses **two direction signals as a union** rather than picking one primitive:

```
notificationDirection(biasAlignment, dStochCross) → +1 / -1 / 0
  if bias and Stoch both fire and disagree → 0 (skip)
  else                                     → bias direction if set, else Stoch direction
```

Implementation lives in `marketscope-worker/src/index.ts` (notification gate) and `CryptoLens/Services/AnalysisPrompt.swift` (LLM prompt rules — STOCH_CROSS block in the treatment-conditional section, which is now always active after the A/B collapse).

### Why this primitive

`ml-training/direction_primitive_sweep.py` tested 12 direction primitives; the union of bias OR dStochCross won on **total R captured** on both markets (stocks 12× / crypto 1.9× the former bias-alone production), per-trade EV nearly identical — it wins by firing more often without diluting EV. Leakage-free re-validation (`edge_revalidate.py`) reproduced the per-trade numbers within ~0.03R and held through the 2022-bear fold. **Full sweep tables, the leaky-vs-clean comparison, and why bias differs on stocks (~5% fire, no derivatives/cross-asset) vs crypto (88% bias∩Stoch agreement): `docs/research/edge-direction-primitive.md`.**

### Tested-but-rejected

The full graveyard — rejected direction primitives (hStochCross, hMacdCross, dEmaCross, dStack, dDivergence, the bias∩Stoch intersection), the Stoch-only notification gate (shipped + rolled back same-day for −80% R), the stock direction model, the exhaustion gate, ML phases 4/5/6 — with the killing numbers: **`docs/research/rejected-hypotheses.md`. Check it before re-proposing anything.**

### Coherence between worker + iOS

The worker decides whether to notify based on the union primitive. The iOS prompt (treatment-conditional STOCH_CROSS block, now always active) has explicit rules for how the LLM should weigh Stoch direction relative to bias direction (agree → high conviction; contradict → flag tension; bias MIXED + Stoch decisive + ML≥65 → override auto-FLAT; both 'none' → bias drives). The result is a system where the notification gate and the LLM analysis see Stoch the same way.

## Known Remaining Issues (Low Severity)

Four of the eight items here were fixed 2026-07-24 (see the decision entry below): the redundant
`pending_setups` table, the missing App Group entitlement, the APNs sandbox-first latency, and the
derivatives archive over-writing. Schema drift is closed by `migrations/007_schema_drift.sql`. What
remains:

- **No certificate pinning on network calls — deliberate WON'T-DO, not a backlog item.** Verified
  2026-07-24: `marketscope.ludikure.org` serves a **90-day Google Trust Services cert** (issuer
  `GTS WE1`, CN=ludikure.org, e.g. Jun 5 → Sep 3 2026) via the cloudflared tunnel. Pinning the leaf
  SPKI would brick every install at each auto-renewal (~quarterly, silently, with no server-side
  signal); pinning the intermediate or root is weaker AND still breaks whenever Cloudflare rotates
  CA (it issues from both GTS and Let's Encrypt and can switch without notice). The asset being
  protected is a device auth token to a single-user hobby backend, already over TLS with a public CA
  — so pinning trades a real, recurring self-inflicted-outage risk for a marginal reduction in an
  already-remote CA-compromise threat. Revisit only if the backend moves to a cert whose rotation we
  control.
- Parity fixtures (BTC/ETH/TSLA at 2026-05-04) still in use under v14 — `expected.mlProbability`
  values were updated in-place via `marketscope-worker/scripts/update-fixture-ml.ts`. Feature-level
  parity assertions are still measured against the 2026-05-04 feature snapshots. **Low value, and
  it needs you:** fixtures are captured by the DEBUG-only "Capture Parity Fixture" button in
  BacktestView on a simulator, then hand-copied out of the sim container — it can't be automated
  headlessly. And parity is computed from each fixture's OWN candle slices, so a stale capture date
  doesn't weaken the 1e-7 assertion; it only means the fixtures don't cover recent market
  conditions. Worth doing when you're next in the simulator anyway, not before.
- Backtester: crypto regen ~7h at concurrency 8 (Binance rate-limit cascade); stocks regen ~3.5h
  across two passes (Yahoo TCP drops at concurrency 8). Section H/K of
  `/Volumes/External/Downloads/marketscope-postponed-work.md` documents the concurrency tuning +
  raw candle cache opportunity. **Genuinely open**, but it's a multi-hour perf project whose only
  honest validation is a full regen, so it wants a dedicated session.
- ~~72h persistence model not yet retrained on fresh data~~ — RESOLVED 2026-06-05: retrained crypto
  on leak-clean `csv_exports_v11_fixed` (stock was leak-spared, reproduced identically). See the
  2026-06-05 decision entry.

## ⏰ Dated action items

- None open. (The 2026-09-03 ICX/STORJ delist is handled in code: `DELISTED_AT` +
  `activeArchiveCrypto()` in `marketscope-worker/src/index.ts` drop them from the live pass at
  03:00 UTC that day automatically. They stay in `ARCHIVE_CRYPTO` and in every training set.)

## Recent Architectural Decisions

Reverse-chronological log of major architectural changes. New sessions should scan from the top — most recent context is most relevant for understanding the current system state.

Entries before 2026-08-26 are in [docs/decisions-archive.md](docs/decisions-archive.md), newest first, continuing where this log stops. They were moved on 2026-09-18 because this file is loaded whole into every session, and at 368 KB it no longer fit a local model's window.

### 2026-12-11 — "No stop, control the size instead" tested: on the bot's trades it keeps ~7% of the profit at the same risk

User, after a YouTube video arguing against stop losses: *"Test it."* Pre-declared at `f1d1b19`
(`docs/research/no-stop-sizing.md`), no amendments. Same entries and targets through `_payoff`, the
stop removed, each no-stop position sized by the symbol's trailing-year 99th-percentile adverse move
over the hold (W) instead of the stop distance; judged per unit of worst-case risk (RU).

- **Bot shorts (57,085 out-of-fold scanner proposals, 1 ATR / 5R / 72h): RU +0.198 with the stop vs
  +0.014 without, Δ −0.184 [−0.335, −0.027], 1/11 half-years → NOT SUPPORTED.** Per trade in percent of
  price the two are equal (+0.38% / +0.42%); W is 14.9× the stop (19% BTC, 35% alts over 72h), so the
  stop buys ~15× the position (41% vs 2.9% of equity per 1% of risk). 0.05R stop slippage or the bot's
  four coins alone put the CI's upper edge at +0.007 / +0.012.
- **App setups: INCONCLUSIVE both sides.** The 4 ATR LONG stop does cut winners in price terms (+0.55%
  vs +0.17% per trade, CI clear; +2.8% held 30 days), worth +0.03 / +0.05 RU, CIs spanning zero, on
  survivor-only coins.
- **No-stop shorts held 30 days broke their own sizing:** worst trade −10.4 RU, worst week −2.0 RU per
  trade, against −1.43 R / −1.16 R with the stop.

Predictions: 1 held, 2 half, 3 failed. **No code change**; the bot's and the app's stops stay.

### 2026-12-08b — Order-book depth adds nothing to the crypto model (v16); the taker ratio is now the same quantity in training and serving

User: *"can this be added?"* (historical depth; the taker train/serve mismatch), then *"Go"*. Pre-declared at
`ab50e8a` (`docs/research/ml-v16-depth-taker.md`), no amendments.

- **Taker ratio, training side fixed (`scripts/fetchers/vision.ts`):** it is now taker-buy / (volume − taker-buy)
  of the bar's own 4h futures kline, which matches the box's settled `takerlongshortRatio` (`period=4h`)
  within 0.5% on 99.9% of 6,179 archived rows; the old source was one arbitrary 5-minute row of the daily
  metrics file (corr 0.015). `derivativesCombined` is clamped ±3 in training as in serving (was ±2; 12.5%
  of rows). **Serving is still wrong at the decision:** in the first 5 minutes after a 4h close fapi returns
  a partial window 81% of the time, and the cron scores then. **Serving fixed the same day at the user's
  request (`1ae91a3` on `cal-grader-fix`, 968 tests):** `fetchLiveDerivatives` reads the closed 4h fapi kline
  (`takerFromClosedKline`), and the 5-minute derivatives cache is invalidated when the closed window
  changes (`derivCacheFresh`); mirrored into the working tree. **Deployed** by the user's command via `tools/release-box-image.sh`; `/health` serves `1ae91a39cb78`, cron heartbeat fresh.
- **Depth:** Vision `bookDepth` daily medians for 77 symbols from 2023 (`bookdepth_backfill.py`), five
  features lagged two days so serving could build them from the same files (the live 500-level book
  spans only ±0.14% on BTC). **Mean ΔAUC D − B −0.0012 [−0.0031, +0.0005], 1/3 folds positive** — the size
  of the noise-column selftest; 1.0% of splits. Nothing staged.
- The taker/clamp fix moves offline AUC by +0.0000..+0.0007. Full regen `csv_exports_v16` (77/77, 7.8h)
  is row-identical to v15 except the three taker-derived columns. Predictions: 4 of 5 held.

No model, worker or app change.

### 2026-12-08 — v15 retrain fails: fresh data does not fix v14's Oct–Nov shortfall; a Vision cache bug had dropped June 2026

User: *"Can we retrain?"* Pre-declared at `4cd7bee` (`docs/research/ml-v15-retrain-2026-12.md`): v14's
exact configuration trained on a full regen to 2026-09-29 (C) vs the shipped v14 (I), held-out
2026-10-01 → 12-05, ship only if ΔAUC ≥ +0.005, CI lower bound > 0, top decile within 0.005.

- **Run 1 was invalid.** `scripts/fetchers/vision.ts` cached every Vision 404 forever, including files
  not yet published: the July regen had recorded June 2026's monthly klines as missing (the daily
  fallback covers only 75 days), so every regen since silently dropped **June 2026 for all symbols**, and
  the October one set October funding to a forward-fill and `basisPct` to 0. Found because C0 lost to I
  and v14's extra rows were all June. **Fix `dbf8b1f`:** a 404 marker written before the file was due
  (monthly: 15 days after month end; daily: 3 days) is re-requested. Amendment A1 re-ran the same test.
- **Run 2 (final): FAIL on all three legs.** I 0.5912 / C 0.5827 / C0 (cutoff Jun 30) 0.5805;
  **C − I −0.0085 [−0.0279, +0.0080]**, C − C0 +0.0022. Five more months add nothing; a fresh model is
  as bad or slightly worse on the same months. Refit folds 0.664 / 0.683 / 0.656 vs v14's 0.672 / 0.670 /
  0.678. Nothing staged. 1 of 5 predictions held.
- **Live:** v14 is below its estimate since October (0.590 Oct–Nov vs 0.674), but a decline trend is not
  significant (+0.069 [−0.017, +0.157]). The shortfall needs new inputs, not more rows: candidates are
  historical order-book depth (Vision `bookDepth`, 2023+) and fixing the taker-ratio train/serve
  mismatch (training one 5-minute row, serving the 4-hour ratio, corr 0.015). USDT-M liquidations have no public history.

No model, worker or app change.

### 2026-12-07 — Whale deposits into offshore exchanges, from our own chain labels: INCONCLUSIVE, and the effect was which week

User: *"explore if we can figure from blockchain if certain whales moved a lot of BTC to or away from
exchanges."* Step 1 (`docs/research/whale-exchange-flows-feasibility.md`, a subagent, no prices read):
every 2020+ transaction moving ≥ 99 BTC extracted from `bigquery-public-data.crypto_bitcoin` into the
user's project (dataset `whale_flows`, 3.67M tx, 400 GB billed, inside December's free TB); exchange
labels from published proof-of-reserves lists (OKX 6,724, Bitstamp 482, Binance 106, Bybit, HTX) plus
DefiLlama and Bitwise ETF wallets, expanded by co-spending to ~1.57M addresses (WalletExplorer agrees
59–60/60). **Coinbase publishes no addresses, so Coinbase and every spot-ETF flow are invisible**;
coverage of Coin Metrics' inflow volume falls from 57% (2022) to 19% (2026). Outflows are unusable (22%
of apparent large withdrawals are the exchange's own change).

Step 2, pre-declared at `7915d39` (`docs/research/whale-inflow-test.md`): point-in-time inflows into
the nine big offshore exchanges, exchange-hours ≥ 1,000 BTC, recognised within 24h, exchange-to-exchange
hops dropped, entry 1–2h after recognition, vs half-year × momentum-matched hours. Development 2020–25:
24h excess **−0.88% [−1.31, −0.46]** on 1,644 hours / 270 weeks, but 2020–22 only (−1.13%); **2023–25
+0.35%**, and the short's net median is negative → **INCONCLUSIVE**, holdout not opened. Post-hoc
same-week control: −0.11% / −0.20%, CIs across zero. Whales deposited during the 2021–22 sell-offs;
the hour itself times nothing. Closed. No code change.

### 2026-11-29 — Paper trader drops ADA: its stops fill worse than the backtest charges

User: *"Ok drop ada"*, after the paper bot gave back ~$2.8k in 12 straight stops since Nov 21
(3 correlated bursts, inside the backtest's −$17k drawdown). Measured on the box's closed stops:
ADA fills **0.144R past the stop** on the thin `ADA-*-CDE` book against ~0.03R on BTC/ETH/SOL/XRP,
so its losses run −1.26R vs −1.13R, a cost no backtest charged. `server/paper-trader.ts` default
`PAPER_SYMBOLS` is now `BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT` (no box env override exists). An open
position keeps its feed after a restart (`wantedProducts` includes open positions). The one open
ADA short had already been closed manually at 18:52 UTC, +0.91R / +$213, before the deploy.
**Deployed `97be9e9` (cal-grader-fix)** by the user's command; `/health` serves it and the log reads
`started: BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT … 0 open restored`. Record at deploy: 43 closed,
equity **$25,515 (+2.1%)**. Mirrored into the working tree.

### 2026-11-23 — Paper trader review, and "skip shorts after a bounce off a 90-day low": INCONCLUSIVE

Paper bot as of 2026-11-21 (read from the box's D1): 30 real trades, all shorts, +18.5R, **+0.62R
per trade** (95% CI −0.24 to +1.47), equity **$28,077 (+12.3%)**; 5 of the 30 reached the 5R target,
including the first BTC trade. The bogus stale-print XRP row (−$169.85) was deleted at the user's
request. Post-mortem: winners and losers are indistinguishable at entry; 0 of 17 stopped trades
would have reached target later; shorting every 4H close on the same coins in the same weeks made
+0.29R, and the bot beat random same-coin same-week shorts by only +0.15R (67% of draws). The bear
market did most of the work.

User: *"entering a short after a price bounced after 90 day low is unrealistic."* Pre-declared at
`fd6558a` ([[bounce-low-short]]): the bot's 1 ATR / 5R / 72h short through `_payoff`, 24 symbols.
**Development passed every SUPPORTED criterion** (−0.22R vs −0.00R, all 24 coins, 9/11 half-years,
9/9 grid cells, −0.26R vs momentum-matched; shorting AT the low with no bounce +0.31R). **The one
holdout look (2026 H1, 21 weeks) did not confirm: +0.14R [−0.41, +0.83] → INCONCLUSIVE.** All five
of my predictions failed. No change to the bot's entries.

**Forward tag deployed** (`4796d9e` on `cal-grader-fix`, `/health` serves it; mirrored into the
working tree): every new paper short records the state at its signal bar in `entryTags.bounceLow90`
(`src/paper/bounce-low.ts`, computed after the fill, read by no rule), and `GET /paper` returns
`forwardTests.bounceLow90` — in-state vs not, with the 30 earlier trades counted as untagged because
the hypothesis came from them. `bounceLowState` is pinned against `bounce_low_short.py`'s own output
on 1,160 bars. A gap in the 90-day 4H series records `null` with the reason (Binance.US has one on
2026-08-31; the box's Binance.com series has none). At deploy all five coins were IN the state.

### 2026-10-25d — Weekly RSI thresholds, every pair from 20–45 × 50–80: none times the market

User: *"test different ratios like rsi < 40 and > 60, or any other combination."* Pre-declared at `75db3a5`
(`docs/research/weekly-rsi-threshold-grid.md`): 42 cells on the 152 long-history series, grid-level max-statistic
null (common circular shifts across cells and series), plateau and survivorship criteria.

- **0 of 42 work out of domain** (16 INCONCLUSIVE, 26 NOT SUPPORTED). All-series median timing alpha within ±0.4%/yr;
  best cell RSI < 25 → > 75 +0.32% vs a random-best of +0.30% (95th +0.49%), **grid p 0.454**. No cell has 60% of
  series above random.
- Groups cancel: stocks and futures slightly positive in nearly every cell, indices positive for entries ≤ 30,
  **FX negative in all 42**. Shallow entries (40, 45) are the worst cells; **RSI < 40 → > 60: −0.25%, NOT SUPPORTED;
  on BTC −12.3%/yr** (14th percentile).
- Closed trades win 60–85% (exit-driven; the timing alpha is zero).

Predictions: 4 held, 1 half, 1 mostly. **No code change.**

### 2026-10-25c — Weekly trend rules out of domain: the Hull MA lead is crypto-only; slow trend is a small, general drawdown tool

User: *"Download any instrument that has many years of data."* 132 instruments (S&P 500 from 1927, 23 indices, 49 US
stocks from 1962, 18 funds, 22 futures, 20 FX pairs both ways = 152 series). Pre-declared at `5533f68`
(`docs/research/weekly-trend-out-of-domain.md`), rules fixed from crypto, 0.05%/side.

- **close > Hull MA 20: DOES NOT GENERALISE** — median timing alpha > 0 in 1 of 5 groups, S&P 500 negative in 9 of 10
  decades; behind SMA40 in every group. The crypto lead does not travel (its forward test continues).
- **close > SMA40: PARTIAL** — +0.85%/yr indices, +0.94% FX, ~0 funds, negative single stocks and futures; S&P 8/10
  decades; 62% of series above random. Median max drawdown −46% vs −65%. At 0.25%/side it drops to 2/5.
- Off crypto every rule's group median is within ±3%/yr; the 2010s were bad for all trend rules; FX trends both ways
  (85–95% above random). RSI < 30 → > 70 is positive in 4 groups (on crypto it made money but its timing was ~zero; it never lost, it trailed B&H); survivor stocks inflate it.

Predictions: 3 held, 1 mostly, 1 failed. **No code change.**

### 2026-10-25b — Weekly close > Hull MA 20 scored on the holdout: MIXED

User: *"Yes, go ahead"* to scoring the battery's best-replicating rule forward. Pre-declared at `3808caa`
(`docs/research/weekly-hma20-holdout.md`) as a single confirmatory test, rule and verdict fixed. Holdout 2025-12-29 →
2026-10-19 (panel to 2026-07-27). **BTC +15.2% vs B&H −6.3%** (timing alpha +22.7%, DD −29% vs −40%), ETH −2.7% vs
−18.6%, **XRP −51% vs −30%** (four whipsaw losses). Panel: loss cut from −41.5% to −26.8% and drawdown smaller on 23/23,
but median timing alpha −1.7% (48% positive) — being out half the time did the work, not the timing. **MIXED.** 3–4
trades per coin, as pre-declared weak either way. Forward readings as data extends; final 2027-12-27. No code change.

### 2026-10-25 — Weekly indicator battery: fast trend rules carry over to falling coins, slow ones do not; close > Hull MA 20 is a lead

User: *"Try other indicators on weekly. This is an unexplored territory I feel."* Pre-declared at `e182d3a`
(`docs/research/weekly-indicator-holding-battery.md`), same judging as 2026-10-24c (timing alpha, random timing,
halving cycles, the 24-coin panel; 80-week warm-up). 26 trend/state rules, 4 oscillator rules, 5 BTC valuation rules.

- **0 of 35 SUPPORTED.** 21 of 26 trend rules give BTC +10–26%/yr timing alpha at the 85th–99th random percentile;
  WRC across the 30 p 0.108, best Holm 0.28. All four oscillator rules lose (−4% to −19%/yr). Volatility targeting
  alone has no timing alpha; × SMA40 it gives the best Sharpe (1.14) and drawdown (−55%), a sizing effect.
- **The new fact is which trend rules replicate.** Fast ones (close > Hull MA 20, Heikin-Ashi green) pass ETH, XRP and
  the panel, where B&H lost −38%/yr median; slow ones (SMA40, 52-week momentum, Donchian 52/26, Ichimoku cloud) are
  the worst there. **close > Hull MA 20**: BTC +25.7%/yr (random 99.1, 4/4 cycles), ETH 97.5, XRP 83.7, 78% of panel
  coins positive, panel median CAGR −2% vs −38%; survives 0.25% fees. Fails only Holm 0.28 / WRC 0.11. Lead; the
  honest test is forward.
- **Arm C:** 200-week-SMA buys and MVRV < 1 buys won every trade (2 completed each); Mayer < 1 rules lose.
- Amendment A1: NEAR skipped (102 complete weeks). Predictions: 3 held, 1 held as worded, 2 failed (slow rules were
  worst, not best; two panel medians turned positive).

**No code change.**

### 2026-10-24c — Weekly RSI + MA combinations, judged with the drift removed: trend timing on BTC is real-looking, RSI adds nothing

User: *"Does any combination of rsi and ema or sma on weekly provide any signal to buy and hold? … Measure it. Buying
and holding is misleading because btc history is short and it was only going up for a long time."* Pre-declared at
`3942ac3` (`docs/research/weekly-rsi-ma-combos.md`): 32 long/cash rules (8 components, 24 combinations), judged on
**timing alpha** (net − average exposure × coin return: zero for B&H, positive only if the timing earns), the
circular-shift random-timing null, BTC halving-cycle windows, and the 24-coin panel where B&H lost −26%/yr.

- **0 SUPPORTED** (30 INCONCLUSIVE, 2 NOT SUPPORTED). Fees at 0.25% change nothing.
- **BTC:** every trend rule and combination has timing alpha +16% to +25%/yr, positive in all three complete halving
  cycles (negative in the 20-month 2024–25 window for most), random percentile 90–98, and **WRC across the 32 passes
  (p 0.035)**. It fails Holm on the per-rule null (best 0.70), fails on XRP (WRC 0.51) and fails the panel: on 19 coins
  that fell, the best rule's median CAGR was −3%/yr (B&H −30%), positive on a third. BTC's best rule (close > SMA40)
  is among the panel's worst. The strongest timing result in the vault's holding tests, and still not a signal.
- **Combining RSI with an MA adds nothing**: no combination beats its best component on BTC, ETH, XRP and the panel
  together. "Buy weekly RSI < 40 while above the 40/50-week SMA" never fired; at < 45 it lost.

Predictions: 4 held, 1 mostly. **No code change.**

### 2026-10-24b — Weekly oversold follow-up: better exits close about half the gap; saving cash for oversold loses to DCA every time

User: *"Yes"* to both follow-ups. Pre-declared at `b1c9ebf` (`docs/research/weekly-oversold-followup.md`).

**Arm X: the RSI < 30 entry with 10 cycle-keeping exits** (trailing stops, armed SMA breaks, RSI > 80 then a fall,
time exits):
- CAGR rises from +15% (the RSI 70 exit) to +40–53%, against B&H +95%. Sharpe about B&H's; drawdown −63% to −70%
  against −85%.
- The only rule ahead of B&H is **"hold 156 weeks"**: +87%, Sharpe 1.14, random percentile 91.5, and 88 to 92 on
  ETH and XRP. It is the halving cycle picked with hindsight, on 3 trades, the best of 20 rules (WRC p 0.82).
  INCONCLUSIVE.

**Arm D: a $100/week saver deploying the whole cash pile at weekly RSI < 30**
- **Loses to plain DCA in all 11 BTC start years** (0.24–0.92×), all 7 on XRP, and 6 of 7 on ETH.
- The oversold weeks themselves are better than random weeks (median percentile 87). Two things sink it: the cash
  waits a whole cycle and then buys at a higher price than DCA paid (2.95× for a 2015 start), and nothing was
  deployed after June 2022.
- The 24-coin panel's 79% is the 2021 top against the 2022 bottom, one episode.
- **NOT SUPPORTED.**

Fixes: A1 removed carried-in positions; A2 fixed a panel/long-panel merge in the display (arm X output byte-identical).
Predictions: 2 held, 2 failed, 1 half.

**No code change.** Untested: oversold as a trigger to add OUTSIDE money on top of DCA.

### 2026-10-24 — Weekly RSI < 30 → sell at 60/70 on BTC: three winning trades and a losing strategy

User: *"buy below 30 rsi and sell when above 60 or 70 … analyze weekly timeframe against rsi, sma and other
indicators and see if holding afterwards can lead to profitable trades."* Every earlier holding test ran on daily
bars. The only weekly test before this, [[weekly-direction]], scored states on the next 1 and 4 weeks and never held
a trade to an exit.

Pre-declared at `334c48d` (`docs/research/weekly-holding-systems.md`):

- **Rules:** 30 long/cash rules. 21 are mean-reversion (buy RSI < 25–40, exit at RSI > 50–80; up-cross variants; an
  SMA20 exit) and 9 are trend.
- **Execution:** the weekly signal is traded at the next daily close.
- **Data:** BTC from 2012, ETH, XRP, and the 24-coin panel.
- **Control:** a circular-shift random-timing null that keeps each rule's exposure, trade count and durations, plus
  Holm, WRC, and at least 5 trades to be SUPPORTED.

**Results:**

- **0 SUPPORTED.**
- **The user's rule (RSI < 30 → > 70):** 3 BTC trades, all winners (+74%, +123%, +67%), entered within weeks of the
  2015, 2018 and 2022 lows. Yet **CAGR +15% against B&H +95%**, Sharpe 0.59 vs 0.85, random-timing percentile 62.5.
  The exit at RSI 70 comes early in each recovery, and the rule then sits in cash through 2016–17, 2020–21 and
  2024–25. What it buys is a −36% max drawdown against −85%.
- **Wider entries are worse:** RSI < 35 or < 40 falls to the 14th–37th percentile, with entries mid-decline.
- **Weekly trend rules repeat the daily G3 result:** 93rd–99th percentile and better drawdown on BTC, WRC p 0.70–0.77,
  and they fail on XRP.
- **The 24-coin panel's 83% above random is one event:** the 2022 bottom, seen 18 times.
- **Fees:** 0.25% per side changes nothing.

**Predictions:** 3 held. 2 failed (BTC percentile 62.5 against ≥ 80, and the panel), plus half of prediction 4.

**No code change.** Untested and the user's call: the same entry with a cycle-keeping exit, or DCA-on-oversold. Neither
can reach 5 BTC entries.

### 2026-10-21 — The stock study verified two ways; the verdict rule had three defects; under v2 nothing is SUPPORTED

User: *"no publishing something like this without really knowing if we are correct"* (book on hold), then *"use two
agents"*. A **clean-room rebuild** from the pre-registration alone (`cleanroom-stock-replication`) reproduced Nison at
chance, Bulkowski's ultimate move = a same-momentum day (0.92–1.15) and Grimes below control — but passed inverse H&S and
triangles instead of the broadening bottom. A **planted-signal test** (`planted-signal-test`) found the machinery honest
(false positives 0–3.5%) and three defects in the shared rule: the absolute 0.55 direction bar (free for LONG on drifting
stocks, blind SHORT), Holm never applied, and an unpurged control (edges reported at ~78%). **Verdict rule v2**
(pre-declared `3e10369`): δ = P − base > +0.05, Holm-adjusted exR p in SUPPORTED, forward-only purge, MDE80 per cell;
calibration passed (false positives ≤ 1%, bias 0.91–0.99). **Under v2: 0 SUPPORTED in both implementations**; the
broadening bottom fails the direction leg only (δ lower bound +3.8pp; purged exR +0.24R, Holm 0.021); Grimes LONG becomes
NOT SUPPORTED. v2 costs LONG power: 80% detection at n 800 is 0.45R (20s LONG) / 0.34R (SHORT). Crypto batteries share
defects 2–3 and are not yet re-scored. Book stays on hold. Research-layer only.

### 2026-10-20b — The book's authors tested on their own market: US stocks, 2009–2025

User: *"well we are debunking the claim they did not make"* → *"Can we verify their claims on stocks?"* The local D1 snapshot
holds split-adjusted daily bars for 63 US stocks from 2009-05 and 68 more from 2019. Pre-declared at `7581e54`
(`docs/research/stock-replication.md`), results `29cb8ec`. **Bulkowski:** pattern ÷ same-momentum-day "average move to the
ultimate high" 0.89–1.13; 14 cells, **1 SUPPORTED — broadening bottom LONG** (60.9% vs 53% base, +0.14R [+0.01, +0.28],
both sub-periods, replicated on the second panel), holdout 21 events, unjudgeable; WRC p 0.41. **Grimes' template −0.20R /
−0.22R vs control** both sides, panels and periods. **Nison** 64 cells, 0 SUPPORTED, gap patterns no better; the symmetric
small positive is the one-week reversal of the prior 10-session leg (labelled post-hoc diagnostic). Chapters 13–15, 28,
appendices and front matter updated; 138 pages. Research-layer only.

### 2026-10-20 — Book verification pass: ~900 claims checked against the vault, 21 corrections, two tables re-sourced

User: *"I think we can continue with the book writing."* Six parallel fact-checks (one per chapter group) compared every
number, attribution and verdict word in `docs/book/` with its research note. Chapters 13–20, rewritten from memory after
the file loss, carried the fewest numeric errors; the first-draft chapters carried the conceptual ones. Fixed:

- **Sign and attribution errors:** the 2025–26 bear capture was the SHORT-below-falling-EMA rule on a 12-coin basket
  (+74.7%), not a cash rule on Bitcoin (ch 2, 4, 5); "561%" is the basket's rise, Bitcoin's was 571% (ch 5); the
  at-chance direction result belongs to the clean re-measure, not the leak-era sweep (ch 4); the convex trade's
  "−0.008R at the trader's fee" used the 0.25% tier the 2026-08-24 correction retracted — it is +0.042R at the real
  0.171% (ch 3, 25); "29%" is the top-decile 5-ATR excursion rate, not 5R-before-stop (ch 25); rail fades lose 0.09–0.13R
  NET, not gross (ch 8); "rounded numbers beat micro levels" was a mislabel of a RETEST-shape test — no round-number
  level test exists (ch 8, 10, and `ta-canon-coverage` corrected); "visited prices hold ~7pp better" is a retracted
  number and was presented as fact (ch 8); liquidation density "replicated every year" on a three-month feed (ch 12);
  three black crows reverse 54%, not 57% (ch 28); a post-FOMC 4h lead (62%) was described as "within 3pp of 50%" (ch 21).
- **Two tables with no source** (ch 24 per-coin 7-day moves and 3-ATR tails; ch 27 by-coin bullets) recomputed by a new
  script and note (`tail_frequency_by_coin.py`, `tail-frequency-by-coin.md`): on calendar weeks **BTC has had no 30%
  week in six years** (the draft said 1.4 a year, from overlapping hourly windows); SOL/XRP two or three a year.
- Smaller: 110 → 111 features; 12 primitives listed correctly; holdout opened for a handful of cells, not one; the
  matched control is a take-all cell mean, not "pattern-free bars" (ch 13–15); Appendix B's CryptoCred-levels row.
- Also folded in: the weekly-direction result (ch 3 Mode 4, 16, 17, 28, appendices); `btc-alt-lead-lag` corrected
  (ρ 0.68 is under half the variance, not two thirds).

- **The on-chain chapter now runs on our own data.** After the user's `gcloud auth login`, the realized-cap query ran
  on BigQuery's public `crypto_bitcoin` dataset (680 GB scanned, inside the free terabyte, 66 seconds; the dataset is
  current to the day). Our MVRV matches Coin Metrics at a log-correlation of 0.9999 with the identical 319 days below 1;
  hash ribbons from block headers give the same 25 signals. Chapter 23, Appendix A and `canon-remainder` G10 cite the
  own series; Coin Metrics remains only as the attributed source of the flows chapter's summary statistics.

- **Title decided:** *The Chart Says Nothing* — subtitle *Six hundred thousand candles, fifty myths, zero that survived a
  control*. The user's intended title played on Wiley's registered "For Dummies" series (which already has a *Technical
  Analysis For Dummies*) and was dropped as a trademark risk at the user's decision.

- **Figures:** 18 black-and-white charts (`docs/book/figures/`, `ml-training/book_figures.py`) from the batteries' saved CSVs
  and notes — the level classes vs random, the leak's decay, cross by horizon, the trendline trap, gap revisits, heatmap
  skill, candlestick and leftover distributions, the pattern forest plot, trend rules vs buy-and-hold, BTC→alt lags,
  calendar ratios, FOMC scatter (r −0.39 reproduced), own-series MVRV, the size model's calibration, the 3-ATR tail, big
  weeks per coin. Budget decision: the $20 self-published route (own figures, Pandoc typesetting, Amazon's ISBN).

- **Built:** `docs/book/build.sh` (pandoc + tectonic) → `build/book.pdf`, a 6×9 11pt paperback of **135 pages** with numbered
  chapters, running heads and 18 figures, and `build/book.epub`; `make_cover.py` → a full-wrap paperback cover sized from
  the page count (spine 0.30 in) and a 1600×2560 Kindle cover, plain typography on cream with Figure 1 as the motif.
  Caught in the build: files concatenated without a blank line turned chapter headings into paragraph text (the
  first PDF had 92 pages and one chapter); a five-column code table in Appendix A cannot be set at 6×9 and is a list now.
  `build/` is gitignored. Author: Bojan Mihovilovic (user's choice, 2026-10-20). Cover art: AI-generated (ChatGPT), disclose at upload.

Research-layer only; no code change. Remaining before an edition: the user's read-through, a second verification pass,
the author name, and the KDP upload (free ISBN, one proof copy).

### 2026-10-19 — Weekly timeframe: SMA / RSI / MACD states, combinations and a model do not predict the next week or month; a contaminated control caught and replaced. Also: Coin Metrics re-sourced for the book

User: *"test if on a weekly time frame you can predict direction by SMA or RSI or any combination of indicators."*
Never tested here — every direction measurement was on 4H/daily bars. Pre-declared at `e3a7440`
(`docs/research/weekly-direction.md`): BTC/ETH/XRP weekly bars from 2011/2016 (748 development weeks) and the
24-coin panel from 2020 (311 weeks); 84 cells (SMA sides and crosses, RSI zones and crosses, MACD, StochRSI, %B,
momentum, Donchian 4-week rule, ADX, pairwise grids, six named set-ups, Murphy's weekly–daily combination) × next
1 / 4 weeks; a walk-forward LR / LightGBM over 16 weekly indicator values; holdout frozen at 2025-12-29.

- **0 of 168 cells SUPPORTED on either panel, model AUC 0.40–0.55, holdout not opened.** Every always-on state is
  within ±2pp of its null at one week; at four weeks the alt panel's uptrend states lean 4–6pp AGAINST continuation.
  Overbought (RSI > 70) continues rather than reverses (+6.5pp at 1w, long panel, p 0.09). Weekly RSI < 30 on BTC
  marked every bear bottom (23 rows, 91% up a month later, +24% mean) — descriptive, 15 weeks; on alts it is a coin flip.
- **My pre-declared control was wrong, and the second control caught it.** A symbol × year base is contaminated for a
  persistent state: the state is on after the weeks that lifted the base. An iid simulation with the real drift and
  volatility reads above-SMA40 −2.0pp / below +1.8pp with no predictability — the "trend states reverse" pattern the
  battery showed. Judged instead on the circular-shift null (one offset for every symbol per shift; run 1's independent
  offsets halved the null spread). Both disclosed as amendments; rule recorded in `edge-methodology`.
- **Leads under the bar:** Murphy's 4-week breakout → next week up, long panel only (+12.4pp [+6.7, +18.2], Holm
  0.076; −0.1pp on alts); **weekly RSI crossing below 50 → the next four weeks down on BOTH panels** (−14.5pp / −10.5pp,
  p 0.005 / 0.006, Holm 0.38 / 0.45) — the most replicated lead of the battery, still under every bar.

Predictions: 4 held, 1 half, 1 failed (the 4-week lean against continuation). **No code change.**
`ml-training/weekly_direction.py`.

Same day, user: *"Can we reproduce their data or source it from a place where it can be used?"* — Coin Metrics
community data is CC BY-NC 4.0 and cannot carry a sold book. `ml-training/onchain_own_series.py`: hash rate from block
headers via mempool.space (log-corr 0.998 with Coin Metrics), Bitstamp / Coinbase daily prices (ratio 0.9999), and a
realized-cap SQL for BigQuery's public `crypto_bitcoin` dataset (every output valued at the Bitstamp close of its
creation day; pending the user's `gcloud auth login`). `onchain_descriptive.py --source cm|own`. Exchange flows are not
reproducible (proprietary wallet attribution) and the flows chapter keeps a one-line attribution of facts.

### 2026-10-18g — A book draft from the vault: *Nothing on the Chart*

User: *"I think it would be useful to publish a book that demystifies all those myths"*, then *"I bet you can
write it up in a day."* First complete draft in `docs/book/` (28 chapters + 4 appendices, ~27,600 words,
`MANUSCRIPT.md` is the concatenation): Part I the method (controls, pre-registration, the six failure modes),
Parts II–VI the myths with their numbers (direction, levels, lines, gaps, liquidations, candlesticks,
patterns, oscillators, trend systems, volume, lead-lag, calendar, news, flows, cycle indicators), Part VII
what survives (size, non-forecasting structures, management rules, buy-and-hold, the lead list). Every number
is drawn from a vault note; Appendix A maps chapters to notes, scripts and pre-declaration / result commits.
**Not yet done:** a second verification pass of every table against its note; figures; title; the Coin
Metrics licence for the on-chain table. Research-layer only; no code change.

### 2026-10-18f — The rest of the canon queue run (G4, G7–G10): zero SUPPORTED; a battery-level rejection recorded as a lead list

User: *"Proceed with the rest."* Pre-declared at `ba10911` (`docs/research/canon-remainder.md`); 24 symbols (77 for
breadth), 2020 → 2025-12; shared machinery in `_canon_common.py` (cached take-all `_payoff` pools, matched cells,
Holm, week-resampled White's Reality Check).

- **G4 chart patterns as objects** (Lo–Mamaysky–Wang kernel detector for the ten classics, Bulkowski's flag, Grimes'
  pullback template, Raschke's Anti, strong-bar streaks; breakout / throwback-retest / busted trades; 34,580 events):
  **38 cells, 0 SUPPORTED, 1 NOT SUPPORTED** (daily broadening bottom −0.33R). Grimes' template −0.01 / −0.07R, the Anti
  +0.02, the flag −0.14, double tops and bottoms −0.08, H&S +0.15R [−0.02, +0.32], retest limits +0.04R pooled. **WRC
  across the battery p = 0.014**, carried by five-bar strong streaks continuing (+0.74R on 80 events) and downside
  breaks of tight 4H rectangles (+0.47 / +0.53R on 150 / 99). **New standing rule in `edge-methodology`: a battery-level
  rejection with no cell-level pass is a lead list for a forward look, never a finding, and never opens the holdout.**
- **G7 calendar:** the day before expiry (0.73× / 0.74× the usual |return| on BTC / ETH) and NYSE holidays (0.74× /
  0.77×) are quieter with CIs clear of 1, under the ≥ 20% bar; expiry day and the 24h after it ordinary; every
  direction cell at chance; day 1 of the month up 57% vs the last day 43% across 24 coins, under the bar.
- **G8 leftovers:** 26 indicator entries (DI, SAR, SuperTrend, Donchian, CCI, %R, MFI, OBV, VSA, inside bars, volume-split
  swing breaks), 243k events, P(correct) 0.465–0.527, WRC p 0.59; Dow's volume confirmation +0.06R [−0.06, +0.18] on
  upside breaks, 0.00 on downside. **Floor pivots and the CPR are touched LESS than a random level the same distance
  away** (R1 −3.1pp, S1 −2.9pp, CIs clear) — the fourth level class to measure below random. Variance ratios 0.96–1.02.
- **G9 cross-section:** 118 state cells, 0 past 55%. Narrow breadth and a down day across alts lean the next day UP
  4–7pp (the own-move reversal seen cross-sectionally); ETH/BTC falling → a better alt week by 5pp; Coinbase premium
  top decile +2.4pp at 24h, Kimchi (19 months of KRW-USDT) +3.0pp at 4h — monotone and under the fee.
- **G10 on-chain, descriptive:** hash-ribbon buys are ordinary days (+38% at 180d vs +51% for all days since 2017);
  MVRV < 1 marked every bottom in 8 episodes (+92% at 180d, P 0.89) — three bear markets, not a test.

Three implementation fixes caught before any number was read (a pandas datetime-resolution unit bug for the second
time this week, now in `edge-methodology`). **No code change.** Six scripts in the Files table. **The canon queue is
closed**: G1–G10 run, zero SUPPORTED, six leads under the bar listed at the end of `ta-canon-coverage`.

### 2026-10-18e — G3 and G5 run: trend rules reproduce the literature and fail its correction; candlesticks are at chance on 111k events

User: *"Continue."* Pre-declared at `3f63067` (`docs/research/trend-systems-holding.md`,
`docs/research/candlestick-battery.md`), both with a universe-wide White's Reality Check per Aronson.

- **G3, 33 trend rules as long/cash holding systems** (Detzel SMAs, BLL crossovers and breakouts, filters, KAMA,
  Kaufman's efficiency-ratio gate, regime-hold), daily, signal → next close, fee per switch, 2020 → 2025-12: on
  BTC **28 of 33 beat buy-and-hold on Sharpe and all 33 have a smaller drawdown** (best: 50-day with a 1% band,
  Sharpe 1.17 vs 0.66, −59% vs −77%), exactly the literature — and **WRC p across the 33 is 0.72 / 0.82 / 0.66 /
  0.78** on BTC / ETH / SOL / XRP (basket 0.43). The best of 33 correlated rules on one six-year path is the best
  of 33 by luck. **NOT SUPPORTED** ×4, basket INCONCLUSIVE; holdout not opened. The golden cross is the worst named
  rule (at or below B&H everywhere, −0.30 on XRP; the 200-day rule on XRP has a negative six-year CAGR). Lead under
  the correction: Kaufman's ER gate is the top rule on SOL, XRP and the basket at half the volatility.
- **G5, 22 candlestick patterns, raw and in Nison's context, 4H and daily, 111,314 events:** event-weighted
  P(correct) **0.5006**; every cell with ≥ 1,000 events between 47% and 54% and within ±0.09R of its
  momentum-matched control; Holm minimum 0.27; WRC p 0.068 from two rare three-bar cells (three white soldiers on
  4H +0.44R on 170 events; a daily long-legged doji +0.44R on 133). Context adds nothing (50.3% vs 50.1%).
  **0 of 91 SUPPORTED.**
- **A look-ahead caught by its fingerprint:** G5's first run grouped hourly bars into days as 01:00 → 01:00 UTC and
  mapped daily patterns to the midnight 4H bar, so one hour of the pattern's confirmation lay after the entry —
  every daily cell, bullish AND bearish, read +0.5 to +1.6R. Fixed; recorded in `edge-leak-daily-candle` as a rule:
  **a large positive result on both sides of a symmetric test is a look-ahead until shown otherwise.** G3 had the
  same grouping with no look-ahead (execution is a day later); fixed to the declared midnight anyway.

Predictions: G3 2 of 4 (CAGR and the ER gate surprised); G5 3 of 4. **No code change.** Two scripts in the Files
table. Remaining queue: G4 (patterns, incl. the FVG limit and the streak objects), G7–G10.

### 2026-10-18d — G1 and G2 run: gaps are revisited, not profitably; alts do not lag BTC, they slightly reverse

User: *"ok, run it."* The two most-repeated crypto TA claims the canon review found untested, pre-declared
at `5e40c4f` (`docs/research/gap-fill-myths.md`, `docs/research/btc-alt-lead-lag.md`), hourly data for 24
symbols 2020 → 2025-12, holdout never opened.

- **CME weekend gap (BTC, ETH; spot proxy):** gaps of ≥ 0.5% are revisited within 24h / 72h / 7d / 30d
  49 / 66 / 75 / 86% of the time; the folklore "95%" is not reached at a month. Against same-size 49-hour
  WEEKDAY moves the weekend gap is revisited **+10pp more within 72h on both coins (CIs clear)** and
  **+1.7pp [−4, +8] more by 7 days on BTC** (ETH +7pp, under the +10 bar). Fading the gap at the reopen
  loses −0.19 to −0.34R (the stop is hit before the fill); the close-to-close mark-out equals a weekday's.
  INCONCLUSIVE by the rule: a reverting path component in the first three days, nothing to trade.
- **Fair-value gap (39,551 on 4H):** revisited 78% / 75% within 72h — and a level the same distance from a
  bar with the same displacement and no gap is revisited 78% / 74%. **The FVG is not a level** (bull NOT
  SUPPORTED, bear INCONCLUSIVE). Lead under the bar: a resting LONG limit at a bullish FVG midpoint nets
  **+0.038R per opportunity, 8/12 half-years, +0.036R [+0.006, +0.067] over the depth-matched random
  limit** — the first visible-level limit here not to lose to its control; it is a pullback-into-impulse
  entry and goes to G4 under that name.
- **BTC → alt lead-lag (23 alts):** contemporaneous ρ 0.68; **lag-1 ρ −0.019 [−0.029, −0.009]**, no alt
  positive; after a BTC 2σ hour the alt goes BTC's way **45–47%** of the time at 1–24h, the same as after a
  small BTC move once the alt's own move is matched (+0.6pp), net −0.2 to −0.4%. The "laggard" filter and
  the reverse direction are no different. **NOT SUPPORTED**; the sign is the other way and below fees.

Predictions: G1 3 of 4 held (the 72h excess and the bullish-FVG limit were the surprises); G2 1 of 4 held
(I expected a small positive lag, got a small negative one). **No code change.** Two scripts in the Files table.

### 2026-10-18c — The TA canon mapped to the vault; ten untested families ranked

User: *"search for pdfs of technical analysis books and analyze them to verify if there is anything
else that we didn't test."* Read the public-domain roots in full (Nelson 1902, Wyckoff 1910/1922,
Selden 1912, Hamilton 1922, **Schabacker 1930** — whose "seven cardinal formations", three gap types,
shake-outs and support recurrence are the whole modern pattern canon under older names), inventoried
the in-copyright canon by chapter (Murphy, Edwards & Magee, Pring, Nison, Wilder, Bollinger,
Bulkowski, Elder, Brooks, Grimes, Dalton, Carney, Ichimoku, ICT/SMC, Zerodha), and the academic rule
universes (BLL 1992, STW 1999, Park & Irwin 2007, LMW 2000, Hudson & Urquhart 2021, Gerritsen 2020,
Detzel 2021, Wei 2024). `docs/research/ta-canon-coverage.md` holds the family-by-family map.

**Every bar-level rule the canon states objectively is already tested here and at chance or under
its fee.** Untested, ranked: **G1** "gaps get filled" (CME weekend gap, fair-value gap) · **G2** BTC →
alt lead-lag at 1–24h · **G3** the academic trend survivors (price-vs-MA hold-or-cash, TRB
50/150/200) run honestly as HOLDING systems on 2020–26 with a snooping correction · **G4** chart
patterns as objects (Lo–Mamaysky–Wang detector) · **G5** the full candlestick set · **G7** calendar
effects with real n (expiry day, turn of month) · **G8** indicator/level leftovers battery · **G9**
breadth / dominance / cross-venue premium · **G10** hash ribbons, descriptive. Not runnable as stated:
Elliott, Gann, harmonics (fib-defined → predicted null), month-of-year (n ≤ 6). No code change.

### 2026-10-18b — Golden and death crosses carry no direction at 4h–72h; at a month they carry the market's drift

User: *"did we test for direction after cross of death or golden cross? 24H and 72H or 4H?"* — never
the cross itself (the regime was at chance three times; `dEmaCross` is a price-vs-EMA count). Then *"we
should test them."* Pre-declared at `53eb627` (`docs/research/ma-cross-direction.md`): daily SMA50/200 on
77 coins, 360 golden / 396 death crosses (119 / 123 weeks), P(cross direction) at 4h/24h/72h/7d/30d vs
the symbol × half-year base rate and vs the settled regime, Holm across 10, holdout opened only on a pass.

- **4h / 24h / 72h: at chance, leaning AGAINST the cross** — golden 4h 43.9% up, death 4h/24h 46% down,
  best Holm 0.41. **7d:** golden → down 58% (median −2.6%, mean +1.5%). **30d:** golden up 40% vs a 47%
  base, death down 64% vs a **60%** base — the alt universe is up in only 43% of 30-day windows, and the
  cross adds nothing to that drift. 5 NOT SUPPORTED, 5 INCONCLUSIVE, 0 SUPPORTED; holdout not opened.
- **A control lesson, recorded as a rule:** the pre-declared "same regime, settled" control read +17pp
  for the cross at 30d on both sides. It was regime AGE — P(claimed direction) decays from 0.41 in a bull
  regime's first month to 0.33 in months 3–6, and a 3–6-month-old bear regime rallies (+9.0% mean 30d).
  The cross day equals the first month of its regime. Prediction 3 failed for that reason.
- **The 50/200 regime is anti-predictive in probability at a month on this universe at every age**
  (bull P(up30d) 33–42%, bear 39–54%) and positive only in the mean — the chase-extended-trend finding
  from the regime side. XRP: 9 of 9 golden crosses followed by a down 30 days (post-hoc, one coin).

Predictions: 4 held, 1 half, 1 failed (the control). **No code change.** `ml-training/ma_cross_direction.py`.

### 2026-10-18 — The paper trader's record read from the box: 8 stops, one of them a stale-print bug, now fixed and deployed

User: *"The live trader lost money only."* Read from the box's own D1 (read-only): 301 signal runs
since 2026-08-29, 9 positions, all SHORT, none on BTC (it has never passed the gate); 8 closed, all
by stop; equity $25,000 → $23,581 (−5.7%, −9.2R); one XRP short open.

- **The 8th loss is a sim defect, not a trade.** XRP opened 2026-10-18 00:03, "stopped" 00:09 at
  1.3194 (−1.30R, −$169.85). The triggering `market_trades` update carried a trade time of
  **2026-10-16 22:20**, 26 hours before the position existed (the row has `exit_at < opened_at`,
  which is how it was found), and Coinbase spot never came within 1.5% of the stop. The venue
  re-sends old prints on the thin dated contracts. The guard existed only in the uncommitted
  working tree; the box ran `5ca0f01` without it.
- **The other 7 are real and correctly priced:** every stop level was reached on Coinbase spot,
  fills 0–21 bps past the stop, fees ≈ 0.11R per trade — the model's costs. They are **two bets**,
  not seven (the Sep 11 morning; Sep 16–18, opened 2h after the FOMC statement, inside the window
  the guard has blocked since Sep 19). Seven straight stops at this structure's hit rate is a
  1-in-2 to 1-in-3 outcome; the record cannot tell +0.22R from zero, and will not in November
  either (se ≈ ±0.35R). What it has settled: execution costs are not the problem.

**Fix `0784cbd` (cal-grader-fix, 948 tests): `PaperSim.onTrade` ignores prints timestamped before
the position opened, and non-finite or non-positive price/size/time, for stop and target alike.**
Deployed by the user's command via `tools/release-box-image.sh`; `/health` serves `0784cbd`, the
open XRP position restored on restart. The bogus −$169.85 row is still in `paper_positions` and in
the equity figure — a DB write, left for the user to call. Test mirrored into the working tree.

### 2026-10-17c — What preceded significant rallies: the same thing that preceded crashes

User: *"the next test should be to evaluate conditions that preceded significant rallies."*
Pre-declared at `78c2b23` (`docs/research/rally-precursors.md`): rally = +15%/72h (5.4% of bars), the
control = a −15% crash of the same size, because selecting on the outcome always produces a list and
the vault's prior is that the list is volatility. Three arms on 77 symbols, 2020 → 2026-06.

- **Profile:** the volatility features (ATR, bandwidth, volume, ADX, time since the last big move)
  are the same before rallies and crashes. The only clear directional gap runs the other way —
  **crashes follow larger 7-/30-day run-ups and larger OI build-ups** (d −0.48 / −0.23 / −0.38, CIs
  clear). A **selection artifact** I did not foresee: the FIRST bar of a +15% move is mechanically a
  down bar (r1 −1.37 sd vs crash onsets), which contaminates every 4H-timescale feature; recorded as
  a standing rule in `edge-methodology` (condition on all bars, never on onsets).
- **Converse, 308 feature-decile cells:** top atrPercent decile catches rallies 2.7× base AND crashes
  2.3×; the directional residual is +3–4pp in volatile UPTRENDS (high daily RSI, high trailing
  return, %B over the band), Holm ≥ 0.25 everywhere, **0 of 308 selected**, holdout never opened.
  The contrarian candidates (fear, drawdown, negative funding) are nowhere near the top.
- **Rally model:** AUC 0.66–0.73, top decile 2–3× base — and **lag-30 costs 0.15–0.20 AUC**, so it is
  timely, the opposite of the LONG excursion head. But the same score ranks crashes at 0.55–0.63 and
  catches them at ~2×: it is the tail head with a longer horizon. Directional lift +1.8 / +7.0 / +2.5pp
  (one CI clear), LONG mean 72h +0.3 to +2.7% in every fold — and through `_payoff` **+0.009R
  [−0.07, +0.09]** at the app's geometry, −0.12R convex. Third time today a positive mean return and
  a zero stopped-trade return came from the same bars.

Predictions: 2 held, 1 mostly, 1 half, 1 failed decisively (lag-30; the detector is timely). **No code
change.** Scripts in the Files table. Lead only, labelled: volatile-uptrend cells vs the 2026-08-26
LONG inversion conflict in sign on different conditioning; not pursued.

### 2026-10-17b — Conditional direction search: one circumstance is predictable, and it loses money

User: *"There must be a time that is predictable enough for things to repeat based on the prior
events. Market cannot be so unique."* Direction had been measured unconditionally six ways; never
searched by STATE. Pre-declared at `bed7750` (`docs/research/conditional-direction-search.md`): 46
mechanism-motivated states × 4h/24h/72h on 77 symbols (870k rows, 314 dev weeks), Holm across 138, a
frozen 26-week holdout opened once; plus k-NN analogs (the user's framing taken literally) and a clean
LightGBM direction model read by confidence decile.

- **Ten Holm-significant rows, all one family: after aggressive buying, the next bars lean DOWN** —
  a 3-ATR up bar 57–58%, an OI surge with price up 55%, four up bars 54%, a blow-off 55%, taker buy
  aggression 51%. Eight of ten are under the 55% bar. Fear/greed, funding, basis, crowding, regimes,
  sessions, weekend, post-FOMC, and the shipped bias/Stoch primitives: within 3pp of 50%.
- **S3 (a 4H close ≥ +3 ATR → DOWN) passed development AND the holdout (68.8% [0.62, 0.79], 173
  events) — PREDICTABLE by the letter of the rule — and is NOT TRADEABLE.** Mean 24h return +1.10%
  against a median of −1.22%: 14% of squeezes keep running and dwarf the 57% that give back. Naked
  short −1.27% per trade on development; through `_payoff` with a 2-ATR stop −0.10R [−0.26, +0.06],
  3/8 half-years, 40% win rate. Artifact checks clean (76 symbols, every year, normal ATR). The
  holdout's positive net is 2026 H1: a bear with half the runaway pumps.
- **Analogs:** 52–53% at ≥ 0.7 agreement, 4–5pp above the shuffled control, never 55% in a block;
  the agreement band is 16–27% of rows because features are shared across symbols on a day. **Model:**
  AUC 0.50–0.55, top-confidence decile 42–60% across folds, no decile clears 55% in all three.
- **Cascade → UP over the next 4h: 67–81% on 52–931 events, fails Holm** — the vault's H3 lead, a
  fourth time, still starved of events.

**A hole in my own rule, recorded not re-worded:** the economic bar (net > 0) applied on the holdout
only; on development both forms of the short lose. **Standing rule (in `edge-methodology`): a direction
claim carries the mean AND the median, and the net-after-fees bar applies on development too.** One
labelled amendment: a microsecond/nanosecond unit bug left the post-FOMC states unmeasured in run 1;
fixed, arm re-run, nothing else moved. Predictions: 4 held, 1 mostly, 1 half, 2 failed (the survivor
confirmed on the holdout; analogs beat shuffle). **No code change.** Four scripts in the Files table.
The one option left is a forward log of S2/S3 on the box; not started.

### 2026-10-17 — Bull vs bear indicator sets: inconclusive by design, and a power rule learned

User: *"did we test if certain set of indicators work better during bear rally vs bull rally?"* —
never had; then *"run it."* Pre-declared at `028ab33` (`docs/research/indicator-regime-sweep.md`):
12 production indicator events × 2 sides (the shipped Stoch / bias / union primitives, MACD, EMA,
RSI, BB, divergence, ADX), 24 symbols, 2020 → 2026-06, G1 trade through `_payoff` against the
momentum-matched control INSIDE each regime (BTC trailing 90-day return, inherited from the
2026-08-26 split), statistic Δ = excess(RISING) − excess(FALLING), bar ±0.04R, Holm across 24.

**24 of 24 INCONCLUSIVE; zero REGIME-DEPENDENT, zero NOT REGIME-DEPENDENT; every Holm p 1.00.**
Shipped primitives sit at Δ −0.016 / +0.024 / +0.008 (daily Stoch, union, 4H Stoch LONG) with
week-cluster CIs of ±0.12–0.19R, so **a regime switch worth ≥ 0.2R per trade is excluded** and
anything smaller is unmeasurable here. The raw regime effect exists but has the wrong shape: the bad
tape for alt LONGs is BTC FLAT over 90 days (take-all −0.161R), not BTC falling (−0.041R).

**The pre-declared power statement missed by 2.5× and that is the lesson.** I computed ±0.07R from
event counts; the week-cluster CI (the wider one in 23 of 24 rows, correctly) gave ±0.18R, because 24
crypto symbols share each week. The test could never have returned its own NOT-SUPPORTED verdict.
**Standing rule (now in `edge-methodology`): power is computed from the cluster count the headline CI
uses, never from events.** Predictions: 1 held trivially, 2 half, 3 failed on 2 of 3, 4 and 5 held.
One post-hoc lead, under every bar: daily bearish crosses short better in a FALLING regime (pooled
+0.115R vs +0.019R, 21/24 symbols, p 0.29). **No code change**; filed in the graveyard. Research-layer
only, no redeploy.

### 2026-10-15 — Calendar actuals come from the publishers; the sentiment card's ATH and range were $0

User screenshots of the Market tab: ATH `$0.000000`, a `$0-$0` 24h range, a fake `+0.00%` 14d,
and no actual for that morning's PPI. *"But the report itself is publicly published."*

- **Sentiment:** the thin-client port cut the worker's CoinGecko parse to the four fields the
  prompt prints and the app zero-filled the rest. `parseCoinInfo` now also carries `ath`,
  `high24h`, `low24h`, `priceChangePercentage14d`; `SentimentView` shows "—" for a missing value.
- **Actuals** (`src/econ-actuals.ts`): the FairEconomy feed has no actuals, and the old backfill
  covered only CPI + jobs, cached an hour in the worker and an hour in the app, and never checked
  the reference month (a pre-08:30 cache served last month's CPI as today's). Now BLS for
  CPI/PPI/jobs, Census for retail sales, attached in `fetchEconomicEvents` only when a
  released-today US event lacks its current-month value: polled every minute for 10 minutes,
  every 10 to 3h, then hourly for the rest of the ET day. Values are taken by month, not by
  index: BLS returns "-" for months it never published (Oct 2025, the shutdown).
- **Core PPI is `WPSFD49104`** (final demand less foods and energy). I first shipped
  `WPSFD4131`, finished GOODS only, which read 0.2% against the published 0.7%; the user caught it.
- **Box secrets added** to the marketscope service env (config backed up first):
  `BLS_API_KEY` (500 req/day, unregistered is 25) and `CENSUS_API_KEY` (the Census API now
  requires a key; without one only the headline retail number is parsed from the release page).

Commits `0db6490`, `937f9a3`, `5d88ca3`, `c27c8c6` on `cal-grader-fix`, mirrored into the working
tree; `/health` serves `c27c8c617244`; Debug build installed on the user's phone.

### 2026-10-11d — No retrain: v14 scores 0.672 on the regenerated quarter. The live record was mismeasured, twice

The pre-declared diagnostic (`fa58955`, `docs/research/ml-v14-drift-2026-10.md`) ran the same day:
75 symbols regenerated for 2026-07-01 → 10-11 with the production runner (`--no-d1`; the
Cloudflare D1 the fetcher targets was deleted in June), scored with the worker's own evaluator
(`scripts/drift-auc.ts`).

| | AUC | realized goodR |
|---|---:|---:|
| shipped v14 on the regenerated Jul-Oct bars (**A_regen**) | **0.672** | 47.7% |
| walk-forward at ship | 0.674 | 50.5% |
| the live record, same dates | 0.563 | 66.0% |

**A_regen ≥ 0.65 → no retrain.** Both my predictions failed in the same direction: I believed
the live record. Decomposed on 8,247 live rows matched to their regen bar (price and ATR agree
to 0.1%), the gap is the measurement:

- **The live label was the wrong quantity.** The training label is DIRECTION-AWARE (bias-aligned
  bars score the move in the bias direction; neutral/conflict the max of both — CLAUDE.md said
  "direction-agnostic", corrected above). The live grader scored max-of-both for every row since
  the table began on 2026-07-02. Graded the training way, the live base rate is 54%, not 66%, and
  the label correlates 0.946 with the backtest's. ~0.05 AUC.
- **My own 52c7fb1 grader had a defect three hours old:** its in-memory path graded rows older
  than the 260-bar series against the series' FIRST bars, weeks later — ~1,700 August rows with
  26 ATR "excursions". Caught by checking that stored labels reproduce from the archive. They
  did not. **Standing rule: a grade must be reproducible from the archive, and that check runs
  before the number is believed.**
- **Live features diverge from the backtest's, more since September** (prediction correlation
  on the same bar 0.88 in Aug → 0.54 in Sep; the derivatives archive is fully populated, so not
  the feed). ~0.03 AUC. **Open: the next parity investigation.**

**Fix (worktree commit on `cal-grader-fix`, 934 tests):** `bias_alignment` stored at log time;
`gradeExcursion` direction-aware with a series-coverage check; rows logged before the column
existed get the alignment recomputed from the bars completed at their log instant
(`historicalAlignment`, the same faithful scorer the live pass uses); a one-off KV-flagged trigger
resets every v14-era graded row so the cron re-grades all of them from the archive (~40 min).
The 2026-10-11b table is therefore superseded: the live curve those numbers came from was fit to
the wrong label. **Deployed** (`/health` serves `72991f82c774`); the regrade ran 40 minutes and
**every stored label now reproduces exactly from the archive (8,280 / 8,280)**. Corrected live
crypto AUC by month: **0.677 / 0.644 / 0.598 / 0.573** (Jul → Oct) against the regen's 0.681 /
0.690 / 0.654 / 0.646 — July matches, the gap opens in August and widens: that is the live-feature
divergence, now the one open cause. Reliability is sane (64% → 70%, 79% → 80%). Stocks measure
0.77 on 448 rows, their first reading on the training window. **The coverage gate's criterion 1
FAILED as written** — the live cut is raw ≥ 63.7% and 1 of 72 crypto symbols passed at the tick
measured — because the criterion compared an instantaneous fraction with a 90-day percentile; the
gate measures what it was built to, the criterion did not. Per the pre-declaration the call is the
user's: keep it with the corrected criterion (symbol-ticks passing over 7 days ≈ 10%), or revert.

### 2026-10-11c — The push gate is now a coverage rule: the strongest 10% of live bars, per market

User: *"go ahead with your suggestions."* Pre-declared at `fa58955`
(`docs/research/notify-gate-coverage.md`), shipped as `960c536` on `cal-grader-fix`. The notify
gate was `calibrated ML >= 65`, a LEVEL on the live PAV scale — the defect the 2026-08-26 floor
work fixed for the envelope and never applied here. With the live base rate at 65-70% since
August, calibrated 65 had come to mean **raw ~35%** and passed most crypto bars; while the grader
was starved the curve's ceiling fell under it and it passed **none**. Both failures are the
level's. Now `NOTIFY_COVERAGE = 0.10`: the cut is computed per cron from the same 90-day live
buckets as the curve (`coverageCut`, raw scale), per market; when the live data is too thin or
stale to cut, the gate is exactly the old level (never shut). **0.10 is the gate's original
selectivity recovered, not fitted** — raw >= 70 passed 10.6% of v14's out-of-fold bars — and is
never to be re-optimised (C6, [[ml-floor-coverage]]). `notifyGate()` in `calibration.ts` carries
the decision; `/notify-debug` reports `mlGate` and the live cut per symbol. Unchanged: the raw-70
mandate band, the envelope precheck, the 3.5h guards, the entry-zone floor (flagged). Criteria
to score after deploy: ~10% ± 5pp of crypto symbols pass on the first cron; push and auto-run
counts per day over 7 days, reported not optimised. 932 tests. **The deploy is the user's
command** (the session's classifier blocks it for me).

### 2026-10-11b — The backlog graded: live v14 discrimination has been under the walk-forward estimate in every month since it shipped. Retrain justified, pre-declare first

Once the grader caught up (crypto 12,367 graded rows, 149 retired; stock 661), the drift detector
could answer the question the user had asked:

| crypto, v14 live (one row per symbol per ~20h) | rows | AUC | realized goodR |
|---|---:|---:|---:|
| 2026-07 (from Jul 6) | 2,294 | 0.601 | 57.9% |
| 2026-08 | 2,521 | 0.552 | 69.1% |
| 2026-09 | 2,592 | 0.595 | 67.1% |
| 2026-10 (to Oct 10) | 792 | 0.484 | 64.6% |
| walk-forward at ship (2026-07-06) | 145k bars | **0.674** | 50.5% |

Every bucket realizes far above its prediction since Aug 10 (model 25-40% → 60-71% realized; 70%+
→ 85%): the tape has produced ≥1.5 ATR moves at a 65-70% rate against the training base of 50%,
and the model separates them at 0.55-0.60 instead of 0.67. Stocks (388 rows) sit at 0.56 and are
now measured on 6 session bars, the training window, for the first time. Rows are correlated
across symbols within a day, so each month is ~20 independent days; but four months with the same
sign is drift, not noise.

**What this does NOT yet say:** whether the model decayed or the live pipeline diverged from the
training one. The diagnostic is the regen itself — score the SHIPPED v14 JSON on freshly
regenerated Jul-Oct bars (out-of-sample for it): ≈0.67 means a live-pipeline/population gap that
a retrain will not fix; ≈0.55-0.60 means decay. **Decision: the regen + retrain is justified now
and wants its own session** (~7h crypto, ~3.5h stocks), pre-declared with the Jul-Oct quarter as
the held-out fold and the usual +0.005 ship bar against the incumbent on that fold. Nothing ships
from this entry.

**One consequence to decide on:** with the curve fitted on live data again, the 65% CALIBRATED
notify threshold maps to raw ≈35%, because the live base rate is itself 65-70%. That is the
2026-08-21 design working as specified — the threshold is the dial — but it means the envelope
precheck is now the only filter on crypto pushes. The two-month silence hid this; the pre-Aug-10
log shows the same state. If the push volume is unwanted, the dial is `ML_THRESHOLD`, not the curve.

### 2026-10-11 — The ML calibration grader had been starved since Aug 10, and the crypto push gate had been shut since Oct 10

User: *"Should we retrain the ML?"* The instrument that answers that — the live forward grading in
`ml_calibration`, the `/ml-calibration` drift detector — turned out to be dead. Read on the box's
own D1 (read-only, over SSH):

- **Nothing logged after 2026-08-09 had been graded.** The grader took its 300 due rows per cron
  with no ORDER BY, i.e. the oldest. 363 rows can never grade — MATICUSDT and XMRUSDT, whose
  archives end 2024-09-10 and 2026-06-12, were still scored every tick on a frozen series and
  logged a row each time (95 + 71); stock rows logged Friday to Sunday never had a bar inside the
  24h CLOCK window (the stuck stock rows are 80/96/78 on Fri/Sat/Sun vs ~44 on weekdays). Once
  those filled the batch, 5,800 newer rows sat pending for two months.
- **So the "live" curve was a fit to Jul 12 - Aug 10 only**, and as the 90-day window slid, its
  PAV ceiling fell to **61.4% at 21:20 UTC on Oct 10 — under the 65% notify threshold**. The
  guard log said it every minute: *no crypto symbol can page until the curve recovers*. It could
  not recover on its own. The TSLA/NVDA stock crosses in the same log went through because the
  stock curve is too thin to fit (raw).
- **The one graded month (v14, Jul 6 - Aug 10) on crypto:** live AUC 0.60 in July and 0.54 in
  August vs 0.674 walk-forward; the model's 25-40% buckets realized ~50%; 60-70% realized 65%.
  Suggestive of drift in the low buckets, but it is ~20 independent days. Not a retrain decision.
  Stock rows were uninformative by construction — a 24h window on a 5-day forecast (2026-08-26).

**Fix (`52c7fb1`, branch `cal-grader-fix`, 929 tests, 5 new):** due rows newest-first; grading is
the first **6 completed 4H bars** after the log (`gradeExcursion` in `calibration.ts` — the
training label's window, which also fixes the stock weekend rows); rows older than the cron's
in-memory 4H series (260 bars, ~43 days) are graded from the D1 candle archive, so **the backlog
clears itself** at up to 300 rows per minute; rows whose symbol has left the live pass, or that
the archive cannot grade 21 days on, are retired (`resolved = 2`, excluded everywhere);
`fetchLiveCalBuckets` serves RAW, loudly, when the newest graded row is over 7 days old — a stale
fit is not a live curve; MATICUSDT and XMRUSDT join `DELISTED_AT`. The same edits are applied to
the working tree, so the next commit carries them; the branch merges cleanly on top.

**Deployed** via `tools/release-box-image.sh` from the worktree (the classifier blocks a production
deploy until the user names the command; `/health` serves `52c7fb12fd60`). The grader drained the
backlog at ~225 rows per minute; the last *tops out* warning was logged 8 minutes after the switch
and the deferred BTC / XRP crosses fired within the half hour. **Standing rule:** a work queue
drained with `LIMIT n` and no ordering starves the moment n permanently failing rows accumulate —
order it, and give failing rows a way out. Drift numbers: next entry.

### 2026-10-10b — The exchange-flow lead closed: the mechanism is flat on both coins, and ETH does not replicate

User: *"How can we make it conclusive?"* then *"Run it."* Two levers, pre-declared at `947d84f`
(`docs/research/exchange-flow-mechanism.md`): test the mechanism as a slope across ALL 24h-decline
days (~520 per coin instead of 121 tail events), and replicate on ETH, whose flows the free tier
also carries and which had never been looked at.

| | BTC | ETH |
|---|---|---|
| partial ρ(inflow, 7d bounce \| r6, r1), decline days | −0.054 [−0.148, +0.038], 6/13 | −0.023 [−0.120, +0.068], 7/13 |
| inflow → SHORT 168h, excess vs matched | +0.310 (parent) | **+0.073 [−0.168, +0.328], 6/13, inside the shuffle band** |

**INCONCLUSIVE by the rule — a statement about power — and closed as a lead on the point
estimates.** As a continuous relation there is nothing on either coin; what the parent saw lives
only in the extreme tail (z ≥ 1.28 within declines: BTC f7 −0.57% vs +0.52%, ETH −2.41% vs +0.35%,
n ≈ 50 each, CIs across zero). ETH's return arm has BOTH flow tails negative at 7d, which reads as
"stressed day", not direction, and its lags do not decay. Predictions: 4 of 6 held; the BTC slope
came in under the −0.08 I expected. A second vendor's attribution or a forward log would now be
spent confirming an effect whose replication is zero — not recommended. Per-exchange and
sub-daily flows (paid) remain the only untested version. Nothing ships; no code change.

### 2026-10-10 — Exchange flows tested: the proposed side (outflows → rise) is at zero; inflow-marked dips not bouncing is a lead

User: *"I think if we knew inflows and outflows of exchanges we could maybe predict what btc will
do."* On-chain flows were the one category `what-we-tried.md` still listed as untested. Coin
Metrics' free community API has daily BTC exchange in/out/supply since 2017, no key (saved as
`ml-training/exchange_flows_btc.csv`). An exploratory look (disclosed in the note) showed the
biggest-outflow decile followed by +2.2% over 7 days; pre-declared at `b8edc84`
(`docs/research/exchange-flow-direction.md`) with the entry at the 04:00 UTC bar AFTER the value
publishes (~01:45 UTC next day), `_payoff` 2 ATR / 3R / 168h vs the momentum-matched control.

| trade | excess vs matched | CI | half-years+ |
|---|---:|---|---:|
| outflow → LONG (the claim) | **−0.009R** | [−0.26, +0.25] | 6/13 |
| inflow → SHORT | **+0.310R** | [−0.001, +0.63] | 8/11, Holm 0.040, outside the shuffle band |
| inflow → LONG (mirror) | −0.397R | [−0.62, −0.17] | 1/12 |

**Both INCONCLUSIVE by the rule.** The outflow LONG does what any LONG in the same state does; its
return-arm lead halved under the causal threshold (+1.01pp, CI across zero) and moves with the
definition. **The inflow side, which the unconditional look called empty, is the lead** — and it
only appears once momentum is matched: large-inflow days follow 24h declines, and those declines
do not bounce (matched rows +1.47% over 7d, inflow days −0.05%). It fails SUPPORTED on the CI
lower bound by 0.001R and on arm A. Net R of the SHORT itself is only +0.08R; what it carries is
"do not buy this dip". My predictions: 4 of 7 held; the two that failed in the interesting
direction are the H2 magnitude and arm A's shuffle band. Two untestable caveats stand — the
vendor revises exchange attribution retroactively, and the latest value is preliminary — which
only a forward log can price. Nothing ships; research-layer only, no redeploy.

### 2026-09-19j — Forward liquidation heatmap rejected: another coin's map scores as well as the coin's own

User: *"Can we build both forward looking and backward looking one and then we could actually see
how accurate forward looking one is."* That is the test Coinglass and peers cannot run — they assume
a leverage mix and entry prices from OI changes and have no ground truth. The box has 1.05M observed
forced liquidations, so the estimate can be graded. Pre-declared at `1e0541a`
(`docs/research/liquidation-heatmap-forward.md`), run by `ml-training/liq_heatmap.py` on 10 symbols,
2026-08-23 → 09-19 (the feed's own start), 113,718 events, scored as liquidation $ per hour spent in
each 0.25% bucket, within visited buckets only.

**The forward map scores 2.23x [1.77, 2.68], 39/40 symbol-weeks — and the SAME map pasted onto a
DIFFERENT coin scores 2.05x.** Where the two disagree, the coin's own map wins 1.08x [0.61, 1.78] in
16 of 38 symbol-weeks. NOT SUPPORTED on control 4: all the apparent skill is the generic distance
profile (positions liquidate at 1/leverage from recent price), none of it is symbol-specific. The
one-line prior-7d-extreme rule scores **2.75x** and beats the whole model; replacing `long_percent`
with a flat 50/50 reproduces the primary exactly, so the only symbol-specific input is worth nothing.

**Without the shuffle control this would have shipped** — 2.23x, tight CI, 39/40 periods, monotone
calibration (0.46x → 1.95x by decile) all pass. Third time a control, not a statistic, decided a
result here (after the level-chart-lines retraction and the channel-slope test).

**Nothing shipped.** A forward overlay would draw confident bands carrying no information about the
coin under them. The OBSERVED map is data and stays shippable; it plus the 7d-extreme rule
([[liquidation-map]], 30-40x) already carry the measured effect.

### 2026-09-19i — Every remaining CryptoCred rule tested: nothing clears its bar

User: *"Yes, test everything that wasn't tested."* Three batteries, pre-declared at `25a6137` with
no parameter tuned (`docs/research/cryptocred-battery.md`). Data: 24 symbols, 4H, 2020 → 2026-06.

- **Entry signals** (`cred_signals.py`, 24 tests against momentum-matched bars): **0 SUPPORTED**,
  every Holm p 1.000. SFP and CDC reclaims are indistinguishable from an equally strong bar. The OTE
  short and RSI-70 short are NOT SUPPORTED. Leads: the Ichimoku TK cross LONG (+0.108R) and RSI
  crossing 50 and holding, LONG (+0.057R, 13/13 half-years).
- **Management** (`cred_management.py`, 12 tests paired against HOLD at the app's geometry):
  **0 material**. **The tracker's live 6-hour tighten rule is immaterial** (−0.004 / +0.001R), which
  makes it the second live rule measured today that does nothing to expectancy. Near-misses on LONG:
  trailing under swings with no target (+0.030R, 12/13, seed-median Holm 0.060) and a stop only on a
  4H close (+0.019R, under the bar, and it loses on SHORT).
- **Level quality** (`cred_levels.py`, 7 tests against a same-distance random price): **0 REAL**.
  Nothing clears the bar: first-retest, rounded-vs-micro, level age, MSB origin or fib extensions.
  **Prior-day highs/lows and weekly opens hold WORSE than random** (−0.53pp, 1/14 half-years).
  Lead: levels whose pre-break touches were rejected hard, +1.6pp [+0.7, +2.4], Holm 0.001. It is
  under the +2pp bar, and its definition was corrected after one miscoded run, which the note
  discloses.
- **Facts:** a first 1H close beyond a level is undone by the 4H close 31% of the time, and by the
  daily close 37%. Breaks that linger near the level fail 79% vs 53%. There is no equilibrium-swing
  mode.

**No code change.** The live break-even, half-off and tighten rules all stay (none is harmful).

### 2026-09-19h — CryptoCred's lessons mapped; the +1R break-even rule tested: no material difference

User supplied a PDF of CryptoCred's TA series. 12 of 14 lessons were read from transcripts (2 removed;
the Medium articles block automation) and ~110 rules mapped to the vault
(`docs/research/cryptocred-rules-map.md`): most level / fib / divergence / structure-direction rules
are already measured here, flat or losing; he offers no statistics and says so ("deliberately
cherry-picked", "I haven't got these stats… at all"). The top untested item touched the live system:
he argues against automatic break-even stops, and **the box's tracker takes half off and moves the
stop to entry at +1R on every setup — never measured.**

Pre-declared at `263abbe` (`docs/research/break-even-stop.md`), no amendments. `_payoff.py` → **1.2.0**
(`be_trigger_r` / `be_partial`; the test asserts the default path equals 1.1.0 exactly and that the
vectorised logic equals a bar-by-bar reference on 9,000 rows). Paired on the envelope's 81k tradable
bars at the app's geometry:

| | LONG | SHORT |
|---|---|---|
| break-even − hold | −0.001R [−0.004, +0.002] | +0.006R [−0.004, +0.015] |
| live rule (half off + BE) − hold | −0.005R | +0.004R |

**All 40 cells inside ±0.02R.** His "graveyard" (stopped at break-even, then the target prints) is
3-13% of break-even exits; being saved from a full stop is 2-10× as common; the two cancel. What the
live rule does is lift the win rate 1-7 points and cut the sd of R 6-20% at unchanged expectancy —
which is also why the Record tab's win count flatters the edge. It costs ~0.017R only at 3R targets
(half the position capped at 1R). **The rule stays; no code change.** Not tested: the tracker's
6-hour stop-tighten rule.

### 2026-09-19g — Tight stops on 1H / 2H bars rejected: the geometry only decides the fee

User: *"Did we ever explore going for 0.75R and risking only 0.25 … maybe in hourly or 2H?"* — never:
the smallest stop tested was 1 ATR (4H) and no scale below 4H. Pre-declared at `b60a332`
(`docs/research/intraday-geometry-grid.md`): 300 cells (ATR scale 1H/2H/4H × stop 0.25-3 ATR × R:R
1-5 × both/momentum/fade/long/short) on 5-minute paths for BTC, ETH, SOL, XRP, DOGE at 0.18% round
trip; best eligible cell per scale picked on 2020-24 (`c6ad3be`), judged once on 2025-26.

**Net R ≈ −(fee in R) in every cell.** Gross sits within ±0.04R of zero and the win rate at the
zero-edge rate for its R:R under every rule (momentum vs fade differ by ≤ 0.007R). A 0.25 ATR stop on
the 1H scale is 0.18% of price, so a 0.18% round trip is **0.78R per trade**; at 3 ATR on the 4H
scale it is 0.03R. The three carried cells (all the grid's corner: 3 ATR × 5R × momentum) scored
−0.055R / −0.021R / +0.003R [−0.05, +0.06] on the holdout — all FAIL. All four predictions held.
**Standing rule: an intraday idea must show a GROSS edge above its fee in R before anything else —
0.20R / 0.13R / 0.09R at a 1 ATR stop on 1H / 2H / 4H.** Research only; nothing shipped.

### 2026-09-19f — External paper audit: cost-aware retention is an execution rule, not an edge

User supplied four external papers and asked for paper 1 (Bysik & Ślepaczuk 2026, hourly BTC ML with
a cost-aware no-trade band, "65.4% ARC vs 56.3% buy-and-hold") to be audited before any code.
`docs/research/external-paper1-audit.md`, placebo pre-declared at `c673967`.

The rule moves position only when |1h forecast| > 2 × 10 bp per unit of change — ~251 changes in
6.75 years, ~12-day holds. The pre-declared data check failed on the assumed window (B&H 26.3% vs
56.3%); the paper's 27 test folds start 2019-04, where ARC and max DD reproduce but its Sharpe
convention does not, so comparisons are relative to B&H (labelled amendment). **My prediction
failed:** skill-free forecasts under the same rule reach its Sharpe ×1.33 in ≤ 0.4% of runs (≤ 1.2%
volatility-scaled). But the headline is the best of **~216 configurations** (neighbours: Sharpe 0.27
to 1.22), its own Holm test vs B&H gives p 0.89, and it omits **funding: +12.8%/yr for a long
Binance perp 2020-25 — the size of its +9.1pp gap**; at this user's executable costs (retail spot
fees or Coinbase futures basis) the gap closes on every route. **Recorded as covered; not
reproduced.** The retention band itself is a sound execution principle worth reusing for any future
signal that clears its own bar. Papers 2-4 not audited (2 and 3 match closed categories; 4 is
cross-venue arbitrage, a different category needing venue access first).

### 2026-09-19e — The H3 lead on unseen 2020-22 data: right sign everywhere, still inconclusive

User: *"Continue."* The two leads from 2026-09-19d had been seen on 2022-11 → 2026-09, so they could
only be tested on data before it: Binance spot/perp/OI reach 2020, OKX 2021-10. Pre-declared at
`4966bf8` (`docs/research/flow-presample-h3-h4.md`) before the download; venue substitution
(Binance-only / +OKX for the missing Bybit) measured on seen data first — Jaccard 0.81-0.93, both
testable. The main study's output stayed byte-identical after the older files were added.

**H3 (post-liquidation recovery): predicted sign at 4h/24h/72h on the pre-sample (72h +0.51σ,
12 events; treated mean 72h +3.1% vs +0.0%), leave-one-out 12/12 positive — but INCONCLUSIVE.** The
script printed SUPPORTED at Holm 0.048; over 20 bootstrap seeds the p is 0.008-0.018 (median 0.013,
Holm ~0.078), clearing the bar in 1 of 20. The first run drew the lucky seed; corrected against the
finding. **Standing rule: a bootstrap p within its own Monte Carlo error of a threshold is reported at
its seed-median.** Across three disjoint periods H3 is positive at 24h and 72h in all three
(49 events) — the most consistent directional pattern this project has measured, and still below
any corrected bar in each period alone. **H4 at |z| ≥ 0.5 did not replicate** (β ≈ 0). No earlier
data exists; the only next test is time (~15 new events, 1.5-2 years). Research only.

### 2026-09-19d — Spot flow and derivatives positioning do not predict BTC direction (4h / 24h / 72h)

The user supplied a full test specification (H1-H5, walk-forward, purging, holdout, costs, paper
trading). Pre-declared at `cc8ffaa` (`docs/research/flow-positioning-direction.md`), development
verdicts committed at `0e36916`, holdout 2025-09-01 → 2026-09-15 evaluated once. New data built for
it: 5-minute aggressive buy/sell from **Binance, Bybit and OKX spot** (72/16/12% of the pooled
volume; the Bybit/OKX tick archives aggregated and discarded), Binance perp flow, OI in BTC (no
price-appreciation artifact), per-8h funding.

**Rejected on both acceptance criteria.** Flow and OI move out-of-sample log-loss by ±0.002 vs a
price/volume/volatility baseline; funding makes forecasts worse. H1 has the wrong sign; **H2 and H4
are untestable in this market** — their conjunctions occur 0-3 times, because price-up and
aggressive buying are nearly one event. H3 (post-liquidation recovery) is the only lead: predicted
sign in 3-4/4 development folds and at 24h in the holdout (9 events) — below every bar. The single
predefined trading rule loses −45%/yr net in the holdout (baseline −59%), negative even BEFORE the
18-23%/yr of costs. Paper trading (step 12) not started.

Harness defects caught before any result: 39% of funding settlements sit 1-2 ms off the 5m grid and
were being dropped; 346 zero-OI snapshots (mostly 2024-07-10..15) produced infinite z-scores; the
tick parser was GIL-bound and was rewritten (verified identical on a sample day). One holdout
re-run repaired display-only NaNs. Research-layer only; no code change, no redeploy.

### 2026-09-19c — Macro guard now covers the 4h AFTER an FOMC announcement; the calendar feed was going blind

User: *"Make the change."* Two deploys, both through `tools/release-box-image.sh` from a clean
worktree of HEAD (your uncommitted worker changes stay out of the image, as before):

- **`23b3674` — post-FOMC window.** The guard looked only at UPCOMING events, so it lifted the
  instant the statement landed. `recentFomcAnnouncement()` now keeps `macroRisk` IMMINENT (auto-FLAT)
  and the counter-trend kill for 4h after the latest FOMC statement / Federal Funds Rate /
  projections / press conference. Minutes, member speeches and every other release (CPI was not
  measured) are excluded. Titles checked against ForexFactory's own event pages. 6 tests.
- **`f7b4286` — the calendar feed.** FairEconomy rate-limits by IP (429, `retry-after: 255`, the Mac
  and the box share one IP). `fetchEconomicEvents` was called uncached from the per-minute cron
  precheck and every analysis, and returned `[]` on any non-OK response — **silently switching the
  whole macro guard off, before AND after events, for as long as the limit held.** Now one
  process-wide copy: refreshed at most every 15 min, never before Retry-After, last good copy
  served through failures, `[econ-calendar] 429` logged. 5 tests. How often the guard was blind
  historically is unknown — the failure left no trace.

919 → 924 tests green in the image build. `/health` serves `f7b42869edf9`; the previous image stays
on the box for rollback.

### 2026-09-19b — Fed rate surprises move BTC: 2.8× the range, and hawkish means down

User: *"How about interest rate changes? I would think that this would have a high impact"*, then
*"can we research on when fed historical decisions were surprise"*. The 2026-08-22 news test could
not answer it — it timestamped Fed releases at 23:59:59 UTC and so measured only the DAY AFTER.
The SF Fed's U.S. Monetary Policy Event-Study Database (updated 2026-09-17) publishes a surprise
per FOMC meeting from 100-minute futures moves; pre-declared at `35ac4f9`
(`docs/research/fomc-surprise-btc.md`), 53 scheduled meetings 2020-01 → 2026-09-16.

| BTC, 2h from the statement | result |
|---|---|
| range vs a normal day, same hours | **2.77×** [2.45, 3.15] |
| bigger surprise → bigger range | r +0.44, p < 0.001 |
| hawkish surprise → BTC down | **r −0.41, p 0.002** (4h: r −0.52) |
| surprises > 2bp | hawkish n 18: −1.34% 2h / −2.43% 24h; dovish n 12: +0.70% / +1.29% |

The S&P 500 positive control passed (r −0.73); ETH replicates (direction r −0.52). **Every
prediction I made about size of effect was too timid** — I expected direction to be inconclusive
at n = 53. The catch is structural: the surprise is contemporaneous (known only as the statement
lands), and post-hoc the move is mostly over within ~4h — BTC's own first-2h move predicts nothing
afterwards. So it is not a signal; it is **the first measured support for the `macro_IMMINENT`
guard**, which had been kept only on principle: holding through FOMC is a coin flip at ~2.8× the
volatility. This week's meeting (Sep 16, 3rd-largest hawkish surprise since 2020) is the clearest
exception — BTC rose. Nothing ships.

### 2026-09-19 — The chart's level lines are not levels, and the "+4.3pp" they rested on was a control artifact

User, after the Levels chip shipped: *"Did we test how relevant these lines are and how often
rejection happens at them?"* Pre-declared at `2b1715f` (`docs/research/level-chart-lines.md`): the
lines generated by the PRODUCTION `computeFullIndicators` at every 6th 4H bar, scored with the
canonical `LV.forward_outcome`, against a random price at the SAME distance.

**The pre-declared harness check failed** — the swing arm, "validated at +4.3pp", measured
−0.80pp — and the diagnostic (original code run unchanged, `level_control_diagnostic.py`) found
why: `LV.sample_control` discarded every random line within ~0.6% of ANY past swing price, which
was **98.4%** of candidates on crypto. The +4.3pp compared swing levels with the prices the market
only ever passed through. It reproduces exactly (+4.29pp) with the original control and becomes
**−1.27pp** [−2.00, −0.60] crypto / **−0.73pp** stock against a same-distance random price.

| chart line (crypto, 391k events) | gap vs same-distance random | half-years + |
|---|---|---|
| R/S clusters | −0.67pp [−1.18, −0.14] | 2/14 |
| swing highs/lows | −0.80pp | 2/14 |
| VWAP | +1.10pp [+0.63, +1.55] | 12/14 |
| POC | +1.44pp [+0.89, +1.96] | 14/14 |
| VAH / VAL | −1.16 / +0.15pp | 2/14, 9/14 |

Price "rejects" (0.5 ATR bounce before a 0.5 ATR close-through) ~9 times in 10 at ANY line. None
clears the +2pp bar; the pivot lines are significantly worse than random, matching the rail-fade
result. **Every `LV.sample_control` "vs random" figure is affected** (daily close +6.69, channel
+4.09, "visited prices hold 5-7pp better"); within-object comparisons are not. The prompt's
Structure/Tagged Levels and TP-snapping rest on the retracted number — **flagged, not changed**.
Nothing shipped; the user decides whether the chart keeps the lines.

### 2026-09-18b — Fading the channel rails rejected: it loses before fees, in every half-year

User, marking the touches on the same chart: *"doesn't it make sense to long at the bottoms where I
marked and short at tops?"* Pre-declared at `540ea37` ([[channel-rail-fade]]), **no amendments**.
Resting limit at the line after pivot 2 confirms (the first two touches DEFINE a line and cannot be
traded), first fill per line, 2 ATR stop / 6 ATR target / 72h, per FILLED trade, 24 symbols.

| | N=10 pivots (headline) | N=3 pivots |
|---|---|---|
| pooled rails, net R | **−0.126** [−0.163, −0.090], **0/13** periods, 8,560 trades | −0.086 [−0.110, −0.064], 0/13, 24,494 |
| gross (before fees) | −0.088 | −0.049 |
| rail − depth-matched random limit | **−0.082** [−0.125, −0.041] | −0.053 [−0.080, −0.025] |
| falling channel, LONG the bottom rail | −0.177, the worst cell | −0.147 |
| falling channel, SHORT the top rail | −0.089, least bad | −0.047 |

**Not "no edge" — a negative one.** I predicted a pooled net within ±0.05R of zero and that the
rail's price would not be special (±0.03R vs the control); both wrong. A limit ON a rail loses
0.05-0.08R more than a limit the same ATR distance away in the same momentum state, and the
ordering is monotone in how visible the level is: random slope −0.053 → matched price −0.044 →
horizontal pivot −0.104 → fitted rail −0.126. Price returning to a level everyone can see tends to
go through it — the same sign as the crypto monthly-low result. With 2026-09-18's breakout test
this brackets the pattern: **the break nets ~0, the bounce loses.** The control carried the sanity
gate the breakout test taught (its mean must sit near an unconditional same-depth limit's: −0.044
vs −0.024 — passed) and used no exclusion window.

`_payoff.py` → **1.1.0**: `entry_mode='limit'` takes a per-row `limit_px` for levels whose distance
varies row to row. It shares the pullback path after the entry price; the test asserts at startup
that it reproduces `pullback` at a matched depth bit-for-bit (it does, 4/4 cases, max |Δ| 9e-15).
Untested lead only: a stop-ENTRY at the rail in the break direction is not this book's mirror (the
geometry is asymmetric and both sides pay fees). **No production change, no redeploy.**

### 2026-09-18 — Channel breakouts rejected: net ≈ 0, and the line loses to the swing high it is drawn from

User, from a hindsight-drawn BTC 4H falling channel: *"I don't understand how a strategy like this
could not make money… riding these channels could have made thousands."* The 2026-08-28c test
measured whether a sloped line HOLDS; the P&L of trading the BREAK had never been measured.
Pre-declared at `93c69d8` ([[channel-breakout]]), run through `_payoff.simulate`: 24 symbols,
2020-01 → 2026-06, ~9,400 breaks per side, market entry at the 4H close, 2 ATR stop / 3R / 72h,
net of 0.171%.

| | LONG | SHORT |
|---|---|---|
| `channel` net R | −0.026 [−0.095, +0.047], 7/13 periods | +0.055 [−0.026, +0.134], 6/13 |
| `channel − horizontal` (same pivot, slope 0) | **−0.039**, 4/13 → NOT SUPPORTED | −0.012 → inconclusive |
| `channel − momentum-matched` (amended) | −0.022 | +0.018 |
| falling line broken UP — the user's chart | **−0.042, the worst subset** | — |

**Both questions fail.** LONG breaks gross +0.010R and the fee is three times that; SHORT's point
estimate is positive but spans zero at 6/13 periods. `channel` is below `horizontal` AND below a
RANDOM slope through the same pivot in **12 of 12** side × geometry cells — the 2026-08-28c
finding again, from the P&L side. 83% of all breaks are of the chart's kind, because a falling
line is crossed by price merely going sideways: time breaks it, not strength.

**A defect in my own pre-declaration, caught by its fingerprint.** The matched control excluded
bars within 4 bars EITHER side of an event. Excluding bars BEFORE an event selects on the future
(their forward window contains the breakout), which stripped the control of its best outcomes and
read `channel − matched` = **+0.14 / +0.20R, "PASS"**. The tell was the control's own mean:
−0.20R against a take-all of −0.04R. Forward-only exclusion gives −0.022 / +0.018. **Standing
rule: an exclusion window around events never extends before them, and a control whose mean sits
far from take-all is a defect until shown otherwise.** Also found:
`vision_backfill/klines_long/ICPUSDT.csv` is flat-filled at 6.44 for 2022-06-10 → 2022-08-27
(338 4H bars) — negligible here, but it is in every `_payoff` result that includes ICP.

Same session, from the live box DB: the Record tab's 16/14 is really **14/16** — two `tp1_win`
rows are −0.7R stop-outs, because TP1 (~0.8R) sits below the +1R where the partial and the BE stop
actually trigger, and `outcomeString` labels `tp1Hit && stopHit` a win (`outcome-tracking.ts:323`;
NOT fixed — the undeployed `realized_r` change corrects the R, not the label). Replayed on Binance
1m data (29/31 outcomes reproduced): +1.46R gross over 31 trades in R, **+8.2% gross / +3.8% net in
percent of price** — the two differ because winners had wider stops — and a trail after +1R would
have added +0.4 to +3.0R, nearly all of it one BTC move entered twice plus two open runners.
Descriptive only (n=31). **No code change, no redeploy.**

### 2026-09-15 — Strict review corrections

Operator-provisioned token hashes now protect shared paper state/control and archive writes;
see [setup and validation instructions](docs/repository-review-fixes.md). Tracked execution
uses completed candles and a persisted cursor, records actual partial/stop R, and retries
missing terminal outcome writes atomically. Paper exits wait for sufficient book liquidity;
allocation includes held exposure; both paper and Swift sizing round contracts down.
Opportunity grading retries incomplete hourly history. Web model Markdown escapes HTML and
request generations prevent stale asset responses. Crash export v2 corrects the pooled-row
purge: 288-hour timestamp gaps, complete labels, AUC 0.6000/0.5939/0.6469 on 863,989 rows.
Earlier overlay returns are separate research evidence and have not been rerun for v2.

### 2026-09-01 — Maintenance pass: delist gate, DeepSeek V4, the image now runs its own tests, image pruning, snapshot health

User: *"what can we improve in the app?"* then *"fix what is necessary."* The necessary set, each
verified against the live box (`/health` on `587f3367`, cron 200, liquidation feed at 118k
messages) before touching anything:

- **ICX/STORJ delist is now automatic.** `DELISTED_AT` + `activeArchiveCrypto(nowMs)` filter the
  symbol pass at 2026-09-03 03:00 UTC (Binance's standard hour). Nothing to remember on the day,
  the archive captures the final tape, training keeps both symbols. Pinned by
  `test/archive-delist.test.ts` on both sides of the instant.
- **DeepSeek allowlist was dead.** Both copies (`callLLM` and the legacy `/analyze` branch) named
  `deepseek-reasoner`/`deepseek-chat`; the published model table lists only `deepseek-v4-pro`,
  `deepseek-v4-flash` (and a vision preview). One module constant now, default v4-pro,
  `max_tokens` 16000 because the 2026-08-28 pilot showed reasoning draws the cap down (documented
  max 384K), and an empty-content 200 is logged as the reasoning-ate-the-cap signature. iOS picker
  updated; a stale persisted pick falls back to the default rather than 400ing.
- **The Dockerfile runs `npm test` in the build stage.** Closes the gap the 2026-08-28d entry
  stated: the release script ran the suite on arm64 while the image built amd64, and vitest is
  pruned from the runtime image. `.dockerignore` now admits `test/` (3 MB) and `scripts/` (which
  `fwd-span.test.ts` reads). `export-envelope.test.ts` self-skips without its gitignored data.
- **`tools/release-box-image.sh` prunes older `-local` images** after the deploy is verified live,
  keeping the current and the previous (rollback) tags. Images a container still holds are left.
- **`/health.snapshots`** reports `oi_snapshots` / `depth_snapshots` freshness from the newest
  BTCUSDT row (an index seek; a table-wide MAX would scan ~500k rows every 30s healthcheck).
  These were the "probably fine" series the 2026-08-22f entry flagged as deserving the same
  surface the liquidation collector got.

Also committed the stray one-line `llm_selection_run.py` change (Sonnet cap 300 → 600) with its
comment corrected. Deliberately NOT done, because they are decisions or features rather than
fixes: reconciling the scanner's 1 ATR @ 5R with the analysis's stop/target geometry (a
pre-declared test), feeding paper positions into the journal's attribution, the auto-analysis
model-pref sync, the crash-model feature prune and tail-shape features.

### 2026-08-28h — Paper trader shipped: MarketScope signal → simulated order → real Coinbase book

User: *"To do this diligently, bot is needed. No one can be watching the app all the time"*, then
proposed the better architecture — simulate orders against Coinbase's REAL market data with a
virtual portfolio, no live orders. Built and deployed the same night (`587f3367`).

**What it is** (`server/paper-trader.ts` + `src/paper/{book,contracts,sim,intents}.ts`): every 4H
close +3m UTC it calls **`buildOpportunityBook()` — the `/opportunities` handler's core, extracted
so the bot runs EXACTLY the code the app runs** — applies the same 0.05R floor and greed cancel the
app applies, and sells into the live Coinbase bids, sized in whole contracts off the FILLED price.
Continuously, every public trade print drives stops and targets; a 15s clock drives 72h exits;
every event is persisted (`paper_positions`/`paper_events`) and pushed. Restarts restore from D1.

**Why this beats the shadow mode I proposed:** it measures the two costs the backtest cannot —
spread and depth at your size, stop slippage when price runs through, on the venue you would
actually trade. Coinbase's "sandbox" is NOT this: its own docs say *"all responses are static and
pre-defined"* — a wire-format test, not paper trading.

**Fill rules, all conservative:** a stop TRIGGERS on a print at/above it and FILLS by walking the
asks, never better than the triggering print (a print at P proves the market traded at P); a
target fills only once prints at/under it accumulate OUR size — a touch is not a fill; fees are
the measured 0.07%/side plus Coinbase's flat $0.12/contract/side. Stated limitation: a paper order
removes no liquidity and holds no queue priority — optimistic in exactly one direction.

**The venue as it actually is**, verified against the products API: BTC/ETH have the 2030
perp-style nanos (`BIP-20DEC30-CDE` 0.01 BTC, `ETP-20DEC30-CDE` 0.1 ETH); **SOL/XRP/ADA exist only
as monthly dated futures** (×5, ×500, ×1000 — front month, never one expiring inside the hold);
**DOGE has no US product**. The true perps for all six are on INTX, closed to US persons, and are
never selected. Market data is public: `wss://advanced-trade-ws.coinbase.com` `level2` +
`market_trades`, no key — **the box's threat model is unchanged**.

**Live 40 seconds after deploy:** feed healthy, 1,425 messages, all five books ready with real
spreads — BTC 1.9 bps, ETH 4.1, XRP 8.6, SOL 10.5, **ADA 14.8** (thin, as its $540k/day volume
predicted; the walk will price it). `GET/POST /paper`: state, open with live marks, closed, Tier 1
stats beside the +0.22R backtest reference, feed health; enable/disable, clearHalt, closeId,
runNow. Halts new entries at −25% drawdown and pages. `PAPER_TRADER=0` disables at boot.

Also: `pushToActiveDevices()` exported for server-side processes. 16 new tests; 909 green. **The
decision point stands** (memory `forward-log-decision-2026-11`): compare paper to backtest around
late November. **iOS (2026-08-29):** the Record tab now LEADS with a "Paper bot" section reading
`/paper` — equity and change since start, feed/contract/last-run status, the closed record beside
the +0.22R reference (marked "too few to judge" under 10), open positions with live marks and a
Close button, the last five closes, an enable toggle and clear-halt. Paper money never takes the
green real positions take. First two signal runs (04:03 and 08:03 UTC): 0 accepted, every symbol
auto-FLAT on ML_WIN < 50 — correctly idle in the same quiet market the Scan tab shows.

### 2026-08-28g — An LLM choosing take/skip: rejected on 1,825 blinded proposals, and the card number beat it

User: *"Can we backtest something like this but instead of me acting use AI to determine if trade
should be taken?"* Yes — and it is the better test, because n stops being the problem: the live
journal needs ~200 trades a side, this got 1,825 in one evening for ~$14.

Pre-declared (`docs/research/llm-selection-test.md`, prompt verbatim, four amendments recorded
before any call). Population = exactly what the scanner would have shown, blinded (no symbol,
date or price). Judges: take-all, the EV number already on the card (top half), DeepSeek v4-pro,
Claude Sonnet 5 — both LLMs at temperature 0, thinking off, same dossier.

| arm | coverage | mean net R | gap vs take-all | CI (day-clustered) | periods+ |
|---|---:|---:|---:|---|---:|
| take-all | 100% | +0.324 | — | — | — |
| **card number** | 50% | **+0.444** | **+0.120** | [−0.028, +0.277] | **8/10** |
| DeepSeek TAKE | 30% | +0.331 | +0.007 | [−0.186, +0.216] | 7/10 |
| Sonnet TAKE | **5%** | +0.301 | −0.023 | [−0.428, +0.401] | — |

**Both fail every applicable criterion.** DeepSeek's picks are indistinguishable from the
population in both directions. Sonnet took 90 of 1,825 — after being told in the prompt that the
structure nets +0.2R and that skipping everything is abstention — and its 90 did slightly worse.
Its skip reasons are textbook mean-reversion ("4H oversold, bounce risk", "bullish structure
against the thesis"), which this project has measured as non-predictive nine separate ways.
**The excursion model's own EV beat both**: a model trained on 110 features outperforms a language
model reading a printout of them.

**Instrument defects caught by piloting, before spending:** v4-pro is a reasoning model and
returned empty content on 5/5 rows at a 200-token cap (thinking disabled for both); Sonnet skipped
3/3 on the original base-rate sentence ("1 in 10 reach the target") because it read a low hit rate
as a losing trade without multiplying through 5R — the sentence now states the net EV, recorded as
an amendment made after seeing pilot output; the 4H candle file starts 2021-12 and silently dropped
all of 2021H1 on the first build; `fundingRateRaw` is already in percent and was ×100'd again.

Predictions: 1 held (neither clears), 2 **failed** (no abstention signal either), 3 sign right but
magnitude wrong (card +0.12 vs +0.02–0.05 predicted), 5 half-failed (Sonnet 5% coverage).
Exploratory and NOT a finding: DeepSeek's ≥70%-confidence skips averaged +0.16R vs +0.53R for its
low-confidence skips — its certainty about skipping tracks worse rows even though its picks carry
nothing. A different hypothesis for a different pre-declared test.

**Nothing ships.** The scanner keeps ranking on net EV, the take/skip decision stays with the
user, and the journal measures it. Research-layer only, no redeploy. Also noted: the worker's
DeepSeek allowlist still names `deepseek-reasoner`/`deepseek-chat`; the API now serves
`deepseek-v4-flash`/`v4-pro`.

### 2026-08-28f — Phase 3 shipped: the journal, and the first attribution the app has ever produced

User: *"Ok build phase 3."* Corrected spec §42 calls it *"the highest-value item in the spec: it
is what catches abstention-vs-selection."* Definitions were pre-declared in
`docs/research/journal-attribution.md` and committed BEFORE the first entry existed.

**The gap, measured before building.** The system graded what it PROPOSED (271 tracked rows) and
had no record of what the user DID: the manual-close endpoint had never been called, `notes` was
empty on all 61 outcomes, every `pnl_percent` was 0. Scanner rows were never logged at all.

**Worker (`src/journal.ts`, 20 tests, 913 green):**
- `opportunity_log` — every scanner row a device was shown, deduped per 4H bar, graded at +72h on
  the box's own 1h archive at the structure it was priced at. **Same-bar target-and-stop counts as
  the STOP** (1h bars cannot order intrabar; the conservative reading cannot flatter the record).
  Sub-floor rows are logged with `shown=0` — a future test of the floor, not a proposal.
- `journal_entries` — fill, size, note, exit. A `setup` entry links to its `tracked_setups` row by
  geometry (the analysis response mints different ids); an `opportunity` entry to that bar's row.
- Attribution — **Tier 1 only (§25)** per population (proposed / taken / skipped): expectancy, win
  rate, MFE/MAE, profit factor, fee burden, **effective n by overlapping-window clustering** (§21
  applied to trades), monthly consistency. The two numbers: **selection** = E[R|taken] −
  E[R|proposed], **abstention** = E[R|skipped], each with a seeded bootstrap CI; **execution drag**
  separates "picked badly" from "entered badly".
- **Verdict rule: no verdict word until taken ≥ 10 AND skipped ≥ 10 graded trades.** It will say
  "not enough data" for months, which is the correct output.
- Realised R for a system-managed setup follows the composite-band execution the cron simulates:
  loss −1 · partial_be +0.5 · tp1_win +½·RR₁ · tp2_win +½·RR₁ + ½·RR₂ — gross, and labelled so.
- Endpoints `POST/PUT/DELETE/GET /journal`, `GET /attribution`. `/opportunities` logs detached;
  the cron grades due rows beside `resolveTrackedSetups`, fault-isolated.
- One defect caught by the suite, not in prod: `computeAttribution` assumed `tracked_setups`
  existed, and it is created lazily — a fresh box or a device that never ran an analysis would
  have 500'd.

**iOS:** "I took this" on the trade card (source `opportunity`) and "Took it" on the verdict card
(source `setup`) → `JournalEntrySheet`, fill prefilled from the proposal, size from
`PositionSizer`, the stop KEPT from the proposal because it is what R is measured against. The
Record tab opens with **Your record** above the system's — three population lines, the verdict
line once the bar is met, and until then exactly what the data supports. Your trades list with
Close (exit + how it ended) and swipe-to-delete. `-startTab record` DEBUG launch arg for
screenshots.

**Deployed via `tools/release-box-image.sh`** — first real use after the proof: 913 green,
built on the box, `/health` serving `981235d7`, gluetun untouched.

**The first attribution the app has ever produced, on the live device:** 15 setups proposed
(~8 independent), 14 graded, **expectancy −0.19R gross — and all 15 skipped**, because nothing
was ever journaled. So the one thing the record can say today is that *not* taking the system's
setups has cost nothing. That is the abstention half of the question, answered on day one; the
selection half starts counting at the first "I took this".

### 2026-08-28e — The scan card grades rows instead of ranking them (third attempt, first one that worked)

User, for the third time: *"The scan screen is still confusing to me. I don't understand what is a
good trading opportunity from bad one."* The first two attempts rewrote COPY. They failed because
the problem was what the row CLAIMED.

**The screen ranked rows by net expected R and led with a dollar figure**, which asserts the model
can order candidates by quality. It measurably cannot — the book's own caveat, which the app was
already receiving, says the edge is *"+0.109R gross with a median of zero — mostly nothing,
occasionally a large hit"*, profitable in 1 of 5 rising-market periods, at a **7.6%** base hit
rate. +0.05R vs +0.09R is inside that noise, so no wording could make those rows feel different.

**Meanwhile the sharpest honest discriminator was in the payload and thrown away.**
`model.heads.{long,short}.shippable` — the short head passes all five ship criteria, the long head
**fails three of five** (*"cross-sectional AUC 0.5421 below the 0.55 floor, a 30-bar-LAGGED model
scores 0.5427, so the head adds nothing over stale information"*). `WorkerOpportunitiesService`
decoded `longAuc`/`shortAuc`/`baseWinRate` and never decoded `heads`, so **a row built on a model
that failed its own test rendered identically to one built on a model that passed.**

Rows now lead with a GRADE — WELL SUPPORTED / QUALIFIED / UNPROVEN — over the named binary facts
that produced it, with the money demoted to *"+$29 average — but 92% of these lose the full stop"*
(both halves from the row). Deliberately not a score: §15 deleted the weighted 0-100 because
summing incommensurable things invents precision, and a grade whose every input is shown beside it
does not reintroduce that — the user can see which facts produced the label and reject any one.
UNPROVEN renders GREY, per the colour law: "adds nothing over stale data" is absence of knowledge,
not hazard; caution stays for a modelled row with a live warning.

**A defect I introduced and caught only by screenshotting.** The first version put fee share on the
row. At a 0.171% round trip against a 1-2.5% stop that lands near half the gross on EVERY row, so
it warned on all of them, said nothing about which was better, and dragged every row to QUALIFIED —
reproducing the exact complaint. It is a FRAME fact and is now stated once above the rows, with a
row mentioning fees only above 65%. Fixing that alone made the rows discriminate: LINK WELL
SUPPORTED vs SOL QUALIFIED (crash risk elevated, size cut). **The file's own header already said
"every caveat that applies to all rows equally is stated ONCE, above them"** — I wrote that and
then broke it.

Also: `answerText` now derives from the best grade present, so the headline cannot say "Two trades
worth taking" over two rows that both warn.

iOS-only — needs a rebuild+install. No worker change, no redeploy.

### 2026-08-28d — Deploying the box is now one command, run from here

User: *"ludikure truenas user can create docker images. Instead of you asking me to redeploy,
you should be able to do it"*, then *"we should start building images locally. We are already
doing it for wmata app."* Both correct — an SSH key named `claude-code-macmini-truenas` and a
known host at `192.168.50.140` had been set up and never used, and the wmata repo already had
the pattern at `82905b9`.

**`tools/release-box-image.sh` + `tools/nas-deploy-app.py`**, ported from there. One command:
run the full suite → `git archive` the COMMIT (never the working tree) over SSH → build on the
box as `marketscope:<short-sha>-local` → smoke-check the baked `GIT_SHA` → `midclt app.update`
with `pull_policy: never` (config backed up first) → wait for a healthy container → verify
`/health.build` **from outside the box**. Proven end-to-end on `27ff998`: 874 green, built,
deployed, `ix-marketscope-marketscope-1` healthy on the local tag, `/health` serving it.

**The workflow's test gate survives in a different shape and that was the point.** The
2026-08-26 entry records that the image job had NO test step and was *"the channel through which
every broken prompt reached production this week"*. Moving the build off Actions must not
re-open it, so a red suite ships nothing and the archive-the-commit rule keeps an unstaged file
from riding along.

**Three adaptations from the wmata version, all forced by differences here:**
1. **This app has TWO services** — `marketscope` and the `gluetun` sidecar whose `PROXIED_HOSTS`
   routing the Binance feeds depend on. The service is named explicitly, everything else is left
   byte-identical, and the health wait matches `ix-<app>-<service>-` rather than a substring, or
   **gluetun's line would satisfy the wait while marketscope was still down**.
2. **No release tags here** (the workflow builds per-push), so it takes a commit-ish defaulting
   to HEAD and refuses a non-HEAD commit unless `--skip-tests` is passed — otherwise the local
   suite would test a different tree than ships.
3. **`--ghcr` reverts** to the registry copy with `pull_policy: always`. GHCR is kept
   deliberately: it is the only offsite immutable record, and the fallback when the box is
   unreachable from this Mac. A local-only tag under `pull_policy: always` makes the app attempt
   a pull nothing can serve and leaves it with no container — that is why the switch needs
   `never`, and it cannot be done from the Apps UI at all.

**Known gap, stated rather than traded away:** the CI gate ran on `ubuntu-latest` (amd64); this
runs the suite on the Mac (arm64) and builds on the box (amd64). `better-sqlite3` is the only
native dep and is rebuilt inside the Docker build, so exposure is small but not zero. Closing it
needs a test stage in the Dockerfile — the runtime image is pruned with `npm prune --omit=dev`,
so vitest is not in it.

Cost: ~250 MB of box disk per image and nothing prunes them; the script lists what has
accumulated after every build.

### 2026-08-28c — Trend channels rejected: the slope is worse than no slope, and worth nothing when fitted

User asked about sloping channels. **Never tested** — zero hits in the vault, the graveyard,
the code or the 110 features. It is the most-used piece of chart TA this project had never
measured.

Pre-declared that this was NOT the ninth repeat: the previous eight all asked "which VISITED
price is special" and always answered *none*, leaving one fact standing — traded prices hold
~5-7pp better than untraded ones. A trendline's projected value is generally a price the
market has **never traded**, so it cannot inherit that effect, and a positive result would
imply a real coordination mechanism. **Recorded in advance that my null prior was weaker here
than in any of the previous eight.** It was the wrong call, and instructively so.

Decisive control: a HORIZONTAL line at the same anchor pivot — the incumbent.

| comparison | crypto | stock |
|---|---|---|
| channel vs horizontal | **−1.12pp** [−1.36, −0.86] | **−1.75pp** [−2.17, −1.33] |
| periods positive | **0 of 10** | 1 of 10 (n=64 stub) |
| paired, both arms resolved | −0.33pp [−0.62, −0.05] | −0.81pp [−1.28, −0.34] |
| channel vs **random slope** | −0.21pp [−0.48, +0.07] | **+0.03pp** [−0.40, +0.45] |

**The sloped line is significantly WORSE than a flat line through the same pivot, on both
markets, in 19 of 20 half-year periods** — the first of nine level tests where the tested
object underperforms the incumbent rather than merely matching it.

**This is the trap in its purest form.** A fitted trendline beats a *random line* by +4.09pp
on crypto and +4.23pp on stocks. Measured against nothing — which is how chart TA is normally
"verified" — that is a large, consistent, real-looking effect, and presumably why the
technique is universally believed. Against the control that matters it loses. **The anchor
pivot does all the work; the slope subtracts.**

**The fitted slope carries no information at all**: indistinguishable from a randomly drawn
slope through the same anchor on both markets (+0.03pp on stocks). The skill the technique is
sold on — drawing the line correctly through the right two pivots — measures at zero.

Also: a projected line is **21-24% less often reached** than the horizontal from identical
anchors, so it is less often actionable as well as less reliable. Regression channels lose to
horizontal too. Decay with projection distance is level staleness, not slope drift — both arms
decay in lockstep, so the gap is flat.

**Method note.** The sloped outcome function is a reconstruction of `LV.forward_outcome`, so
per the 2026-08-25j rule the script **refuses to run** unless it reproduces the original
exactly at slope 0 (2,800 cases, 0 mismatches). Two of my own harness defects were caught
before trusting the output: a hardcoded projection distance that would have made the decay
table degenerate, and the fact that the two arms need not resolve the same events — a
projected line can be unreachable while the horizontal at the same anchor is hit — which
would have made the pooled gap partly a selection artifact. The paired subset is now reported
alongside and is the honest number.

**No code change.** The app builds horizontal swing levels and has no channel concept; the
LLM system prompt never mentions trendlines, channels, wedges or triangles either (grep
verified — the `sloping` hits are the 200D EMA). The value is preventive: a channel overlay is
an obvious-looking feature request, and this is the measurement saying it would make the level
layer worse. `docs/research/level-trend-channels.md`,
`ml-training/level_channel_test.py`. Research-layer only, no redeploy.

### 2026-08-28b — Monthly extremes rejected too; and a variance estimator that hid its own result

User asked for monthly to be tested after the daily-close rejection. Matched control: the
trailing-W-bar extreme anchored at a NON-month-end bar, same window length — the same object,
differing only in whether the window ends on a calendar boundary.

| market | arm | gap vs matched | 95% CI | periods+ |
|---|---|---:|---|---:|
| crypto | monthly HIGH | +1.68pp | [−0.03, +3.53] | 6/9 |
| crypto | monthly LOW | **−2.19pp** | [−3.67, **−0.64**] | 3/9 |
| crypto | monthly CLOSE | −0.68pp | [−1.66, +0.26] | 6/9 |
| stock | monthly HIGH | −0.62pp | [−1.41, +0.20] | **2/9** |
| stock | monthly LOW | −0.39pp | [−1.42, +0.58] | 4/9 |
| stock | monthly CLOSE | +0.95pp | [−0.01, +1.88] | 6/9 |

Five of six NOT SUPPORTED. **The one inconclusive cell fails the pre-declared ship bar on its
own point estimate** — under +2.0pp, 6/9 not 7/9, opposite sign on stocks.

**Crypto monthly LOWS hold significantly WORSE than a matched non-calendar low.** Both crypto
extremes sit below even the random-line control. Consistent with the momentum thesis — on a
24/7 tape a widely-watched extreme is where the stops are.

**The stock month-end close is ~90% an effect already identified yesterday.** A month-end close
is always an afternoon bar; the control is ~50% afternoon; the +1.70pp afternoon-vs-morning
effect therefore predicts +0.85pp of the observed +0.95pp, leaving ~0.10pp for the month.
Crypto decomposes identically via the hour-20 bucket.

**A variance estimator that would have buried its own significant result.** The first run used
a Kish design effect clustered on (symbol, period). On the sparse monthly arms — ~1,200 events
over ~675 cells — most cells fell under the minimum-count filter, the between-block variance
went unstable, and it reported **eff_n of 21 and CIs of ±15pp**, i.e. "hopelessly
underpowered". A symbol-level block bootstrap gives eff_n ~1,500-2,400 and ±1.8pp, and
**crypto monthly LOW moves from inconclusive to decisively negative**. Caught before
publishing. Standing note: a design-effect estimate needs enough events per block to be
stable; a bootstrap does not.

**Power was stated BEFORE running** (3,846 crypto / 8,578 stock symbol-months against the
~3,200 eff_n needed for +2pp) along with the verdict rule — CI upper bound under +2.0pp is
NOT SUPPORTED, a CI spanning it is INCONCLUSIVE, never "no effect". That rule is what makes
the one surviving cell reportable as inconclusive rather than quietly rounded to zero.

**Eighth level-selection metric to measure flat or inverted.** Standing conclusion:
*prices the market recently traded at hold ~5-7pp better than prices it has not, and no way of
choosing which traded price — calendar, structure, ratio or volume — has ever measured better
than the others.* Research-layer only, no code change, no redeploy.
`docs/research/level-monthly-extremes.md`, `ml-training/level_monthly_test.py`.

### 2026-08-28 — Daily-close levels rejected: a three-month-old "actionable find" was a control artifact

User asked whether reversals cluster at weekly/monthly extremes. Weekly WAS tested
(`level_validation_htf.py`, 2026-05-31) — weekly highs are **+0.3pp over random on crypto,
i.e. noise**; monthly never was. But the same table's headline claim, that **daily closes are
the strongest level class** and "the one genuinely actionable find", had been sitting
**NOT YET IMPLEMENTED — pending decision** for three months. Verified it. It does not hold.

The control was random lines 0.5-3.0 ATR from price, so a daily close differed from it in
**three** ways at once — a visited price, distance 0 at formation, and a day boundary — and
only the third was the hypothesis. **The same confound that killed the Fibonacci class**
(Finding 5: fib looked strong until controlled against random ratios in the same legs).

Decisive contrast, which matches all three at once: evaluate EVERY 4H close as a level
through identical logic, then split on whether its bar is the last of the day. Exhaustive,
perfectly matched, no sampling noise.

| | daily close | other 4H close | gap | periods+ |
|---|---:|---:|---:|---:|
| crypto | 91.36% | **91.62%** | **−0.26pp** | 4/10 |
| stock | 85.65% | 83.99% | +1.66pp | 10/10 |

**An arbitrary 4H close beats the random control by +6.95pp — more than the daily close
(+6.69) and more than the 4H swing the app actually uses (+5.13).** All six hour-of-day
buckets sit in a 0.85pp band with the boundary hour second worst. Pre-declared bar (≥2.0pp
crypto AND ≥7/9 periods AND same sign both markets) fails on all three.

**The stock gap is real at 10/10 and is not a calendar effect.** By within-session position
it is the **afternoon bar vs the morning bar** (+1.70pp, reproducing the gap almost exactly)
— the morning bar carries the open, the gap and the session's peak volatility. Predicted in
advance that a genuine effect should be *stronger* on stocks, which have a real session
close, than on crypto, where the boundary is an arbitrary UTC cut on a 24/7 tape. It is —
and that asymmetry is what identifies the mechanism as the session, not the calendar.

**Seventh level-selection metric to measure flat**, after test-count, flip-role, timeframe,
Fibonacci ratio, formation volume and volume-at-price. Standing conclusion, now reached from
a third direction: *prices the market recently traded at hold ~7pp better than prices it has
not, and which traded price you pick has never mattered.*

Also corrected: every `vs random` figure in Finding 4 rests on a control of **n≈1,750**
(2σ ≈ ±1.7pp), so the weekly-high-vs-weekly-low ordering inside it was never a ranking.

**Nothing shipped and no production behaviour was wrong** — levels remain swing-pivot-only,
which this now supports. Research-layer only, no code change, no redeploy.
`docs/research/level-daily-close.md`, `ml-training/level_daily_close_test.py`.

### 2026-08-27d — Two review rounds on the same day's work: 15 + 15 findings, one of them mine-and-new

Two max-effort reviews of the Phase 1/2 commits. Every finding acted on was verified by execution
first. The headline is uncomfortable and worth stating plainly: **round one's fix introduced the bug
round two led with.**

**TP1 and TP2 collapsed onto the IDENTICAL price** — `TP1: $72,330.00 … TP2: $72,330.00 … Viable:
true`, on 6 of 48 candidate rows, under a comment asserting it was impossible. `tp2MinRR` derived
from a `tp1RR` that was 0 whenever no LEVEL qualified (always, on the non-wideBand path), so it
collapsed to `tp2RRBand[0]` = 1.3 — numerically identical to non-wideBand `idealTP1RR` — and both
anti-collision guards degraded to comparing against `entry.price`. **TP1 is now resolved before
anything derives from it**, the guards key on the resolved price, and a final ladder assertion runs
on the FINAL prices rather than trusting how they were chosen.

**The same rewrite silently re-tuned two branches** while calling itself "a re-expression of intent
rather than a re-tune": non-wideBand TP2 1.25R → 2.5R and counter-trend 1.25R → 1.8R. The old
fallback was `base * stopScale * atr` with `stopScale = risk/(2·atr)` — algebraically `base/2` in R,
already stop-invariant — so the equivalence held only on the wideBand cell that was checked.
`fallbackTP1R`/`fallbackTP2R` are now named constants at the OLD values; only TP1 moved, because its
old values (0.6R non-wideBand, 0.75R counter-trend) could not clear their own viability bars of 1.0
and 0.8 **at any stop width, including the 2 ATR floor that predates all of this**.

**`Number('')` is 0, not NaN** — so the `Number(null)` fix closed one hole and left three: `?fee=`,
bare `?fee`, and `?fee=%20` all still priced at zero cost. `?equity=abc` was worse: NaN serialises as
JSON `null`, Swift's `positionUsd: Double` is non-optional, so the whole Book failed to decode and
the LAUNCH tab rendered empty with no error. One strict `num()` parser now covers all three params.

**Six of thirty findings were the same failure mode the commit message itself names** — a threshold
compared against a quantity whose attainable range was never re-checked after something moved. The
fee guard, the equity guard, both band intersections, `tp2MinRR`, and the viability bar.

Also fixed: R-to-money used `maxRiskPerTrade` (the CAP) where the row's realised `riskFraction`
belongs — a 39% overstatement on a crash-cut row, printed directly above the correct number on the
same card; `totals` described every accepted candidate rather than the rows on screen, and the guard
added in round one suppressed the correlation warning instead of correcting it (now computed
server-side over `shown`); `rejected` was served and decoded and rendered nowhere; `OutcomeTracker
.refresh()` gated the primary content on a secondary fetch; and `structure.id`/`limits.id` did not
move with their overrides, so the journal recorded two different books identically.

**Two tests could not observe what they were named for.** `expect(src).not.toMatch(/tp2Multiple…/)`
names a symbol that has NEVER existed in `prompt.ts`, so the test called "the reward:risk ratio is
NOT changed alongside it" passed unconditionally while this very change moved it. And
`target-scaling.test.ts` asserted `TP1 R:R >= 0.5` against a real bar of 1.0 on non-wideBand — 2x
loose, so a `Viable: false` row passed green. Both now run per-branch at each branch's own floor.

**Standing lesson, now twice-earned:** run the real builder on a NON-DEFAULT symbol. Both rounds
found defects invisible to BTCUSDT, because `envelopeFor` defaults to it and the wideBand numbers
happen to coincide there. 874/874 green.

### 2026-08-27c — Joint stop × target: rejected, and the reward:risk lever is the bigger one

The test §9 demanded ([[stop-target-joint]], pre-declared at e286e31). Both sides **NOT SUPPORTED** —
each fails period consistency at **5 of 10** half-year windows, which the pre-declaration named as
the thing that makes a result a regime finding rather than a geometry finding. Shipped stops and
targets unchanged.

| | magnitude (bar +0.0200) | periods (bar 6/9) | gross | eff n |
|---|---|---|---|---|
| SHORT 2A@1.5R → **1A@5R** | **+0.0340** CI [+0.0132,+0.0559] PASS | **5/10 FAIL** | +0.0692 | 4,444 |
| LONG 4A@1.5R → **3A@5R** | +0.0186 FAIL | **5/10 FAIL** | +0.0236 | 3,097 |

**The prediction recorded before running was half right, and the wrong half matters.** I expected the
magnitude bar to fail on both sides; SHORT's passed, clearly, and died elsewhere.

**What the map shows, none of it shipped.** (a) **The R:R gradient DOMINATES the stop gradient and
nothing had measured it** — at a fixed 2 ATR LONG stop, 0.75R → 5.0R is worth **+0.056R**, larger
than the entire 2→4 ATR stop-width effect (+0.0362R) that is the vault's best-validated result. Every
cell improves monotonically in R:R, on every stop, on both entries; the project has been optimising
the smaller lever. (b) The app's shipped SHORT geometry sits in the **worst region of its own grid**
(2A@1.5R = −0.0149; the whole 2 ATR row is negative until R:R 3.0). (c) **The scanner's 1 ATR @ 5R is
the single best SHORT cell** (+0.0191) — the two geometries in the product are the best short cell and
a poor one, which makes reconciling them a decision rather than a tidy-up. (d) SHORT **pullback entry
is negative in every cell** (−0.0220 to −0.0526) against a market entry reaching +0.0191,
independently reproducing the 2026-08-26 finding that entry discipline inverts on SHORT.

**A defect in the shared payoff module, found by running it.** `_payoff.align_arms` de-duplicated the
KEY set and then LEFT-merged each arm undeduplicated, so one repeated `(symbol, timestamp)`
multiplies the row set by 2 **per arm** — `2**n`. `csv_exports_v14/AVAXUSDT.csv` has exactly one, at
2026-05-06 00:00:00. **Silent in both directions, which is what hid it:** at this test's 98 arms it is
an instant `SIGKILL` (exit 137, no traceback — it reads as a hang, and cost three restarts before I
checked the exit code); at the 12 arms `phase3_stop_width_test.py` uses it does not crash at all, it
would simply weight one bar 4,096 times. **The shipped stop-width result was re-run with the fix and
reproduces EXACTLY** (+0.0362R, CI [+0.0245,+0.0484], 10/10, 55,752 bars, all five criteria PASS), so
that finding is clean and the defect never reached a published number. Duplicates are now dropped and
REPORTED rather than silently multiplied.

### 2026-08-27b — LONG setups have been unemittable since the 4 ATR stop shipped (Phase 2)

Phase 2 opened on the risk engine and the first thing it found was a live outage. **`stop-width.md`
raised the LONG stop floor to 4 ATR on 2026-08-26 — the single best-validated result in the vault,
10/10 periods across a bear and a bull — and in doing so it silently made every ordinary LONG setup
impossible to emit.**

The mechanism is arithmetic, not judgement. `viable` requires `TP1 distance / risk >= 0.5`, and all
three TP1 variants cap `tp1ATRBand` at **2.0 ATR**, so `finalTP1RR <= 2 / stopAtr` unconditionally.
At a 4 ATR floor that ceiling IS the threshold, so `Viable: true` survives only at a measure-zero
point. `prompt-system.json` says in three places *"Emit a setup ONLY if a Viable risk-defined level
exists … Otherwise empty array"*, so the JSON block came back empty. Only a mandate window
(`HIGH_CONVICTION_WINDOW` / `MIXED_HIGH_ML_WINDOW`) could still force one through.

Measured on the real BTC tape through `test/helpers/envelope.ts`: **LONG 0 of 3 candidates viable,
SHORT 1 of 3.** TP1 R:R came out 0.18 / 0.26 / 0.35.

**The code did the opposite of what its own research says it does.** `stop-width.md:44`: *"The
reward:risk ratio is NOT changed — widening the stop widens the target with it, which is what was
tested."* The stop widened; the targets are absolute ATR distances tuned when the floor was 2 ATR,
so reward:risk HALVED instead of holding. This is exactly the corrected spec's §9 — **stop and
target INTERACT, and a change to one voids measurements of the other** — going unapplied to the
change that motivated writing it down.

**Fix: `stopScale = max(1, stopAtr / 2)` multiplies every ATR-DISTANCE band and both ATR fallbacks.**
The R:R bands are already stop-relative and are untouched, as are the level-spacing tolerances. It
is a UNITS fix, not a re-tune: exactly 1.0 at a 2 ATR stop, so every band keeps the value it was
tuned with, stocks (1.5 ATR floor) are unaffected by the clamp, and the ATR fallback's reward:risk
becomes invariant at the 0.75 it always had by construction. After: **LONG 3/3 viable, SHORT 3/3**;
TP1 R:R 0.60/0.75/0.75, TP2 1.50/1.50/1.69 — the ~1.25-1.5 structure that was actually tested. The
SHORT row sitting exactly on its 2 ATR floor is byte-identical, which is the no-op property holding.

**Fourth instance of this project's recurring defect class** — after the 2026-08-22 calibration
ceiling, the `conformal_abstain` flag that was declared and never assigned, and `continuation < 3`
which had never once fired satisfiably on a stock. The shared fingerprint is now unmistakable: **a
threshold compared against a quantity whose attainable RANGE was never re-checked after something
moved.** A 0% or 100% rate is the tell, and asserting it is cheap. `test/target-scaling.test.ts`
pins the invariant behaviourally rather than pinning the numbers, so a future band re-tune cannot
reintroduce it. 870/870 green. Worker-only — **needs a box redeploy**.

### 2026-08-27 — Phase 1 of the redesign: the scanner replaces the symbol-first landing screen

The app opens on **Scan** ("is there anything worth doing right now?") instead of a symbol
switcher. `ChartTabContent` becomes the **Symbol** tab; `NavigationCoordinator.Tab` names the tags
and `symbol` KEEPS 0, so a tapped push still lands on the symbol screen rather than being silently
redirected by a renumbering. New: `Views/OpportunitiesView.swift`, `Views/TradeCardView.swift`,
`Utils/OpportunityCopy.swift`. Design: `design/trade-opportunities/`.

**`docs/redesign-spec-corrections.md` is new and is the governing document for this whole
programme** — it overrides the base spec wherever they disagree, and it had no durable home before
today. Four of its ten defects are one kind: a measured number applied outside the population it
was measured on, the same class as the 2026-08-25 entry-discipline retraction. What it changed
here: §15 deletes the weighted 0-100 score, so the trade card is a CHECKLIST and nothing is summed;
§20 ranks on net expected R shown in R; §2E makes the PROVISIONAL regime label a rule rather than a
footnote; §6's short edge is **mood-conditioned**, so in greed the answer line says "but not in
this mood" rather than presenting it as available. A5's condition ("at move likelihood 55%+")
travels with those numbers wherever they appear — they are not general short expectancy.

**Worker: additive fields on `/opportunities`** (865/865 green) — `floorR`, `scanned`, `nearMiss`,
`fearGreed`, `structure`, `crashReadings`, per-row `feeBurdenR` / `grossExpectedValueR` /
`branches`, `model.baseWinRate`. Two were computed and thrown away: the closest sub-floor candidate,
and the fee — 0.081R against a 0.154R gross is **52% of the edge** and had never been displayed.
`crashReadings` exists because warnings fire on the MARGIN over the 41% base rate, so on an ordinary
day there are none, and a gauge that renders nothing most days teaches the user it is broken.
`AssetInput.features` was USED but never DECLARED, so it typed as `any` on the one input that
decides both the excursion curve and the crash overlay. **Needs a box redeploy**; until then the app
renders the subset the current box serves.

**The 2026-08-25 contradiction is reopened deliberately, with the reconciliation that was missing.**
That entry deleted the book's trade cards because it proposed an ADA SHORT beside an ADA LONG SETUP.
Three things are different: `/opportunities` now runs the real envelope precheck and drops anything
the analysis would auto-FLAT; the two are no longer on the same screen; and where they still differ
on direction the row says so. `DrawdownRiskCard` is deleted rather than left compiling — the gauge
owns those warnings, and the HIGH message renders verbatim because `crash.ts` builds the episodic
caveat into it.

**Three defects found by installing and screenshotting, none of which a build catches:** a symbol
switcher and a "BTC ⌄" title across the top of the one screen in the app that is not symbol-scoped;
"+0.050R" for a threshold, which is precision the number does not have; and green on a target price
and on a +5R branch payout, breaking the colour law that keeps green meaning money that already
exists. `WorkerOpportunitiesService.demoBook()` renders the rare populated state from worker-shaped
JSON — decoded, not constructed, so it asserts the DTO against the real key names. **It needs
`-configuration Debug`: the install command documented above builds Release and strips `#if DEBUG`
silently.**

### 2026-08-26c — Envelope tests converted from source regexes to behaviour (Phase 0.4)

The four files that asserted on `prompt.ts` SOURCE TEXT — `continuation-gate`, `stock-gates`,
`divergence-demoted`, `entry-discipline` — now execute the envelope through
`test/helpers/envelope.ts` instead. Blocking work: those regexes pin an implementation spelling, so
they pass when behaviour is wrong, fail when it is right but written differently, and would fight
both the Phase 3 gate re-decisions and the Phase 1.8 `evaluateEnvelope` extraction.

**What behavioural coverage bought immediately:** the ladder bug (2026-08-26b) surfaced on the
helper's first run, and writing the macro tests turned up that **`NEARBY` is a 2-hour band**
(`hoursUntil <= 2 ? IMMINENT : <= 4 ? NEARBY : <= 12 ? UPCOMING`) — narrow enough that a probe at
2h and 5h misses it entirely, which is how it stayed untested. All four macro tiers are now pinned.

**`BIAS.counterTrendPullback` is the one that matters for future work.** The Kill Conditions block is
wrapped in `if (oneHOpposes && oneH)`, so `ANY_KILLED` — and therefore *every* kill condition — only
exists on counter-trend-pullback bars. Nothing renders it otherwise; `Kill Conditions:` is simply
absent from an aligned prompt. **Any measurement of a kill rule that evaluates it on every bar is
scoped to a population an order of magnitude larger than the rule's own domain**, which is exactly
what Part 7 did to both of its kill rows.

**Evidence status is now stated in each file** rather than implied: Part 6's and Part 8's EV arms are
UNSUPPORTED (retracted column), Part 8's LONG_CONFIRMATION arms are **not re-runnable at all** without
an export change (the live day-over-day daily-RSI delta is exported under no name), and Part 9's
stock degeneracy + crypto coverage facts survive because they are code and distribution facts rather
than payoff claims. The tests pin CURRENT behaviour so Phase 3 re-decides deliberately — they are not
a claim any removal was proven right.

Source-level assertions are kept only where the property genuinely is source: absence of dead code,
and exact prompt WORDING. 776/776 green.

### 2026-08-26b — The conviction ladder skipped a rung: every moderateBlock was inert at high ML

Found on the FIRST run of the new behavioural test helper, which is the argument for the helper.

```ts
// before
autoFlat.length ? 'FLAT' : highBlocks.length === 0 ? 'HIGH' : moderateBlocks.length === 0 ? 'MODERATE' : 'LOW'
```

`highBlocks` cap conviction at MODERATE and `moderateBlocks` cap it at LOW — their own labels say so
(`earnings_in_5d_cap_MODERATE` vs `earnings_in_1d_cap_LOW`). But the expression tests `highBlocks`
FIRST, so **any moderateBlock was silently ignored whenever no highBlock fired** — precisely the
high-ML case where a cap matters most.

Measured on the real fixture: a stock **one day from earnings** reported `max_allowed: HIGH`
alongside its own `earnings_in_1d_cap_LOW`. The model is instructed *"You may NOT output a tier above
max_allowed"*, so the operative half was the wrong one — and **the earnings 0-2d gate is the single
condition in this system validated on its own stated mechanism** (7.08× the baseline gap rate, 8/8
periods). It was being overridden to the TOP tier. `continuation<2` (crypto SHORT) and
`treatment_long_confirm_PARTIAL` were equally inert.

Fixed to a monotone ladder: `FLAT → LOW → MODERATE → HIGH`, checking `moderateBlocks` before
`highBlocks`. If MODERATE is disallowed, HIGH cannot be allowed.

**`test/helpers/envelope.ts` is the new behavioural seam.** It builds a REAL prompt from the real BTC
tape and parses the envelope's actual verdict — all four block lists plus `max_allowed`, where the
old tests were regexes over `prompt.ts` SOURCE TEXT that never executed the envelope at all. Those
regexes pin an implementation spelling: they pass when behaviour is wrong, fail when behaviour is
right but written differently, and during the 2026-08-25 corrections they fought every change six at
a time. The parser throws if the envelope block is missing, so a rename fails loudly instead of
turning every assertion vacuous. `test/envelope-ladder.test.ts` pins the monotonicity invariant as a
property across seven states rather than as one example. 767/767 green.

### 2026-08-26 — Phase 0: my retraction was wrong too; and the image build never ran the tests

An adversarial design review of the remediation plan caught the retraction committing the same class
of error it was written to fix. **`close[base+3]` and `open[base+4]` are the same instant** (verified
at 2.79e-07), so the first future bar is `base+4` and scans must run `arange(0, H)` from it. My
re-run used `arange(1, …)` — an hour late, discarding the highest-hazard bar of every trade.

| | as shipped (leaky) | my retraction | **true** |
|---|---:|---:|---:|
| SHORT gain | +0.0660 (9/9) | −0.0296 (0/9) | **−0.0123 (2/9)** |
| LONG gain | +0.0919 (9/9) | +0.0009 (7/9) | **+0.0216 (8/9)** |

**Entry discipline is direction-dependent**: it inverts on SHORT and survives on LONG at 8/9 periods.
Two caveats keep it un-shipped — both LONG arms are NEGATIVE in absolute terms (a pullback makes a
losing proposition less bad), and the period count is on non-independent samples (72h hold at 4h
spacing ⇒ ~18 rows share each outcome). The prompt now states the corrected numbers and that **no
entry-method rule is in force**.

**The number has now been hand-computed three times and produced three answers** — +0.0919, +0.0009,
+0.0216 — each reported confidently. The defect is not any one calculation; it is that a load-bearing
number was computed in a throwaway script at all. **No further one-off simulation may justify a
production change.**

**The real hole, and it is the important part of this entry:
`.github/workflows/build-box-image.yml` had NO test step.** It checked out, built and pushed to
`:latest`; the 758-test suite only ever ran on a developer machine, by choice. `CLAUDE.md` documents
a `predeploy` hook, but that belongs to `wrangler deploy`, which this box does not use. **That is the
channel through which every broken prompt reached production this week.** A `test` job now gates
`build-and-push` via `needs:` — a red suite means no image.

Also swept from live prompt text: the reason string `aligned_bearish_stock_SHORT_measured_-0.11R`
(the number came from the retracted column; the gate stands for now on the anchor-independent fact
that its escape hatch fired 7 times in four years) and the earnings claim "43% of stops fill BEYOND
the stop" (same anchor). The earnings **gap rates** survive — they compare gap frequency near vs far
from earnings, which a few bars of window shift does not move.

Full remediation plan: `~/.claude/plans/jolly-crunching-crown.md`. 758/758 green.

## How to keep this doc current

When making a material change to architecture, prompt logic, ML pipeline, notification gating, or A/B configuration:

1. Update the relevant in-line section (Pre-Computed Flags, Notifications, A/B Infrastructure, etc.).
2. Add a dated entry to "Recent Architectural Decisions" at the top of that section. Include: what changed, where (file path), why (one paragraph with rationale + supporting data if relevant), and what was rolled back / superseded if applicable.
3. If the change adds new ml-training scripts, add their paths to the Files reference table.
4. If the change closes a known issue, remove it from "Known Remaining Issues".
5. Keep "Recent Architectural Decisions" to about the last month. When the log passes ~50 KB, move its oldest entries to the top of `docs/decisions-archive.md`. This file is loaded whole into every session, and a local model's window is ~100K tokens: at 368 KB it left a pi session two thousand tokens to answer in (2026-09-18).

The doc is auto-loaded into every Claude Code session, so it's the right place for knowledge that should persist between sessions. Treat it like a system-level changelog — future sessions read this to catch up quickly.
