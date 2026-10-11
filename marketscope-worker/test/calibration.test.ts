// Live calibration refit (2026-08-21): PAV fit over the forward-graded ml_calibration
// buckets + piecewise-linear application. Regression context: the Aug 2026 live curve was
// compressed (predicted 25→77 realizing 41→69) with one small inversion; the fit must
// pool the inversion, interpolate honestly, and refuse to fit thin data.
import { describe, it, expect } from 'vitest';
import { fitCalibrationCurve, applyCalibration, CAL_MIN_BUCKET_N, CAL_MIN_TOTAL_N, type CalBucket } from '../src/calibration';

// The live curve observed 2026-08-21 (mixed-market /ml-calibration, rates as 0-1).
const LIVE_AUG_2026: CalBucket[] = [
  { predMean: 0.2496, realized: 0.4120, n: 1170 },
  { predMean: 0.3939, realized: 0.5973, n: 3588 },
  { predMean: 0.5495, realized: 0.5870, n: 1644 },   // inversion vs previous — PAV must pool
  { predMean: 0.6406, realized: 0.6197, n: 823 },    // still below the 30-50 bucket
  { predMean: 0.7716, realized: 0.6859, n: 382 },
];

describe('fitCalibrationCurve', () => {
  it('produces a monotone nondecreasing curve, pooling the live inversion', () => {
    const curve = fitCalibrationCurve(LIVE_AUG_2026)!;
    expect(curve).not.toBeNull();
    for (let i = 1; i < curve.length; i++) {
      expect(curve[i].y).toBeGreaterThanOrEqual(curve[i - 1].y);
      expect(curve[i].x).toBeGreaterThan(curve[i - 1].x);
    }
    // The 39/55/64 buckets (59.7 / 58.7 / 62.0) violate monotonicity pairwise; the pooled
    // block's value must sit between the extremes and preserve total mass.
    const totalN = curve.reduce((s, p) => s + p.n, 0);
    expect(totalN).toBe(LIVE_AUG_2026.reduce((s, b) => s + b.n, 0));
  });

  it('drops buckets below CAL_MIN_BUCKET_N before fitting', () => {
    const clean = fitCalibrationCurve(LIVE_AUG_2026)!;
    const withNoise: CalBucket[] = [...LIVE_AUG_2026, { predMean: 0.9, realized: 0.1, n: CAL_MIN_BUCKET_N - 1 }];
    const curve = fitCalibrationCurve(withNoise)!;
    // Pinned EXACTLY, not "> 0.6": PAV would pool an unfiltered thin bucket into the top block and
    // return 0.6304 instead of 0.6859 — a loose bound passes both ways, making this a non-test of
    // the filter it names. The top y is load-bearing (it is the curve's ceiling, which the
    // unreachable-gate guard alarms on), so it gets an equality assertion.
    expect(curve).toEqual(clean);
    expect(applyCalibration(curve, 0.9)).toBeCloseTo(clean[clean.length - 1].y, 10);
    expect(curve[curve.length - 1].n).toBe(382);   // top block is the real 70-85 bucket, unpolluted
  });

  it('returns null on insufficient total samples (fallback to raw)', () => {
    const thin: CalBucket[] = [
      { predMean: 0.3, realized: 0.5, n: 100 },
      { predMean: 0.6, realized: 0.6, n: 100 },
    ];
    expect(100 + 100).toBeLessThan(CAL_MIN_TOTAL_N);
    expect(fitCalibrationCurve(thin)).toBeNull();
  });

  it('returns null with fewer than 2 usable buckets', () => {
    expect(fitCalibrationCurve([{ predMean: 0.5, realized: 0.6, n: 10_000 }])).toBeNull();
    expect(fitCalibrationCurve([])).toBeNull();
  });
});

