import { describe, it, expect } from 'vitest';
import { readFileSync } from 'fs';
import { bounceLowState, bounceLowSplit, BOUNCE_LOW_DEF, type Bar4h } from '../src/paper/bounce-low';

const H4 = BOUNCE_LOW_DEF.barMs;
const T0 = Date.UTC(2026, 0, 1);

/** Flat bars at `level` with a 1.0 range, so ATR = 1 exactly; then overrides. */
function series(n: number, level = 100): Bar4h[] {
  return Array.from({ length: n }, (_, i) => ({ time: T0 + i * H4, high: level + 0.5, low: level - 0.5, close: level }));
}

describe('bounceLowState — the frozen research definition', () => {
  it('needs 540 contiguous bars', () => {
    expect(bounceLowState(series(539))).toBeNull();
    expect(bounceLowState(series(540))).not.toBeNull();
    const early = series(600); for (let i = 50; i < early.length; i++) early[i] = { ...early[i], time: early[i].time + H4 };
    expect(bounceLowState(early)).not.toBeNull();                           // a hole BEFORE the 540-bar window is fine
    const g = series(600); for (let i = 300; i < g.length; i++) g[i] = { ...g[i], time: g[i].time + H4 };
    expect(bounceLowState(g)).toBeNull();                                   // a missing bar is
  });

  it('in state: a fresh low 3 days ago and a close 2.5 ATR above it', () => {
    const s = series(600);
    s[600 - 1 - 18] = { ...s[600 - 1 - 18], low: 97 };                       // 18 bars = 3 days ago
    s[599] = { ...s[599], close: 99.5 };                                     // 2.5 above the low
    const t = bounceLowState(s)!;
    expect(t.daysSinceLow).toBe(3);
    expect(t.low90).toBe(97);
    expect(t.inState).toBe(true);
    expect(t.barTime).toBe(s[599].time);
  });

  it('not in state: the low is older than 7 days, or the bounce is under 2 ATR', () => {
    const old = series(600); old[600 - 1 - 48] = { ...old[600 - 1 - 48], low: 97 }; old[599] = { ...old[599], close: 99.5 };
    expect(bounceLowState(old)!.daysSinceLow).toBe(8);
    expect(bounceLowState(old)!.inState).toBe(false);
    const small = series(600); small[590] = { ...small[590], low: 98.6 };
    expect(bounceLowState(small)!.inState).toBe(false);
  });

  it('a tied low counts from its LAST print', () => {
    const s = series(600); s[100] = { ...s[100], low: 97 }; s[590] = { ...s[590], low: 97 };
    expect(bounceLowState(s)!.daysSinceLow).toBe(9 / 6);
  });

  it('reproduces ml-training/bounce_low_short.py exactly (BTC 2022, SOL 2024)', () => {
    const fx = JSON.parse(readFileSync(new URL('./fixtures/bounce-low-parity.json', import.meta.url), 'utf8'));
    let checked = 0, inState = 0;
    for (const sym of Object.keys(fx)) {
      const bars: Bar4h[] = fx[sym].bars.map((b: number[]) => ({ time: b[0], high: b[1], low: b[2], close: b[3] }));
      for (const [j, days, bounce] of fx[sym].expected as number[][]) {
        const t = bounceLowState(bars.slice(0, j + 1))!;
        expect(t.daysSinceLow).toBeCloseTo(days, 12);
        expect(Math.abs(t.bounceAtr - bounce)).toBeLessThan(1e-9);
        expect(t.inState).toBe(days <= 7 && bounce >= 2);
        checked++; if (t.inState) inState++;
      }
    }
    expect(checked).toBe(1160);
    expect(inState).toBe(113);
  });
});

describe('bounceLowSplit', () => {
  it('splits tagged rows and counts untagged ones separately', () => {
    const tag = (inState: boolean) => ({ bounceLow90: { id: BOUNCE_LOW_DEF.id, inState, daysSinceLow: 1, bounceAtr: 3, low90: 1, atr: 1, barTime: 0 } });
    const s = bounceLowSplit([
      { realizedR: -1.1, pnlUsd: -100, openedAt: 5, entryTags: tag(true) },
      { realizedR: 4.9, pnlUsd: 500, openedAt: 3, entryTags: tag(false) },
      { realizedR: -1.2, pnlUsd: -120, openedAt: 4, entryTags: tag(false) },
      { realizedR: 2.0, pnlUsd: 200, openedAt: 1 },
    ]);
    expect(s.untagged).toBe(1);
    expect(s.since).toBe(3);
    expect(s.inState.n).toBe(1);
    expect(s.inState.meanR).toBeCloseTo(-1.1);
    expect(s.notInState.n).toBe(2);
    expect(s.notInState.sumR).toBeCloseTo(3.7);
    expect(s.notInState.wins).toBe(1);
  });
});
