import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X } from 'lucide-react';
import { Language, translations } from '../i18n/translations';
import { BharatGlyph, BharatGlyphName } from './BharatGlyph';

interface NavbarProps {
  lang: Language;
  setLang: (l: Language) => void;
}

export function Navbar({ lang, setLang }: NavbarProps) {
  const [open, setOpen] = useState(false);
  const location = useLocation();
  const t = translations[lang];

  const navItems: { to: string; label: string; icon: BharatGlyphName; match: (p: string) => boolean }[] = [
    { to: '/', label: t.navExplore, icon: 'chakra', match: (p) => p === '/' || p.startsWith('/explore') || p.startsWith('/village') || p.startsWith('/facility') || p.startsWith('/service') },
    { to: '/metro', label: 'Metro Atlas', icon: 'rail', match: (p) => p.startsWith('/metro') },
    { to: '/rail', label: 'Rail Tracks', icon: 'rail', match: (p) => p.startsWith('/rail') },
    { to: '/bus', label: 'Bus Atlas', icon: 'bus', match: (p) => p.startsWith('/bus') },
    { to: '/connections', label: t.navConnections, icon: 'bridge', match: (p) => p.startsWith('/connections') },
    { to: '/districts', label: t.navDistricts, icon: 'district', match: (p) => p.startsWith('/district') },
    { to: '/operators', label: t.navOperators, icon: 'civic', match: (p) => p.startsWith('/operators') },
    { to: '/coverage', label: t.navCoverage, icon: 'coverage', match: (p) => p.startsWith('/coverage') },
    { to: '/sources', label: t.navSources, icon: 'folio', match: (p) => p.startsWith('/sources') },
  ];

  return (
    <header className="bharat-header sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-[4.25rem] max-w-[1720px] items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link to="/" className="group flex min-w-0 items-center gap-3 focus:outline-none" aria-label="BharatMarg home">
          <span className="bharat-brand-mark flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-amber-700/30 bg-amber-50 text-amber-800">
            <BharatGlyph name="chakra" className="h-7 w-7" />
          </span>
          <span className="min-w-0 leading-none">
            <span className="flex items-baseline gap-2">
              <span className="font-serif text-[1.28rem] font-semibold tracking-tight text-slate-900">BharatMarg</span>
              <span className="font-serif text-sm text-amber-800">भारतमार्ग</span>
            </span>
            <span className="mt-1.5 block text-[9px] font-semibold uppercase tracking-[0.19em] text-slate-500">{t.brandSub}</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 lg:flex" aria-label="Primary navigation">
          {navItems.map((item) => {
            const active = item.match(location.pathname);
            return (
              <Link key={item.to} to={item.to} className={`bharat-nav-link flex items-center gap-2 rounded-full px-3 py-2 text-[12px] font-medium transition-all ${active ? 'is-active bg-slate-900 text-white' : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'}`}>
                <BharatGlyph name={item.icon} className="h-[17px] w-[17px]" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <div className="inline-flex rounded-full border border-slate-200 bg-slate-50 p-1 text-[11px]" role="group" aria-label="Language selector">
            <button type="button" onClick={() => setLang('en')} aria-pressed={lang === 'en'} className={`rounded-full px-3 py-1.5 font-semibold transition-colors ${lang === 'en' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'}`}>EN</button>
            <button type="button" onClick={() => setLang('mr')} aria-pressed={lang === 'mr'} className={`rounded-full px-3 py-1.5 font-semibold transition-colors ${lang === 'mr' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'}`}>मराठी</button>
          </div>
          <button type="button" onClick={() => setOpen(!open)} className="rounded-full p-2 text-slate-700 hover:bg-slate-100 lg:hidden" aria-label="Toggle navigation menu" aria-expanded={open}>
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {open && (
        <nav className="border-t border-slate-200 bg-white px-4 py-3 lg:hidden" aria-label="Mobile navigation">
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {navItems.map((item) => {
              const active = item.match(location.pathname);
              return <Link key={item.to} to={item.to} onClick={() => setOpen(false)} className={`flex items-center gap-2 rounded-xl border px-3 py-3 text-xs font-medium ${active ? 'border-slate-900 bg-slate-900 text-white' : 'border-slate-200 bg-slate-50 text-slate-700'}`}>
                <BharatGlyph name={item.icon} className="h-5 w-5 shrink-0" /><span>{item.label}</span>
              </Link>;
            })}
          </div>
        </nav>
      )}
    </header>
  );
}
