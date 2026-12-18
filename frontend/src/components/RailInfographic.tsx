import { useState } from 'react';

interface EraCard {
  period: string;
  title: string;
  summary: string;
  highlight: string;
  /** SVG path(s) highlighted in accent color for this era */
  accentPaths: string[];
  accentColor: string;
}

const ERAS: EraCard[] = [
  {
    period: '1853–1947',
    title: 'Trunk Origins',
    summary: 'First passenger line (1853) and multi-gauge trunk arteries linking port presidencies.',
    highlight: 'Multi-gauge network',
    accentPaths: ['M 44 68 L 48 54 L 64 46'],
    accentColor: '#78716C',
  },
  {
    period: '1951–1990',
    title: 'Zonal Integration',
    summary: 'Indian Railways reorganized into zones; Golden Quadrilateral & early AC electrification.',
    highlight: 'Trunk consolidation',
    accentPaths: ['M 44 26 L 30 56 L 54 78 L 76 42 Z'],
    accentColor: '#1E3A8A',
  },
  {
    period: '1991–2013',
    title: 'Unigauge & Early BG',
    summary: 'Broad Gauge conversion across trunk routes; 21,801 RKm electrified over ~60 years.',
    highlight: '21,801 RKm electrified',
    accentPaths: ['M 44 26 L 76 42', 'M 44 26 L 30 56'],
    accentColor: '#0284C7',
  },
  {
    period: '2014–2024',
    title: 'DFCCIL & Mission Mode',
    summary: 'EDFC (1,337 km) & WDFC (1,506 km) commissioned; Kavach 4.0 approved (July 2024).',
    highlight: '2,843 RKm DFC core',
    accentPaths: ['M 36 22 L 74 42', 'M 42 24 L 30 58'],
    accentColor: '#B45309',
  },
  {
    period: '2025–2026',
    title: '99.6% Electrified',
    summary: '48,072 RKm electrified (2014–26); 738 RKm Kavach 4.0 live; 6,851 TKm CTR.',
    highlight: '99.6% BG electrified',
    accentPaths: ['M 44 26 L 30 56 L 54 78 L 76 42 Z', 'M 44 26 L 54 78'],
    accentColor: '#059669',
  },
  {
    period: '2027+ HORIZON',
    title: 'HSR & New DFC',
    summary: 'MAHSR 508 km (Surat–Vapi 97 km Aug 2027); Dankuni–Surat DFC (Budget 2026).',
    highlight: 'B28 280 kmph HSR',
    accentPaths: ['M 29 44 L 30 58', 'M 76 42 L 30 52'],
    accentColor: '#BE123C',
  },
];

interface NodeInfo {
  id: string;
  label: string;
  x: number;
  y: number;
  role: string;
  corridor: string;
  anchor?: 'start' | 'end' | 'middle';
  dx?: number;
  dy?: number;
}

