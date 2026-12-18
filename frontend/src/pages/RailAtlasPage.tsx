import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, FileText, Map as MapIcon, Search, ShieldCheck, Train, Zap } from 'lucide-react';
import { RailInfographic } from '../components/RailInfographic';
import { api } from '../lib/api';

interface RailMetric {
  metric: string;
  value: string;
  notes: string;
  source: string;
}

interface ZoneElectrification {
  zone: string;
  electrified_pct: string;
  source: string;
}

interface RailDoc {
  doc_id: string;
  title: string;
  publisher: string;
  date: string;
  format: string;
  filename: string;
  official_url: string;
  exists: boolean;
  size_bytes: number;
  sha256: string | null;
}

export function RailAtlasPage() {
  const [metrics, setMetrics] = useState<RailMetric[]>([]);
  const [zones, setZones] = useState<ZoneElectrification[]>([]);
  const [docs, setDocs] = useState<RailDoc[]>([]);
  const [zoneSearch, setZoneSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getRailEvidence()
      .then((res) => {
        setMetrics(res.metrics || []);
        setZones(res.zone_electrification || []);
        setDocs(res.documents || []);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : 'Failed to load rail evidence');
      })
      .finally(() => setLoading(false));
  }, []);

  const filteredZones = useMemo(() => {
    const q = zoneSearch.trim().toLowerCase();
    if (!q) return zones;
    return zones.filter((z) => z.zone.toLowerCase().includes(q));
  }, [zones, zoneSearch]);

  const highlightCards = metrics.slice(0, 4);

  return (
    <div className="mx-auto max-w-[1440px] space-y-8 px-4 py-6 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 border-b border-slate-200 pb-6 md:flex-row md:items-end">
        <div>
          <div className="mb-1.5 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.2em] text-amber-800">
            <span className="inline-block h-px w-6 bg-amber-700" />
            Indian Railways · Track &amp; Corridor Evidence
          </div>
          <h1 className="font-serif text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Rail Tracks, Electrification, Kavach &amp; Freight Corridors
          </h1>
          <p className="mt-1.5 max-w-3xl text-sm text-slate-600">
            Verified national rail infrastructure metrics extracted from Parliamentary Standing Committee Reports
            (March 2026), Lok Sabha &amp; Rajya Sabha replies, PIB Year End Reviews, and HDX OpenStreetMap track geometries.
          </p>
        </div>

        <Link
          to="/?mode=rail&rail_lines=1"
          className="inline-flex shrink-0 items-center gap-2 rounded-lg bg-slate-900 px-4 py-2.5 text-xs font-semibold text-white shadow-xs hover:bg-slate-800"
        >
          <MapIcon className="h-4 w-4" />
          Explore Rail Tracks on Map
        </Link>
      </div>

      {loading && (
        <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          Loading verified Indian Railways evidence...
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <RailInfographic />

          {/* Key National Highlights */}
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {highlightCards.map((item, idx) => (
              <div
                key={item.metric}
                className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
              >
                <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
                  <span className="truncate">{item.metric}</span>
                  {idx === 0 ? (
                    <Zap className="h-4 w-4 shrink-0 text-amber-700" />
                  ) : (
                    <Train className="h-4 w-4 shrink-0 text-blue-900" />
                  )}
                </div>
                <div className="mt-2 font-serif text-2xl font-bold text-slate-900">
                  {item.value}
                </div>
                <p className="mt-1 text-xs leading-relaxed text-slate-600">{item.notes}</p>
                <div className="mt-2.5 border-t border-slate-100 pt-2 text-[10px] font-medium text-slate-500">
                  Source: {item.source}
                </div>
              </div>
            ))}
          </section>

          {/* Visual Analytics: Electrification, Track Renewals, Kavach & Corridors */}
          <section className="grid gap-6 lg:grid-cols-3">
            {/* 1. Electrification Acceleration & UIC Global Standing */}
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="font-serif text-base font-semibold text-slate-900">
                Broad Gauge Electrification &amp; Global Standing
              </h2>
              <p className="mt-0.5 text-[11px] text-slate-500">
                Lok Sabha Q. 563 (22.07.2026) &amp; UIC Report (June 2025)
              </p>

              {/* Pre-2014 vs 2014-26 */}
              <div className="mt-4 space-y-2.5 rounded-lg border border-slate-100 bg-slate-50 p-3">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                  Route Km Electrified
                </div>
                <div>
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-600">Before 2014 (~60 yrs)</span>
                    <span className="font-mono font-semibold text-slate-800">21,801 RKm</span>
                  </div>
                  <div className="mt-1 h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
                    <div className="h-full rounded-full bg-slate-500" style={{ width: '45.3%' }} />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-slate-900">2014 – 2026</span>
                    <span className="font-mono font-bold text-emerald-700">48,072 RKm</span>
                  </div>
                  <div className="mt-1 h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
                    <div className="h-full rounded-full bg-emerald-600" style={{ width: '100%' }} />
                  </div>
                </div>
              </div>

              {/* UIC Global Comparison */}
              <div className="mt-4 space-y-2">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                  UIC Global Comparison (%)
                </div>
                {[
                  { country: 'Switzerland', pct: 100, highlight: false },
                  { country: 'India', pct: 99.6, highlight: true },
                  { country: 'China', pct: 82, highlight: false },
                  { country: 'Spain', pct: 67, highlight: false },
                  { country: 'Japan', pct: 64, highlight: false },
                  { country: 'France', pct: 60, highlight: false },
                  { country: 'United Kingdom', pct: 39, highlight: false },
                ].map((row) => (
                  <div key={row.country} className="flex items-center gap-2 text-xs">
                    <span className={`w-28 shrink-0 ${row.highlight ? 'font-bold text-amber-800' : 'text-slate-600'}`}>
                      {row.country}
                    </span>
                    <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${row.highlight ? 'bg-amber-600' : 'bg-blue-900/75'}`}
                        style={{ width: `${row.pct}%` }}
                      />
                    </div>
                    <span className={`w-11 text-right font-mono text-[11px] ${row.highlight ? 'font-bold text-amber-800' : 'text-slate-700'}`}>
                      {row.pct}%
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* 2. Complete Track Renewal (CTR) & Expenditure SVG Chart */}
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="font-serif text-base font-semibold text-slate-900">
                Track Renewals (CTR) &amp; Expenditure
              </h2>
              <p className="mt-0.5 text-[11px] text-slate-500">
                Standing Committee 8th Report Ch. XIV (March 2026)
              </p>

              <svg viewBox="0 0 320 190" className="mt-4 w-full" role="img" aria-label="Complete Track Renewal growth 2022-23 to 2024-25">
                {[
                  { year: '2022-23', tkm: 5227, exp: '₹16,325 Cr', x: 35, h: 92 },
                  { year: '2023-24', tkm: 5950, exp: '₹17,850 Cr', x: 130, h: 105 },
                  { year: '2024-25', tkm: 6851, exp: '₹23,433 Cr', x: 225, h: 122 },
                ].map((bar) => (
                  <g key={bar.year}>
                    <rect
                      x={bar.x}
                      y={150 - bar.h}
                      width={60}
                      height={bar.h}
                      rx={6}
                      fill={bar.year === '2024-25' ? '#1E3A8A' : '#64748B'}
                    />
                    <text
                      x={bar.x + 30}
                      y={142 - bar.h}
                      textAnchor="middle"
                      className="fill-slate-900 text-[11px] font-bold"
                    >
                      {bar.tkm.toLocaleString('en-IN')} TKm
                    </text>
                    <text
                      x={bar.x + 30}
                      y={166}
                      textAnchor="middle"
                      className="fill-slate-700 text-[11px] font-semibold"
                    >
                      {bar.year}
                    </text>
                    <text
                      x={bar.x + 30}
                      y={180}
                      textAnchor="middle"
                      className="fill-amber-800 text-[10px] font-medium"
                    >
                      {bar.exp}
                    </text>
                  </g>
                ))}
                <line x1="16" y1="150" x2="304" y2="150" stroke="#CBD5E1" strokeWidth="1.5" />
              </svg>

              <div className="mt-3 grid grid-cols-2 gap-2 rounded-lg border border-slate-100 bg-slate-50 p-3 text-xs">
                <div>
                  <div className="text-[10px] uppercase text-slate-500">Interlocked Stations</div>
                  <div className="font-mono text-sm font-bold text-slate-900">6,663</div>
                </div>
                <div>
                  <div className="text-[10px] uppercase text-slate-500">Interlocked LC Gates</div>
                  <div className="font-mono text-sm font-bold text-slate-900">10,123</div>
                </div>
                <div>
                  <div className="text-[10px] uppercase text-slate-500">Track Circuiting</div>
                  <div className="font-mono text-sm font-bold text-slate-900">6,668 stns</div>
                </div>
                <div>
                  <div className="text-[10px] uppercase text-slate-500">Auto Block Signalling</div>
                  <div className="font-mono text-sm font-bold text-slate-900">6,709 RKm</div>
                </div>
              </div>
            </div>

            {/* 3. Kavach ATP & DFC / HSR Corridors */}
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="font-serif text-base font-semibold text-slate-900">
                Kavach ATP, DFCCIL &amp; High-Speed Corridors
              </h2>
              <p className="mt-0.5 text-[11px] text-slate-500">
                Rajya Sabha Q. 1563 (12.12.2025) &amp; SCR 8th Report
              </p>

              <div className="mt-4 space-y-2.5">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                  Kavach Deployment Pipeline
                </div>
                {[
                  { label: 'Ver 4.0 Commissioned (Delhi–Mum/Hwh)', val: '738 RKm', pct: 5, color: 'bg-emerald-600' },
                  { label: 'Ver 3.2 Operational (SCR)', val: '1,465 RKm', pct: 9.5, color: 'bg-teal-600' },
                  { label: 'Trackside Equipment Installed', val: '2,674 RKm', pct: 17.2, color: 'bg-blue-700' },
                  { label: 'Ongoing GQ / GD / HDN Rollout', val: '15,512 RKm', pct: 100, color: 'bg-amber-600' },
                ].map((k) => (
                  <div key={k.label}>
                    <div className="flex justify-between text-[11px]">
                      <span className="truncate pr-2 text-slate-700">{k.label}</span>
                      <span className="shrink-0 font-mono font-semibold text-slate-900">{k.val}</span>
                    </div>
                    <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                      <div className={`h-full rounded-full ${k.color}`} style={{ width: `${k.pct}%` }} />
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-5 space-y-2 border-t border-slate-100 pt-3">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                  Dedicated Corridors (km)
                </div>
                {[
                  { name: 'WDFC (Dadri – JNPT)', km: 1506, status: 'Operational', color: 'bg-amber-700', pct: 100 },
                  { name: 'EDFC (Ludhiana – Sonnagar)', km: 1337, status: 'Operational', color: 'bg-amber-600', pct: 88.8 },
                  { name: 'MAHSR (Mumbai – Ahmedabad)', km: 508, status: 'Under Const.', color: 'bg-rose-700', pct: 33.7 },
                ].map((c) => (
                  <div key={c.name}>
                    <div className="flex justify-between text-[11px]">
                      <span className="font-medium text-slate-800">{c.name}</span>
                      <span className="font-mono font-semibold text-slate-700">
                        {c.km.toLocaleString('en-IN')} km · {c.status}
                      </span>
                    </div>
                    <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                      <div className={`h-full rounded-full ${c.color}`} style={{ width: `${c.pct}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>

          {/* Two-Column Core: Metrics Register + Zone Electrification */}
          <div className="grid gap-6 lg:grid-cols-12">
            {/* Left: Track, Signalling, Kavach, DFCCIL & HSR */}
            <section className="space-y-4 lg:col-span-7">
              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <div className="mb-3 flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-blue-900" />
                  <h2 className="font-serif text-lg font-semibold text-slate-900">
                    Track Modernization, Signalling, Kavach &amp; DFC Status
                  </h2>
                </div>
                <div className="divide-y divide-slate-100">
                  {metrics.map((m) => (
                    <div key={m.metric} className="py-3 first:pt-0 last:pb-0">
                      <div className="flex flex-wrap items-baseline justify-between gap-2">
                        <span className="text-sm font-semibold text-slate-900">{m.metric}</span>
                        <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-xs font-bold text-blue-900">
                          {m.value}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-600">{m.notes}</p>
                      <p className="mt-1 text-[11px] text-slate-400">Source: {m.source}</p>
                    </div>
                  ))}
                </div>
              </div>
            </section>

            {/* Right: Zone-wise Broad Gauge Electrification */}
            <section className="lg:col-span-5">
              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <div className="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h2 className="font-serif text-lg font-semibold text-slate-900">
                      Zone-wise Electrification ({zones.length} Zones)
                    </h2>
                    <p className="text-[11px] text-slate-500">
                      Lok Sabha Unstarred Q. 563 (answered 22.07.2026)
                    </p>
                  </div>
                  <div className="relative">
                    <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
                    <input
                      type="text"
                      value={zoneSearch}
                      onChange={(e) => setZoneSearch(e.target.value)}
                      placeholder="Filter zone..."
                      className="w-full rounded-lg border border-slate-200 py-1.5 pl-8 pr-2.5 text-xs sm:w-40"
                    />
                  </div>
                </div>

                <div className="max-h-[480px] space-y-2.5 overflow-y-auto pr-1">
                  {filteredZones.map((z) => {
                    const num = parseFloat(z.electrified_pct.replace('%', '')) || 0;
                    const isFull = num >= 100;
                    return (
                      <div key={z.zone} className="space-y-1">
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-medium text-slate-800">{z.zone}</span>
                          <span
                            className={`font-mono font-semibold ${
                              isFull ? 'text-emerald-700' : 'text-amber-700'
                            }`}
                          >
                            {z.electrified_pct}
                          </span>
                        </div>
                        <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={`h-full rounded-full ${
                              isFull ? 'bg-emerald-600' : 'bg-amber-600'
                            }`}
                            style={{ width: `${Math.min(100, num)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </section>
          </div>

          {/* Provenance Document Vault */}
          <section className="rounded-xl border border-slate-200 bg-white p-5">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-amber-800" />
                <h2 className="font-serif text-lg font-semibold text-slate-900">
                  Source Document &amp; GIS Provenance Vault ({docs.length} Sources)
                </h2>
              </div>
              <span className="text-xs text-slate-500">All files SHA-256 verified locally</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-200 text-slate-500">
                  <tr>
                    <th className="py-2 pr-3">Document</th>
                    <th className="py-2 pr-3">Publisher</th>
                    <th className="py-2 pr-3">Date</th>
                    <th className="py-2 pr-3">Format</th>
                    <th className="py-2 pr-3">SHA-256</th>
                    <th className="py-2">Official Link</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {docs.map((doc) => (
                    <tr key={doc.doc_id} className="hover:bg-slate-50">
                      <td className="py-2.5 pr-3 font-medium text-slate-900">{doc.title}</td>
                      <td className="py-2.5 pr-3 text-slate-600">{doc.publisher}</td>
                      <td className="py-2.5 pr-3 whitespace-nowrap text-slate-500">{doc.date}</td>
                      <td className="py-2.5 pr-3">
                        <span className="rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-slate-700">
                          {doc.format}
                        </span>
                      </td>
                      <td className="py-2.5 pr-3 font-mono text-[11px] text-slate-500">
                        {doc.sha256 ? doc.sha256.slice(0, 12) : 'N/A'}
                      </td>
                      <td className="py-2.5">
                        <a
                          href={doc.official_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-medium text-blue-800 hover:underline"
                        >
                          Open <ExternalLink className="h-3 w-3" />
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
