import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, Bus, ExternalLink, FileText, Map as MapIcon, Search } from 'lucide-react';
import { api } from '../lib/api';
import { formatIndianNumber } from '../lib/format';
import {
  BusGtfsFeedItem,
  BusGtfsReportResponse,
  BusOrganizationItem,
  BusOverviewResponse,
  BusStateTrackerItem,
} from '../types';

export function BusAtlasPage() {
  const [overview, setOverview] = useState<BusOverviewResponse | null>(null);
  const [states, setStates] = useState<BusStateTrackerItem[]>([]);
  const [orgs, setOrgs] = useState<BusOrganizationItem[]>([]);
  const [feeds, setFeeds] = useState<BusGtfsFeedItem[]>([]);
  const [gtfsReport, setGtfsReport] = useState<BusGtfsReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [tab, setTab] = useState<'states' | 'orgs' | 'gtfs' | 'sources'>('states');
  const [unitFilter, setUnitFilter] = useState<'all' | 'State' | 'UT'>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [search, setSearch] = useState('');

  useEffect(() => {
    Promise.all([
      api.getBusOverview().then(setOverview),
      api.getBusStates().then((r) => setStates(r.items)),
      api.getBusOrganizations().then((r) => setOrgs(r.items)),
      api.getBusGtfsFeeds().then((r) => setFeeds(r.items)),
      api.getBusGtfsReport().then(setGtfsReport),
    ])
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load bus atlas'))
      .finally(() => setLoading(false));
  }, []);

  const filteredStates = useMemo(() => {
    const q = search.trim().toLowerCase();
    return states.filter((s) => {
      if (unitFilter !== 'all' && s.unit_type !== unitFilter) return false;
      if (!q) return true;
      return (
        s.state_ut.toLowerCase().includes(q) ||
        s.organization_codes.toLowerCase().includes(q) ||
        s.recent_update_2024_26.toLowerCase().includes(q)
      );
    });
  }, [states, unitFilter, search]);

  const filteredOrgs = useMemo(() => {
    const q = search.trim().toLowerCase();
    return orgs.filter((o) => {
      if (categoryFilter !== 'all' && o.ownership_category !== categoryFilter) return false;
      if (!q) return true;
      return (
        o.name.toLowerCase().includes(q) ||
        o.code.toLowerCase().includes(q) ||
        o.state_ut.toLowerCase().includes(q)
      );
    });
  }, [orgs, categoryFilter, search]);

  const filteredFeeds = useMemo(() => {
    const q = search.trim().toLowerCase();
    const rows = gtfsReport?.feeds || [];
    if (!q) return rows;
    return rows.filter(
      (f) =>
        f.feed_id.toLowerCase().includes(q) ||
        (f.name || '').toLowerCase().includes(q) ||
        (f.state || '').toLowerCase().includes(q)
    );
  }, [gtfsReport, search]);

  const topStatesByDbFacilities = useMemo(() => {
    return [...states]
      .sort((a, b) => (Number(b.db_bus_facilities) || 0) - (Number(a.db_bus_facilities) || 0))
      .slice(0, 10);
  }, [states]);
  const maxDbFac = Math.max(1, ...topStatesByDbFacilities.map((s) => Number(s.db_bus_facilities) || 0));

  const maxTopFleet = useMemo(() => {
    const arr = overview?.top_states_by_morth_fleet_2022 || [];
    return Math.max(1, ...arr.map((s) => Number(s.morth_fleet_held_2021_22) || 0));
  }, [overview]);

  const categories = overview ? Object.keys(overview.organizations_by_category) : [];
  const fy22 = overview?.morth_3yr_totals.find((r) => r.fy === '2021-22');

  return (
    <div className="mx-auto max-w-[1440px] space-y-7 px-4 py-6 sm:px-6 lg:px-8">
      {/* Editorial Header */}
      <div className="flex flex-col justify-between gap-4 border-b border-stone-300 pb-5 md:flex-row md:items-end">
        <div>
          <div className="mb-1.5 flex items-center gap-2 font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-amber-800">
            <span className="inline-block h-px w-6 bg-amber-700" />
            All India · 28 States &amp; 8 Union Territories
          </div>
          <h1 className="font-serif text-2xl font-bold tracking-tight text-stone-900 sm:text-3xl">
            National Government Bus Transport Atlas
          </h1>
          <p className="mt-1.5 max-w-3xl text-sm text-stone-600">
            Complete 36-unit research tracker covering <strong>68 government bus organizations</strong>, anchored by the
            official 151-page <strong>MoRTH SRTU Performance Review (2019–20 to 2021–22)</strong>, 2024–26 state updates,
            and <strong>80 indexed GTFS bus feeds</strong>.
          </p>
        </div>
        <Link
          to="/?mode=bus"
          className="inline-flex shrink-0 items-center gap-2 border border-stone-900 bg-stone-900 px-4 py-2.5 text-xs font-semibold text-white hover:bg-stone-800"
        >
          <MapIcon className="h-4 w-4" />
          Explore Bus Map
        </Link>
      </div>

      {loading && (
        <div className="border border-stone-300 bg-white p-10 text-center text-sm text-stone-500">
          Loading national government bus atlas data...
        </div>
      )}

      {error && (
        <div className="border border-rose-300 bg-rose-50 p-4 text-sm text-rose-900">{error}</div>
      )}

      {!loading && !error && overview && (
        <>
          {/* National Official KPI Strip */}
          <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <span>MoRTH Fleet Held (FY 2021-22)</span>
                <Bus className="h-4 w-4 text-amber-800" />
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {fy22 ? formatIndianNumber(fy22.fleet_held) : '—'}
              </div>
              <div className="mt-1 text-xs text-stone-600">
                {fy22 ? `${formatIndianNumber(fy22.fleet_operated)} operated (${fy22.utilization_pct}%)` : ''}
              </div>
              <div className="mt-2 border-t border-stone-300 pt-1.5 font-mono text-[10px] text-stone-500">
                58 reporting SRTUs · MoRTH Annex I p.90
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                Organizations Catalogued
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {overview.organizations_catalogued}
              </div>
              <div className="mt-1 text-xs text-stone-600">
                {overview.db_bus_operators} synced in DB (up from 1)
              </div>
              <div className="mt-2 border-t border-stone-300 pt-1.5 font-mono text-[10px] text-stone-500">
                58 MoRTH + 10 non-reporting / UT / revived
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                Bus Depots &amp; Stations in DB
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {formatIndianNumber(overview.db_bus_facilities)}
              </div>
              <div className="mt-1 text-xs text-stone-700">
                <strong>{formatIndianNumber(overview.db_bus_depots || 0)}</strong> depots ·{' '}
                <strong>{formatIndianNumber(overview.db_bus_terminals || 0)}</strong> terminals
              </div>
              <div className="mt-2 border-t border-stone-300 pt-1.5 font-mono text-[10px] text-stone-500">
                {overview.db_states_with_bus_facilities}/36 units · 0 in {overview.db_states_missing_bus_facilities.join(', ') || 'None'}
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                GTFS Bus Feeds Ingested
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-teal-900">
                {overview.gtfs_feeds_ingested || 0}/{overview.gtfs_bus_feeds_indexed}
              </div>
              <div className="mt-1 text-xs text-stone-700">
                {formatIndianNumber(overview.gtfs_total_stops_scanned || 0)} stops · {formatIndianNumber(overview.gtfs_total_routes || 0)} routes
              </div>
              <div className="mt-2 border-t border-stone-300 pt-1.5 font-mono text-[10px] text-stone-500">
                {formatIndianNumber(overview.gtfs_total_trips || 0)} scheduled trips scanned
              </div>
            </div>
          </section>

          {/* Two Editorial Visual Charts: 3-Year MoRTH Trend + Top 10 States */}
          <section className="grid gap-6 lg:grid-cols-12">
            <div className="border border-stone-300 bg-white p-5 lg:col-span-5">
              <h2 className="font-serif text-base font-bold text-stone-900">
                MoRTH 58-SRTU 3-Year Fleet Held vs. Operated
              </h2>
              <p className="text-[11px] text-stone-500">
                Official Annexure I totals (excludes non-reporting states / private operators)
              </p>
              <svg viewBox="0 0 360 190" className="mt-4 w-full" role="img" aria-label="MoRTH 3-year fleet held and operated chart">
                {overview.morth_3yr_totals.map((yr, idx) => {
                  const x = 34 + idx * 112;
                  const maxVal = 160000;
                  const hHeld = (yr.fleet_held / maxVal) * 120;
                  const hOp = (yr.fleet_operated / maxVal) * 120;
                  return (
                    <g key={yr.fy}>
                      <rect x={x} y={145 - hHeld} width={34} height={hHeld} fill="#D6D3D1" />
                      <rect x={x + 36} y={145 - hOp} width={34} height={hOp} fill="#B45309" />
                      <text x={x + 17} y={140 - hHeld} textAnchor="middle" className="fill-stone-600 text-[9px] font-semibold">
                        {(yr.fleet_held / 1000).toFixed(1)}k
                      </text>
                      <text x={x + 53} y={140 - hOp} textAnchor="middle" className="fill-amber-900 text-[9px] font-bold">
                        {(yr.fleet_operated / 1000).toFixed(1)}k
                      </text>
                      <text x={x + 35} y={162} textAnchor="middle" className="fill-stone-800 text-[10.5px] font-semibold">
                        FY {yr.fy}
                      </text>
                      <text x={x + 35} y={176} textAnchor="middle" className="fill-stone-500 text-[9.5px]">
                        {yr.utilization_pct}% util.
                      </text>
                    </g>
                  );
                })}
                <line x1="16" y1="145" x2="344" y2="145" stroke="#A8A29E" strokeWidth="1.2" />
              </svg>
              <div className="mt-2 flex items-center gap-4 text-[10.5px] text-stone-600">
                <span className="inline-flex items-center gap-1.5"><span className="inline-block h-2.5 w-2.5 bg-stone-300" />Avg Fleet Held</span>
                <span className="inline-flex items-center gap-1.5"><span className="inline-block h-2.5 w-2.5 bg-amber-700" />Avg Fleet Operated</span>
              </div>
            </div>

            <div className="border border-stone-300 bg-white p-5 lg:col-span-7">
              <h2 className="font-serif text-base font-bold text-stone-900">
                Top 10 States / UTs by Official MoRTH Fleet Held (FY 2021–22)
              </h2>
              <p className="text-[11px] text-stone-500">
                Table 6.1, MoRTH SRTU Review — Maharashtra (16.56%), Karnataka (16.41%), Tamil Nadu (13.67%) lead
              </p>
              <div className="mt-3 space-y-2">
                {overview.top_states_by_morth_fleet_2022.map((s) => {
                  const val = Number(s.morth_fleet_held_2021_22) || 0;
                  const pct = (val / maxTopFleet) * 100;
                  return (
                    <div key={s.state_ut} className="flex items-center gap-2 text-xs">
                      <span className="w-32 shrink-0 truncate font-medium text-stone-800">{s.state_ut}</span>
                      <div className="h-2.5 flex-1 bg-stone-100">
                        <div className="h-full bg-amber-700" style={{ width: `${pct}%` }} />
                      </div>
                      <span className="w-16 text-right font-mono font-semibold text-stone-900">
                        {formatIndianNumber(val)}
                      </span>
                      <span className="w-16 text-right font-mono text-[10px] text-stone-500">
                        {s.morth_buses_per_10lakh_2022}/10L
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </section>

          {/* Top 10 States by DB Geocoded Bus Depots, Terminals & Stands */}
          <section className="border border-stone-300 bg-white p-5">
            <h2 className="font-serif text-base font-bold text-stone-900">
              Top 10 States by Geocoded Bus Stations, Depots &amp; Terminals in BharatMarg DB
            </h2>
            <p className="text-[11px] text-stone-500">
              Combined deduplicated GTFS Bus Depots/Terminals ({formatIndianNumber((overview.db_bus_depots || 0) + (overview.db_bus_terminals || 0))}) + OSM Bus Stands (excluding 16 flagged ZuPeshawar records)
            </p>
            <div className="mt-3 grid gap-2 sm:grid-cols-2">
              {topStatesByDbFacilities.map((s) => {
                const val = Number(s.db_bus_facilities) || 0;
                const pct = (val / maxDbFac) * 100;
                return (
                  <div key={s.state_ut} className="flex items-center gap-2 text-xs">
                    <span className="w-32 shrink-0 truncate font-medium text-stone-800">{s.state_ut}</span>
                    <div className="h-2.5 flex-1 bg-stone-100">
                      <div className="h-full bg-teal-700" style={{ width: `${pct}%` }} />
                    </div>
                    <span className="w-14 text-right font-mono font-semibold text-stone-900">
                      {formatIndianNumber(val)}
                    </span>
                  </div>
                );
              })}
            </div>
          </section>

          {/* Sub-Navigation & Filter Bar */}
          <div className="flex flex-col gap-3 border-b border-stone-300 pb-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap gap-1.5">
              {[
                { id: 'states', label: `36 States & UTs Tracker (${states.length})` },
                { id: 'orgs', label: `68 Organizations (${orgs.length})` },
                { id: 'gtfs', label: `GTFS Bus Feeds (${feeds.length})` },
                { id: 'sources', label: 'Sources & Audit' },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setTab(t.id as 'states' | 'orgs' | 'gtfs' | 'sources')}
                  className={`border px-3 py-1.5 text-xs font-semibold ${
                    tab === t.id
                      ? 'border-stone-900 bg-stone-900 text-white'
                      : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-50'
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {tab !== 'sources' && (
              <div className="flex items-center gap-2">
                {tab === 'states' && (
                  <select
                    value={unitFilter}
                    onChange={(e) => setUnitFilter(e.target.value as 'all' | 'State' | 'UT')}
                    className="border border-stone-300 bg-white px-2.5 py-1.5 text-xs"
                  >
                    <option value="all">All 36 Units</option>
                    <option value="State">28 States</option>
                    <option value="UT">8 UTs</option>
                  </select>
                )}
                {tab === 'orgs' && (
                  <select
                    value={categoryFilter}
                    onChange={(e) => setCategoryFilter(e.target.value)}
                    className="border border-stone-300 bg-white px-2.5 py-1.5 text-xs"
                  >
                    <option value="all">All Ownership Types</option>
                    {categories.map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                )}
                <div className="relative">
                  <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-stone-400" />
                  <input
                    type="text"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder="Search state, operator..."
                    className="w-48 border border-stone-300 bg-white py-1.5 pl-8 pr-2.5 text-xs"
                  />
                </div>
              </div>
            )}
          </div>

          {/* Tab 1: 36 States & UTs Research Tracker */}
          {tab === 'states' && (
            <div className="overflow-x-auto border border-stone-300 bg-white">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-stone-300 bg-[#FAF7F0] text-stone-600">
                  <tr>
                    <th className="px-3 py-2.5">State / UT</th>
                    <th className="px-3 py-2.5">Type</th>
                    <th className="px-3 py-2.5">Organizations</th>
                    <th className="px-3 py-2.5 text-right">MoRTH 2021-22</th>
                    <th className="px-3 py-2.5 text-right">Buses/10L</th>
                    <th className="px-3 py-2.5 text-right">DB Fac.</th>
                    <th className="px-3 py-2.5 text-right">GTFS</th>
                    <th className="px-3 py-2.5">2024–26 Update &amp; Remaining Gap</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-200">
                  {filteredStates.map((s) => (
                    <tr key={s.state_ut} className="align-top hover:bg-stone-50">
                      <td className="px-3 py-2.5 font-semibold text-stone-900">{s.state_ut}</td>
                      <td className="px-3 py-2.5 font-mono text-[10px] text-stone-500">{s.unit_type}</td>
                      <td className="px-3 py-2.5 text-stone-700">
                        <span className="font-mono font-semibold">{s.organizations_discovered}</span>{' '}
                        <span className="text-[11px] text-stone-500">{s.organization_codes}</span>
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono font-semibold text-stone-900">
                        {s.morth_fleet_held_2021_22 === 'NIL' ? (
                          <span className="text-stone-400">NIL</span>
                        ) : (
                          formatIndianNumber(Number(s.morth_fleet_held_2021_22))
                        )}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-stone-700">
                        {s.morth_buses_per_10lakh_2022}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-stone-700">
                        {Number(s.db_bus_facilities) === 0 ? (
                          <span className="text-rose-700 font-semibold">0</span>
                        ) : (
                          formatIndianNumber(Number(s.db_bus_facilities))
                        )}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-teal-800">
                        {s.gtfs_bus_feeds_indexed}
                      </td>
                      <td className="min-w-[260px] px-3 py-2.5 text-[11px]">
                        <div className="text-stone-800">{s.recent_update_2024_26}</div>
                        <div className="mt-0.5 text-amber-900">Gap: {s.remaining_research_gaps}</div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Tab 2: 68 Government Bus Organizations */}
          {tab === 'orgs' && (
            <div className="overflow-x-auto border border-stone-300 bg-white">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-stone-300 bg-[#FAF7F0] text-stone-600">
                  <tr>
                    <th className="px-3 py-2.5">Code / Name</th>
                    <th className="px-3 py-2.5">State / UT</th>
                    <th className="px-3 py-2.5">Ownership</th>
                    <th className="px-3 py-2.5 text-right">FY 19–20</th>
                    <th className="px-3 py-2.5 text-right">FY 21–22 Held</th>
                    <th className="px-3 py-2.5 text-right">Operated</th>
                    <th className="px-3 py-2.5 text-right">Util. %</th>
                    <th className="px-3 py-2.5">Depots &amp; Notes</th>
                    <th className="px-3 py-2.5">Portal</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-200">
                  {filteredOrgs.map((o) => (
                    <tr key={o.code} className="align-top hover:bg-stone-50">
                      <td className="px-3 py-2.5">
                        <div className="font-semibold text-stone-900">{o.name}</div>
                        <div className="font-mono text-[10px] text-stone-500">{o.code}</div>
                      </td>
                      <td className="px-3 py-2.5 text-stone-700">{o.state_ut}</td>
                      <td className="px-3 py-2.5">
                        <span className="border border-stone-200 bg-stone-50 px-1.5 py-0.5 text-[10px] font-medium text-stone-700">
                          {o.ownership_category}
                        </span>
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-stone-600">
                        {o.fleet_held_2019_20 !== null ? formatIndianNumber(o.fleet_held_2019_20) : '—'}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono font-semibold text-stone-900">
                        {o.fleet_held_2021_22 !== null ? formatIndianNumber(o.fleet_held_2021_22) : 'NR'}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-stone-700">
                        {o.fleet_operated_2021_22 !== null ? formatIndianNumber(o.fleet_operated_2021_22) : '—'}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-stone-700">
                        {o.utilization_pct_2021_22 !== null ? `${o.utilization_pct_2021_22}%` : '—'}
                      </td>
                      <td className="max-w-[240px] px-3 py-2.5 text-[11px] text-stone-600">
                        {o.depot_infrastructure_note}
                      </td>
                      <td className="px-3 py-2.5">
                        {o.official_url ? (
                          <a
                            href={o.official_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 font-medium text-blue-800 hover:underline"
                          >
                            Link <ExternalLink className="h-3 w-3" />
                          </a>
                        ) : (
                          '—'
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Tab 3: Ingested GTFS Bus Feeds Matrix */}
          {tab === 'gtfs' && (
            <div className="overflow-x-auto border border-stone-300 bg-white">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-stone-300 bg-[#FAF7F0] text-stone-600">
                  <tr>
                    <th className="px-3 py-2.5">Feed ID</th>
                    <th className="px-3 py-2.5">Name</th>
                    <th className="px-3 py-2.5">State</th>
                    <th className="px-3 py-2.5 text-right">Stops Scanned</th>
                    <th className="px-3 py-2.5 text-right">Depots</th>
                    <th className="px-3 py-2.5 text-right">Terminals</th>
                    <th className="px-3 py-2.5 text-right">Routes</th>
                    <th className="px-3 py-2.5 text-right">Trips</th>
                    <th className="px-3 py-2.5">SHA-256 / Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-200">
                  {filteredFeeds.map((f) => (
                    <tr key={f.feed_id} className="hover:bg-stone-50">
                      <td className="px-3 py-2 font-mono text-[11px] font-semibold text-stone-800">{f.feed_id}</td>
                      <td className="px-3 py-2 font-medium text-stone-900">{f.name || f.feed_id}</td>
                      <td className="px-3 py-2 text-stone-600">{f.state}</td>
                      <td className="px-3 py-2 text-right font-mono">{formatIndianNumber(f.stops_in_zip || 0)}</td>
                      <td className="px-3 py-2 text-right font-mono font-semibold text-amber-800">{f.depots_found ?? 0}</td>
                      <td className="px-3 py-2 text-right font-mono font-semibold text-teal-800">{f.terminals_found ?? 0}</td>
                      <td className="px-3 py-2 text-right font-mono">{formatIndianNumber(f.routes_count || 0)}</td>
                      <td className="px-3 py-2 text-right font-mono">{formatIndianNumber(f.trips_count || 0)}</td>
                      <td className="px-3 py-2 font-mono text-[10px]">
                        <span className="border border-emerald-200 bg-emerald-50 px-1.5 py-0.5 text-emerald-800">{f.status}</span>{' '}
                        <span className="text-stone-400">{f.sha256 ? f.sha256.slice(0, 8) : ''}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {feeds.length > (gtfsReport?.feeds_ingested || 0) && (
                <div className="border-t border-stone-200 bg-stone-50 px-3 py-2 text-[11px] text-stone-600">
                  Note: {gtfsReport?.feeds_ingested || 0} of {feeds.length} indexed GTFS bus feeds have downloadable ZIP archives currently ingested.
                </div>
              )}
            </div>
          )}

          {/* Tab 4: Sources & Data Quality Audit */}
          {tab === 'sources' && (
            <div className="space-y-4">
              {overview.osm_bus_audit?.cross_border_contaminated_zupeshawar ? (
                <div className="flex items-start gap-2.5 border border-amber-300 bg-amber-50/70 p-4 text-xs text-stone-800">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-800" />
                  <div>
                    <div className="font-semibold text-amber-950">OSM Cross-Border Data Contamination Caught</div>
                    <p className="mt-1">
                      Auditing <code>osm_india_bus.json</code> ({formatIndianNumber(overview.osm_bus_audit.total_elements || 0)} elements) detected{' '}
                      <strong>{overview.osm_bus_audit.cross_border_contaminated_zupeshawar} ZuPeshawar (Pakistan)</strong> elements inside the bounding box.
                      {overview.osm_bus_audit.note}
                    </p>
                  </div>
                </div>
              ) : null}

              <div className="border border-stone-300 bg-white p-5">
                <div className="mb-3 flex items-center gap-2">
                  <FileText className="h-4 w-4 text-amber-800" />
                  <h2 className="font-serif text-lg font-bold text-stone-900">Primary Bus Sources &amp; Checksums</h2>
                </div>
                <div className="divide-y divide-stone-200 text-xs">
                  {overview.source_manifest.map((src) => (
                    <div key={src.id} className="flex flex-wrap items-start justify-between gap-2 py-3">
                      <div>
                        <div className="font-semibold text-stone-900">{src.title}</div>
                        <div className="text-stone-600">
                          {src.publisher} · {src.format}
                          {src.pages ? ` (${src.pages} pages)` : ''}
                        </div>
                        {src.sha256 && (
                          <div className="mt-0.5 font-mono text-[10px] text-stone-500">
                            SHA-256: {src.sha256.slice(0, 16)}… · {formatIndianNumber(src.size_bytes)} bytes
                          </div>
                        )}
                      </div>
                      <a
                        href={src.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-medium text-blue-800 hover:underline"
                      >
                        Official URL <ExternalLink className="h-3 w-3" />
                      </a>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
