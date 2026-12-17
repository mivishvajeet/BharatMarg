import type { SVGProps } from 'react';

export type BharatGlyphName = 'chakra' | 'bridge' | 'district' | 'civic' | 'coverage' | 'folio' | 'bus' | 'rail' | 'air' | 'water' | 'place' | 'route';

const common: SVGProps<SVGSVGElement> = {
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.65,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
};

export function BharatGlyph({ name, className = '' }: { name: BharatGlyphName; className?: string }) {
  return (
    <svg {...common} className={className}>
      {name === 'chakra' && <><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="1.5" />{Array.from({ length: 8 }, (_, i) => <path key={i} d="M12 3v7.5" transform={`rotate(${i * 45} 12 12)`} />)}</>}
      {name === 'bridge' && <><path d="M2.5 18.5h19M4 18.5v-3.2c0-4.5 3.6-8.1 8-8.1s8 3.6 8 8.1v3.2M7 18.5v-3m10 3v-3M3 6.5h3m12 0h3M6 6.5l2 2m10-2-2 2" /><path d="M12 7.2v11.3" strokeDasharray="1.5 2" /></>}
      {name === 'district' && <><path d="M4 5.5 10 3l5 2 5-2v15l-5 2-5-2-6 2z" /><path d="m10 3v15m5-13v15" /><circle cx="15" cy="10" r="2.2" /><path d="M15 12.2v2" /></>}
      {name === 'civic' && <><path d="M3 9 12 3l9 6M4.5 10h15M5.5 20h13M7 10v9m5-9v9m5-9v9M3.5 21h17" /><path d="M10 6.8h4" /></>}
      {name === 'coverage' && <><circle cx="12" cy="12" r="8.8" /><path d="M12 3.2v17.6M3.2 12h17.6M5.8 5.8l12.4 12.4M18.2 5.8 5.8 18.2" /><circle cx="12" cy="12" r="2.3" /></>}
      {name === 'folio' && <><path d="M4 5.5c3-1.5 5.7-1.1 8 1.1v13c-2.3-2.2-5-2.6-8-1.1zM20 5.5c-3-1.5-5.7-1.1-8 1.1v13c2.3-2.2 5-2.6 8-1.1z" /><path d="M7 9h2.5M7 12h2.5m5-3H17m-2.5 3H17" /></>}
      {name === 'bus' && <><rect x="4" y="4" width="16" height="14" rx="3" /><path d="M7 18v2m10-2v2M4 13h16M7.5 8h9" /><circle cx="8" cy="15.5" r=".8" fill="currentColor"/><circle cx="16" cy="15.5" r=".8" fill="currentColor"/></>}
      {name === 'rail' && <><rect x="6" y="3" width="12" height="15" rx="4" /><path d="M8.5 7h7M9 18l-2 3m8-3 2 3M4 21h16M8 13h.1m7.8 0h.1" /></>}
      {name === 'air' && <><path d="m3 13 8-2.5L13 3l2 1-1 6 6 2.5c1 .4 1 1.6 0 2l-6 1-2 5-1.5-.5.5-5L3 14.5z" /></>}
      {name === 'water' && <><path d="M3 15.5h18l-3 4H7zM5 12l2-2 2 2 2-2 2 2 2-2 2 2" /><path d="M12 3v5m-2-3 2 3 2-3" /></>}
      {name === 'place' && <><path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z" /><circle cx="12" cy="10" r="2.2" /></>}
      {name === 'route' && <><circle cx="5" cy="18" r="2" /><circle cx="19" cy="6" r="2" /><path d="M7 18h3a3 3 0 0 0 3-3v-6a3 3 0 0 1 3-3h1" /><path d="m15 3 2 3-2 3" /></>}
    </svg>
  );
}
