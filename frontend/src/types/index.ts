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
  state_name?: string | null;
  source_name?: string | null;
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

export interface BusStateTrackerItem {
  state_ut: string;
  unit_type: string;
  organizations_discovered: string;
  organization_codes: string;
  morth_reporting_srtus_2022: string;
  morth_fleet_held_2021_22: string;
  morth_buses_per_10lakh_2022: string;
  db_bus_facilities: string;
  gtfs_bus_feeds_indexed: string;
  gtfs_feed_ids: string;
  fleet_data_status: string;
  village_connectivity_status: string;
  recent_update_2024_26: string;
  remaining_research_gaps: string;
}

export interface BusOrganizationItem {
  code: string;
  name: string;
  state_ut: string;
  ownership_category: string;
  official_url: string;
  morth_2021_22_reported: string;
  depot_infrastructure_note: string;
  verification_status: string;
  fleet_held_2019_20: number | null;
  fleet_held_2020_21: number | null;
  fleet_held_2021_22: number | null;
  fleet_operated_2019_20: number | null;
  fleet_operated_2020_21: number | null;
  fleet_operated_2021_22: number | null;
  utilization_pct_2019_20: number | null;
  utilization_pct_2021_22: number | null;
}

export interface BusOverviewResponse {
  states_uts_tracked: number;
  organizations_catalogued: number;
  organizations_by_category: Record<string, number>;
  db_bus_operators: number;
  db_bus_facilities: number;
  db_bus_depots?: number;
  db_bus_terminals?: number;
  db_states_with_bus_facilities: number;
  db_states_missing_bus_facilities: string[];
  gtfs_bus_feeds_indexed: number;
  gtfs_feeds_ingested?: number;
  gtfs_total_stops_scanned?: number;
  gtfs_total_routes?: number;
  gtfs_total_trips?: number;
  osm_bus_audit: {
    total_elements?: number;
    cross_border_contaminated_zupeshawar?: number;
    note?: string;
  };
  morth_3yr_totals: Array<{
    fy: string;
    fleet_held: number;
    fleet_operated: number;
    utilization_pct: number;
  }>;
  top_states_by_morth_fleet_2022: BusStateTrackerItem[];
  source_manifest: Array<{
    id: string;
    title: string;
    publisher: string;
    url: string;
    format: string;
    pages?: number;
    size_bytes: number;
    sha256: string | null;
  }>;
}

export interface BusGtfsFeedItem {
  id: string;
  name: string;
  state: string;
  download?: string;
  routes?: number;
  stops?: number;
  trips?: number;
  agencies?: string[];
}

export interface BusGtfsReportFeed {
  feed_id: string;
  name?: string;
  state: string;
  status: string;
  stops_in_zip?: number;
  depots_found?: number;
  terminals_found?: number;
  stands_in_zip?: number;
  new_hubs_inserted?: number;
  routes_count?: number;
  trips_count?: number;
  size_bytes?: number;
  sha256?: string;
}

export interface BusGtfsReportResponse {
  feeds_processed: number;
  feeds_ingested: number;
  total_stops_scanned_in_zips?: number;
  total_depots_found?: number;
  total_terminals_found?: number;
  total_routes_in_zips?: number;
  total_trips_in_zips?: number;
  unique_hubs_in_geojson?: number;
  feeds: BusGtfsReportFeed[];
}
