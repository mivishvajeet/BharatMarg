import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, FileText, Map as MapIcon, Search, ShieldCheck, Train, Zap } from 'lucide-react';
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
