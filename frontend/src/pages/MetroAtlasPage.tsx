import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Box, ExternalLink, GitCommitHorizontal, MapPin, Train, ArrowRight } from 'lucide-react';
import { Metro3DMap } from '../components/Metro3DMap';
import { api } from '../lib/api';
import { formatIndianNumber } from '../lib/format';
import { Metro3DNetworkResponse } from '../types';

export function MetroAtlasPage() {
  const [networks, setNetworks] = useState<any[]>([]);
  const [coverage, setCoverage] = useState<any | null>(null);
  const [expansion, setExpansion] = useState<any[]>([]);
  const [stationEvidence, setStationEvidence] = useState<any[]>([]);
  const [rollingStock, setRollingStock] = useState<any[]>([]);
  const [manufacturingFacilities, setManufacturingFacilities] = useState<any[]>([]);
  const [engineeringCentres, setEngineeringCentres] = useState<any[]>([]);
  const [technologyPartnerships, setTechnologyPartnerships] = useState<any[]>([]);
  const [tab, setTab] = useState<'3d' | 'explorer' | 'timeline' | 'route' | 'engineering'>('3d');
  const [selected3DCity, setSelected3DCity] = useState<string>('GTFS-DELHI');
  const [metro3D, setMetro3D] = useState<Metro3DNetworkResponse | null>(null);
  const [loading3D, setLoading3D] = useState(false);
  const [selected3DLineId, setSelected3DLineId] = useState<number | null>(null);
  const [selected3DStation, setSelected3DStation] = useState<Record<string, string | number | boolean | null> | null>(null);
  const [theme3D, setTheme3D] = useState<'light' | 'dark'>('light');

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
    api.getMetroExpansion().then((r) => setExpansion(r.items)).catch(() => {});
    api.getMetroStationEvidence().then((r) => setStationEvidence(r.items)).catch(() => {});
    api.getMetroRollingStock().then((r) => setRollingStock(r.items)).catch(() => {});
    api.getMetroManufacturingFacilities().then((r) => setManufacturingFacilities(r.items)).catch(() => {});
    api.getMetroEngineeringCentres().then((r) => setEngineeringCentres(r.items)).catch(() => {});
    api.getMetroTechnologyPartnerships().then((r) => setTechnologyPartnerships(r.items)).catch(() => {});
  }, []);

  useEffect(() => {
    if (!selected3DCity) return;
    setLoading3D(true);
    setSelected3DLineId(null);
    setSelected3DStation(null);
    api
      .getMetro3DNetwork(selected3DCity)
      .then(setMetro3D)
      .catch(() => setMetro3D(null))
      .finally(() => setLoading3D(false));
  }, [selected3DCity]);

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
      <div className="flex flex-wrap gap-2 border-b border-stone-300 pb-2">
        {[
          { id: '3d', label: '3D Interactive Map' },
          { id: 'explorer', label: 'Network Explorer & Compare' },
          { id: 'route', label: 'Metro Route Explorer' },
          { id: 'timeline', label: 'Infrastructure Timeline' },
          { id: 'engineering', label: 'Expansion & Engineering' },
        ].map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id as '3d' | 'explorer' | 'timeline' | 'route' | 'engineering')}
            className={`border px-3 py-1.5 text-xs font-semibold ${
              tab === item.id ? 'border-stone-900 bg-stone-900 text-white' : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-50'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {/* Tab 0: Interactive 3D Metro Map */}
      {tab === '3d' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border border-stone-300 bg-[#FAF7F0] p-3">
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="mr-1 inline-flex items-center gap-1 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <Box className="h-3.5 w-3.5 text-teal-800" />
                Select City (3D):
              </span>
              {networks.map((n) => (
                <button
                  key={n.code}
                  type="button"
                  onClick={() => setSelected3DCity(n.code)}
                  className={`border px-2 py-1 text-[11px] font-medium ${
                    selected3DCity === n.code
                      ? 'border-teal-800 bg-teal-800 text-white'
                      : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-100'
                  }`}
                >
                  {n.city_name} ({n.line_count})
                </button>
              ))}
            </div>
            <button
              type="button"
              onClick={() => setTheme3D(theme3D === 'light' ? 'dark' : 'light')}
              className="border border-stone-300 bg-white px-2.5 py-1 text-[11px] font-semibold text-stone-800 hover:bg-stone-100"
            >
              {theme3D === 'light' ? 'Dark 3D' : 'Light 3D'}
            </button>
          </div>

          {loading3D && (
            <div className="border border-stone-300 bg-white p-10 text-center text-sm text-stone-500">
              Loading 3D Metro alignment and OSM structural tags...
            </div>
          )}

          {!loading3D && metro3D && (
            <div className="grid gap-4 lg:grid-cols-12">
              <div className="space-y-3 lg:col-span-8">
                <Metro3DMap
                  data={metro3D}
                  theme={theme3D}
                  selectedServiceId={selected3DLineId}
                  onSelectStation={setSelected3DStation}
                />
                <div className="border border-amber-200 bg-[#FAF7F0] px-3 py-2 text-[11px] text-stone-600">
                  <strong>Methodology &amp; Honesty Note:</strong> {metro3D.elevation_disclaimer}
                </div>
              </div>

              <div className="space-y-3 lg:col-span-4">
                {/* Elevation Evidence Breakdown */}
                <div className="border border-stone-300 bg-white p-3.5">
                  <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-500">
                    {metro3D.city_name} · OSM Evidence Breakdown
                  </div>
                  <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">Stations</div>
                      <div className="font-mono text-base font-bold text-stone-900">{metro3D.stats.total_stations}</div>
                    </div>
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">Interchanges</div>
                      <div className="font-mono text-base font-bold text-amber-800">{metro3D.stats.interchange_count}</div>
                    </div>
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">OSM Elevated</div>
                      <div className="font-mono text-sm font-bold text-teal-800">{metro3D.stats.osm_elevated_count}</div>
                    </div>
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">OSM Underground</div>
                      <div className="font-mono text-sm font-bold text-blue-900">{metro3D.stats.osm_underground_count}</div>
                    </div>
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">Wheelchair Tagged</div>
                      <div className="font-mono text-sm font-bold text-emerald-700">{metro3D.stats.wheelchair_tagged_count}</div>
                    </div>
                    <div className="border border-stone-200 bg-stone-50 p-2">
                      <div className="text-[10px] text-stone-500">Elevation Unverified</div>
                      <div className="font-mono text-sm font-bold text-stone-600">{metro3D.stats.unverified_elevation_count}</div>
                    </div>
                  </div>
                </div>

                {/* Clicked 3D Station Details */}
                {selected3DStation && (
                  <div className="border border-teal-700 bg-teal-50/40 p-3.5 text-xs">
                    <div className="font-mono text-[10px] font-bold uppercase text-teal-900">Selected 3D Station</div>
                    <div className="mt-1 font-serif text-base font-bold text-stone-900">{String(selected3DStation.name_en)}</div>
                    <div className="text-stone-700">{String(selected3DStation.line_names)}</div>
                    <div className="mt-1 text-[11px] text-stone-600">
                      Evidence: {String(selected3DStation.elevation_evidence)}
                      {selected3DStation.osm_layer ? ` (layer ${String(selected3DStation.osm_layer)})` : ''}
                      {selected3DStation.wheelchair ? ` · Wheelchair: ${String(selected3DStation.wheelchair)}` : ''}
                    </div>
                  </div>
                )}

                {/* Lines Filter List */}
                <div className="border border-stone-300 bg-white p-3.5">
                  <div className="mb-2 flex items-center justify-between">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-500">
                      Operational Lines ({metro3D.lines.length})
                    </span>
                    {selected3DLineId && (
                      <button
                        type="button"
                        onClick={() => setSelected3DLineId(null)}
                        className="text-[11px] font-semibold text-teal-800 hover:underline"
                      >
                        Show all
                      </button>
                    )}
                  </div>
                  <div className="max-h-60 space-y-1.5 overflow-y-auto pr-1">
                    {metro3D.lines.map((ln) => (
                      <button
                        key={ln.service_id}
                        type="button"
                        onClick={() => setSelected3DLineId(selected3DLineId === ln.service_id ? null : ln.service_id)}
                        className={`flex w-full items-center justify-between border px-2.5 py-2 text-left text-xs ${
                          selected3DLineId === ln.service_id ? 'border-stone-900 bg-stone-100' : 'border-stone-200 bg-white hover:border-stone-400'
                        }`}
                      >
                        <div className="flex min-w-0 items-center gap-2">
                          <span className="h-3 w-3 shrink-0" style={{ backgroundColor: ln.color }} />
                          <span className="truncate font-semibold text-stone-900">{ln.line_name}</span>
                        </div>
                        <span className="ml-2 shrink-0 font-mono text-[10px] text-stone-500">
                          {ln.stop_count} stns · ~{ln.approx_length_km} km
                        </span>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Under Construction / Planned Corridors (strictly separated) */}
                {metro3D.future_corridors.length > 0 && (
                  <div className="border border-rose-200 bg-rose-50/40 p-3.5 text-xs">
                    <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-rose-900">
                      Under Construction / Planned ({metro3D.future_corridors.length})
                    </div>
                    <div className="mt-1.5 max-h-36 space-y-1 overflow-y-auto">
                      {metro3D.future_corridors.slice(0, 6).map((fc, idx) => (
                        <div key={idx} className="border-b border-rose-100 pb-1 last:border-b-0">
                          <div className="font-medium text-stone-900">{fc.corridor_name || fc.line_name || fc.name}</div>
                          <div className="text-[10px] text-stone-600">{fc.status || fc.project_status || 'Planned / DPR'}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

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


      {/* Tab 4: Evidence-backed expansion and rolling stock */}
      {tab === 'engineering' && (
        <div className="space-y-5">
          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-sm font-bold text-slate-900">Future corridors & project evidence</h2>
                <p className="mt-1 max-w-3xl text-xs leading-5 text-slate-600">
                  Approved projects, DPR-stage proposals and reported studies are kept separate. These records are not drawn as tracks until their official alignment geometry is acquired and verified.
                </p>
              </div>
              <span className="rounded-full bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-900">
                {expansion.length} evidence records
              </span>
            </div>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-xs">
                <thead className="border-b border-slate-200 text-slate-500">
                  <tr>
                    <th className="py-2 pr-3">City</th>
                    <th className="py-2 pr-3">Corridor</th>
                    <th className="py-2 pr-3">Length</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2 pr-3">Geometry</th>
                    <th className="py-2">Evidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {expansion.map((item) => (
                    <tr key={item.project_id}>
                      <td className="py-2.5 pr-3 font-semibold text-slate-900">{item.city}</td>
                      <td className="py-2.5 pr-3">
                        <div className="font-medium text-slate-900">{item.corridor_name}</div>
                        <div className="mt-0.5 text-[10px] text-slate-500">{item.project_name}</div>
                      </td>
                      <td className="py-2.5 pr-3 font-mono">{item.length_km ? `${Number(item.length_km).toFixed(2)} km` : '—'}</td>
                      <td className="py-2.5 pr-3">
                        <span className={`rounded-full px-2 py-1 text-[10px] font-semibold ${item.status === 'approved' ? 'bg-emerald-50 text-emerald-800' : item.status === 'under_construction' ? 'bg-sky-50 text-sky-800' : 'bg-amber-50 text-amber-900'}`}>
                          {String(item.status || 'unknown').replace(/_/g, ' ')}
                        </span>
                      </td>
                      <td className="py-2.5 pr-3 text-slate-600">{String(item.geometry_status || 'not acquired').replace(/_/g, ' ')}</td>
                      <td className="py-2.5">
                        {item.source_url ? <a href={item.source_url} target="_blank" rel="noreferrer" className="text-amber-800 hover:underline">Open source ↗</a> : '—'}
                        <div className="mt-0.5 text-[10px] text-slate-500">Grade {item.confidence || '—'} · {item.document_status || 'source pending'}</div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-sm font-bold text-slate-900">Official station sequence evidence</h2>
                <p className="mt-1 text-xs text-slate-600">Station names transcribed from official project maps and operator pages. Coordinates have not been geocoded, so these are evidence records, not map pins.</p>
              </div>
              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[11px] font-semibold text-slate-700">{stationEvidence.length} station labels</span>
            </div>
            <div className="mt-4 grid gap-4 lg:grid-cols-3">
              {Array.from(new Map(stationEvidence.map((item) => [item.corridor_id, item])).values()).map((corridor) => {
                const items = stationEvidence
                  .filter((item) => item.corridor_id === corridor.corridor_id)
                  .sort((a, b) => Number(a.station_order) - Number(b.station_order));
                const sourceUrl = items[0]?.source_url;
                const statusLabel = String(corridor.project_status || '').replace(/_/g, ' ');
                return (
                  <div key={corridor.corridor_id} className="rounded-lg border border-slate-200 border-l-4 border-l-amber-600 p-3">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <h3 className="text-xs font-semibold text-slate-900">{corridor.city} · {corridor.corridor_name}</h3>
                        <p className="mt-1 text-[10px] capitalize text-slate-500">{statusLabel}</p>
                      </div>
                      <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] text-slate-600">{items.length} records</span>
                    </div>
                    <ol className="mt-3 grid gap-x-3 gap-y-1 sm:grid-cols-2">
                      {items.map((item) => (
                        <li key={item.record_id} className="flex items-start gap-2 text-[11px]">
                          <span className="w-5 shrink-0 font-mono text-slate-400">{item.station_order}</span>
                          <span className="text-slate-700">{item.station_name}</span>
                          {item.station_role !== 'Metro station' && <span className="ml-auto text-[9px] font-medium text-amber-800">{item.station_role}</span>}
                        </li>
                      ))}
                    </ol>
                    {corridor.verification_notes && (
                      <p className="mt-3 text-[10px] leading-4 text-amber-800">{corridor.verification_notes}</p>
                    )}
                    {sourceUrl && <a href={sourceUrl} target="_blank" rel="noreferrer" className="mt-2 inline-block text-[10px] text-amber-800 hover:underline">Open primary source ↗</a>}
                  </div>
                );
              })}
            </div>
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="text-sm font-bold text-slate-900">Who builds India's metro trains?</h2>
            <p className="mt-1 text-xs text-slate-600">Supplier, OEM country and physical assembly location are separate fields. Unknown locations are deliberately not inferred.</p>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-xs">
                <thead className="border-b border-slate-200 text-slate-500">
                  <tr>
                    <th className="py-2 pr-3">City / line</th>
                    <th className="py-2 pr-3">Manufacturer</th>
                    <th className="py-2 pr-3">OEM country</th>
                    <th className="py-2 pr-3">Trainsets / cars</th>
                    <th className="py-2 pr-3">Manufacturing location</th>
                    <th className="py-2">Evidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {rollingStock.map((item) => (
                    <tr key={item.record_id}>
                      <td className="py-2.5 pr-3"><div className="font-semibold text-slate-900">{item.city}</div><div className="text-[10px] text-slate-500">{item.metro_line_or_project}</div></td>
                      <td className="py-2.5 pr-3 font-medium">{item.manufacturer}</td>
                      <td className="py-2.5 pr-3">{item.manufacturer_country}</td>
                      <td className="py-2.5 pr-3 font-mono">{item.trainsets || '—'} / {item.coaches || '—'}</td>
                      <td className="py-2.5 pr-3">{item.manufacturing_location || 'Not verified'}{item.manufacturing_country ? `, ${item.manufacturing_country}` : ''}</td>
                      <td className="py-2.5">{item.source_url ? <a href={item.source_url} target="_blank" rel="noreferrer" className="text-amber-800 hover:underline">Source ↗</a> : '—'}<div className="text-[10px] text-slate-500">Grade {item.confidence || '—'}</div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <div className="grid gap-4 lg:grid-cols-2">
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h2 className="text-sm font-bold text-slate-900">Manufacturing facilities</h2>
              <div className="mt-3 space-y-3">
                {manufacturingFacilities.map((item) => (
                  <div key={item.facility_id} className="border-b border-slate-100 pb-3 last:border-0">
                    <div className="flex items-start justify-between gap-2">
                      <div className="text-xs font-semibold text-slate-900">{item.facility_name}</div>
                      <span className="text-[10px] text-slate-500">{String(item.status).replace(/_/g, ' ')}</span>
                    </div>
                    <div className="mt-1 text-[11px] text-slate-600">{item.manufacturer} · {item.city}, {item.state}</div>
                    <div className="mt-1 text-[10px] text-slate-500">{item.capability}</div>
                  </div>
                ))}
              </div>
            </section>
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h2 className="text-sm font-bold text-slate-900">Engineering & design centres</h2>
              <p className="mt-1 text-[10px] text-slate-500">Design capability is shown separately from physical train manufacturing.</p>
              <div className="mt-3 space-y-3">
                {engineeringCentres.map((item) => (
                  <div key={item.centre_id} className="border-b border-slate-100 pb-3 last:border-0">
                    <div className="text-xs font-semibold text-slate-900">{item.centre_name}</div>
                    <div className="mt-1 text-[11px] text-slate-600">{item.company} · {item.city}, {item.state}</div>
                    <div className="mt-1 text-[10px] text-slate-500">{item.functions}</div>
                    {item.source_url && <a href={item.source_url} target="_blank" rel="noreferrer" className="mt-1 inline-block text-[10px] text-amber-800 hover:underline">Evidence ↗</a>}
                  </div>
                ))}
              </div>
            </section>
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h2 className="text-sm font-bold text-slate-900">Technology & component partnerships</h2>
              <div className="mt-3 space-y-3">
                {technologyPartnerships.map((item) => (
                  <div key={item.partnership_id} className="border-b border-slate-100 pb-3 last:border-0">
                    <div className="text-xs font-semibold text-slate-900">{item.indian_company} + {item.foreign_partner}</div>
                    <div className="mt-1 text-[11px] text-slate-600">{item.metro_project} · {item.partner_country}</div>
                    <div className="mt-1 text-[10px] text-slate-500">{item.technology_or_component}</div>
                    {item.evidence_url && <a href={item.evidence_url} target="_blank" rel="noreferrer" className="mt-1 inline-block text-[10px] text-amber-800 hover:underline">Contract / announcement ↗</a>}
                  </div>
                ))}
              </div>
            </section>
          </div>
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
