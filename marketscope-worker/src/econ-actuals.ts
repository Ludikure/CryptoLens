// Official actuals for US releases, straight from the publishers, attached to the calendar
// (2026-10-15). The FairEconomy feed carries forecast and previous but almost never `actual`,
// and the old /bls/actuals backfill (a) covered only CPI + jobs, (b) cached for an hour in the
// worker and another in the app, and (c) never checked WHICH month a value belonged to, so a
// cache filled before 08:30 served last month's number as today's actual.
//
// Sources: the BLS API v2 (CPI, PPI, jobs; it updates at 08:30 ET exactly; 25 requests/day
// unregistered, 500 with BLS_API_KEY) and the Census Bureau (retail sales). Census's API now
// requires a key: with CENSUS_API_KEY we read headline and ex-autos ("core") from it; without
// one, the headline is parsed from the release page's lead sentence, which names its month.
//
// Fetching is release-driven: nothing is requested unless a released-today USD event maps to a
// series and lacks a current-month value. Then each source is polled at most once per minute
// for 10 minutes after the release, every 10 minutes up to 3 hours, then hourly for the rest of
// the ET day (a restarted process must still fill the morning's numbers in the afternoon).

export interface Actual { value: string; period: string }   // period 'YYYY-MM' (reference month)
type Source = 'bls' | 'census';
interface Spec { source: Source; id: string; kind: 'mom' | 'yoy' | 'level' | 'diffK' }

/** Calendar titles (exact, case-insensitive) → series. */
export const ACTUAL_SPECS: Record<string, Spec> = {
  'CPI m/m': { source: 'bls', id: 'CUSR0000SA0', kind: 'mom' },
  'CPI y/y': { source: 'bls', id: 'CUSR0000SA0', kind: 'yoy' },
  'Core CPI m/m': { source: 'bls', id: 'CUSR0000SA0L1E', kind: 'mom' },
  'PPI m/m': { source: 'bls', id: 'WPSFD4', kind: 'mom' },              // final demand, SA
  // Final demand less foods and energy (the headline core). NOT WPSFD4131, which is finished
  // GOODS only and read 0.2% on 2026-10-15 against the published 0.7%.
  'Core PPI m/m': { source: 'bls', id: 'WPSFD49104', kind: 'mom' },
  'Unemployment Rate': { source: 'bls', id: 'LNS14000000', kind: 'level' },
  'Non-Farm Employment Change': { source: 'bls', id: 'CES0000000001', kind: 'diffK' },
  'Retail Sales m/m': { source: 'census', id: '44X72', kind: 'mom' },
  'Core Retail Sales m/m': { source: 'census', id: '44Y72', kind: 'mom' },  // ex motor vehicles & parts
};
const SPEC_BY_LC = new Map(Object.entries(ACTUAL_SPECS).map(([k, v]) => [k.toLowerCase(), { key: k, spec: v }]));
export function specFor(title: string) { return SPEC_BY_LC.get(title.trim().toLowerCase()) ?? null; }

const fmtPct = (x: number) => x.toFixed(1) + '%';
const pad2 = (n: number) => String(n).padStart(2, '0');

/** The month a release on `eventMs` reports on: the month before, in ET. A late (shutdown-
 *  delayed) release reports on an older month and is then simply not attached: never wrong. */
export function expectedPeriod(eventMs: number): string {
  const p = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', year: 'numeric', month: 'numeric' }).formatToParts(new Date(eventMs));
  let y = +p.find(x => x.type === 'year')!.value, m = +p.find(x => x.type === 'month')!.value - 1;
  if (m === 0) { m = 12; y -= 1; }
  return `${y}-${pad2(m)}`;
}

