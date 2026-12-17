import { useEffect, useRef, useState } from 'react';
import { Search } from 'lucide-react';
import { BharatGlyph, BharatGlyphName } from './BharatGlyph';
import { api } from '../lib/api';
import { SearchResultItem } from '../types';

interface SearchBarProps {
  placeholder: string;
  onSelect: (item: SearchResultItem) => void;
}

export function SearchBar({ placeholder, onSelect }: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < 2) {
      setResults([]);
      setLoading(false);
      return;
    }
    const controller = new AbortController();
    const timer = window.setTimeout(async () => {
      setLoading(true);
      try {
        const res = await api.search(trimmed, controller.signal);
        if (!controller.signal.aborted) {
          setResults(res.items);
          setOpen(true);
        }
      } catch (error) {
        if (!controller.signal.aborted) setResults([]);
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }, 240);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  const getIcon = (item: SearchResultItem) => {
    let name: BharatGlyphName = 'place';
    if (item.entity_type === 'facility') {
      name = item.mode === 'bus' ? 'bus' : item.mode === 'rail' || item.mode === 'metro' ? 'rail' : item.mode === 'air' ? 'air' : item.mode === 'water' ? 'water' : 'place';
    } else if (item.entity_type === 'service') name = 'route';
    else if (item.entity_type === 'operator') name = 'civic';
    return <BharatGlyph name={name} className="h-[18px] w-[18px] text-amber-800" />;
  };

  return (
    <div ref={containerRef} className="relative w-full">
      <div className="relative">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          type="search"
          value={query}
          onFocus={() => results.length > 0 && setOpen(true)}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={placeholder}
          aria-label={placeholder}
          className="w-full rounded-lg border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-slate-700 focus:outline-none focus:ring-1 focus:ring-slate-700"
        />
      </div>

      {open && (query.trim().length >= 2) && (
        <div
          className="absolute left-0 right-0 z-50 mt-1 max-h-80 overflow-y-auto rounded-lg border border-slate-200 bg-white shadow-lg"
          role="listbox"
        >
          {loading ? (
            <div className="px-3 py-2.5 text-xs text-slate-500">Searching India geography & transport...</div>
          ) : results.length === 0 ? (
            <div className="px-3 py-2.5 text-xs text-slate-500">No matching places or transport facilities found.</div>
          ) : (
            results.map((item) => (
              <button
                key={`${item.entity_type}-${item.id}`}
                type="button"
                role="option"
                onClick={() => {
                  setOpen(false);
                  onSelect(item);
                }}
                className="flex w-full items-start gap-2.5 border-b border-slate-100 px-3 py-2 text-left last:border-b-0 hover:bg-slate-50"
              >
                <div className="mt-0.5 shrink-0">{getIcon(item)}</div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="truncate text-sm font-medium text-slate-900">{item.name_en}</span>
                    {item.name_local && (
                      <span className="truncate text-xs text-slate-500">{item.name_local}</span>
                    )}
                    {item.lgd_code && (
                      <span className="ml-auto shrink-0 rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[10px] text-slate-600">
                        LGD {item.lgd_code}
                      </span>
                    )}
                  </div>
                  <p className="truncate text-xs text-slate-500">{item.subtitle}</p>
                </div>
              </button>
            ))
          )}
        </div>
      )}
    </div>
  );
}
