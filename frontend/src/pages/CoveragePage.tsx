import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { formatAvailabilityLabel, formatIndianNumber, MODE_META } from '../lib/format';

export function CoveragePage() {
  const [data, setData] = useState<any | null>(null);

  useEffect(() => {
    api.getNationalCoverage().then(setData).catch(() => {});
  }, []);

  if (!data) {
    return <div className="mx-auto max-w-6xl p-6 text-sm text-slate-500">Loading national coverage report...</div>;
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">National Data Coverage</h1>
        <p className="text-sm text-slate-600">
          Independent availability indicators for facility locations, route paths, timetables, and operational statistics.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="text-xs text-slate-500">States & UTs</div>
          <div className="mt-1 text-2xl font-bold text-slate-900">{data.totals.states_and_uts}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="text-xs text-slate-500">Districts</div>
          <div className="mt-1 text-2xl font-bold text-slate-900">{formatIndianNumber(data.totals.districts)}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="text-xs text-slate-500">Villages Imported</div>
          <div className="mt-1 text-2xl font-bold text-slate-900">{formatIndianNumber(data.totals.villages_imported)}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="text-xs text-slate-500">Facilities Imported</div>
          <div className="mt-1 text-2xl font-bold text-slate-900">{formatIndianNumber(data.totals.facilities_imported)}</div>
        </div>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-200 text-slate-500">
            <tr>
              <th className="py-2 pr-3">Mode</th>
              <th className="py-2 pr-3">Facilities</th>
              <th className="py-2 pr-3">Facility Locations</th>
              <th className="py-2 pr-3">Route Paths</th>
              <th className="py-2 pr-3">Timetables</th>
              <th className="py-2 pr-3">Operational Stats</th>
              <th className="py-2">Notes</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data.modes.map((m: any) => (
              <tr key={m.mode}>
                <td className="py-3 pr-3 font-semibold text-slate-900">
                  {MODE_META[m.mode]?.label || m.mode} ({m.mode_name_mr})
                </td>
                <td className="py-3 pr-3 font-mono">{formatIndianNumber(m.facilities_imported)}</td>
                {['facility_locations_status', 'route_paths_status', 'timetables_status', 'operational_stats_status'].map((col) => {
                  const b = formatAvailabilityLabel(m[col]);
                  return (
                    <td key={col} className="py-3 pr-3">
                      <span className={`inline-block rounded border px-1.5 py-0.5 text-[10px] font-medium ${b.badgeClass}`}>
                        {b.symbol} {b.label}
                      </span>
                    </td>
                  );
                })}
                <td className="py-3 text-slate-600">{m.notes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
