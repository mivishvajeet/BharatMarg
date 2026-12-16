import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X, Compass, Route as RouteIcon, MapPin, Building2, Database, BookOpen } from 'lucide-react';
import { Language, translations } from '../i18n/translations';

interface NavbarProps {
  lang: Language;
  setLang: (l: Language) => void;
}

export function Navbar({ lang, setLang }: NavbarProps) {
  const [open, setOpen] = useState(false);
  const location = useLocation();
  const t = translations[lang];

  const navItems = [
    { to: '/', label: t.navExplore, icon: Compass, match: (p: string) => p === '/' || p.startsWith('/explore') || p.startsWith('/village') || p.startsWith('/facility') || p.startsWith('/service') },
    { to: '/connections', label: t.navConnections, icon: RouteIcon, match: (p: string) => p.startsWith('/connections') },
    { to: '/districts', label: t.navDistricts, icon: MapPin, match: (p: string) => p.startsWith('/district') },
    { to: '/operators', label: t.navOperators, icon: Building2, match: (p: string) => p.startsWith('/operators') },
    { to: '/coverage', label: t.navCoverage, icon: Database, match: (p: string) => p.startsWith('/coverage') },
    { to: '/sources', label: t.navSources, icon: BookOpen, match: (p: string) => p.startsWith('/sources') },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-[1600px] items-center justify-between px-3 sm:px-5">
        <Link to="/" className="flex items-center gap-2.5 focus:outline-none">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-amber-700 text-xs font-bold tracking-tight text-white">
            BM
          </div>
          <div className="leading-tight">
            <div className="flex items-baseline gap-1.5">
              <span className="text-base font-bold tracking-tight text-slate-900">
                {t.brand}
              </span>
              <span className="text-xs font-medium text-amber-800">भारतमार्ग</span>
            </div>
            <p className="hidden text-[11px] text-slate-500 sm:block">{t.brandSub}</p>
          </div>
        </Link>

        <nav className="hidden items-center gap-1 lg:flex" aria-label="Primary navigation">
          {navItems.map((item) => {
            const active = item.match(location.pathname);
            const Icon = item.icon;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs font-medium transition-colors ${
                  active
                    ? 'bg-slate-900 text-white'
                    : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                <Icon className="h-3.5 w-3.5" aria-hidden="true" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <div
            className="inline-flex rounded-md border border-slate-200 bg-slate-50 p-0.5 text-xs"
            role="group"
            aria-label="Language selector"
          >
            <button
              type="button"
              onClick={() => setLang('en')}
              className={`rounded px-2 py-1 font-medium ${
                lang === 'en' ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
              }`}
            >
              EN
            </button>
            <button
              type="button"
              onClick={() => setLang('mr')}
              className={`rounded px-2 py-1 font-medium ${
                lang === 'mr' ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
              }`}
            >
              मराठी
            </button>
          </div>

          <button
            type="button"
            onClick={() => setOpen(!open)}
            className="rounded-md p-1.5 text-slate-700 hover:bg-slate-100 lg:hidden"
            aria-label="Toggle navigation menu"
            aria-expanded={open}
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {open && (
        <nav className="border-t border-slate-200 bg-white px-3 py-2 lg:hidden" aria-label="Mobile navigation">
          <div className="grid grid-cols-2 gap-1.5">
            {navItems.map((item) => {
              const active = item.match(location.pathname);
              const Icon = item.icon;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setOpen(false)}
                  className={`flex items-center gap-2 rounded-md px-3 py-2 text-xs font-medium ${
                    active ? 'bg-slate-900 text-white' : 'bg-slate-50 text-slate-700'
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </div>
        </nav>
      )}
    </header>
  );
}
