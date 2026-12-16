import { useEffect, useState } from 'react';
import { ExternalLink } from 'lucide-react';
import { api } from '../lib/api';

export function SourcesPage() {
  const [sources, setSources] = useState<any[]>([]);

  useEffect(() => {
    api.getSources().then((res) => setSources(res.items)).catch(() => {});
  }, []);

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">About & Source Inventory</h1>
        <p className="mt-1 text-sm text-slate-600">
          Every geographic entity, transport facility, route, and statistic in BharatMarg is linked to its original dataset source, reporting period, and verification status.
        </p>
      </div>

      <div className="space-y-3">
        {sources.map((s) => (
          <div key={s.id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] font-semibold text-slate-700">
                    {s.source_code}
                  </span>
                  <h2 className="text-sm font-bold text-slate-900">{s.dataset_name}</h2>
                </div>
                <p className="mt-1 text-xs text-slate-600">
                  Publisher: {s.publisher} · Coverage: {s.geographic_coverage} · Format: {s.data_format}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="rounded border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-slate-700">
                  Status: {s.import_status}
                </span>
                <a
                  href={s.official_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-medium text-amber-800 hover:underline"
                >
                  Official URL <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            </div>
            <div className="mt-2 grid gap-1 text-xs text-slate-600 sm:grid-cols-2">
              <div><strong>Reporting period:</strong> {s.reporting_period || 'N/A'}</div>
              <div><strong>Last verified:</strong> {s.last_verification_date || 'N/A'}</div>
              <div><strong>Reuse terms:</strong> {s.reuse_terms}</div>
              <div><strong>Attribution:</strong> {s.attribution_text}</div>
            </div>
            {s.known_limitations && (
              <p className="mt-2 rounded bg-slate-50 p-2 text-xs text-slate-600">
                <strong>Known limitations:</strong> {s.known_limitations}
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