const NODES: NodeInfo[] = [
  { id: 'LDH', label: 'Ludhiana', x: 265, y: 78, role: 'EDFC Northern Terminus', corridor: 'EDFC (1,337 km)', anchor: 'end', dx: -10, dy: 4 },
  { id: 'NDLS', label: 'Delhi NCR / Dadri', x: 315, y: 128, role: 'GQ / GD & WDFC Hub', corridor: 'WDFC + Kavach 4.0', anchor: 'start', dx: 12, dy: -6 },
  { id: 'MTJ', label: 'Palwal–Mathura', x: 325, y: 168, role: 'Kavach 4.0 Live (633 RKm to Nagda)', corridor: 'Rajya Sabha Q. 1563', anchor: 'start', dx: 12, dy: 4 },
  { id: 'CNB', label: 'Kanpur', x: 425, y: 175, role: 'EDFC + Delhi–Howrah Trunk', corridor: 'EDFC / IR-GD', anchor: 'start', dx: 10, dy: -8 },
  { id: 'ADI', label: 'Ahmedabad', x: 205, y: 245, role: 'MAHSR Northern Terminus', corridor: 'MAHSR (508 km)', anchor: 'end', dx: -10, dy: -4 },
  { id: 'ST', label: 'Surat – Vapi', x: 215, y: 292, role: 'First HSR Run Target: Aug 2027 (97 km, B28)', corridor: 'SCR 8th Report Ch. XV', anchor: 'end', dx: -12, dy: 4 },
  { id: 'NAD', label: 'Nagda', x: 295, y: 245, role: 'Kavach 4.0 Western Sector End', corridor: 'Palwal–Mathura–Nagda', anchor: 'start', dx: 10, dy: -6 },
  { id: 'HWH', label: 'Dankuni / Howrah', x: 585, y: 235, role: 'EDFC East Terminus + Kavach 4.0 (105 RKm)', corridor: 'EDFC + Howrah–Bardhaman', anchor: 'start', dx: 12, dy: 4 },
  { id: 'BOMBAY', label: 'Mumbai / JNPT', x: 220, y: 345, role: 'WDFC South Terminus & MAHSR', corridor: 'WDFC (1,506 km)', anchor: 'end', dx: -12, dy: 4 },
  { id: 'NGP', label: 'Nagpur', x: 395, y: 300, role: 'Central India Diamond Crossing', corridor: 'North–South / East–West', anchor: 'start', dx: 12, dy: 4 },
  { id: 'SC', label: 'Secunderabad (SCR)', x: 395, y: 382, role: 'Kavach Ver 3.2 Pioneer (1,465 RKm)', corridor: 'South Central Railway', anchor: 'start', dx: 12, dy: 4 },
  { id: 'MAS', label: 'Chennai', x: 465, y: 455, role: 'Southern GQ Anchor', corridor: 'IR Golden Quadrilateral', anchor: 'start', dx: 12, dy: 4 },
  { id: 'SBC', label: 'Bengaluru', x: 375, y: 465, role: 'SWR (96.1% Electrified)', corridor: 'Lok Sabha Q. 563', anchor: 'end', dx: -12, dy: 4 },
];