/** BLS v2 response → actuals for every spec it covers. Observations are newest first. */
export function parseBls(json: any): Record<string, Actual> {
  const out: Record<string, Actual> = {};
  const series: any[] = json?.Results?.series ?? [];
  for (const [key, spec] of Object.entries(ACTUAL_SPECS)) {
    if (spec.source !== 'bls') continue;
    const s = series.find(x => x?.seriesID === spec.id);
    // By month, never by position: BLS returns "-" for months it never published (the 2025
    // shutdown left October 2025 empty), and an index would silently compare the wrong months.
    const byMonth = new Map<string, number>();
    for (const o of s?.data ?? []) {
      const v = parseFloat(o?.value);
      if (/^M(0[1-9]|1[0-2])$/.test(o?.period) && isFinite(v)) byMonth.set(`${o.year}-${o.period.slice(1)}`, v);
    }
    if (!byMonth.size) continue;
    const period = [...byMonth.keys()].sort().pop()!;
    const [y, m] = period.split('-').map(Number);
    const prevMonth = m === 1 ? `${y - 1}-12` : `${y}-${pad2(m - 1)}`;
    const cur = byMonth.get(period)!, prev = byMonth.get(prevMonth), yearAgo = byMonth.get(`${y - 1}-${pad2(m)}`);
    let value: string | null = null;
    if (spec.kind === 'level') value = fmtPct(cur);
    else if (spec.kind === 'mom' && prev) value = fmtPct((cur / prev - 1) * 100);
    else if (spec.kind === 'diffK' && prev != null) { const d = cur - prev; value = (d >= 0 ? '+' : '') + d.toFixed(0) + 'K'; }
    else if (spec.kind === 'yoy' && yearAgo) value = fmtPct((cur / yearAgo - 1) * 100);
    if (value) out[key] = { value, period };
  }
  return out;
}

/** Census API (eits/marts, data_type MPCSM, seasonally adjusted) rows → actuals. */
export function parseCensusApi(rows: any): Record<string, Actual> {
  const out: Record<string, Actual> = {};
  if (!Array.isArray(rows) || rows.length < 2) return out;
  const h: string[] = rows[0];
  const ix = (n: string) => h.indexOf(n);
  for (const [key, spec] of Object.entries(ACTUAL_SPECS)) {
    if (spec.source !== 'census') continue;
    let best: Actual | null = null;
    for (const r of rows.slice(1)) {
      if (r[ix('category_code')] !== spec.id || r[ix('data_type_code')] !== 'MPCSM' || r[ix('seasonally_adj')] !== 'yes') continue;
      const t = String(r[ix('time')] ?? ''), val = parseFloat(r[ix('cell_value')]);
      if (!/^\d{4}-\d{2}$/.test(t) || !isFinite(val)) continue;
      if (!best || t > best.period) best = { value: fmtPct(val), period: t };
    }
    if (best) out[key] = best;
  }
  return out;
}

const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
/** Keyless fallback: the headline from census.gov/retail/sales.html's lead sentence, e.g.
 *  "…sales for September 2026, adjusted …, were $745.0 billion, up 0.8 percent (±0.4 percent)
 *  from the previous month". Headline only (ex-autos is in the PDF tables). */
export function parseCensusPage(html: string): Record<string, Actual> {
  const text = html.replace(/<[^>]+>/g, ' ').replace(/&plusmn;/g, '±').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
  const m = /retail and food services sales for (\w+) (\d{4}),[\s\S]{0,200}?were \$[\d.,]+ billion, (up|down|virtually unchanged)(?: ([\d.]+) percent)?[\s\S]{0,40}?from the previous month/i.exec(text);
  if (!m) return {};
  const mi = MONTHS.indexOf(m[1].toLowerCase());
  if (mi < 0) return {};
  const pct = m[3].toLowerCase() === 'virtually unchanged' ? 0 : parseFloat(m[4]) * (m[3].toLowerCase() === 'down' ? -1 : 1);
  if (!isFinite(pct)) return {};
  return { 'Retail Sales m/m': { value: fmtPct(pct), period: `${m[2]}-${pad2(mi + 1)}` } };
}

const env = (k: string): string | undefined => (globalThis as any).process?.env?.[k] || undefined;

