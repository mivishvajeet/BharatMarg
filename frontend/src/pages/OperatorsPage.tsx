import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { formatIndianNumber, formatLakhCrore, MODE_META } from '../lib/format';

export function OperatorsPage() {
  const [operators, setOperators] = useState<any[]>([]);
  const [selected, setSelected] = useState<any | null>(null);

  useEffect(() => {
    api.getOperators().then((res) => {
      setOperators(res.items);
      const msrtc = res.items.find((o: any) => o.code === 'MSRTC') || res.items[0];
      if (msrtc) {
        api.getOperatorStats(msrtc.id).then(setSelected);
      }
    });
  }, []);

  const loadOperator = (id: number) => {
    api.getOperatorStats(id).then(setSelected);
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Transport Operators</h1>
        <p className="text-sm text-slate-600">
          Published operational statistics are displayed strictly at their official reporting level and period.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-[300px_1fr]">
        <div className="space-y-1.5 rounded-xl border border-slate-200 bg-white p-3 shadow-xs">
          {operators.map((op) => (
            <button
              key={op.id}
              type="button"
              onClick={() => loadOperator(op.id)}
              className={`w-full rounded-lg border px-3 py-2 text-left text-xs ${
                selected?.operator?.id === op.id
                  ? 'border-slate-900 bg-slate-900 text-white'
                  : 'border-slate-200 bg-white text-slate-800 hover:bg-slate-50'
              }`}
            >
              <div className="font-semibold">{op.name_en}</div>
              <div className="mt-0.5 text-[11px] opacity-80">
                {op.operator_type} · {op.state_name}
              </div>
            </button>
          ))}
        </div>

        {selected && (
          <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div>
              <span
                className="inline-block rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase text-white"
                style={{ backgroundColor: MODE_META[selected.operator.mode]?.color || '#475569' }}
              >
                {selected.operator.mode}
              </span>
              <h2 className="mt-1 text-xl font-bold text-slate-900">{selected.operator.name_en}</h2>
              {selected.operator.name_local && (
                <p className="text-sm text-slate-600">{selected.operator.name_local}</p>
              )}
              <p className="mt-1 text-xs text-slate-500">
                Reporting scope: <strong>{selected.operator.reporting_level}</strong> ({selected.operator.state_name})
              </p>
            </div>

            {selected.statistics.length === 0 ? (
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-xs text-slate-600">
                Published operational statistics for this operator have not yet been imported.
              </div>
            ) : (
              selected.statistics.map((st: any, idx: number) => (
                <div key={idx} className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <div className="mb-3 flex flex-wrap items-center justify-between gap-2 text-xs">
                    <span className="font-semibold text-slate-900">
                      Reporting Period: {st.reporting_period} · Level: {st.geographic_level.toUpperCase()}
                    </span>
                    <span className="text-slate-500">Verified: {st.last_verified_at}</span>
                  </div>
                  <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                    <div className="rounded bg-white p-2.5 border border-slate-200">
                      <div className="text-[11px] text-slate-500">Fleet Size</div>
                      <div className="text-base font-bold text-slate-900">{formatIndianNumber(st.fleet_size)}</div>
                    </div>
                    <div className="rounded bg-white p-2.5 border border-slate-200">
                      <div className="text-[11px] text-slate-500">Daily Passengers</div>
                      <div className="text-base font-bold text-slate-900">{formatLakhCrore(st.daily_passengers)}</div>
                    </div>
                    <div className="rounded bg-white p-2.5 border border-slate-200">
                      <div className="text-[11px] text-slate-500">Daily Schedules</div>
                      <div className="text-base font-bold text-slate-900">{formatIndianNumber(st.daily_schedules)}</div>
                    </div>
                    <div className="rounded bg-white p-2.5 border border-slate-200">
                      <div className="text-[11px] text-slate-500">Routes</div>
                      <div className="text-base font-bold text-slate-900">{formatIndianNumber(st.route_count)}</div>
                    </div>
                  </div>
                  <p className="mt-2.5 text-xs text-slate-600">{st.notes}</p>
                  <p className="mt-1 text-[11px] text-slate-500">Source: {st.source}</p>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
}