export function RailInfographic() {
  const [activeNode, setActiveNode] = useState<NodeInfo | null>(NODES[2]);

  return (
    <section
      className="rounded-xl border border-stone-300 bg-[#F7F3EA] p-5 text-stone-900 shadow-xs sm:p-7"
      aria-label="Indian Railways Track & Corridor Editorial Infographic"
    >
      {/* Top Chronology Strip (Era Small Multiples) */}
      <div className="border-b border-stone-300 pb-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="inline-flex items-center gap-2 bg-stone-900 px-2.5 py-1 text-[10px] font-bold uppercase tracking-[0.18em] text-[#F7F3EA]">
            <span>Chronology</span>
            <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
          </div>
          <span className="font-mono text-[10px] uppercase tracking-widest text-stone-500">
            Indian Railways · Track &amp; Corridor Evolution (1853–2027+)
          </span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
          {ERAS.map((era) => (
            <div key={era.period} className="flex flex-col justify-between border-t border-stone-300 pt-2.5">
              <div>
                <div className="mb-2 flex items-center justify-center rounded border border-stone-200/80 bg-[#F1ECE1] py-2">
                  <svg viewBox="0 0 100 95" className="h-16 w-20" aria-hidden="true">
                    {/* Muted India schematic silhouette */}
                    <path
                      d="M 44 10 L 58 24 L 78 36 L 86 44 L 72 56 L 54 86 L 40 76 L 26 52 L 18 42 L 32 24 Z"
                      fill="#E7E0D2"
                      stroke="#C7BEAE"
                      strokeWidth="1"
                    />
                    {/* Base muted trunk lines */}
                    <path
                      d="M 44 26 L 30 56 L 54 78 L 76 42 Z"
                      fill="none"
                      stroke="#CBC3B4"
                      strokeWidth="1.5"
                    />
                    {era.accentPaths.map((d, i) => (
                      <path
                        key={i}
                        d={d}
                        fill="none"
                        stroke={era.accentColor}
                        strokeWidth="2.8"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    ))}
                  </svg>
                </div>
                <div className="font-serif text-sm font-bold text-stone-900">{era.period}</div>
                <div className="text-[11px] font-semibold text-stone-700">{era.title}</div>
                <p className="mt-1 text-[11px] leading-snug text-stone-600">{era.summary}</p>
              </div>
              <div className="mt-2 inline-block self-start rounded bg-stone-200/70 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-stone-800">
                {era.highlight}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Main Split: Editorial Headline + Legend (Left) & Topological Corridor Diagram (Right) */}
      <div className="mt-6 grid gap-6 lg:grid-cols-12">
        {/* Left Editorial Column */}
        <div className="flex flex-col justify-between space-y-5 lg:col-span-4">
          <div>
            <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-800">
              Infographic · National Rail Atlas
            </div>
            <h2 className="mt-1 font-serif text-3xl font-black leading-[1.02] tracking-tight text-stone-900 sm:text-4xl">
              99.6%
              <span className="mt-1 block text-xl font-bold tracking-normal text-stone-800 sm:text-2xl">
                BROAD GAUGE ELECTRIFIED
              </span>
            </h2>
            <p className="mt-3 text-xs leading-relaxed text-stone-700">
              India’s broad-gauge rail network has transitioned from <strong>21,801 RKm</strong> electrified
              before 2014 to <strong>48,072 RKm</strong> added during 2014–26, reaching <strong>99.6%</strong>{' '}
              electrification alongside <strong>2,843 RKm</strong> of Dedicated Freight Corridors and{' '}
              <strong>Kavach 4.0</strong> automatic train protection.
            </p>
          </div>

          {/* Active Node Inspector Card */}
          {activeNode && (
            <div className="rounded-lg border border-stone-300 bg-white/80 p-3.5 shadow-2xs">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-amber-800">
                  Selected Corridor Node
                </span>
                <span className="rounded bg-stone-900 px-1.5 py-0.5 font-mono text-[10px] font-bold text-white">
                  {activeNode.id}
                </span>
              </div>
              <div className="mt-1 font-serif text-base font-bold text-stone-900">{activeNode.label}</div>
              <div className="text-xs font-medium text-stone-700">{activeNode.role}</div>
              <div className="mt-1 text-[11px] text-stone-500">Evidence: {activeNode.corridor}</div>
            </div>
          )}

          {/* Compact Line Badges (Barcelona-style system legend) */}
          <div className="space-y-2 border-t border-stone-300 pt-4">
            <div className="text-[10px] font-bold uppercase tracking-[0.16em] text-stone-700">
              National Corridor Layers
            </div>
            <div className="flex flex-wrap gap-1.5">
              {[
                { code: 'IR-GQ', name: 'Golden Quad', bg: '#1E3A8A' },
                { code: 'EDFC', name: '1,337 km', bg: '#D97706' },
                { code: 'WDFC', name: '1,506 km', bg: '#B45309' },
                { code: 'KAV-4', name: '738 RKm', bg: '#059669' },
                { code: 'MAHSR', name: '508 km', bg: '#BE123C' },
              ].map((b) => (
                <span
                  key={b.code}
                  className="inline-flex items-center gap-1.5 rounded border border-stone-300 bg-white/80 px-2 py-1 text-[11px]"
                >
                  <span
                    className="rounded px-1 py-0.5 font-mono text-[10px] font-bold text-white"
                    style={{ backgroundColor: b.bg }}
                  >
                    {b.code}
                  </span>
                  <span className="font-medium text-stone-700">{b.name}</span>
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Right Hero Schematic Transit Diagram */}
        <div className="relative rounded-lg border border-stone-300 bg-[#F2EDE2] p-3 lg:col-span-8">
          <svg
            viewBox="0 0 700 520"
            className="h-auto w-full select-none"
            role="img"
            aria-label="Schematic map of India Golden Quadrilateral, Dedicated Freight Corridors, Kavach 4.0 and High Speed Rail"
          >
            {/* Subtle India Outline */}
            <path
              d="M 290 25 L 360 65 L 430 125 L 555 170 L 635 160 L 665 190 L 615 245 L 580 265 L 495 360 L 455 465 L 395 505 L 350 480 L 295 415 L 220 350 L 185 280 L 145 245 L 185 205 L 210 155 L 255 75 Z"
              fill="#EAE3D3"
              stroke="#CFC6B4"
              strokeWidth="1.5"
            />

            {/* Callout Box 1: Kavach 4.0 */}
            <g>
              <rect x="440" y="42" width="225" height="68" rx="4" fill="#FCFBF7" stroke="#A8A29E" strokeWidth="1" />
              <text x="452" y="60" className="fill-emerald-800 text-[10px] font-bold uppercase">
                ◆ Kavach 4.0 Commissioned
              </text>
              <text x="452" y="75" className="fill-stone-700 text-[10px]">
                738 RKm live: Palwal–Mathura–Nagda
              </text>
              <text x="452" y="89" className="fill-stone-700 text-[10px]">
                (633 RKm) + Howrah–Bardhaman (105 RKm).
              </text>
              <text x="452" y="102" className="fill-stone-500 text-[9px]">
                15,512 RKm ongoing · 4,154 Locos equipped
              </text>
              <line x1="440" y1="84" x2="325" y2="168" stroke="#059669" strokeWidth="1" strokeDasharray="3 2" />
            </g>

            {/* Callout Box 2: Future Corridors */}
            <g>
              <rect x="28" y="390" width="232" height="72" rx="4" fill="#FCFBF7" stroke="#A8A29E" strokeWidth="1" />
              <text x="40" y="408" className="fill-rose-800 text-[10px] font-bold uppercase">
                ◆ Upcoming Projects (2026–27)
              </text>
              <text x="40" y="423" className="fill-stone-700 text-[10px]">
                MAHSR (508 km): Surat–Vapi 97 km
              </text>
              <text x="40" y="437" className="fill-stone-700 text-[10px]">
                target Aug 2027 with indigenous B28.
              </text>
              <text x="40" y="451" className="fill-stone-700 text-[10px]">
                New Dankuni–Surat DFC (Budget 2026).
              </text>
              <line x1="150" y1="390" x2="215" y2="292" stroke="#BE123C" strokeWidth="1" strokeDasharray="3 2" />
            </g>

            {/* 1. Golden Quadrilateral & Diagonal (Indigo) */}
            <path
              d="M 315 128 L 425 175 L 585 235 L 465 455 L 375 465 L 220 345 L 295 245 L 325 168 Z"
              fill="none"
              stroke="#1E3A8A"
              strokeWidth="4.5"
              strokeLinejoin="round"
            />
            <path
              d="M 315 128 L 395 300 L 395 382 L 465 455"
              fill="none"
              stroke="#1E3A8A"
              strokeWidth="3.5"
              strokeLinejoin="round"
            />

            {/* 2. EDFC (Amber) */}
            <path
              d="M 265 78 L 315 128 L 425 175 L 585 235"
              fill="none"
              stroke="#D97706"
              strokeWidth="4"
              strokeDasharray="8 3"
              strokeLinecap="round"
            />

            {/* 3. WDFC (Burnt Sienna) */}
            <path
              d="M 315 128 L 205 245 L 215 292 L 220 345"
              fill="none"
              stroke="#B45309"
              strokeWidth="4"
              strokeDasharray="8 3"
              strokeLinecap="round"
            />

            {/* 4. Kavach 4.0 Live Halo (Emerald) */}
            <path
              d="M 315 128 L 325 168 L 295 245"
              fill="none"
              stroke="#059669"
              strokeWidth="8"
              strokeOpacity="0.35"
              strokeLinecap="round"
            />

            {/* 5. MAHSR Under Construction (Crimson Dotted) */}
            <path
              d="M 205 245 L 215 292 L 220 345"
              fill="none"
              stroke="#BE123C"
              strokeWidth="3"
              strokeDasharray="3 4"
              strokeLinecap="round"
            />

            {/* Station / Junction Nodes */}
            {NODES.map((node) => {
              const isSelected = activeNode?.id === node.id;
              return (
                <g
                  key={node.id}
                  onMouseEnter={() => setActiveNode(node)}
                  onClick={() => setActiveNode(node)}
                  className="cursor-pointer"
                >
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={isSelected ? 7.5 : 5.5}
                    fill="#FFFFFF"
                    stroke={isSelected ? '#B45309' : '#1C1917'}
                    strokeWidth={isSelected ? 3 : 2.2}
                  />
                  <text
                    x={node.x + (node.dx || 0)}
                    y={node.y + (node.dy || 0)}
                    textAnchor={node.anchor || 'start'}
                    className={`text-[10.5px] ${isSelected ? 'fill-amber-900 font-bold' : 'fill-stone-800 font-semibold'}`}
                  >
                    {node.label}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>
      </div>
    </section>
  );
}
