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
  lgd_code: string;
  name_en: string;
  name_local: string | null;
  census_code: string | null;
  centroid_lat: number | null;
  centroid_lon: number | null;
  boundary_geojson?: GeoJSON.Geometry | null;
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
