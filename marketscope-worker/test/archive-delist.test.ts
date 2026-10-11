// Two small guards added 2026-09-01.
//
// activeArchiveCrypto: Binance delists ICX + STORJ at 2026-09-03 03:00 UTC. The symbols stay in
// ARCHIVE_CRYPTO (training keeps them — first non-survivors in the dataset) and must leave the
// LIVE symbol pass exactly at that instant: before it the archive captures the final tape; after
// it a cron slot per minute per symbol would score a price that never updates.
//
// snapshotVerdict: the /health freshness read for oi_snapshots / depth_snapshots — the two series
// that had no health surface (2026-08-22f). Pinned so a missing table reads as unhealthy-with-null
// rather than as a quiet market.
import { describe, it, expect } from 'vitest';
import { activeArchiveCrypto, snapshotVerdict, SNAPSHOT_STALE_SEC } from '../src/index';

const DELIST = Date.UTC(2026, 8, 3, 3);

describe('activeArchiveCrypto', () => {
  it('keeps ICX and STORJ until the delist instant', () => {
    const list = activeArchiveCrypto(DELIST - 1);
    expect(list).toContain('ICXUSDT');
    expect(list).toContain('STORJUSDT');
  });

  it('drops exactly those two from the delist instant on', () => {
    const before = activeArchiveCrypto(DELIST - 1);
    const after = activeArchiveCrypto(DELIST);
    expect(after).not.toContain('ICXUSDT');
    expect(after).not.toContain('STORJUSDT');
    expect(before.length - after.length).toBe(2);
    expect(after).toContain('BTCUSDT');
    expect(before.filter(s => s !== 'ICXUSDT' && s !== 'STORJUSDT')).toEqual(after);
  });
});

describe('activeArchiveCrypto — dead pairs (2026-10-11)', () => {
  it('never serves MATIC or XMR after their archives froze (2024-09-10 / 2026-06-12)', () => {
    const now = activeArchiveCrypto(Date.UTC(2026, 9, 11));
    expect(now).not.toContain('MATICUSDT');
    expect(now).not.toContain('XMRUSDT');
    expect(activeArchiveCrypto(Date.UTC(2024, 0, 1))).toContain('MATICUSDT');
    expect(activeArchiveCrypto(Date.UTC(2026, 0, 1))).toContain('XMRUSDT');
  });
});

describe('snapshotVerdict', () => {
  const now = 1_800_000_000;
  it('is healthy inside the stale window and unhealthy past it', () => {
    expect(snapshotVerdict(now - 20 * 60, now)).toEqual({ latest: now - 20 * 60, ageSec: 20 * 60, healthy: true });
    expect(snapshotVerdict(now - SNAPSHOT_STALE_SEC, now).healthy).toBe(true);
    expect(snapshotVerdict(now - SNAPSHOT_STALE_SEC - 1, now).healthy).toBe(false);
  });
  it('reports a missing table as unhealthy with latest null, never as a quiet market', () => {
    expect(snapshotVerdict(null, now)).toEqual({ latest: null, ageSec: null, healthy: false });
    expect(snapshotVerdict(NaN, now)).toEqual({ latest: null, ageSec: null, healthy: false });
  });
  it('clamps a clock skew (row newer than now) to age 0', () => {
    expect(snapshotVerdict(now + 30, now).ageSec).toBe(0);
  });
});
