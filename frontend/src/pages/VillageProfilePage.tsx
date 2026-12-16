import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Clock, Compass, ArrowLeft } from 'lucide-react';
import { api } from '../lib/api';
import { formatIndianNumber, MODE_META } from '../lib/format';

export function VillageProfilePage() {
  const { id } = useParams<{ id: string }>();
  const [profile, setProfile] = useState<any | null>(null);
  const [connections, setConnections] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    const vid = Number(id);
    Promise.all([api.getVillageTransport(vid), api.getVillageConnections(vid)])
      .then(([p, c]) => {
        setProfile(p);
        setConnections(c);
      })
      .catch((e) => setError(e.message));
  }, [id]);

  if (error) {
    return <div className="mx-auto max-w-4xl p-6 text-sm text-rose-700">Error loading village profile: {error}</div>;
  }
  if (!profile) {
    return <div className="mx-auto max-w-4xl p-6 text-sm text-slate-500">Loading village transport profile...</div>;
  }

  const { identity, board_here, same_day_return, verified_interchanges, interchange_note } = profile;

  return (
    <div className="mx-auto max-w-5xl space-y-6 px-4 py-6 sm:px-6">
      <div>
        <Link to="/" className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 hover:text-slate-900">
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Explore Map
        </Link>
      </div>

      {/* Village Identity */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-2xl font-bold text-slate-900">{identity.name_en}</h1>
              {identity.name_local && (
                <span className="text-lg font-medium text-slate-600">({identity.name_local})</span>
              )}
            </div>
            <p className="mt-1 text-sm text-slate-600">
              {identity.subdistrict?.name_en} {identity.subdistrict?.unit_type} ·{' '}
              <Link to={`/district/${identity.district?.id}`} className="font-medium text-amber-800 hover:underline">
                {identity.district?.name_en} District
              </Link>{' '}
              · {identity.state?.name_en}
            </p>
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 font-mono text-slate-700">
              LGD: {identity.lgd_code}
            </span>
            {identity.population && (
              <span className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-slate-700">
                Pop: {formatIndianNumber(identity.population)} ({identity.census_year})
              </span>
            )}
          </div>
        </div>
        <div className="mt-3 text-xs text-slate-500">
          Source: {identity.source || 'Ministry of Panchayati Raj (LGD)'}
        </div>
      </section>

      {/* Board Here */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h2 className="text-base font-bold text-slate-900">Board here (Local Boarding Facilities)</h2>
        {board_here.length === 0 ? (
          <div className="mt-3 rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
            No verified boarding facilities are currently recorded inside this village. Access status:{' '}
            <strong className="font-semibold">{identity.access_status.replace('_', ' ')}</strong>.
          </div>
        ) : (
          <div className="mt-3 space-y-4">
            {board_here.map((fac: any) => (
              <div key={fac.facility_id} className="rounded-lg border border-slate-200 p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <span
                      className="mr-2 inline-block rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase text-white"
                      style={{ backgroundColor: MODE_META[fac.mode]?.color || '#475569' }}
                    >
                      {fac.mode}
                    </span>
                    <span className="font-semibold text-slate-900">{fac.name_en}</span>
                    {fac.name_local && <span className="ml-1.5 text-xs text-slate-500">{fac.name_local}</span>}
                  </div>
                  <span className="text-xs text-slate-500">
                    Verified {fac.last_verified_at || 'N/A'} · {fac.source}
                  </span>
                </div>

                {fac.services.length === 0 ? (
                  <p className="mt-2 text-xs text-slate-500">Boarding point verified; route timetables are unavailable.</p>
                ) : (
                  <div className="mt-3 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="border-b border-slate-200 text-slate-500">
                        <tr>
                          <th className="py-1.5 pr-3">Service</th>
                          <th className="py-1.5 pr-3">Operator</th>
                          <th className="py-1.5 pr-3">Destination</th>
                          <th className="py-1.5 pr-3">Days</th>
                          <th className="py-1.5 pr-3">Departure</th>
                          <th className="py-1.5">Source & Period</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {fac.services.map((s: any, i: number) => (
                          <tr key={i}>
                            <td className="py-2 pr-3 font-medium text-slate-900">{s.service_name}</td>
                            <td className="py-2 pr-3 text-slate-700">{s.operator}</td>
                            <td className="py-2 pr-3 text-slate-700">{s.destination} ({s.direction})</td>
                            <td className="py-2 pr-3 text-slate-600">{s.service_days}</td>
                            <td className="py-2 pr-3 font-mono text-slate-800">{s.first_departure || 'Unavailable'}</td>
                            <td className="py-2 text-slate-500">
                              {s.source} ({s.reporting_period || 'N/A'})
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Same-Day Return Evaluation */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex items-center gap-2">
          <Clock className="h-4 w-4 text-slate-600" />
          <h2 className="text-base font-bold text-slate-900">Same-day return evaluation</h2>
        </div>
        <div className="mt-3 space-y-2.5">
          {same_day_return.map((item: any, idx: number) => (
            <div
              key={idx}
              className={`rounded-lg border p-3.5 text-sm ${
                item.verifiable
                  ? item.same_day_return_possible
                    ? 'border-emerald-200 bg-emerald-50/70 text-emerald-950'
                    : 'border-amber-200 bg-amber-50 text-amber-950'
                  : 'border-slate-200 bg-slate-50 text-slate-700'
              }`}
            >
              <div className="flex items-start gap-2">
                {item.verifiable ? (
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
                ) : (
                  <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-slate-500" />
                )}
                <div>
                  {item.service_name && <div className="font-semibold">{item.service_name}</div>}
                  <p className="text-xs leading-relaxed">{item.message}</p>
                  {item.verifiable && (
                    <div className="mt-1.5 flex flex-wrap gap-3 text-xs text-slate-700">
                      <span>Days: {item.operating_days}</span>
                      <span>Out: {item.outbound_departure} → {item.outbound_arrival}</span>
                      <span>Return: {item.return_departure} → {item.return_arrival}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Nearest Connections */}
      {connections && (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Compass className="h-4 w-4 text-slate-600" />
              <h2 className="text-base font-bold text-slate-900">Nearest connections</h2>
            </div>
            <span className="text-xs text-slate-500">{connections.distance_method_note}</span>
          </div>
          <div className="mt-3 grid gap-2.5 sm:grid-cols-2">
            {connections.connections.map((c: any) => (
              <div key={c.facility_id} className="rounded-lg border border-slate-200 p-3 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-slate-900">{c.facility_name}</span>
                  <span
                    className="rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase text-white"
                    style={{ backgroundColor: MODE_META[c.mode]?.color || '#475569' }}
                  >
                    {c.mode}
                  </span>
                </div>
                <div className="mt-1 text-slate-600">
                  {c.distance_km} km ({c.distance_method.replace('_', ' ')})
                  {c.crosses_district_boundary && (
                    <span className="ml-1.5 rounded bg-amber-50 px-1.5 py-0.5 text-[10px] text-amber-800">
                      {c.district_name} District
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Verified Interchanges */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h2 className="text-base font-bold text-slate-900">Verified interchanges</h2>
        {verified_interchanges.length === 0 ? (
          <p className="mt-2 text-xs text-slate-500">{interchange_note}</p>
        ) : (
          <ul className="mt-2 space-y-1.5 text-xs text-slate-700">
            {verified_interchanges.map((ic: any) => (
              <li key={ic.facility_id}>
                ↔ {ic.facility_name} ({ic.distance_meters}m, {ic.distance_method}) — {ic.evidence_notes}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