describe('applyCalibration', () => {
  const curve = fitCalibrationCurve(LIVE_AUG_2026)!;

  it('lifts the BTC Aug-2026 case toward the live realized rate', () => {
    // With these COARSE 5 buckets, PAV pools the inverted 39/55 buckets into a centroid at
    // x=0.443, so raw 0.391 interpolates to ~0.545 — above the 35/65 blend's 0.529 but
    // conservative. Production fits 5pp fine buckets, where a raw 0.39 sits essentially on
    // its own bucket's centroid (~0.59 realized) instead of interpolating across a gap.
    const v = applyCalibration(curve, 0.391);
    expect(v).toBeGreaterThan(0.53);
    expect(v).toBeLessThan(0.60);
    // Fine-bucket shape (flat ~59-60% across 30-50, as the live coarse bucket implies):
    const fine = fitCalibrationCurve([
      { predMean: 0.275, realized: 0.44, n: 400 },
      { predMean: 0.325, realized: 0.55, n: 800 },
      { predMean: 0.375, realized: 0.59, n: 1200 },
      { predMean: 0.425, realized: 0.60, n: 1100 },
      { predMean: 0.475, realized: 0.60, n: 700 },
    ])!;
    expect(applyCalibration(fine, 0.391)).toBeGreaterThan(0.58);
  });

  it('clamps below the fitted range to the bottom realized rate', () => {
    expect(applyCalibration(curve, 0.05)).toBeCloseTo(curve[0].y, 10);
  });

  it('clamps above the fitted range to the top realized rate (no extrapolated confidence)', () => {
    const top = curve[curve.length - 1].y;
    expect(applyCalibration(curve, 0.85)).toBeCloseTo(top, 10);
    // The honest ceiling: the live top bucket realizes ~69%, so nothing maps above it.
    expect(top).toBeLessThan(0.70);
  });

  it('interpolates linearly between fitted points', () => {
    const simple = [
      { x: 0.2, y: 0.4, n: 500 },
      { x: 0.6, y: 0.6, n: 500 },
    ];
    expect(applyCalibration(simple, 0.4)).toBeCloseTo(0.5, 10);
    expect(applyCalibration(simple, 0.3)).toBeCloseTo(0.45, 10);
  });

  it('is monotone in raw across the whole domain', () => {
    let prev = -1;
    for (let raw = 0; raw <= 1.0001; raw += 0.01) {
      const v = applyCalibration(curve, raw);
      expect(v).toBeGreaterThanOrEqual(prev);
      prev = v;
    }
  });

  it('returns raw unchanged on an empty curve', () => {
    expect(applyCalibration([], 0.42)).toBe(0.42);
  });
});

// 2026-10-11 grader fix: the forward-grading rule and the staleness rule, pinned as behaviour.
import { gradeExcursion, calDataIsStale, CAL_GRADE_BARS, CAL_STALE_DAYS } from '../src/calibration';

describe('gradeExcursion', () => {
  const H = 4 * 3600_000; const t0 = 1_760_000_000_000;
  const bar = (i: number, high: number, low: number) => ({ time: t0 + i * H, high, low });

  it('needs the first CAL_GRADE_BARS bars after the log instant, then grades the max excursion', () => {
    const bars = [bar(-1, 999, 1), ...Array.from({ length: CAL_GRADE_BARS }, (_, i) => bar(i + 1, 101 + i, 99))];
    expect(gradeExcursion(bars.slice(0, CAL_GRADE_BARS), t0, 100, 2)).toBeNull();   // one bar short
    const g = gradeExcursion(bars, t0, 100, 2)!;
    expect(g.favR).toBeCloseTo(CAL_GRADE_BARS / 2, 10);   // high of the last bar = 100 + 6 → 3 ATR
    expect(g.goodR).toBe(1);
  });

  it('neutral rows take the max of both sides, ignore bars beyond the window, and key goodR on 1.5 ATR', () => {
    const bars = [bar(-1, 100, 100), ...Array.from({ length: CAL_GRADE_BARS }, (_, i) => bar(i + 1, 100.5, 97)), bar(CAL_GRADE_BARS + 1, 150, 50)];
    const g = gradeExcursion(bars, t0, 100, 2)!;
    expect(g.favR).toBeCloseTo(1.5, 10);
    expect(g.goodR).toBe(1);
    expect(gradeExcursion(bars, t0, 100, 4)!.goodR).toBe(0);
    expect(gradeExcursion([...bars].reverse(), t0, 100, 2)!.favR).toBeCloseTo(1.5, 10);   // order-independent
  });

  it('refuses a non-positive ATR or entry', () => {
    expect(gradeExcursion([bar(-1, 1, 1), bar(1, 1, 1)], t0, 1, 0)).toBeNull();
    expect(gradeExcursion([bar(-1, 1, 1), bar(1, 1, 1)], t0, 0, 1)).toBeNull();
  });

  it('refuses a series that starts after the log (the 2026-10-11 backlog defect), unless told the series begins at the log', () => {
    const later = Array.from({ length: CAL_GRADE_BARS }, (_, i) => bar(i + 100, 200, 150));   // weeks later
    expect(gradeExcursion(later, t0, 100, 2)).toBeNull();
    expect(gradeExcursion(later, t0, 100, 2, CAL_GRADE_BARS, 1.5, 'neutral', false)!.favR).toBeCloseTo(50, 10);
  });

  it('is direction-aware like the training label: bearish → down move, bullish → up move', () => {
    const bars = [bar(-1, 100, 100), ...Array.from({ length: CAL_GRADE_BARS }, (_, i) => bar(i + 1, 104, 99))];   // up 4, down 1
    expect(gradeExcursion(bars, t0, 100, 2, CAL_GRADE_BARS, 1.5, 'aligned_bullish')).toEqual({ favR: 2, goodR: 1 });
    expect(gradeExcursion(bars, t0, 100, 2, CAL_GRADE_BARS, 1.5, 'aligned_bearish')).toEqual({ favR: 0.5, goodR: 0 });
    expect(gradeExcursion(bars, t0, 100, 2, CAL_GRADE_BARS, 1.5, 'conflict')!.favR).toBe(2);
    expect(gradeExcursion(bars, t0, 100, 2)!.favR).toBe(2);
  });
});

