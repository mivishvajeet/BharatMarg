import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, ExternalLink, GitCommitHorizontal, MapPin, Train } from 'lucide-react';
import { api } from '../lib/api';
import { formatIndianNumber } from '../lib/format';

export function MetroAtlasPage() {
  const [networks, setNetworks] = useState<any[]>([]);
  const [coverage, setCoverage] = useState<any | null>(null);
  const [tab, setTab] = useState<'explorer' | 'timeline' | 'route'>('explorer');

  // Route explorer state
  const [fromQuery, setFromQuery] = useState('Rajiv Chowk');
  const [toQuery, setToQuery] = useState('Kashmere Gate');
  const [fromResults, setFromResults] = useState<any[]>([]);
  const [toResults, setToResults] = useState<any[]>([]);
  const [fromStation, setFromStation] = useState<any | null>(null);
  const [toStation, setToStation] = useState<any | null>(null);
  const [routeResult, setRouteResult] = useState<any | null>(null);
  const [routeLoading, setRouteLoading] = useState(false);

  useEffect(() => {
    api.getMetroNetworks().then((r) => setNetworks(r.items)).catch(() => {});
    api.getMetroCoverage().then(setCoverage).catch(() => {});
  }, []);

  const searchStations = async (q: string, setter: (items: any[]) => void) => {
    if (q.trim().length < 2) return;
    const res = await api.search(q.trim());
    setter(res.items.filter((i) => i.entity_type === 'facility' && i.mode === 'metro'));
  };

  const runRouteExplore = async () => {
    if (!fromStation || !toStation) return;
    setRouteLoading(true);
    try {
      const res = await api.exploreMetroRoute(fromStation.id, toStation.id);
      setRouteResult(res);
    } finally {
      setRouteLoading(false);
    }
  };

  const gtfsSystems = coverage?.gtfs_coverage?.systems || [];
  const bench = coverage?.official_national_benchmark;
  const timelineSorted = [...networks].sort((a, b) => (a.opening_year || 9999) - (b.opening_year || 9999));

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">India Metro & Rapid Transit Atlas</h1>
          <p className="mt-1 text-sm text-slate-600">
            18 SHA-256 verified GTFS metro networks across India, paired with official PIB / MoHUA benchmarks.
          </p>
        </div>
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-2 text-xs font-medium text-white hover:bg-slate-800"
        >
          <MapPin className="h-3.5 w-3.5" /> Open Interactive Map
        </Link>
      </div>

      {/* National Benchmark Cards */}
      {bench && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Operational Network (2025)</div>
            <div className="mt-1 text-2xl font-bold text-slate-900">{formatIndianNumber(bench.operational_network_km)} km</div>
            <div className="text-[11px] text-slate-500">PIB / MoHUA Mar 2026</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Operational Cities (Official)</div>
            <div className="mt-1 text-2xl font-bold text-slate-900">{bench.operational_cities}</div>
            <div className="text-[11px] text-slate-500">Up from 5 cities in 2014</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">GTFS Systems Imported</div>
            <div className="mt-1 text-2xl font-bold text-teal-800">{gtfsSystems.length}</div>
            <div className="text-[11px] text-slate-500">100% SHA-256 verified</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Sanctioned Expansion</div>
            <div className="mt-1 text-2xl font-bold text-slate-900">{formatIndianNumber(bench.sanctioned_km_since_2014)} km</div>
            <div className="text-[11px] text-slate-500">{bench.sanctioned_projects_since_2014} projects since 2014</div>
          </div>
        </div>
      )}

      {/* Sub-navigation tabs */}
      <div className="flex gap-2 border-b border-slate-200 pb-2">
        {[
          { id: 'explorer', label: 'Network Explorer & Compare' },
          { id: 'route', label: 'Metro Route Explorer' },
          { id: 'timeline', label: 'Infrastructure Timeline' },
        ].map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id as 'explorer' | 'timeline' | 'route')}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
              tab === item.id ? 'bg-slate-900 text-white' : 'bg-white text-slate-700 border border-slate-200 hover:bg-slate-50'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {/* Tab 1: Network Explorer & City Comparison */}
      {tab === 'explorer' && (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 text-slate-500">
              <tr>
                <th className="py-2 pr-3">City / Region</th>
                <th className="py-2 pr-3">Operator</th>
                <th className="py-2 pr-3">Opened</th>
                <th className="py-2 pr-3">Lines</th>
                <th className="py-2 pr-3">GTFS Stops</th>
                <th className="py-2 pr-3">Trips / Feed</th>
                <th className="py-2">Official Portal</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {networks.map((n) => {
                const gtfs = gtfsSystems.find((g: any) => `GTFS-${String(g.feed_id).replace('-india-metro', '').toUpperCase()}` === n.code);
                return (
                  <tr key={n.code}>
                    <td className="py-2.5 pr-3 font-semibold text-slate-900">{n.city_name}</td>
                    <td className="py-2.5 pr-3 text-slate-700">{n.name_en}</td>
                    <td className="py-2.5 pr-3 font-mono text-slate-600">{n.opening_year}</td>
                    <td className="py-2.5 pr-3 font-mono font-semibold text-teal-800">{n.line_count}</td>
                    <td className="py-2.5 pr-3 font-mono">{gtfs ? formatIndianNumber(gtfs.stops_imported) : '—'}</td>
                    <td className="py-2.5 pr-3 font-mono">{gtfs ? formatIndianNumber(gtfs.total_trips_in_feed) : '—'}</td>
                    <td className="py-2.5">
                      {n.official_url ? (
                        <a href={n.official_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-amber-800 hover:underline">
                          Portal <ExternalLink className="h-3 w-3" />
                        </a>
                      ) : (
                        <span className="text-slate-400">—</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Tab 2: Metro Route Explorer */}
      {tab === 'route' && (
        <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <label className="text-xs font-semibold text-slate-700">Origin Station</label>
              <div className="mt-1 flex gap-2">
                <input
                  type="text"
                  value={fromQuery}
                  onChange={(e) => setFromQuery(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
                />
                <button
                  type="button"
                  onClick={() => searchStations(fromQuery, setFromResults)}
                  className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-1.5 text-xs font-medium hover:bg-slate-100"
                >
                  Find
                </button>
              </div>
              {fromResults.length > 0 && (
                <div className="mt-1.5 max-h-36 overflow-y-auto rounded border border-slate-200 text-xs">
                  {fromResults.map((s) => (
                    <button
                      key={s.id}
                      type="button"
                      onClick={() => {
                        setFromStation(s);
                        setFromQuery(s.name_en);
                        setFromResults([]);
                      }}
                      className="block w-full border-b border-slate-100 px-2.5 py-1.5 text-left hover:bg-slate-50"
                    >
                      <span className="font-medium text-slate-900">{s.name_en}</span>
                      <span className="ml-1.5 text-slate-500">{s.subtitle}</span>
                    </button>
                  ))}
                </div>
              )}
              {fromStation && <p className="mt-1 text-[11px] text-teal-800">Selected: {fromStation.name_en}</p>}
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-700">Destination Station</label>
              <div className="mt-1 flex gap-2">
                <input
                  type="text"
                  value={toQuery}
                  onChange={(e) => setToQuery(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
                />
                <button
                  type="button"
                  onClick={() => searchStations(toQuery, setToResults)}
                  className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-1.5 text-xs font-medium hover:bg-slate-100"
                >
                  Find
                </button>
              </div>
              {toResults.length > 0 && (
                <div className="mt-1.5 max-h-36 overflow-y-auto rounded border border-slate-200 text-xs">
                  {toResults.map((s) => (
                    <button
                      key={s.id}
                      type="button"
                      onClick={() => {
                        setToStation(s);
                        setToQuery(s.name_en);
                        setToResults([]);
                      }}
                      className="block w-full border-b border-slate-100 px-2.5 py-1.5 text-left hover:bg-slate-50"
                    >
                      <span className="font-medium text-slate-900">{s.name_en}</span>
                      <span className="ml-1.5 text-slate-500">{s.subtitle}</span>
                    </button>
                  ))}
                </div>
              )}
              {toStation && <p className="mt-1 text-[11px] text-teal-800">Selected: {toStation.name_en}</p>}
            </div>
          </div>

          <button
            type="button"
            disabled={!fromStation || !toStation || routeLoading}
            onClick={runRouteExplore}
            className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
          >
            <Train className="h-3.5 w-3.5" />
            {routeLoading ? 'Finding path...' : 'Find Verified Metro Route'}
          </button>

          {routeResult && !routeResult.found && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
              {routeResult.message}
            </div>
          )}

          {routeResult?.found && (
            <div className="space-y-3 border-t border-slate-200 pt-4">
              <div className="text-xs font-semibold text-slate-800">
                {routeResult.interchanges === 0
                  ? 'Direct Metro Route'
                  : `1 Interchange at ${routeResult.interchange_station}`}
              </div>
              {routeResult.legs.map((leg: any, idx: number) => (
                <div key={idx} className="rounded-lg border border-slate-200 p-3">
                  <div className="flex items-center gap-2 text-xs font-bold text-slate-900">
                    <span className="inline-block h-3 w-3 rounded-full" style={{ backgroundColor: leg.color }} />
                    <span>{leg.line_name}</span>
                    <span className="ml-auto font-normal text-slate-500">{leg.stops.length} stops</span>
                  </div>
                  <div className="mt-2 flex flex-wrap items-center gap-1.5 text-[11px] text-slate-700">
                    {leg.stops.map((st: any, sIdx: number) => (
                      <span key={st.facility_id} className="inline-flex items-center gap-1">
                        <span className="rounded bg-slate-100 px-1.5 py-0.5">{st.name_en}</span>
                        {sIdx < leg.stops.length - 1 && <ArrowRight className="h-3 w-3 text-slate-400" />}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Infrastructure Timeline */}
      {tab === 'timeline' && (
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="mb-4 text-sm font-bold text-slate-900">India Metro Network Opening Timeline (1984 – 2025)</h2>
          <ol className="space-y-3 border-l-2 border-teal-700 pl-4">
            {timelineSorted.map((n) => (
              <li key={n.code} className="relative text-xs">
                <div className="flex items-center gap-2">
                  <GitCommitHorizontal className="h-3.5 w-3.5 text-teal-700" />
                  <span className="rounded bg-teal-50 px-1.5 py-0.5 font-mono font-bold text-teal-900">
                    {n.opening_year}
                  </span>
                  <span className="font-semibold text-slate-900">{n.city_name}</span>
                  <span className="text-slate-500">— {n.name_en} ({n.line_count} lines)</span>
                </div>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
