import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Download, Filter } from 'lucide-react';
import { api } from '../lib/api';

const STATUS_META: Record<string, { label: string; symbol: string; cls: string }> = {
  confirmed_service: { label: 'Confirmed service', symbol: '✓', cls: 'border-emerald-200 bg-emerald-50 text-emerald-900' },
  confirmed_gap: { label: 'Confirmed service gap', symbol: '✕', cls: 'border-rose-200 bg-rose-50 text-rose-900' },
  awaiting_verification: { label: 'Awaiting verification', symbol: '◔', cls: 'border-sky-200 bg-sky-50 text-sky-900' },
  data_unavailable: { label: 'Data unavailable', symbol: '○', cls: 'border-slate-200 bg-slate-100 text-slate-800' },
};

export function DistrictAccessPage() {
  const { id } = useParams<{ id?: string }>();
  const navigate = useNavigate();

  const [states, setStates] = useState<any[]>([]);
  const [selectedStateId, setSelectedStateId] = useState<number | null>(null);
  const [districts, setDistricts] = useState<any[]>([]);
  const [data, setData] = useState<any | null>(null);
  const [statusFilter, setStatusFilter] = useState<string | undefined>(undefined);

  useEffect(() => {
    api.getStates().then((res) => {
      setStates(res.items);

    });
  }, [id]);

  useEffect(() => {
    if (!selectedStateId) return;
    api.getDistricts(selectedStateId, false).then((res) => {
      setDistricts(res.items);

    });
  }, [selectedStateId, id, navigate]);

  useEffect(() => {
    if (!id) return;
    setData(null);
    api.getDistrictAccess(Number(id), statusFilter).then((result) => {
      setData(result);
      const districtRecord = result.district as { state_id?: number } | undefined;
      if (districtRecord?.state_id) setSelectedStateId(districtRecord.state_id);
    }).catch(() => {});
  }, [id, statusFilter]);

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">District Transport Access Analysis</h1>
          <p className="text-sm text-slate-600">
            Distinguishing confirmed service, confirmed gaps, awaiting verification, and missing data.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selectedStateId || ''}
            onChange={(e) => {
              setSelectedStateId(e.target.value ? Number(e.target.value) : null);
              setDistricts([]);
              setData(null);
              navigate('/districts', { replace: true });
            }}
            aria-label="Select state"
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800"
          >
            <option value="">Choose a state…</option>
            {states.map((s) => (
              <option key={s.id} value={s.id}>{s.name_en}</option>
            ))}
          </select>

          {districts.length > 0 && (
            <select
              value={id || ''}
              onChange={(e) => navigate(`/district/${e.target.value}`)}
              aria-label="Select district"
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800"
            >
              <option value="">Choose a district…</option>
              {districts.map((d) => (
                <option key={d.id} value={d.id}>{d.name_en}</option>
              ))}
            </select>
          )}
        </div>
      </div>

      {!id && (
        <section className="rounded-2xl border border-dashed border-slate-300 bg-white/70 px-6 py-10 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full border border-amber-700/25 bg-amber-50 text-amber-800">
            <span className="font-serif text-xl">भारत</span>
          </div>
          <h2 className="font-serif text-xl font-semibold text-slate-900">Start with a state</h2>
          <p className="mx-auto mt-2 max-w-md text-sm leading-relaxed text-slate-600">Choose any state or Union Territory, then select a district to explore village-level transport access. No region is preselected.</p>
        </section>
      )}

      {data && (
        <>
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-slate-900">
                  {data.district.name_en} {data.district.name_local ? `(${data.district.name_local})` : ''}
                </h2>
                <p className="text-xs text-slate-500">
                  {data.district.state?.name_en} · LGD {data.district.lgd_code}
                </p>
              </div>
              <a
                href={`/api/v1/districts/${data.district.id}/villages/export`}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 hover:bg-slate-50"
              >
                <Download className="h-3.5 w-3.5" /> Download CSV
              </a>
            </div>

            {/* Clickable Summary Counts */}
            <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
              <button
                type="button"
                onClick={() => setStatusFilter(undefined)}
                className={`rounded-lg border p-3 text-left ${!statusFilter ? 'border-slate-900 bg-slate-900 text-white' : 'border-slate-200 bg-slate-50 text-slate-900'}`}
              >
                <div className="text-xs opacity-80">Total villages</div>
                <div className="mt-1 text-xl font-bold">{data.summary.total_villages}</div>
              </button>
              {(['confirmed_service', 'confirmed_gap', 'awaiting_verification', 'data_unavailable'] as const).map((key) => {
                const meta = STATUS_META[key];
                const active = statusFilter === key;
                return (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setStatusFilter(active ? undefined : key)}
                    className={`rounded-lg border p-3 text-left transition-all ${meta.cls} ${active ? 'ring-2 ring-slate-900' : ''}`}
                  >
                    <div className="text-xs font-medium">{meta.symbol} {meta.label}</div>
                    <div className="mt-1 text-xl font-bold">{data.summary[key]}</div>
                  </button>
                );
              })}
            </div>

            {/* Methodology & Definitions */}
            <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-700">
              <div className="font-semibold text-slate-900">Definitions & Methodology</div>
              <div className="mt-1 grid gap-1 sm:grid-cols-2">
                <div><strong>Mode:</strong> {data.methodology.mode}</div>
                <div><strong>Reporting period:</strong> {data.methodology.reporting_period}</div>
                <div><strong>Service definition:</strong> {data.methodology.service_definition}</div>
                <div><strong>Verification date:</strong> {data.methodology.verification_date}</div>
              </div>
              <p className="mt-1.5 text-slate-500">{data.methodology.notes}</p>
            </div>
          </div>

          {/* Underlying Village Records */}
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-900">
                Village Records ({data.villages.length})
              </h3>
              {statusFilter && (
                <button
                  type="button"
                  onClick={() => setStatusFilter(undefined)}
                  className="inline-flex items-center gap-1 text-xs font-medium text-amber-800 hover:underline"
                >
                  <Filter className="h-3 w-3" /> Clear filter
                </button>
              )}
            </div>
            {data.villages.length === 0 ? (
              <p className="text-xs text-slate-500">
                No village records match this filter or LGD village census import is pending for this district.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-slate-200 text-slate-500">
                    <tr>
                      <th className="py-2 pr-3">Village</th>
                      <th className="py-2 pr-3">Taluka / Subdistrict</th>
                      <th className="py-2 pr-3">LGD Code</th>
                      <th className="py-2 pr-3">Status</th>
                      <th className="py-2">Profile</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {data.villages.map((v: any) => {
                      const meta = STATUS_META[v.access_status] || STATUS_META.data_unavailable;
                      return (
                        <tr key={v.id}>
                          <td className="py-2 pr-3 font-medium text-slate-900">
                            {v.name_en} {v.name_local ? `(${v.name_local})` : ''}
                          </td>
                          <td className="py-2 pr-3 text-slate-600">{v.subdistrict_name}</td>
                          <td className="py-2 pr-3 font-mono text-slate-600">{v.lgd_code}</td>
                          <td className="py-2 pr-3">
                            <span className={`inline-block rounded border px-1.5 py-0.5 text-[10px] font-medium ${meta.cls}`}>
                              {meta.symbol} {meta.label}
                            </span>
                          </td>
                          <td className="py-2">
                            <Link to={`/village/${v.id}`} className="font-medium text-amber-800 hover:underline">
                              Open profile →
                            </Link>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