describe('calDataIsStale', () => {
  const now = 1_760_000_000_000;
  it('is stale with no graded rows, or rows older than CAL_STALE_DAYS', () => {
    expect(calDataIsStale(null, now)).toBe(true);
    expect(calDataIsStale(now - CAL_STALE_DAYS * 86400_000 - 1, now)).toBe(true);
    expect(calDataIsStale(now - CAL_STALE_DAYS * 86400_000, now)).toBe(false);
    expect(calDataIsStale(now - 3600_000, now)).toBe(false);
  });
});

// 2026-10-11: the notify gate as coverage (docs/research/notify-gate-coverage.md).
import { notifyGate, coverageCut } from '../src/calibration';

describe('notifyGate', () => {
  it('uses the raw coverage cut when one exists, else the calibrated level', () => {
    expect(notifyGate(0.62, 0.90, 0.60, 0.65)).toEqual({ passes: true, mode: 'coverage', threshold: 0.60 });
    expect(notifyGate(0.58, 0.90, 0.60, 0.65)).toEqual({ passes: false, mode: 'coverage', threshold: 0.60 });
    expect(notifyGate(0.35, 0.66, null, 0.65)).toEqual({ passes: true, mode: 'level', threshold: 0.65 });
    expect(notifyGate(0.35, 0.64, null, 0.65).passes).toBe(false);
    expect(notifyGate(0.35, 0.66, NaN, 0.65).mode).toBe('level');
  });

  // Criterion 2 of the pre-declaration. Two drifts the live system actually showed:
  //  (a) the prediction histogram shifts (centre 0.35 → 0.55): the coverage cut still passes ~10%;
  //  (b) the BASE RATE shifts while predictions do not (what happened Aug-Oct 2026: realized rose
  //      from 50% to 65-70% at the same raw scores): the calibrated-65 level swings from passing
  //      almost nothing to passing most bars, while the coverage cut is untouched by definition.
  function distribution(centre: number, shift = 0, n = 400): CalBucket[] {
    const out: CalBucket[] = [];
    for (let i = 1; i <= 19; i++) {
      const x = i / 20;
      const w = Math.exp(-((x - centre) ** 2) / (2 * 0.14 ** 2));
      out.push({ predMean: x, realized: Math.min(0.95, Math.max(0.02, x * 1.1 + shift)), n: Math.round(n * w) + 1 });
    }
    return out;
  }
  const passFraction = (b: CalBucket[], pass: (x: number) => boolean) =>
    b.filter(x => pass(x.predMean)).reduce((s, x) => s + x.n, 0) / b.reduce((s, x) => s + x.n, 0);

  it('(a) passes ~10% of live bars wherever the prediction histogram sits', () => {
    for (const centre of [0.35, 0.45, 0.55]) {
      const b = distribution(centre);
      const cut = coverageCut(b, 0.90)!;
      expect(cut).not.toBeNull();
      const f = passFraction(b, x => x >= cut);
      expect(f).toBeGreaterThan(0.07);
      expect(f).toBeLessThan(0.13);
    }
  });

  it('(b) a base-rate shift moves the level gate by >20pp and the coverage gate by <1pp', () => {
    const cov: number[] = [], lvl: number[] = [];
    for (const shift of [-0.10, 0, 0.25]) {
      const b = distribution(0.40, shift);
      const cut = coverageCut(b, 0.90)!;
      cov.push(passFraction(b, x => x >= cut));
      const curve = fitCalibrationCurve(b)!;
      lvl.push(passFraction(b, x => applyCalibration(curve, x) >= 0.65));
    }
    expect(Math.max(...cov) - Math.min(...cov)).toBeLessThan(0.01);
    expect(Math.max(...lvl) - Math.min(...lvl)).toBeGreaterThan(0.20);
  });
});
