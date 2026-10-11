// Live ML calibration refit (2026-08-21) — the honest replacement for the 35/65 bucket blend.
//
// The model JSONs ship a STATIC isotonic calibration fit at training time. It drifts: by
// Aug 2026 the live forward-graded curve (ml_calibration D1) was compressed to ~41→69%
// while predictions spanned 25→77% — the 30-50% bucket was realizing ~60%. The interim
// 35/65 blend (2026-07-02 → 2026-08-14) corrected per coarse bucket but kept 35% of the
// stale raw scale, so a raw 39% still gated as ~52% when the live truth was ~60%.
//
// This module fits a fresh monotone mapping raw → realized on the live forward data:
// weighted PAV (pool-adjacent-violators) over fine (5pp) prediction buckets, applied via
// piecewise-linear interpolation. Self-updating — refit from D1 on every use, so regime
// shifts are absorbed without retraining. Pure math here; the D1 bucket query lives in
// index.ts (fetchLiveCalBuckets).
//
// Honesty note: the mapping CLAMPS at the top bucket's realized rate. If the live curve's
// best bucket only realizes ~69%, no raw score maps above ~69% — a threshold set at 70
// then never passes. That is the honest read, not a bug; the threshold is the dial.

/** One fine prediction bucket from ml_calibration D1. Rates are 0-1. */
export interface CalBucket { predMean: number; realized: number; n: number }

/** A fitted curve point: raw prediction x maps to realized rate y (both 0-1). */
export interface CalPoint { x: number; y: number; n: number }

/** Buckets thinner than this are noise — dropped before the fit. */
export const CAL_MIN_BUCKET_N = 40;
/** Below this many total graded samples the live curve isn't trustworthy — fit returns null
 *  and callers fall back to the raw (embedded-calibration) probability. */
export const CAL_MIN_TOTAL_N = 300;

/**
 * Weighted PAV isotonic fit: enforce realized nondecreasing in predicted by pooling
 * adjacent violating buckets (n-weighted means). Returns null when the data is too thin
 * (< 2 usable buckets or < CAL_MIN_TOTAL_N samples) — callers then serve raw unchanged.
 */
export function fitCalibrationCurve(buckets: CalBucket[]): CalPoint[] | null {
  const pts = buckets
    .filter(b => b.n >= CAL_MIN_BUCKET_N && Number.isFinite(b.predMean) && Number.isFinite(b.realized))
    .sort((a, b) => a.predMean - b.predMean);
  const total = pts.reduce((s, b) => s + b.n, 0);
  if (pts.length < 2 || total < CAL_MIN_TOTAL_N) return null;
  // Stack-based PAV on (sum-x, sum-y, n) blocks; a block's value is its weighted mean.
  const stack: Array<{ sx: number; sy: number; n: number }> = [];
  for (const p of pts) {
    stack.push({ sx: p.predMean * p.n, sy: p.realized * p.n, n: p.n });
    while (stack.length >= 2) {
      const b = stack[stack.length - 1], a = stack[stack.length - 2];
      if (a.sy / a.n <= b.sy / b.n) break;          // monotone — done pooling
      stack.pop(); stack.pop();
      stack.push({ sx: a.sx + b.sx, sy: a.sy + b.sy, n: a.n + b.n });
    }
  }
  return stack.map(b => ({ x: b.sx / b.n, y: b.sy / b.n, n: b.n }));
}

/**
 * Map a raw (embedded-calibration) probability through the fitted live curve.
 * Piecewise-linear between fitted points; clamped to the end points outside the fitted
 * range — extrapolating beyond observed data would claim precision the data doesn't have.
 */
export function applyCalibration(curve: CalPoint[], raw: number): number {
  if (!curve.length) return raw;
  if (raw <= curve[0].x) return curve[0].y;
  const last = curve[curve.length - 1];
  if (raw >= last.x) return last.y;
  for (let i = 1; i < curve.length; i++) {
    if (raw <= curve[i].x) {
      const a = curve[i - 1], b = curve[i];
      const t = (raw - a.x) / (b.x - a.x);
      return a.y + t * (b.y - a.y);
    }
  }
  return last.y;   // unreachable, but keeps the function total
}


/**
 * The raw-scale cut that rejects the weakest `coverage` fraction of the LIVE prediction distribution.
 *
 * WHY THIS EXISTS. The envelope's hard floor was a fixed LEVEL on a MOVING scale. `applyCalibration`
 * refits from live forward outcomes on every use — correctly — but a cutoff expressed as
 * "calibrated < 50" drifts in meaning as the curve moves under it. Measured 2026-08-21: the floor
 * was built to reject ~45% of bars and had come to reject 8.0%, because calibrated 50 now
 * corresponds to raw 30.3%. That is a ~5x loosening nobody decided.
 *
 * A coverage cut cannot drift that way: it is re-derived from the distribution each time, so the
 * SELECTIVITY is the invariant rather than the number.
 *
 * The buckets carry `predMean` and `n`, which is a histogram of live predictions — enough to invert
 * the CDF without a second query. Interpolates within the bucket that straddles the target so the
 * cut is not quantised to bucket edges.
 *
 * Returns null when there is too little data to invert a distribution; the caller must then fall
 * back to the level-based gate rather than blocking everything or nothing.
 */
