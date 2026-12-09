// The model's `takerRatioRaw` must describe the 4h window of the bar being scored, the quantity
// training reads (taker-buy / (volume − taker-buy) of the bar's own 4h futures kline,
// scripts/fetchers/vision.ts). The cron used `takerlongshortRatio?period=4h&limit=1`, which in the
// first ~5 minutes after a close — when the decision is made — returned a partial window 81% of
// the time (docs/research/ml-v16-depth-taker.md). It now reads the closed 4h fapi kline.
import { describe, it, expect } from 'vitest';
import { lastClosed4hOpen, takerFromClosedKline, derivCacheFresh } from '../src/index';

const H = 3600_000;
const DAY = Date.UTC(2026, 11, 8);            // 2026-12-08 00:00 UTC, a 4h boundary

// fapi kline row: [openTime, open, high, low, close, volume, closeTime, quoteVol, trades,
//                  takerBuyBase, takerBuyQuote, ignore]
const kline = (open: number, vol: string, buy: string) =>
  [open, '100', '101', '99', '100.5', vol, open + 4 * H - 1, '0', 1000, buy, '0', '0'];

describe('lastClosed4hOpen', () => {
  it('is the window that just closed, from the first millisecond after the close', () => {
    expect(lastClosed4hOpen(DAY + 4 * H)).toBe(DAY);
    expect(lastClosed4hOpen(DAY + 4 * H + 30_000)).toBe(DAY);           // the decision tick
    expect(lastClosed4hOpen(DAY + 8 * H - 1)).toBe(DAY);                // constant for the whole bar
  });
  it('one millisecond before a close is still the previous window', () => {
    expect(lastClosed4hOpen(DAY + 4 * H - 1)).toBe(DAY - 4 * H);
  });
});

describe('takerFromClosedKline', () => {
  it('computes taker-buy / (volume − taker-buy) from the kline opening at the window', () => {
    const t = takerFromClosedKline([kline(DAY, '1000', '600')], DAY)!;
    expect(t.buyVol).toBe(600);
    expect(t.sellVol).toBe(400);
    expect(t.ratio).toBeCloseTo(1.5, 12);
  });
  it('ignores any other kline (the in-progress one must never be read)', () => {
    const rows = [kline(DAY - 4 * H, '1000', '100'), kline(DAY, '1000', '500'), kline(DAY + 4 * H, '10', '9')];
    expect(takerFromClosedKline(rows, DAY)!.ratio).toBeCloseTo(1, 12);
    expect(takerFromClosedKline([kline(DAY + 4 * H, '10', '9')], DAY)).toBeNull();
  });
  it('returns null for a failed fetch or an empty window, so the feature falls back to neutral 1.0', () => {
    expect(takerFromClosedKline(null, DAY)).toBeNull();
    expect(takerFromClosedKline({ code: -1121, msg: 'Invalid symbol.' }, DAY)).toBeNull();
    expect(takerFromClosedKline([], DAY)).toBeNull();
    expect(takerFromClosedKline([kline(DAY, '0', '0')], DAY)).toBeNull();
    expect(takerFromClosedKline([kline(DAY, '100', '100')], DAY)).toBeNull();   // no sells
  });
});

describe('derivCacheFresh', () => {
  const at = (ms: number) => ({ ts: ms, takerWindow: lastClosed4hOpen(ms) });

  it('a bundle fetched before the close is NOT served to the decision after it', () => {
    // fetched 03:58 (taker = the 20:00 window); the cron scores the 00:00 bar at 04:01
    expect(derivCacheFresh(at(DAY + 4 * H - 2 * 60_000), DAY + 4 * H + 60_000)).toBe(false);
  });
  it('a bundle fetched after the close is served for the usual 5 minutes', () => {
    const e = at(DAY + 4 * H + 30_000);
    expect(derivCacheFresh(e, DAY + 4 * H + 3 * 60_000)).toBe(true);
    expect(derivCacheFresh(e, DAY + 4 * H + 30_000 + 300_000)).toBe(false);
  });
  it('a bundle cached before this change (no takerWindow) is refetched', () => {
    expect(derivCacheFresh({ ts: DAY + 5 * H }, DAY + 5 * H + 60_000)).toBe(false);
    expect(derivCacheFresh(undefined, DAY)).toBe(false);
  });
});
