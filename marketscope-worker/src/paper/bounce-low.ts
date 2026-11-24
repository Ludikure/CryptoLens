// Forward tag for the paper trader: was this short entered after a bounce off a fresh 90-day low?
//
// docs/research/bounce-low-short.md (pre-declared fd6558a) tested exactly this on 2020-2025 and
// found such shorts lost −0.22R vs −0.00R for other shorts on all 24 coins — and the 2026 H1
// holdout did not confirm (+0.14R, 21 weeks), so the verdict is INCONCLUSIVE and nothing gates on
// it. This tag only RECORDS the state at entry so the paper record can answer it forward. It must
// never influence an entry.
//
// The definition is frozen and mirrors ml-training/bounce_low_short.py bar for bar (pinned by
// test/paper-bounce-low.test.ts against that script's own output):
//   - 4H bars on the UTC grid, completed bars only, the LAST one being the signal bar;
//   - the trailing 90-day low = min LOW over the last 540 contiguous 4H bars, this bar included;
//   - days since the low = bars since the LAST bar that printed it / 6;
//   - ATR = mean of the last 14 true ranges (simple rolling mean, LV.atr_series), floor 0.3% of close;
//   - in state: days since the low ≤ 7 AND (close − low) ≥ 2 × ATR.

export const BOUNCE_LOW_DEF = {
  id: 'bounce-low-90d-7d-2atr-2026-11-23',
  windowBars: 540,
  maxDays: 7,
  minBounceAtr: 2,
  atrPeriod: 14,
  barMs: 14_400_000,
} as const;

export interface Bar4h { time: number; high: number; low: number; close: number }   // time = bar OPEN, ms

export interface BounceLowTag {
  id: string;
  inState: boolean;
  daysSinceLow: number;
  bounceAtr: number;
  low90: number;
  atr: number;
  barTime: number;          // open time of the signal bar the state was read at
}

/** The state at the LAST bar of `bars`, or null when there are not 540 contiguous bars. */
export function bounceLowState(bars: Bar4h[]): BounceLowTag | null {
  const { windowBars: W, atrPeriod: P, barMs } = BOUNCE_LOW_DEF;
  const n = bars.length;
  if (n < W) return null;
  for (let i = n - W + 1; i < n; i++) if (bars[i].time - bars[i - 1].time !== barMs) return null;

  // ATR exactly as LV.atr_series: TR uses the previous row's close; rolling mean over 14.
  let trSum = 0;
  for (let i = n - P; i < n; i++) {
    const b = bars[i], pc = i > 0 ? bars[i - 1].close : b.close;
    trSum += Math.max(b.high - b.low, Math.abs(b.high - pc), Math.abs(b.low - pc));
  }
  const last = bars[n - 1];
  let atr = trSum / P;
  if (!(atr > 0)) atr = last.close * 0.003;

  let low = Infinity, k = -1;
  for (let i = n - W; i < n; i++) if (bars[i].low <= low) { low = bars[i].low; k = i; }   // <= keeps the LAST
  const daysSinceLow = (n - 1 - k) / 6;
  const bounceAtr = (last.close - low) / atr;
  return {
    id: BOUNCE_LOW_DEF.id,
    inState: daysSinceLow <= BOUNCE_LOW_DEF.maxDays && bounceAtr >= BOUNCE_LOW_DEF.minBounceAtr,
    daysSinceLow, bounceAtr, low90: low, atr, barTime: last.time,
  };
}

interface Closed { realizedR?: number; pnlUsd?: number; openedAt: number; entryTags?: { bounceLow90?: BounceLowTag | null } }

/** The forward record split by the tag. Untagged rows (opened before the tag shipped) are counted, never mixed in. */
export function bounceLowSplit(closed: Closed[]) {
  const agg = (xs: Closed[]) => {
    const rs = xs.map(p => p.realizedR ?? 0);
    return {
      n: xs.length,
      meanR: rs.length ? rs.reduce((a, b) => a + b, 0) / rs.length : null,
      sumR: rs.reduce((a, b) => a + b, 0),
      pnlUsd: xs.reduce((a, p) => a + (p.pnlUsd ?? 0), 0),
      wins: rs.filter(r => r > 0).length,
    };
  };
  const tagged = closed.filter(p => p.entryTags?.bounceLow90);
  return {
    definition: BOUNCE_LOW_DEF.id,
    note: 'Forward test only. 2020-2025 said these shorts lose ~0.2R; the 2026 H1 holdout did not confirm. Nothing gates on it.',
    since: tagged.length ? Math.min(...tagged.map(p => p.openedAt)) : null,
    inState: agg(tagged.filter(p => p.entryTags!.bounceLow90!.inState)),
    notInState: agg(tagged.filter(p => !p.entryTags!.bounceLow90!.inState)),
    untagged: closed.length - tagged.length,
  };
}
