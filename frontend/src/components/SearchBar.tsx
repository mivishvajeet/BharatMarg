import { useEffect, useRef, useState } from 'react';
import { Search, MapPin, Train, Bus, Plane, Ship, Building2, Route } from 'lucide-react';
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
      return;
    }
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await api.search(trimmed);
        setResults(res.items);
        setOpen(true);
      } catch {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 220);
    return () => clearTimeout(timer);
  }, [query]);

  const getIcon = (item: SearchResultItem) => {
    if (item.entity_type === 'facility') {
      switch (item.mode) {
        case 'bus':
          return <Bus className="h-4 w-4 text-amber-700" />;
        case 'rail':
          return <Train className="h-4 w-4 text-blue-900" />;
        case 'air':
          return <Plane className="h-4 w-4 text-violet-700" />;
        case 'water':
          return <Ship className="h-4 w-4 text-sky-700" />;
        default:
          return <MapPin className="h-4 w-4 text-teal-700" />;
      }
    }
    if (item.entity_type === 'operator') return <Building2 className="h-4 w-4 text-slate-600" />;
    if (item.entity_type === 'service') return <Route className="h-4 w-4 text-amber-700" />;
    return <MapPin className="h-4 w-4 text-slate-600" />;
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
