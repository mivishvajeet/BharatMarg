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

export interface ResearchStatsResponse {
  methodology: string;
  discovery: {
    unique_urls_catalogued: number;
    unique_domains_catalogued: number;
    metro_evidence_sources_registered: number;
    rail_evidence_documents_catalogued: number;
    sample_domains: string[];
  };
  downloaded_and_collected: {
    total_source_files: number;
    pdfs_downloaded: number;
    docx_downloaded: number;
    csv_datasets: number;
    geojson_datasets: number;
    gtfs_zip_feeds: number;
    html_press_releases: number;
    by_extension: Record<string, number>;
  };
  processed_and_reviewed: {
    metro_pdf_page_findings: number;
    rail_documents_sha256_verified: number;
    web_research_updates_recorded: number;
    ocr_scanned_pdfs_processed: number;
    ocr_note: string;
    images_catalogued: number;
    images_note: string;
  };
  database_records: {
    states_and_uts: number;
    districts: number;
    subdistricts: number;
    villages: number;
    facilities_total: number;
    facilities_verified: number;
    facilities_awaiting_verification: number;
    operators: number;
    services: number;
    routes: number;
    ordered_stops: number;
    data_sources_registered: number;
    import_jobs_total: number;
    import_jobs_completed: number;
  };
  recent_verified_updates: Array<{
    id: string;
    category: string;
    system: string;
    operator: string;
    status: string;
    route_length_km?: number;
    milestone_date?: string;
    notes: string;
    source_url: string;
    verification_status: string;
  }>;
  rail_documents: Array<{
    doc_id: string;
    title: string;
    publisher: string;
    date: string;
    format: string;
    official_url: string;
    exists: boolean;
    size_bytes: number;
    sha256: string | null;
  }>;
  metro_document_findings_sample: Array<Record<string, string>>;
  metro_evidence_sources: Array<{
    id: string;
    publisher: string;
    title: string;
    city?: string;
    source_type?: string;
    landing_page?: string;
    evidence_grade?: string;
    geometry_status?: string;
    notes?: string;
  }>;
}

export interface Metro3DNetworkResponse {
  operator_code: string;
  operator_name: string;
  city_name: string;
  center: { lat: number; lon: number; zoom: number };
  elevation_disclaimer: string;
  stats: {
    total_stations: number;
    interchange_count: number;
    osm_underground_count: number;
    osm_elevated_count: number;
    osm_at_grade_count: number;
    unverified_elevation_count: number;
    wheelchair_tagged_count: number;
  };
  lines: Array<{
    service_id: number;
    line_name: string;
    color: string;
    stop_count: number;
    approx_length_km: number;
    opening_date: string;
    stops: Array<{ id: number; seq: number; name_en: string; lat: number; lon: number }>;
  }>;
  lines_geojson: GeoJSON.FeatureCollection;
  stations_geojson: GeoJSON.FeatureCollection;
  pillars_geojson: GeoJSON.FeatureCollection;
  segments_count: number;
  future_corridors: Array<Record<string, string>>;
}
