import { useEffect, useState } from 'react';
import { ExternalLink, FileText, Database, Globe, CheckCircle2, AlertTriangle } from 'lucide-react';
import { api } from '../lib/api';
import { formatIndianNumber } from '../lib/format';
import { DataSourceItem, ResearchStatsResponse } from '../types';

export function SourcesPage() {
  const [sources, setSources] = useState<DataSourceItem[]>([]);
  const [stats, setStats] = useState<ResearchStatsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getSources().then((res) => setSources(res.items)),
      api.getResearchStats().then(setStats),
    ])
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-[1440px] space-y-8 px-4 py-6 sm:px-6 lg:px-8">
      {/* Editorial Header */}
      <div className="border-b border-stone-300 pb-5">
        <div className="mb-1.5 flex items-center gap-2 font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-amber-800">
          <span className="inline-block h-px w-6 bg-amber-700" />
          Research Transparency &amp; Source Governance
        </div>
        <h1 className="font-serif text-2xl font-bold tracking-tight text-stone-900 sm:text-3xl">
          Research Inventory, Verified Evidence &amp; Source Registry
        </h1>
        <p className="mt-1.5 max-w-3xl text-sm text-stone-600">
          Every figure below is computed live from local files, SHA-256 manifests, source registries, and database rows —
          strictly distinguishing discovered, downloaded, processed, reviewed, and verified records. No numbers are fabricated.
        </p>
      </div>

      {loading && (
        <div className="border border-stone-300 bg-white p-8 text-center text-sm text-stone-500">
          Computing live research &amp; database statistics...
        </div>
      )}

      {stats && (
        <>
          {/* Pipeline Stage Metrics (4 Honest Stages) */}
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <span>1. Discovered</span>
                <Globe className="h-4 w-4 text-blue-900" />
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {formatIndianNumber(stats.discovery.unique_urls_catalogued)}
              </div>
              <div className="text-xs text-stone-700">
                unique URLs across <strong>{stats.discovery.unique_domains_catalogued}</strong> domains
              </div>
              <div className="mt-2 border-t border-stone-300 pt-2 text-[11px] text-stone-500">
                {stats.discovery.metro_evidence_sources_registered} metro portals · {stats.discovery.rail_evidence_documents_catalogued} rail evidence refs
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <span>2. Downloaded</span>
                <FileText className="h-4 w-4 text-amber-800" />
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {formatIndianNumber(stats.downloaded_and_collected.total_source_files)}
              </div>
              <div className="text-xs text-stone-700">source files archived locally</div>
              <div className="mt-2 border-t border-stone-300 pt-2 text-[11px] text-stone-500">
                {stats.downloaded_and_collected.pdfs_downloaded} PDFs · {stats.downloaded_and_collected.docx_downloaded} DOCX ·{' '}
                {stats.downloaded_and_collected.csv_datasets} CSVs · {stats.downloaded_and_collected.gtfs_zip_feeds} GTFS ZIPs
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <span>3. Processed &amp; Reviewed</span>
                <CheckCircle2 className="h-4 w-4 text-teal-800" />
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {stats.processed_and_reviewed.metro_pdf_page_findings +
                  stats.processed_and_reviewed.rail_documents_sha256_verified}
              </div>
              <div className="text-xs text-stone-700">
                page snippets &amp; SHA-256 verified rail docs
              </div>
              <div className="mt-2 border-t border-stone-300 pt-2 text-[11px] text-stone-500">
                {stats.processed_and_reviewed.metro_pdf_page_findings} metro PDF snippets ·{' '}
                {stats.processed_and_reviewed.web_research_updates_recorded} verified 2025–26 updates
              </div>
            </div>

            <div className="border border-stone-300 bg-[#FAF7F0] p-4">
              <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                <span>4. Database Records</span>
                <Database className="h-4 w-4 text-emerald-800" />
              </div>
              <div className="mt-2 font-serif text-3xl font-bold text-stone-900">
                {formatIndianNumber(stats.database_records.facilities_total)}
              </div>
              <div className="text-xs text-stone-700">
                transport facilities ({formatIndianNumber(stats.database_records.facilities_verified)} verified)
              </div>
              <div className="mt-2 border-t border-stone-300 pt-2 text-[11px] text-stone-500">
                {stats.database_records.import_jobs_completed}/{stats.database_records.import_jobs_total} import jobs completed
              </div>
            </div>
          </section>

          {/* Honest Unmeasured / Limitations Banner */}
          <div className="flex flex-col gap-2 border border-amber-300 bg-amber-50/70 p-4 text-xs text-stone-800 sm:flex-row sm:items-start">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-800" />
            <div className="space-y-1">
              <div className="font-semibold text-amber-950">Transparent Gaps &amp; Unmeasured Items</div>
              <p>
                <strong>OCR Scanned PDFs:</strong> {stats.processed_and_reviewed.ocr_scanned_pdfs_processed} — {stats.processed_and_reviewed.ocr_note}
              </p>
              <p>
                <strong>Historical Infrastructure Images:</strong> {stats.processed_and_reviewed.images_catalogued} — {stats.processed_and_reviewed.images_note}
              </p>
              <p>
                <strong>Facility Verification Gap:</strong> {formatIndianNumber(stats.database_records.facilities_awaiting_verification)} facilities are imported from traceable open sources and explicitly marked as awaiting field/authority verification rather than falsely labelled verified.
              </p>
            </div>
          </div>

          {/* Verified 2025–2026 Research Updates & Discrepancies */}
          {stats.recent_verified_updates.length > 0 && (
            <section className="space-y-3">
              <h2 className="font-serif text-xl font-bold text-stone-900">
                Recent Verified Research Updates (2025–2026)
              </h2>
              <div className="grid gap-3 md:grid-cols-2">
                {stats.recent_verified_updates.map((u) => (
                  <div key={u.id} className="border border-stone-300 bg-white p-4 text-xs">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <span className="inline-block bg-stone-900 px-1.5 py-0.5 font-mono text-[10px] font-bold uppercase text-white">
                          {u.category}
                        </span>
                        <span className="ml-2 font-mono text-[10px] uppercase text-stone-500">
                          {u.status.replace(/_/g, ' ')}
                        </span>
                        <h3 className="mt-1 font-serif text-base font-bold text-stone-900">{u.system}</h3>
                      </div>
                      <a
                        href={u.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex shrink-0 items-center gap-1 font-medium text-blue-800 hover:underline"
                      >
                        Source <ExternalLink className="h-3 w-3" />
                      </a>
                    </div>
                    <p className="mt-1.5 leading-relaxed text-stone-700">{u.notes}</p>
                    <div className="mt-2 font-mono text-[10px] text-stone-500">
                      Operator: {u.operator} · Milestone: {u.milestone_date || 'Indexed'} · Verification: {u.verification_status}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Domains Investigated Sample */}
          <section className="border border-stone-300 bg-white p-4">
            <h2 className="font-serif text-base font-bold text-stone-900">
              Sample of {stats.discovery.unique_domains_catalogued} Unique Domains Referenced
            </h2>
            <div className="mt-2.5 flex flex-wrap gap-1.5">
              {stats.discovery.sample_domains.map((dom) => (
                <span
                  key={dom}
                  className="border border-stone-200 bg-stone-50 px-2 py-0.5 font-mono text-[11px] text-stone-700"
                >
                  {dom}
                </span>
              ))}
            </div>
          </section>
        </>
      )}

      {/* Registered Database DataSources */}
      <section className="space-y-3">
        <h2 className="font-serif text-xl font-bold text-stone-900">
          Registered Ingestion Data Sources ({sources.length})
        </h2>
        <div className="space-y-3">
          {sources.map((s) => (
            <div key={s.id} className="border border-stone-300 bg-white p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="border border-stone-300 bg-stone-100 px-1.5 py-0.5 font-mono text-[11px] font-semibold text-stone-800">
                      {s.source_code}
                    </span>
                    <h3 className="font-serif text-sm font-bold text-stone-900">{s.dataset_name}</h3>
                  </div>
                  <p className="mt-1 text-xs text-stone-600">
                    Publisher: {s.publisher} · Coverage: {s.geographic_coverage} · Format: {s.data_format}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="border border-stone-200 bg-stone-50 px-2 py-0.5 font-mono text-[10px] font-medium text-stone-700">
                    {s.import_status}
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
              <div className="mt-2 grid gap-1 text-xs text-stone-600 sm:grid-cols-2">
                <div><strong>Reporting period:</strong> {s.reporting_period || 'N/A'}</div>
                <div><strong>Last verified:</strong> {s.last_verification_date || 'N/A'}</div>
                <div><strong>Reuse terms:</strong> {s.reuse_terms}</div>
                <div><strong>Attribution:</strong> {s.attribution_text}</div>
              </div>
              {s.known_limitations && (
                <p className="mt-2 border-l-2 border-amber-500 bg-stone-50 p-2 text-xs text-stone-600">
                  <strong>Known limitations:</strong> {s.known_limitations}
                </p>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
