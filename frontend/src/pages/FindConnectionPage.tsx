import { FormEvent, useState } from 'react';
import { ArrowRight, AlertTriangle } from 'lucide-react';
import { api } from '../lib/api';
import { MODE_META } from '../lib/format';

export function FindConnectionPage() {
  const [fromQ, setFromQ] = useState('Shivajinagar');
  const [toQ, setToQ] = useState('Shirur');
  const [result, setResult] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (fromQ.trim().length < 2 || toQ.trim().length < 2) return;
    setLoading(true);
    try {
      const res = await api.findConnections(fromQ.trim(), toQ.trim());
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-6 sm:px-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Find a Verified Connection</h1>
        <p className="mt-1 text-sm text-slate-600">
          Displays connections only when verified route and timetable evidence exists. Missing timetables are never fabricated.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs sm:grid-cols-[1fr_1fr_auto]">
        <input
          type="text"
          value={fromQ}
          onChange={(e) => setFromQ(e.target.value)}
          placeholder="Origin (e.g. Shivajinagar, Swargate)"
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="text"
          value={toQ}
          onChange={(e) => setToQ(e.target.value)}
          placeholder="Destination (e.g. Shirur, Satara)"
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {loading ? 'Checking...' : 'Search'}
        </button>
      </form>

      {result && !result.sufficient_data && (
        <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{result.message}</span>
        </div>
      )}

      {result?.sufficient_data && (
        <div className="space-y-3">
          {result.connections.map((c: any, idx: number) => (
            <div key={idx} className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span
                    className="mr-2 inline-block rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase text-white"
                    style={{ backgroundColor: MODE_META[c.mode]?.color || '#475569' }}
                  >
                    {c.mode}
                  </span>
                  <span className="font-bold text-slate-900">{c.service_name}</span>
                </div>
                <span className="text-xs text-slate-500">{c.operator}</span>
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-800">
                <span>{c.from_facility} ({c.departure_time || 'Timetable unavailable'})</span>
                <ArrowRight className="h-4 w-4 text-slate-400" />
                <span>{c.to_facility} ({c.arrival_time || 'Timetable unavailable'})</span>
              </div>
              <div className="mt-2 text-xs text-slate-500">
                Evidence: {c.evidence_type.replace('_', ' ')} · Source: {c.source}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