async function fetchBls(): Promise<Record<string, Actual> | null> {
  const ids = [...new Set(Object.values(ACTUAL_SPECS).filter(s => s.source === 'bls').map(s => s.id))];
  const y = new Date().getUTCFullYear();
  const body: any = { seriesid: ids, startyear: String(y - 1), endyear: String(y) };
  const key = env('BLS_API_KEY'); if (key) body.registrationkey = key;
  const r = await fetch('https://api.bls.gov/publicAPI/v2/timeseries/data/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  if (!r.ok) { console.warn(`[econ-actuals] BLS http ${r.status}`); return null; }
  const j: any = await r.json();
  if (j?.status !== 'REQUEST_SUCCEEDED') { console.warn(`[econ-actuals] BLS ${j?.status}: ${String(j?.message ?? '').slice(0, 160)}`); return null; }
  return parseBls(j);
}

async function fetchCensus(): Promise<Record<string, Actual> | null> {
  let api: Record<string, Actual> = {};
  const key = env('CENSUS_API_KEY');
  if (key) {
    const y = new Date().getUTCFullYear();
    const u = `https://api.census.gov/data/timeseries/eits/marts?get=cell_value,data_type_code,category_code,seasonally_adj&time=from+${y - 1}-01&key=${encodeURIComponent(key)}`;
    try {
      const r = await fetch(u);
      if (r.ok) api = parseCensusApi(await r.json());
      else console.warn(`[econ-actuals] Census API http ${r.status}; using the release page`);
    } catch { /* fall through to the page */ }
  }
  let page: Record<string, Actual> = {};
  try {
    const r = await fetch('https://www.census.gov/retail/sales.html', { headers: { 'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)' } });
    if (r.ok) page = parseCensusPage(await r.text());
    else console.warn(`[econ-actuals] Census page http ${r.status}`);
  } catch { /* nothing more to try */ }
  // The newer month wins per series (the API can lag the page by minutes on release day).
  const out: Record<string, Actual> = { ...api };
  for (const [k, a] of Object.entries(page)) if (!out[k] || a.period > out[k].period) out[k] = a;
  return Object.keys(out).length ? out : null;
}

const POLL_FAST_MS = 60_000, POLL_SLOW_MS = 10 * 60_000, POLL_LATE_MS = 3600_000, FAST_FOR_MS = 10 * 60_000, SLOW_FOR_MS = 3 * 3600_000;
const store: Record<Source, { fetchedAt: number; data: Record<string, Actual> }> = {
  bls: { fetchedAt: 0, data: {} }, census: { fetchedAt: 0, data: {} },
};
const fetchers: Record<Source, () => Promise<Record<string, Actual> | null>> = { bls: fetchBls, census: fetchCensus };

/** Test hook. */
export function resetActualsCache(): void { for (const s of Object.values(store)) { s.fetchedAt = 0; s.data = {}; } }

interface EventLike { title: string; country: string; date: number; actual: string | null }
/** The current value for an event, or null if the source has not published its month yet. */
function currentFor(e: EventLike): Actual | null {
  const hit = specFor(e.title);
  if (!hit) return null;
  const a = store[hit.spec.source].data[hit.key];
  return a && a.period >= expectedPeriod(e.date) ? a : null;
}

/** Fill `actual` on released-today USD events from the publishers. Mutates and returns `events`.
 *  `released(e)` says whether an event counts as released today (the caller's own flag). */
export async function attachActuals<T extends EventLike>(events: T[], nowMs: number, released: (e: T) => boolean): Promise<T[]> {
  const candidates = events.filter(e => e.country === 'USD' && !e.actual && released(e) && specFor(e.title));
  const due = new Set<Source>();
  for (const e of candidates) {
    if (currentFor(e)) continue;
    const src = specFor(e.title)!.spec.source, st = store[src];
    const age = nowMs - e.date;
    const gap = age < FAST_FOR_MS ? POLL_FAST_MS : age < SLOW_FOR_MS ? POLL_SLOW_MS : POLL_LATE_MS;
    if (nowMs - st.fetchedAt >= gap) due.add(src);
  }
  await Promise.all([...due].map(async src => {
    store[src].fetchedAt = nowMs;   // stamp first: a failure still waits a full interval
    try { const d = await fetchers[src](); if (d) store[src].data = { ...store[src].data, ...d }; }
    catch (e: any) { console.warn(`[econ-actuals] ${src} fetch failed: ${String(e?.message ?? e).slice(0, 120)}`); }
  }));
  for (const e of candidates) { const a = currentFor(e); if (a) e.actual = a.value; }
  return events;
}
