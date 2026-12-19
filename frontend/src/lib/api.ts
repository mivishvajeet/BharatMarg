import {
  BusGtfsFeedItem,
  BusGtfsReportResponse,
  BusOrganizationItem,
  BusOverviewResponse,
  BusStateTrackerItem,
  DataSourceItem,
  DistrictItem,
  FacilityItem,
  Metro3DNetworkResponse,
  ResearchStatsResponse,
  SearchResultItem,
  ServiceSummaryItem,
  StateItem,
  SubdistrictItem,
  VillageItem,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function fetchJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { signal });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`API ${res.status}: ${errText}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getMapConfig: () => fetchJson<{ vector_tiles_enabled: boolean; tile_url: string; tile_max_zoom: number; available_layers: string[] }>('/api/v1/geography/map-config'),
  getVectorTileTemplate: () => `${API_BASE}/api/v1/geography/tiles/{z}/{x}/{y}.pbf`,
  getBasemap: () => fetchJson<GeoJSON.FeatureCollection>('/api/v1/geography/basemap'),
  getStates: () => fetchJson<{ count: number; items: StateItem[] }>('/api/v1/geography/states'),
  getDistricts: (stateId: number, includeBoundary = false) =>
    fetchJson<{ count: number; items: DistrictItem[] }>(
      `/api/v1/geography/districts?state_id=${stateId}&include_boundary=${includeBoundary}`
    ),
  getSubdistricts: (districtId: number) =>
    fetchJson<{ count: number; items: SubdistrictItem[] }>(
      `/api/v1/geography/subdistricts?district_id=${districtId}`
    ),
  getVillages: (params: { subdistrictId?: number; districtId?: number; stateId?: number }) => {
    const sp = new URLSearchParams();
    if (params.subdistrictId) sp.set('subdistrict_id', String(params.subdistrictId));
    if (params.districtId) sp.set('district_id', String(params.districtId));
    if (params.stateId) sp.set('state_id', String(params.stateId));
    return fetchJson<{ total: number; items: VillageItem[] }>(`/api/v1/geography/villages?${sp.toString()}`);
  },
  search: (q: string, signal?: AbortSignal) =>
    fetchJson<{ query: string; count: number; items: SearchResultItem[] }>(
      `/api/v1/geography/search?q=${encodeURIComponent(q)}`,
      signal
    ),
  getGeographyEntity: (entityType: string, id: number) =>
    fetchJson<DistrictItem & { entity_type: string; subdistricts?: SubdistrictItem[] }>(
      `/api/v1/geography/${entityType}/${id}`
    ),
  getFacilities: (
    params: {
      mode?: string;
      stateId?: number;
      districtId?: number;
      bbox?: string;
      zoom?: number;
      limit?: number;
    },
    signal?: AbortSignal
  ) => {
    const sp = new URLSearchParams();
    if (params.mode && params.mode !== 'all') sp.set('mode', params.mode);
    if (params.stateId) sp.set('state_id', String(params.stateId));
    if (params.districtId) sp.set('district_id', String(params.districtId));
    if (params.bbox) sp.set('bbox', params.bbox);
    if (params.zoom !== undefined) sp.set('zoom', String(params.zoom));
    if (params.limit !== undefined) sp.set('limit', String(params.limit));
    return fetchJson<{ total: number; returned: number; truncated?: boolean; items: FacilityItem[] }>(
      `/api/v1/facilities?${sp.toString()}`,
      signal
    );
  },
  getFacility: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/facilities/${id}`),
  getServices: (mode?: string) =>
    fetchJson<{ count: number; items: ServiceSummaryItem[] }>(
      `/api/v1/services${mode && mode !== 'all' ? `?mode=${mode}` : ''}`
    ),
  getService: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/services/${id}`),
  getServiceRoute: (id: number, direction: string) =>
    fetchJson<{
      service_id: number;
      direction_code: string;
      headsign_en: string;
      evidence_type: string;
      evidence_label: string;
      geometry: GeoJSON.LineString | null;
      stops: Array<{ stop_sequence: number; facility_id: number; name_en: string; lat: number; lon: number }>;
      source: string | null;
      last_verified_at: string | null;
    }>(`/api/v1/services/${id}/route?direction=${direction}`),
  findConnections: (fromQ: string, toQ: string) =>
    fetchJson<Record<string, unknown>>(
      `/api/v1/connections/find?from_query=${encodeURIComponent(fromQ)}&to_query=${encodeURIComponent(toQ)}`
    ),
  getVillageTransport: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/villages/${id}/transport`),
  getVillageConnections: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/villages/${id}/connections`),
  getDistrictAccess: (id: number, statusFilter?: string) =>
    fetchJson<Record<string, unknown>>(
      `/api/v1/districts/${id}/access${statusFilter ? `?status_filter=${statusFilter}` : ''}`
    ),
  getOperators: () =>
    fetchJson<{
      count: number;
      items: Array<{
        id: number;
        code: string;
        name_en: string;
        name_local: string | null;
        mode: string | null;
        operator_type: string;
        state_name: string;
        reporting_level: string;
      }>;
    }>('/api/v1/operators'),
  getOperatorStats: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/operators/${id}/statistics`),
  getSources: () => fetchJson<{ count: number; items: DataSourceItem[] }>('/api/v1/sources'),
  getResearchStats: () => fetchJson<ResearchStatsResponse>('/api/v1/sources/research-stats'),
  getMetro3DNetwork: (operatorCode: string) =>
    fetchJson<Metro3DNetworkResponse>(`/api/v1/metro/3d-network?operator_code=${encodeURIComponent(operatorCode)}`),
  getBusOverview: () => fetchJson<BusOverviewResponse>('/api/v1/bus/overview'),
  getBusStates: (unitType?: string) =>
    fetchJson<{ count: number; items: BusStateTrackerItem[] }>(
      `/api/v1/bus/states${unitType ? `?unit_type=${encodeURIComponent(unitType)}` : ''}`
    ),
  getBusOrganizations: () => fetchJson<{ count: number; items: BusOrganizationItem[] }>('/api/v1/bus/organizations'),
  getBusGtfsFeeds: () => fetchJson<{ count: number; items: BusGtfsFeedItem[] }>('/api/v1/bus/gtfs-feeds'),
  getBusGtfsReport: () => fetchJson<BusGtfsReportResponse>('/api/v1/bus/gtfs-report'),
  getBusHubs: () => fetchJson<GeoJSON.FeatureCollection>('/api/v1/bus/hubs'),
  getSourceDetail: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/sources/${id}`),
  getNationalCoverage: () => fetchJson<Record<string, unknown>>('/api/v1/coverage/national'),
  getStateCoverage: (id: number) => fetchJson<Record<string, unknown>>(`/api/v1/coverage/states/${id}`),
  getMetroNetworks: () =>
    fetchJson<{
      count: number;
      items: Array<{
        operator_id: number;
        code: string;
        city_name: string;
        name_en: string;
        official_url: string | null;
        opening_year: number;
        line_count: number;
        center_lat: number;
        center_lon: number;
        zoom: number;
        status: string;
      }>;
    }>('/api/v1/metro/networks'),
  getMetroLines: (operatorCode?: string) =>
    fetchJson<GeoJSON.FeatureCollection>(
      `/api/v1/metro/lines${operatorCode ? `?operator_code=${encodeURIComponent(operatorCode)}` : ''}`
    ),
  getRailwayCorridors: () =>
    fetchJson<GeoJSON.FeatureCollection>('/api/v1/metro/railway-corridors'),
  getRailTracks: () =>
    fetchJson<GeoJSON.FeatureCollection>('/api/v1/rail/tracks'),
  getRailEvidence: () =>
    fetchJson<{
      metrics: Array<{ metric: string; value: string; notes: string; source: string }>;
      zone_electrification: Array<{ zone: string; electrified_pct: string; source: string }>;
      documents: Array<{
        doc_id: string;
        title: string;
        publisher: string;
        date: string;
        format: string;
        filename: string;
        official_url: string;
        exists: boolean;
        size_bytes: number;
        sha256: string | null;
      }>;
      documents_count: number;
    }>('/api/v1/rail/evidence'),
  getMetroExpansion: () =>
    fetchJson<{ count: number; geometry_ready_count: number; items: Array<Record<string, any>> }>('/api/v1/metro/expansion'),
  getMetroExpansionGeometry: () =>
    fetchJson<GeoJSON.FeatureCollection & { geometry_ready?: boolean; message?: string }>('/api/v1/metro/expansion/geometry'),
  getMetroRollingStock: () =>
    fetchJson<{ count: number; items: Array<Record<string, any>> }>('/api/v1/metro/rolling-stock'),
  getMetroManufacturingFacilities: () =>
    fetchJson<{ count: number; items: Array<Record<string, any>> }>('/api/v1/metro/manufacturing-facilities'),
  getMetroEngineeringCentres: () =>
    fetchJson<{ count: number; items: Array<Record<string, any>> }>('/api/v1/metro/engineering-centres'),
  getMetroStationEvidence: () =>
    fetchJson<{ count: number; items: Array<Record<string, any>> }>('/api/v1/metro/station-evidence'),
  getMetroTechnologyPartnerships: () =>
    fetchJson<{ count: number; items: Array<Record<string, any>> }>('/api/v1/metro/technology-partnerships'),
  getMetroCoverage: () =>
    fetchJson<{
      official_national_benchmark: Record<string, unknown>;
      gtfs_coverage: {
        systems_discovered: number;
        systems_imported: number;
        systems: Array<Record<string, unknown>>;
      };
    }>('/api/v1/metro/coverage'),
  exploreMetroRoute: (fromStationId: number, toStationId: number) =>
    fetchJson<{
      found: boolean;
      interchanges?: number;
      interchange_station?: string;
      message?: string;
      legs: Array<{
        service_id: number;
        line_name: string;
        color: string;
        stops: Array<{ facility_id: number; name_en: string }>;
      }>;
    }>(`/api/v1/metro/route-explorer?from_station_id=${fromStationId}&to_station_id=${toStationId}`),
};
