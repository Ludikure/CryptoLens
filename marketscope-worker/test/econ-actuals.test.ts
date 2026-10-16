// Publisher actuals (2026-10-15): the calendar showed no actual for PPI or retail sales because
// nothing fetched them, and the old CPI backfill could serve last month's value after 08:30.
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseBls, parseCensusPage, parseCensusApi, expectedPeriod, attachActuals, resetActualsCache, specFor } from '../src/econ-actuals';
import { fetchEconomicEvents, resetEconomicCalendarCache } from '../src/enrichment';

// Real BLS v2 response captured 2026-10-15 10:39 ET (September data, released that morning for PPI).
const BLS = JSON.parse(readFileSync(join(__dirname, 'fixtures/econ/bls-2026-10-15.json'), 'utf8'));
// The real lead sentence of census.gov/retail/sales.html on 2026-10-15.
const CENSUS_PAGE = `<p>Advance estimates of U.S. retail and food services sales for September 2026, adjusted for seasonal
 variation and holiday and trading-day differences, but not for price changes, were $745.0 billion, up 0.8 percent
 (&plusmn;0.4 percent) from the previous month, and up 6.3 percent (&plusmn;0.5 percent) from September 2025.</p>`;
const AUG_BLS = { status: 'REQUEST_SUCCEEDED', Results: { series: BLS.Results.series.map((s: any) => ({ ...s, data: s.data.slice(1) })) } };

const PPI_830 = Date.parse('2026-10-15T08:30:00-04:00');

describe('parsers', () => {
  it('BLS: month-over-month from index levels, with the reference month', () => {
    const a = parseBls(BLS);
    expect(a['PPI m/m']).toEqual({ value: '1.3%', period: '2026-09' });       // 159.780 / 157.662
    expect(a['Core PPI m/m']).toEqual({ value: '0.7%', period: '2026-09' });  // as published (BLS 2026-10-15)
    expect(a['CPI m/m']).toEqual({ value: '0.6%', period: '2026-09' });
    expect(a['CPI y/y']).toEqual({ value: '3.7%', period: '2026-09' });       // vs 2025-09 324.245
    expect(a['Unemployment Rate']).toEqual({ value: '4.2%', period: '2026-09' });
    expect(a['Non-Farm Employment Change']).toEqual({ value: '+29K', period: '2026-09' });
  });
  it('BLS: a failed request yields nothing', () => {
    expect(parseBls({ status: 'REQUEST_NOT_PROCESSED', Results: {} })).toEqual({});
  });
  it('Census page: the headline with its month; down and unchanged too', () => {
    expect(parseCensusPage(CENSUS_PAGE)).toEqual({ 'Retail Sales m/m': { value: '0.8%', period: '2026-09' } });
    expect(parseCensusPage(CENSUS_PAGE.replace('up 0.8 percent', 'down 0.3 percent'))['Retail Sales m/m'].value).toBe('-0.3%');
    expect(parseCensusPage(CENSUS_PAGE.replace('up 0.8 percent', 'virtually unchanged'))['Retail Sales m/m'].value).toBe('0.0%');
    expect(parseCensusPage('<p>page redesigned</p>')).toEqual({});
  });
  it('Census API: newest month per category, seasonally adjusted percent change only', () => {
    const rows = [['cell_value', 'data_type_code', 'category_code', 'seasonally_adj', 'time'],
      ['1.3', 'MPCSM', '44X72', 'yes', '2026-08'], ['0.8', 'MPCSM', '44X72', 'yes', '2026-09'],
      ['0.5', 'MPCSM', '44Y72', 'yes', '2026-09'], ['9.9', 'MPCSM', '44Y72', 'no', '2026-09'], ['745000', 'SM', '44X72', 'yes', '2026-09']];
    expect(parseCensusApi(rows)).toEqual({
      'Retail Sales m/m': { value: '0.8%', period: '2026-09' },
      'Core Retail Sales m/m': { value: '0.5%', period: '2026-09' },
    });
  });
  it('titles match exactly, so "PPI m/m" never takes core PPI\'s value', () => {
    expect(specFor('Core PPI m/m')!.spec.id).toBe('WPSFD49104');
    expect(specFor('PPI m/m')!.spec.id).toBe('WPSFD4');
    expect(specFor('PPI y/y')).toBeNull();
  });
  it('expected reference month is the month before release, in ET, across a year end', () => {
    expect(expectedPeriod(PPI_830)).toBe('2026-09');
    expect(expectedPeriod(Date.parse('2027-01-13T08:30:00-05:00'))).toBe('2026-12');
  });
});

