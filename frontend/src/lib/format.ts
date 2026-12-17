/**
 * Indian numbering system formatters (thousand separators, Lakh, Crore, ₹).
 */
export function formatIndianNumber(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return 'Unavailable';
  return new Intl.NumberFormat('en-IN').format(val);
}

export function formatLakhCrore(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return 'Unavailable';
  if (val >= 10000000) {
    return `${(val / 10000000).toFixed(2)} Cr (${formatIndianNumber(val)})`;
  }
  if (val >= 100000) {
    return `${(val / 100000).toFixed(2)} Lakh (${formatIndianNumber(val)})`;
  }
  return formatIndianNumber(val);
}

export function formatINR(croreVal: number | null | undefined): string {
  if (croreVal === null || croreVal === undefined) return 'Unavailable';
  return `₹ ${new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 }).format(croreVal)} Cr`;
}

export function formatAvailabilityLabel(status: string): {
  label: string;
  badgeClass: string;
  symbol: string;
} {
  switch (status) {
    case 'available':
      return {
        label: 'Available',
        badgeClass: 'bg-emerald-50 text-emerald-800 border-emerald-200',
        symbol: '●',
      };
    case 'partially_available':
      return {
        label: 'Partially available',
        badgeClass: 'bg-amber-50 text-amber-800 border-amber-200',
        symbol: '◐',
      };
    case 'awaiting_verification':
      return {
        label: 'Awaiting verification',
        badgeClass: 'bg-sky-50 text-sky-800 border-sky-200',
        symbol: '◌',
      };
    default:
      return {
        label: 'Data unavailable',
        badgeClass: 'bg-slate-100 text-slate-700 border-slate-300',
        symbol: '○',
      };
  }
}

export const MODE_META: Record<
  string,
  { label: string; labelMr: string; color: string; shortCode: string }
> = {
  bus: { label: 'Bus', labelMr: 'बस', color: '#B86A40', shortCode: 'BUS' },
  rail: { label: 'Rail', labelMr: 'रेल्वे', color: '#315C70', shortCode: 'RAIL' },
  metro: { label: 'Metro', labelMr: 'मेट्रो', color: '#486B57', shortCode: 'MTR' },
  air: { label: 'Air', labelMr: 'विमान', color: '#8B6B8E', shortCode: 'AIR' },
  water: { label: 'Water', labelMr: 'जलमार्ग', color: '#3C7D8A', shortCode: 'WTR' },
};