export function coverageCut(buckets: CalBucket[], coverage: number, minN = 500): number | null {
  if (!(coverage > 0 && coverage < 1)) return null;
  const pts = buckets.filter(b => Number.isFinite(b.predMean) && b.n > 0)
                     .sort((a, b) => a.predMean - b.predMean);
  const total = pts.reduce((s, b) => s + b.n, 0);
  if (total < minN || pts.length < 3) return null;

  const target = total * coverage;
  let cum = 0;
  for (let i = 0; i < pts.length; i++) {
    const next = cum + pts[i].n;
    if (next >= target) {
      // Linear interpolation across the straddling bucket, using its neighbours to size the step.
      const lo = i > 0 ? (pts[i - 1].predMean + pts[i].predMean) / 2 : pts[i].predMean;
      const hi = i < pts.length - 1 ? (pts[i].predMean + pts[i + 1].predMean) / 2 : pts[i].predMean;
      const within = pts[i].n > 0 ? (target - cum) / pts[i].n : 0;
      return lo + (hi - lo) * Math.min(1, Math.max(0, within));
    }
    cum = next;
  }
  return pts[pts.length - 1].predMean;
}


// ── Forward grading + staleness (2026-10-11) ─────────────────────────────────────────────
// Added when the grader was found starved (see index.ts, the ml_calibration due-load block).

/** Bars graded after each log: the training label's forward window (6 × 4H = 24h on crypto,
 *  ~5 sessions on stocks — the two markets' bars differ 5× in hours, 2026-08-26). */
export const CAL_GRADE_BARS = 6;

/**
 * Grade one logged prediction: the direction-agnostic max excursion (in ATR) over the first
 * `bars` COMPLETED 4H bars after `loggedAt`. null until all `bars` exist — the row is retried on a
 * later cron. Shared by the cron grader and `scripts/backfill-calibration.mjs`, so the backfilled
 * history and the live rows carry the same definition. The previous rule was a 24h CLOCK window,
 * which never contained a stock bar for a Friday-to-Sunday log, so those rows never graded.
 */
export function gradeExcursion(
  candles: ReadonlyArray<{ time: number; high: number; low: number }>,
  loggedAt: number, entry: number, atr: number,
  bars = CAL_GRADE_BARS, goodRAtr = 1.5,
  alignment = 'neutral', requireCoverage = true,
): { favR: number; goodR: 0 | 1 } | null {
  if (!(atr > 0) || !(entry > 0)) return null;
  // Coverage: a series that STARTS after the log does not contain the window. Without this check
  // the first 6 bars of a 43-day in-memory series graded rows logged weeks earlier against bars
  // weeks later (26 ATR "excursions" on 2026-10-11, ~1,700 August rows). The archive path, whose
  // query begins at the log by construction, passes requireCoverage = false.
  if (requireCoverage && !candles.some(c => c.time <= loggedAt)) return null;
  const after = candles.filter(c => c.time > loggedAt).sort((a, b) => a.time - b.time).slice(0, bars);
  if (after.length < bars) return null;
  let hi = -Infinity, lo = Infinity;
  for (const c of after) { if (c.high > hi) hi = c.high; if (c.low < lo) lo = c.low; }
  const up = hi - entry, down = entry - lo;
  // The training label (runBacktest computeFwdMaxFavRDirectional, BacktestEngine.swift:1022-1026)
  // is DIRECTION-AWARE: bearish-aligned bars score the down move, bullish-aligned the up move, and
  // only neutral / conflict bars the max of both. The live grader scored max-of-both for every row
  // until 2026-10-11, which inflated the live realized rate by ~12pp on the aligned half.
  const fav = alignment.includes('bearish') ? down : alignment.includes('bullish') ? up : Math.max(up, down);
  const favR = fav / atr;
  return { favR, goodR: favR >= goodRAtr ? 1 : 0 };
}

/** Graded data older than this is not a LIVE curve. The grader starved on 2026-08-10 and for two
 *  months every gate applied a fit to Jul-Aug rows; on 2026-10-10 that fit's ceiling fell under
 *  the notify threshold and no crypto symbol could page. Stale data → serve raw, loudly. */
export const CAL_STALE_DAYS = 7;
export function calDataIsStale(newestGradedLoggedAt: number | null, now: number, staleDays = CAL_STALE_DAYS): boolean {
  return newestGradedLoggedAt == null || now - newestGradedLoggedAt > staleDays * 86400_000;
}


// ── Notify gate (2026-10-11, docs/research/notify-gate-coverage.md) ─────────────────────
/** The proactive-push gate decision. `cutRaw` is the live coverage cut on the RAW scale (the
 *  strongest NOTIFY_COVERAGE of live bars); when the live data cannot give one (thin, stale) the
 *  gate falls back to the calibrated LEVEL — exactly the pre-2026-10-11 behaviour, never shut. */
export interface NotifyGate { passes: boolean; mode: 'coverage' | 'level'; threshold: number }
export function notifyGate(raw: number, calibrated: number, cutRaw: number | null, level: number): NotifyGate {
  if (cutRaw != null && Number.isFinite(cutRaw)) return { passes: raw >= cutRaw, mode: 'coverage', threshold: cutRaw };
  return { passes: calibrated >= level, mode: 'level', threshold: level };
}