describe('attachActuals', () => {
  let calls: string[] = [];
  const route = (bls: any) => vi.stubGlobal('fetch', vi.fn(async (u: string) => {
    calls.push(String(u));
    if (String(u).includes('bls.gov')) return new Response(JSON.stringify(bls), { status: 200 });
    return new Response(CENSUS_PAGE, { status: 200 });
  }));
  const ev = (title: string, date = PPI_830) => ({ title, country: 'USD', date, actual: null as string | null });
  beforeEach(() => { resetActualsCache(); calls = []; vi.spyOn(console, 'warn').mockImplementation(() => {}); });
  afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

  it('fills PPI and retail sales from the publishers after the release', async () => {
    route(BLS);
    const evs = [ev('Core PPI m/m'), ev('PPI m/m'), ev('Retail Sales m/m'), ev('Core Retail Sales m/m')];
    await attachActuals(evs, PPI_830 + 5 * 60_000, () => true);
    expect(evs.map(e => e.actual)).toEqual(['0.7%', '1.3%', '0.8%', null]);   // core retail needs CENSUS_API_KEY
  });

  it("never shows last month's number as today's actual, and keeps polling until the new month lands", async () => {
    route(AUG_BLS);                                         // 08:31: BLS still serving August
    const evs = [ev('PPI m/m')];
    await attachActuals(evs, PPI_830 + 60_000, () => true);
    expect(evs[0].actual).toBeNull();
    route(BLS);                                             // 08:32: September is up
    await attachActuals(evs, PPI_830 + 120_000, () => true);
    expect(evs[0].actual).toBe('1.3%');
  });

  it('polls at most once a minute right after the release, then every 10 minutes', async () => {
    route(AUG_BLS);
    const t = PPI_830 + 60_000;
    for (const dt of [0, 10_000, 30_000, 59_000]) await attachActuals([ev('PPI m/m')], t + dt, () => true);
    expect(calls.length).toBe(1);
    await attachActuals([ev('PPI m/m')], t + 60_000, () => true);
    expect(calls.length).toBe(2);
    const late = PPI_830 + 30 * 60_000;
    await attachActuals([ev('PPI m/m')], late, () => true);
    await attachActuals([ev('PPI m/m')], late + 5 * 60_000, () => true);
    expect(calls.length).toBe(3);
  });

  it('fetches nothing when no released event needs an actual', async () => {
    route(BLS);
    await attachActuals([ev('FOMC Statement'), { ...ev('PPI m/m'), actual: '0.4%' }, ev('CPI m/m')], PPI_830, () => false);
    expect(calls.length).toBe(0);
  });

  it('a process restarted in the afternoon still fills the morning release, then polls hourly', async () => {
    route(BLS);
    const afternoon = PPI_830 + 8 * 3600_000;
    const evs = [ev('PPI m/m')];
    await attachActuals(evs, afternoon, () => true);
    expect(evs[0].actual).toBe('1.3%');
    resetActualsCache(); calls = []; route(AUG_BLS);
    await attachActuals([ev('PPI m/m')], afternoon, () => true);
    await attachActuals([ev('PPI m/m')], afternoon + 30 * 60_000, () => true);
    expect(calls.length).toBe(1);
    await attachActuals([ev('PPI m/m')], afternoon + 60 * 60_000, () => true);
    expect(calls.length).toBe(2);
  });

  it('the calendar carries the actual and its surprise into the prompt path', async () => {
    resetEconomicCalendarCache();
    const feed = [{ title: 'PPI m/m', country: 'USD', impact: 'High', date: '2026-10-15T08:30:00-04:00', forecast: '0.6%', previous: '0.4%' }];
    vi.stubGlobal('fetch', vi.fn(async (u: string) => {
      if (String(u).includes('faireconomy')) return new Response(JSON.stringify(feed), { status: 200 });
      if (String(u).includes('bls.gov')) return new Response(JSON.stringify(BLS), { status: 200 });
      return new Response('', { status: 404 });
    }));
    const out = await fetchEconomicEvents(PPI_830 + 10 * 60_000);
    expect(out[0]).toMatchObject({ title: 'PPI m/m', actual: '1.3%', surprise: 'BEAT', isRecentlyReleased: true });
  });
});
