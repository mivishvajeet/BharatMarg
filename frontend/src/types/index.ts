export type TransportModeCode = 'all' | 'bus' | 'rail' | 'metro' | 'air' | 'water';

export type AvailabilityStatus =
  | 'available'
  | 'partially_available'
  | 'awaiting_verification'
  | 'data_unavailable';

export interface StateItem {
  id: number;
  lgd_code: string;
  name_en: string;
  name_local: string | null;
  state_type: string;
  iso_code: string | null;
  local_terminology_subdistrict: string;
  centroid_lat: number | null;
  centroid_lon: number | null;
}

export interface DistrictItem {
  id: number;
  state_id: number;
  lgd_code: string | null;
  name_en: string;
  name_local: string | null;
  census_code: string | null;
  centroid_lat: number | null;
  centroid_lon: number | null;
  boundary_geojson?: GeoJSON.Geometry | null;
}

export interface SubdistrictItem {
  id: number;
  district_id: number;
  state_id: number;
  lgd_code: string;
  name_en: string;
  name_local: string | null;
  unit_type: string;
  centroid_lat: number | null;
  centroid_lon: number | null;
}

export interface VillageItem {
  id: number;
  subdistrict_id: number;
  district_id: number;
  state_id: number;
  lgd_code: string;
  name_en: string;
  name_local: string | null;
  population: number | null;
  census_year: number | null;
  centroid_lat: number | null;
  centroid_lon: number | null;
  access_status: string;
}

export interface SearchResultItem {
  entity_type: 'state' | 'district' | 'subdistrict' | 'village' | 'facility' | 'operator' | 'service';
  id: number;
  mode?: string | null;
  code?: string | null;
  name_en: string;
  name_local: string | null;
  lgd_code?: string | null;
  subtitle: string;
  state_id?: number;
  district_id?: number;
  subdistrict_id?: number;
  lat?: number | null;
  lon?: number | null;
  url: string;
}

export interface FacilityItem {
  id: number;
  mode: 'bus' | 'rail' | 'metro' | 'air' | 'water';
  facility_type: string;
  facility_type_name: string;
  category: string;
  name_en: string;
  name_local: string | null;
  code: string | null;
  lat: number;
  lon: number;
  state_id: number | null;
  district_id: number | null;
  village_id: number | null;
  is_interchange: boolean;
  verification_status: string;
  last_verified_at: string | null;
}

export interface ServiceSummaryItem {
  id: number;
  service_code: string | null;
  name_en: string;
  name_local: string | null;
  service_type: string;
  mode: string;
  operator: { id: number; code: string; name_en: string } | null;
  source: string | null;
  last_verified_at: string | null;
}

export interface DataSourceItem {
  id: number;
  source_code: string;
  dataset_name: string;
  publisher: string;
  official_url: string;
  geographic_coverage: string;
  reporting_period: string | null;
  data_format: string;
  reuse_terms: string;
  attribution_text: string;
  refresh_frequency: string | null;
  last_retrieval_date: string | null;
  last_verification_date: string | null;
  known_limitations: string | null;
  original_source_id: string | null;
  import_status: string;
}
