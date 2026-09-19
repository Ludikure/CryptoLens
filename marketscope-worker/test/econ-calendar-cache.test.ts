// The economic calendar is fetched through ONE cached copy (2026-09-19). FairEconomy rate-limits
// by IP (429, retry-after ~255s from the box), and an uncached call per cron tick + per analysis
// meant most calls got 429 and returned [] — silently switching the macro guard off.
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { fetchEconomicEvents, resetEconomicCalendarCache } from '../src/enrichment';

const NOW = Date.parse('2026-09-16T17:00:00Z');   // FOMC day, 13:00 ET
const FEED = [
  { title: 'FOMC Statement', country: 'USD', impact: 'High', date: '2026-09-16T14:00:00-04:00' },
  { title: 'CPI m/m', country: 'USD', impact: 'High', date: '2026-09-17T08:30:00-04:00' },
];
const ok = () => new Response(JSON.stringify(FEED), { status: 200 });
const limited = (retryAfter = '255') => new Response('Rate Limited', { status: 429, headers: { 'retry-after': retryAfter } });

describe('economic calendar cache', () => {
  let calls = 0;
  const stub = (...responses: Array<() => Response>) => {
    calls = 0;
    vi.stubGlobal('fetch', vi.fn(async () => { const r = responses[Math.min(calls, responses.length - 1)]; calls++; return r(); }));
  };
  beforeEach(() => { resetEconomicCalendarCache(); vi.spyOn(console, 'warn').mockImplementation(() => {}); });
  afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

  it('fetches once, then serves the cached copy inside the TTL', async () => {
    stub(ok);
    const a = await fetchEconomicEvents(NOW);
    const b = await fetchEconomicEvents(NOW + 60_000);
    expect(calls).toBe(1);
    expect(a.map(e => e.title)).toEqual(['FOMC Statement', 'CPI m/m']);
    expect(b.map(e => e.title)).toEqual(a.map(e => e.title));
  });

  it('a 429 after the TTL serves the LAST GOOD copy, not an empty guard', async () => {
    stub(ok, limited);
    await fetchEconomicEvents(NOW);
    const later = await fetchEconomicEvents(NOW + 20 * 60_000);
    expect(calls).toBe(2);
    expect(later.map(e => e.title)).toContain('CPI m/m');
  });

  it('honours Retry-After: no refetch until it passes', async () => {
    stub(ok, limited, ok);
    await fetchEconomicEvents(NOW);
    await fetchEconomicEvents(NOW + 20 * 60_000);             // 429, back off 255s
    await fetchEconomicEvents(NOW + 20 * 60_000 + 60_000);    // still inside the backoff
    expect(calls).toBe(2);
    await fetchEconomicEvents(NOW + 20 * 60_000 + 300_000);   // backoff over
    expect(calls).toBe(3);
  });

  it('flags are recomputed from nowMs, so a cached copy stays correct for timing', async () => {
    stub(ok);
    const before = await fetchEconomicEvents(Date.parse('2026-09-16T17:55:00Z'));   // 13:55 ET
    const after = await fetchEconomicEvents(Date.parse('2026-09-16T18:05:00Z'));    // 14:05 ET, same cached copy
    expect(calls).toBe(1);
    expect(before.find(e => e.title === 'FOMC Statement')?.isUpcoming).toBe(true);
    expect(after.find(e => e.title === 'FOMC Statement')?.isRecentlyReleased).toBe(true);
  });

  it('a cold start that is rate-limited returns [] (nothing to serve yet)', async () => {
    stub(limited);
    expect(await fetchEconomicEvents(NOW)).toEqual([]);
  });
});
