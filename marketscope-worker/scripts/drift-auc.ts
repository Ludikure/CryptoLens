#!/usr/bin/env tsx
// v14 drift diagnostic (docs/research/ml-v14-drift-2026-10.md, pre-declared 2026-10-11).
//
// Scores the SHIPPED crypto model (src/ml-model-crypto.json via the worker's own mlPredict — no
// evaluator drift) on runBacktest CSVs restricted to a date window, daily-downsampled exactly as
// calibrate_v14.load_data does (last 4H row per symbol per UTC day), label goodR = fwdMaxFavR >= 1.5.
// Prints AUC overall and per month, coarse-bucket reliability, mean prediction, derivatives coverage.
//
//   npx tsx scripts/drift-auc.ts --csvs ../ml-training/csv_exports_v15_tail --from 2026-07-06 --to 2026-10-10
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { mlPredict } from '../src/ml-predict.js';

const a: Record<string, string> = {};
for (let i = 2; i < process.argv.length; i += 2) a[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const dir = a.csvs; const fromS = Date.parse(a.from) / 1000; const toS = Date.parse(a.to) / 1000;
if (!dir || !Number.isFinite(fromS) || !Number.isFinite(toS)) throw new Error('usage: --csvs <dir> --from YYYY-MM-DD --to YYYY-MM-DD');

const dumpLines: string[] = ['symbol,timestamp,prob,fwdMaxFavR,price,atrPercent'];
type Row = { sym: string; ts: number; p: number; y: number; month: string; fund: number; oi: number; basis: number };
const rows: Row[] = [];
for (const f of readdirSync(dir).filter(f => f.endsWith('.csv')).sort()) {
  const lines = readFileSync(join(dir, f), 'utf8').trim().split('\n');
  const cols = lines[0].split(','); const ix: Record<string, number> = {}; cols.forEach((c, i) => { ix[c] = i; });
  if (!('fwdMaxFavR' in ix) || !('fwdReturn24H' in ix)) continue;
  const perDay = new Map<string, Row>();   // last row per UTC day — calibrate_v14's downsample
  for (let li = 1; li < lines.length; li++) {
    const fl = lines[li].split(','); if (fl.length < cols.length) continue;
    const ts = parseFloat(fl[ix.timestamp]); if (!(ts >= fromS && ts < toS)) continue;
    const fav = parseFloat(fl[ix.fwdMaxFavR]); const r24 = parseFloat(fl[ix.fwdReturn24H]);
    if (!Number.isFinite(fav) || !Number.isFinite(r24)) continue;
    const input: Record<string, number> = {};
    for (let ci = 0; ci < cols.length; ci++) { const v = parseFloat(fl[ci]); if (!Number.isNaN(v)) input[cols[ci]] = v; }
    const day = new Date(ts * 1000).toISOString().slice(0, 10);
    if (a.dump) dumpLines.push([fl[ix.symbol] ?? f.slice(0, -4), ts, mlPredict(input, true), fav, input.price ?? NaN, input.atrPercent ?? NaN].join(','));
    perDay.set(day, { sym: fl[ix.symbol] ?? f.slice(0, -4), ts, p: mlPredict(input, true), y: fav >= 1.5 ? 1 : 0, month: day.slice(0, 7),
      fund: input.fundingRateRaw ?? 0, oi: input.oiChangePct ?? 0, basis: input.basisPct ?? 0 });
  }
  for (const r of perDay.values()) rows.push(r);
}
function auc(rs: Row[]): number | null {
  const pos = rs.filter(r => r.y === 1).map(r => r.p), neg = rs.filter(r => r.y === 0).map(r => r.p).sort((x, y) => x - y);
  if (!pos.length || !neg.length) return null;
  let s = 0;
  for (const p of pos) { let lo = 0, hi = neg.length; while (lo < hi) { const m = (lo + hi) >> 1; if (neg[m] < p) lo = m + 1; else hi = m; }
    let lo2 = lo, hi2 = neg.length; while (lo2 < hi2) { const m = (lo2 + hi2) >> 1; if (neg[m] <= p) lo2 = m + 1; else hi2 = m; } s += lo + 0.5 * (lo2 - lo); }
  return s / (pos.length * neg.length);
}
const pct = (x: number) => (x * 100).toFixed(1) + '%';
console.log(`rows ${rows.length} (daily-downsampled), symbols ${new Set(rows.map(r => r.sym)).size}, window ${a.from} → ${a.to}`);
console.log(`goodR base ${pct(rows.reduce((s, r) => s + r.y, 0) / rows.length)}, mean prediction ${pct(rows.reduce((s, r) => s + r.p, 0) / rows.length)}`);
console.log(`A_regen (AUC, shipped v14 crypto) = ${auc(rows)?.toFixed(3)}`);
for (const m of [...new Set(rows.map(r => r.month))].sort()) { const rs = rows.filter(r => r.month === m); console.log(`  ${m}  n ${rs.length}  auc ${auc(rs)?.toFixed(3)}  base ${pct(rs.reduce((s, r) => s + r.y, 0) / rs.length)}`); }
console.log('reliability (predicted bucket → realized):');
for (const [lo, hi, label] of [[0, .3, '<30'], [.3, .5, '30-50'], [.5, .6, '50-60'], [.6, .7, '60-70'], [.7, 1.01, '70+']] as const) {
  const rs = rows.filter(r => r.p >= lo && r.p < hi); if (!rs.length) continue;
  console.log(`  ${label.padEnd(6)} n ${String(rs.length).padStart(5)}  predicted ${pct(rs.reduce((s, r) => s + r.p, 0) / rs.length)}  realized ${pct(rs.reduce((s, r) => s + r.y, 0) / rs.length)}`);
}
if (a.dump) { writeFileSync(a.dump, dumpLines.join('\n') + '\n'); console.log(`dumped ${dumpLines.length - 1} 4H rows → ${a.dump}`); }
console.log(`derivatives coverage: funding ${pct(rows.filter(r => r.fund !== 0).length / rows.length)}, OI ${pct(rows.filter(r => r.oi !== 0).length / rows.length)}, basis ${pct(rows.filter(r => r.basis !== 0).length / rows.length)}`);
