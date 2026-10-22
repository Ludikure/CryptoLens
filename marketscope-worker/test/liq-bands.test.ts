import { describe, it, expect } from 'vitest';
import { bucketLiquidations, type LiqPoint } from '../src/index';

const pt = (price: number, notional: number, side = 'long'): LiqPoint => ({ price, notional, side });

describe('bucketLiquidations — the observed heat map', () => {
  it('buckets on a 0.25%-of-median grid and keeps the sides apart', () => {
    const b = bucketLiquidations([pt(100, 1000), pt(100, 500), pt(105, 2000, 'short')]);
    expect(b.length).toBe(2);                                   // 5% apart ⇒ different buckets
    const hot = b[0];                                           // hottest first
    expect(hot.usd).toBe(2000);
    expect(hot.short).toBe(2000);
    expect(hot.long).toBe(0);
    const at100 = b.find(x => x.low <= 100 && x.high > 100)!;
    expect(at100.long).toBe(1500);                              // same price ⇒ same bucket, summed
    expect(at100.high - at100.low).toBeCloseTo(100 * 0.0025, 9);
  });

  it('is sorted hottest first and capped', () => {
    const rows = Array.from({ length: 300 }, (_, i) => pt(100 + i, (i % 7) + 1));
    const b = bucketLiquidations(rows, 0.0025, 60);
    expect(b.length).toBe(60);
    for (let i = 1; i < b.length; i++) expect(b[i - 1].usd).toBeGreaterThanOrEqual(b[i].usd);
  });

  it('survives an empty feed and junk rows without inventing bands', () => {
    expect(bucketLiquidations([])).toEqual([]);
    expect(bucketLiquidations([pt(0, 10), pt(NaN, 10), pt(100, NaN)])).toEqual([]);
  });

  it('a single fat-finger print far from the tape does not rescale every bucket', () => {
    const tape = Array.from({ length: 50 }, (_, i) => pt(100 + i * 0.01, 100));
    const width = (rows: LiqPoint[]) => bucketLiquidations(rows)[0].high - bucketLiquidations(rows)[0].low;
    expect(width([...tape, pt(100000, 5)])).toBeCloseTo(width(tape), 6);   // median, not max
  });
});
