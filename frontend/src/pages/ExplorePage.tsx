import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { ArrowLeftRight, ChevronRight, Layers, ExternalLink, Info, X, Box } from 'lucide-react';
import { IndiaMap, MetroNetworkHub } from '../components/IndiaMap';
import { BharatGlyph } from '../components/BharatGlyph';
import { SearchBar } from '../components/SearchBar';
import { Language, translations } from '../i18n/translations';
import { api } from '../lib/api';
import { formatAvailabilityLabel, formatIndianNumber, MODE_META } from '../lib/format';
import {
  DistrictItem,
  FacilityItem,
  SearchResultItem,
  ServiceSummaryItem,
  StateItem,
  SubdistrictItem,
  TransportModeCode,
  VillageItem,
} from '../types';

interface ExplorePageProps {
  lang: Language;
}

interface FacilityDetail extends FacilityItem {
  verified_interchanges?: Array<{
    facility_id: number;
    facility_name: string;
    distance_meters: number;
    distance_method: string;
  }>;
  services?: Array<{ service_id: number; name_en: string }>;
  provenance?: { dataset_name: string };
}

interface ServiceRouteDetail {
  service_id: number;
  direction_code: string;
  headsign_en: string;
  evidence_label: string;
  evidence_type: string;
  source: string;
  last_verified_at: string | null;
  geometry: GeoJSON.LineString | null;
  stops: Array<{ stop_sequence: number; name_en: string; lat: number; lon: number; facility_id: number }>;
}

interface CoverageRow {
  mode: string;
  facility_locations_status: string;
}

interface CoveragePayload {
  modes?: CoverageRow[];
  by_mode?: CoverageRow[];
}

export function ExplorePage({ lang }: ExplorePageProps) {
  const t = translations[lang];
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { entityType, entityId } = useParams<{ entityType?: string; entityId?: string }>();

  const initialMode = (searchParams.get('mode') as TransportModeCode) || 'all';
  const [mode, setMode] = useState<TransportModeCode>(
    ['all', 'bus', 'rail', 'metro', 'air', 'water'].includes(initialMode) ? initialMode : 'all'
  );
  const [states, setStates] = useState<StateItem[]>([]);
  const [selectedState, setSelectedState] = useState<StateItem | null>(null);
  const [districts, setDistricts] = useState<DistrictItem[]>([]);
  const [selectedDistrict, setSelectedDistrict] = useState<DistrictItem | null>(null);
  const [subdistricts, setSubdistricts] = useState<SubdistrictItem[]>([]);
  const [selectedSubdistrict, setSelectedSubdistrict] = useState<SubdistrictItem | null>(null);
  const [villages, setVillages] = useState<VillageItem[]>([]);

  const [facilities, setFacilities] = useState<FacilityItem[]>([]);
  const [busHubsCache, setBusHubsCache] = useState<FacilityItem[] | null>(null);
  const [facilityTotal, setFacilityTotal] = useState(0);
  const [facilityTruncated, setFacilityTruncated] = useState(false);
  const [selectedFacility, setSelectedFacility] = useState<FacilityDetail | null>(null);

  const [services, setServices] = useState<ServiceSummaryItem[]>([]);
  const [selectedServiceRoute, setSelectedServiceRoute] = useState<ServiceRouteDetail | null>(null);
  const [routeDirection, setRouteDirection] = useState<'outbound' | 'inbound'>('outbound');

  const [metroNetworks, setMetroNetworks] = useState<MetroNetworkHub[]>([]);
  const [selectedMetroNetwork, setSelectedMetroNetwork] = useState<string>('');
  const [metroLinesGeojson, setMetroLinesGeojson] = useState<GeoJSON.FeatureCollection | null>(null);

  const [coverage, setCoverage] = useState<CoveragePayload | null>(null);
  const [boundaryGeojson, setBoundaryGeojson] = useState<GeoJSON.FeatureCollection | null>(null);
  const [centerTarget, setCenterTarget] = useState<{ lat: number; lon: number; zoom: number } | null>(null);
  const [viewport, setViewport] = useState<{ bbox: string; zoom: number }>({
    bbox: '68,6.5,97.5,37.5',
    zoom: 4.3,
  });
  const [mapTheme, setMapTheme] = useState<'light' | 'dark'>('light');
  const [showRailCorridors, setShowRailCorridors] = useState<boolean>(
    searchParams.get('rail_lines') === '1' || initialMode === 'rail'
  );
  const [railwayLinesGeojson, setRailwayLinesGeojson] = useState<GeoJSON.FeatureCollection | null>(null);

  // Contextual drawer — closed by default so the map gets 100% of the canvas
  const [drawerOpen, setDrawerOpen] = useState<boolean>(false);

  // Load color-coded Metro networks & lines when Metro mode is active
  useEffect(() => {
    if (mode !== 'metro') {
      setMetroLinesGeojson(null);
      return;
    }
    api.getMetroNetworks().then((res) => setMetroNetworks(res.items)).catch(() => {});
    api.getMetroLines(selectedMetroNetwork || undefined).then(setMetroLinesGeojson).catch(() => {});
  }, [mode, selectedMetroNetwork]);

  // Load real OSM/DFC/HSR rail tracks when toggled or Rail mode is active
  useEffect(() => {
    if (!showRailCorridors && mode !== 'rail') {
      setRailwayLinesGeojson(null);
      return;
    }
    api.getRailwayCorridors().then(setRailwayLinesGeojson).catch(() => {});
  }, [showRailCorridors, mode]);

  // Initial load: states + national coverage
  useEffect(() => {
    api.getStates().then((res) => setStates(res.items)).catch(() => {});
    api.getNationalCoverage().then((res) => setCoverage(res as CoveragePayload)).catch(() => {});
  }, []);

  // Load shareable deep links /explore/state/:id or /explore/district/:id
  useEffect(() => {
    if (!entityType || !entityId) return;
    const idNum = Number(entityId);
    if (Number.isNaN(idNum)) return;
    if (entityType === 'state') {
      const found = states.find((s) => s.id === idNum);
      if (found) handleSelectState(found);
    } else if (entityType === 'district') {
      api.getGeographyEntity('district', idNum).then((d) => {
        const dist = d as DistrictItem;
        setSelectedDistrict(dist);
        setDrawerOpen(true);
        if (dist.centroid_lat && dist.centroid_lon) {
          setCenterTarget({ lat: dist.centroid_lat, lon: dist.centroid_lon, zoom: 8.5 });
        }
        api.getSubdistricts(dist.id).then((sd) => setSubdistricts(sd.items)).catch(() => {});
      }).catch(() => {});
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [entityType, entityId, states]);

  // Load nationwide GTFS hubs plus explicitly labelled APSRTC / OSM station candidates once when Bus mode is active
  useEffect(() => {
    if (mode !== 'bus' || busHubsCache !== null) return;
    api
      .getBusHubs()
      .then((gj) => {
        const items: FacilityItem[] = (gj.features || []).map((f, idx) => {
          const coords = (f.geometry as GeoJSON.Point).coordinates;
          const p = (f.properties || {}) as Record<string, string>;
          const isOsmCandidate = p.map_layer_status === 'candidate_unverified';
          const hasApsrtcEvidence = Array.isArray(p.apsrtc_station_evidence) && p.apsrtc_station_evidence.length > 0;
          const ftype = p.facility_type === 'bus_depot' ? 'bus_depot' : 'bus_terminal';
          return {
            id: -(idx + 1),
            mode: 'bus',
            facility_type: ftype,
            facility_type_name: isOsmCandidate ? 'Bus Station (OSM candidate)' : ftype === 'bus_depot' ? 'Bus Depot (GTFS)' : 'Bus Terminal / Station (GTFS)',
            category: ftype === 'bus_depot' ? 'hub' : 'terminal',
            name_en: p.name_en || 'Bus Hub',
            name_local: null,
            code: p.feed_id || null,
            lat: coords[1],
            lon: coords[0],
            state_id: null,
            state_name: p.state || null,
            source_name: p.source_name || (hasApsrtcEvidence ? 'India GTFS feed + APSRTC / OSM cross-reference' : 'India GTFS feed'),
            district_id: null,
            village_id: null,
            is_interchange: ftype === 'bus_terminal',
            verification_status: p.verification_status || (hasApsrtcEvidence ? 'osm_candidate_unverified' : 'unverified'),
            last_verified_at: null,
          };
        });
        setBusHubsCache(items);
      })
      .catch(() => setBusHubsCache([]));
  }, [mode, busHubsCache]);

  // Fetch viewport facilities with debouncing + AbortController cancellation
  useEffect(() => {
    if (mode === 'metro' && viewport.zoom < 7.2) {
      setFacilities([]);
      setFacilityTotal(0);
      setFacilityTruncated(false);
      return;
    }
    if (mode === 'bus' && viewport.zoom < 8.5 && !selectedDistrict && !selectedState && busHubsCache && busHubsCache.length > 0) {
      setFacilities(busHubsCache);
      setFacilityTotal(busHubsCache.length);
      setFacilityTruncated(false);
      return;
    }
    const controller = new AbortController();
    const timer = setTimeout(() => {
      api
        .getFacilities(
          {
            mode,
            stateId: selectedState?.id,
            districtId: selectedDistrict?.id,
            bbox: viewport.bbox,
            zoom: viewport.zoom,
            limit: mode === 'bus' ? 1000 : 500,
          },
          controller.signal
        )
        .then((res) => {
          setFacilities(res.items);
          setFacilityTotal(res.total);
          setFacilityTruncated(Boolean(res.truncated));
        })
        .catch((err) => {
          if (err?.name !== 'AbortError') {
            setFacilityTruncated(false);
          }
        });
    }, 240);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [mode, selectedState?.id, selectedDistrict?.id, viewport.bbox, viewport.zoom, busHubsCache]);

  useEffect(() => {
    if (mode === 'bus' || selectedState) {
      api.getServices(mode).then((res) => setServices(res.items)).catch(() => {});
    } else {
      setServices([]);
    }
  }, [mode, selectedState?.id]);

  const handleViewportChange = useCallback((bbox: string, zoom: number) => {
    setViewport({ bbox, zoom });
  }, []);

  const handleSelectState = async (st: StateItem) => {
    setSelectedState(st);
    setSelectedDistrict(null);
    setSelectedSubdistrict(null);
    setVillages([]);
    setSelectedFacility(null);
    setSelectedServiceRoute(null);
    setDrawerOpen(true);
    if (st.centroid_lat && st.centroid_lon) {
      setCenterTarget({ lat: st.centroid_lat, lon: st.centroid_lon, zoom: 6.3 });
    }
    const [dRes, covRes] = await Promise.all([
      api.getDistricts(st.id, true),
      api.getStateCoverage(st.id),
    ]);
    setDistricts(dRes.items);
    setCoverage(covRes as CoveragePayload);
    const features = dRes.items
      .filter((d) => d.boundary_geojson)
      .map((d) => ({
        type: 'Feature' as const,
        geometry: d.boundary_geojson!,
        properties: { district_id: d.id, name_en: d.name_en },
      }));
    setBoundaryGeojson({ type: 'FeatureCollection', features });
  };

  const handleSelectDistrict = async (d: DistrictItem) => {
    setSelectedDistrict(d);
    setSelectedSubdistrict(null);
    setVillages([]);
    setSelectedFacility(null);
    setDrawerOpen(true);
    if (d.centroid_lat && d.centroid_lon) {
      setCenterTarget({ lat: d.centroid_lat, lon: d.centroid_lon, zoom: 8.6 });
    }
    const sdRes = await api.getSubdistricts(d.id);
    setSubdistricts(sdRes.items);
    const vRes = await api.getVillages({ districtId: d.id });
    setVillages(vRes.items);
  };

  const handleSelectSubdistrict = async (sd: SubdistrictItem) => {
    setSelectedSubdistrict(sd);
    setDrawerOpen(true);
    if (sd.centroid_lat && sd.centroid_lon) {
      setCenterTarget({ lat: sd.centroid_lat, lon: sd.centroid_lon, zoom: 10.5 });
    }
    const vRes = await api.getVillages({ subdistrictId: sd.id });
    setVillages(vRes.items);
  };

  const handleResetIndia = () => {
    setSelectedState(null);
    setSelectedDistrict(null);
    setSelectedSubdistrict(null);
    setDistricts([]);
    setSubdistricts([]);
    setVillages([]);
    setSelectedFacility(null);
    setSelectedServiceRoute(null);
    setBoundaryGeojson(null);
    setDrawerOpen(false);
    setCenterTarget({ lat: 22.5937, lon: 78.9629, zoom: 4.4 });
    api.getNationalCoverage().then((res) => setCoverage(res as CoveragePayload)).catch(() => {});
  };

  const handleFacilityClick = async (fac: FacilityItem) => {
    if (fac.id < 0) {
      setCenterTarget({ lat: fac.lat, lon: fac.lon, zoom: 12.2 });
      return;
    }
    const detail = (await api.getFacility(fac.id)) as unknown as FacilityDetail;
    setSelectedFacility(detail);
    setDrawerOpen(true);
  };

  const handleInspectService = async (serviceId: number, dir: 'outbound' | 'inbound' = 'outbound') => {
    setRouteDirection(dir);
    const routeData = (await api.getServiceRoute(serviceId, dir)) as unknown as ServiceRouteDetail;
    setSelectedServiceRoute(routeData);
    setDrawerOpen(true);
    if (routeData.stops?.length > 0) {
      const mid = routeData.stops[Math.floor(routeData.stops.length / 2)];
      setCenterTarget({ lat: mid.lat, lon: mid.lon, zoom: 9.2 });
    }
  };

  const handleSearchSelect = async (item: SearchResultItem) => {
    if (item.entity_type === 'village') {
      navigate(`/village/${item.id}`);
      return;
    }
    if (item.entity_type === 'district') {
      navigate(`/district/${item.id}`);
      return;
    }
    if (item.entity_type === 'state') {
      const found = states.find((s) => s.id === item.id);
      if (found) handleSelectState(found);
      return;
    }
    if (item.entity_type === 'facility') {
      if (item.lat && item.lon) {
        setCenterTarget({ lat: item.lat, lon: item.lon, zoom: 12.5 });
      }
      const detail = (await api.getFacility(item.id)) as unknown as FacilityDetail;
      setSelectedFacility(detail);
      setDrawerOpen(true);
      return;
    }
    if (item.entity_type === 'service') {
      handleInspectService(item.id, 'outbound');
      return;
    }
    if (item.entity_type === 'operator') {
      navigate(`/operators`);
    }
  };

  const modes: TransportModeCode[] = ['all', 'bus', 'rail', 'metro', 'air', 'water'];

  return (
    <div className="relative flex h-[calc(100dvh-4.25rem)] min-h-[520px] flex-col overflow-hidden bg-[#F7F3EA]">
      {/* Compact Editorial Map Command Bar */}
      <div className="z-20 border-b border-stone-300 bg-[#FAF7F0] px-3 py-2 sm:px-5">
        <div className="mx-auto flex max-w-[1720px] flex-col gap-2 md:flex-row md:items-center md:justify-between">
          <div className="w-full md:max-w-md lg:max-w-lg">
            <SearchBar placeholder={t.searchPlaceholder} onSelect={handleSearchSelect} />
          </div>

          <div className="flex items-center gap-2 overflow-x-auto">
            <div className="inline-flex border border-stone-300 bg-white p-0.5" role="group" aria-label="Transport mode filter">
              {modes.map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setMode(m)}
                  className={`inline-flex items-center gap-1.5 whitespace-nowrap px-2.5 py-1 text-xs font-medium transition-colors ${
                    mode === m
                      ? 'bg-stone-900 text-[#FAF7F0]'
                      : 'text-stone-700 hover:bg-stone-100'
                  }`}
                >
                  <BharatGlyph
                    name={m === 'all' ? 'chakra' : m === 'bus' ? 'bus' : m === 'rail' || m === 'metro' ? 'rail' : m === 'air' ? 'air' : 'water'}
                    className="h-3.5 w-3.5"
                  />
                  {m === 'all' ? t.allModes : lang === 'mr' ? MODE_META[m].labelMr : MODE_META[m].label}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={() => setShowRailCorridors(!showRailCorridors)}
              className={`inline-flex shrink-0 items-center gap-1 border px-2.5 py-1.5 text-xs font-medium ${
                showRailCorridors || mode === 'rail'
                  ? 'border-blue-900 bg-blue-900 text-white'
                  : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-100'
              }`}
              title="Toggle Indian Railways, DFC & HSR track corridors"
            >
              Tracks
            </button>

            <Link
              to="/bus"
              className="inline-flex shrink-0 items-center gap-1 border border-amber-700 bg-amber-50 px-2.5 py-1.5 text-xs font-semibold text-amber-900 hover:bg-amber-100"
              title="Open National Government Bus Atlas (36 States/UTs, 68 Orgs)"
            >
              Bus Atlas
            </Link>

            <Link
              to="/metro"
              className="inline-flex shrink-0 items-center gap-1 border border-teal-800 bg-teal-50 px-2.5 py-1.5 text-xs font-semibold text-teal-900 hover:bg-teal-100"
              title="Open 3D Metro Atlas"
            >
              <Box className="h-3.5 w-3.5" />
              3D Metro
            </Link>

            <button
              type="button"
              onClick={() => setMapTheme(mapTheme === 'light' ? 'dark' : 'light')}
              className="inline-flex shrink-0 items-center gap-1 border border-stone-300 bg-white px-2.5 py-1.5 text-xs font-medium text-stone-700 hover:bg-stone-100"
              title="Toggle light/dark map theme"
            >
              {mapTheme === 'light' ? 'Dark' : 'Light'}
            </button>

            <button
              type="button"
              onClick={() => setDrawerOpen((prev) => !prev)}
              className={`inline-flex shrink-0 items-center gap-1.5 border px-2.5 py-1.5 text-xs font-semibold ${
                drawerOpen
                  ? 'border-stone-900 bg-stone-900 text-white'
                  : 'border-stone-300 bg-white text-stone-800 hover:bg-stone-100'
              }`}
              title="Open contextual atlas index & layer details"
            >
              <Layers className="h-3.5 w-3.5" />
              <span>Atlas Index</span>
            </button>
          </div>
        </div>
      </div>

      {/* Metro City Selector Strip when Metro mode is active */}
      {mode === 'metro' && metroNetworks.length > 0 && (
        <div className="z-20 border-b border-stone-300 bg-[#F2EDE2] px-3 py-1.5 sm:px-5">
          <div className="mx-auto flex max-w-[1720px] items-center gap-1.5 overflow-x-auto text-xs">
            <span className="shrink-0 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
              Metro Systems:
            </span>
            <button
              type="button"
              onClick={() => {
                setSelectedMetroNetwork('');
                setCenterTarget({ lat: 22.5937, lon: 78.9629, zoom: 4.5 });
              }}
              className={`shrink-0 border px-2 py-0.5 text-[11px] font-medium ${
                selectedMetroNetwork === ''
                  ? 'border-teal-800 bg-teal-800 text-white'
                  : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-100'
              }`}
            >
              All India ({metroNetworks.length})
            </button>
            {metroNetworks.map((net) => (
              <button
                key={net.code}
                type="button"
                onClick={() => {
                  setSelectedMetroNetwork(net.code);
                  setCenterTarget({ lat: net.center_lat, lon: net.center_lon, zoom: net.zoom });
                }}
                className={`shrink-0 border px-2 py-0.5 text-[11px] font-medium ${
                  selectedMetroNetwork === net.code
                    ? 'border-teal-800 bg-teal-800 text-white'
                    : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-100'
                }`}
              >
                {net.city_name || net.name_en.split(' (')[0]} ({net.line_count})
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Full-Viewport Map Area (NO permanent right-side state sidebar!) */}
      <div className="relative flex-1 overflow-hidden">
        {mode === 'bus' && !selectedDistrict && !selectedState && viewport.zoom < 8.5 && busHubsCache && busHubsCache.length > 0 && (
          <div className="pointer-events-none absolute left-3 top-3 z-10 max-w-[min(92vw,390px)] border border-amber-300 bg-[#FFFCF4]/95 px-3 py-2 text-[11px] text-stone-800 shadow-sm backdrop-blur-sm">
            <div className="font-semibold">Bus facilities · GTFS-derived map layer</div>
            <div className="mt-0.5">{formatIndianNumber(busHubsCache.length)} depot / terminal candidates · {new Set(busHubsCache.map((f) => f.state_name).filter(Boolean)).size}/36 State/UT units represented</div>
            <div className="mt-0.5 text-stone-600">Feed coordinates are not independently verified. Missing map coverage does not mean no bus service.</div>
          </div>
        )}
        <IndiaMap
          facilities={mode === 'metro' && viewport.zoom < 7.5 ? [] : facilities}
          boundaryGeojson={boundaryGeojson}
          metroLinesGeojson={metroLinesGeojson}
          metroNetworks={metroNetworks}
          railwayLinesGeojson={railwayLinesGeojson}
          mode={mode}
          theme={mapTheme}
          routeOverlay={selectedServiceRoute}
          centerTarget={centerTarget}
          onViewportChange={handleViewportChange}
          onFacilityClick={handleFacilityClick}
          onMetroLineClick={(svcId) => handleInspectService(svcId, 'outbound')}
          onMetroCityClick={(hub) => {
            setSelectedMetroNetwork(hub.code);
            setCenterTarget({ lat: hub.center_lat, lon: hub.center_lon, zoom: hub.zoom });
          }}
          onResetView={() => {
            setSelectedMetroNetwork('');
            handleResetIndia();
          }}
          onDistrictClick={async (distId) => {
            const d = districts.find((x) => x.id === distId);
            if (d) {
              handleSelectDistrict(d);
              return;
            }
            try {
              const fetched = (await api.getGeographyEntity('district', distId)) as DistrictItem;
              if (fetched) handleSelectDistrict(fetched);
            } catch {
              // ignore unresolvable click
            }
          }}
          onVillageClick={(villageId) => navigate(`/village/${villageId}`)}
        />

        {/* Floating Geographic Breadcrumb Pill (only shown when drilled down) */}
        {(selectedState || selectedDistrict || facilityTotal > 0) && (
          <div className="pointer-events-auto absolute left-28 top-3 z-10 hidden items-center gap-1.5 border border-stone-300 bg-[#FAF7F0]/95 px-2.5 py-1 text-[11px] text-stone-700 shadow-sm sm:flex">
            <button type="button" onClick={handleResetIndia} className="font-semibold text-stone-900 hover:underline">
              India
            </button>
            {selectedState && (
              <>
                <ChevronRight className="h-3 w-3 text-stone-400" />
                <button type="button" onClick={() => handleSelectState(selectedState)} className="font-medium text-stone-900 hover:underline">
                  {selectedState.name_en}
                </button>
              </>
            )}
            {selectedDistrict && (
              <>
                <ChevronRight className="h-3 w-3 text-stone-400" />
                <button type="button" onClick={() => handleSelectDistrict(selectedDistrict)} className="font-medium text-stone-900 hover:underline">
                  {selectedDistrict.name_en}
                </button>
              </>
            )}
            {selectedSubdistrict && (
              <>
                <ChevronRight className="h-3 w-3 text-stone-400" />
                <span className="font-medium text-stone-900">{selectedSubdistrict.name_en}</span>
              </>
            )}
            <span className="ml-1 border-l border-stone-300 pl-2 font-mono text-[10px] text-stone-500">
              {formatIndianNumber(facilityTotal)} in view
            </span>
          </div>
        )}

        {/* Contextual Slide-Over Drawer (ONLY visible when opened by user or map click) */}
        {drawerOpen && (
          <aside
            className="absolute inset-y-0 right-0 z-30 flex w-full max-w-[410px] flex-col border-l border-stone-300 bg-[#FAF7F0] shadow-xl"
            aria-label="Contextual atlas inspector"
          >
            <div className="flex items-center justify-between border-b border-stone-300 px-4 py-3">
              <div>
                <div className="font-mono text-[9px] font-bold uppercase tracking-[0.2em] text-amber-800">
                  Atlas Inspector · {selectedDistrict ? 'District' : selectedState ? 'State' : 'India'}
                </div>
                <h2 className="font-serif text-lg font-bold leading-tight text-stone-900">
                  {selectedFacility
                    ? selectedFacility.name_en
                    : selectedServiceRoute
                    ? `Towards ${selectedServiceRoute.headsign_en}`
                    : selectedDistrict
                    ? `${selectedDistrict.name_en} District`
                    : selectedState
                    ? selectedState.name_en
                    : mode === 'metro'
                    ? 'Metro Lines & Systems'
                    : 'Geographic & Coverage Index'}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                className="border border-stone-300 bg-white p-1.5 text-stone-700 hover:bg-stone-100"
                aria-label="Close inspector panel"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="flex-1 space-y-4 overflow-y-auto p-4">
              {facilityTruncated && (
                <div className="border border-amber-300 bg-amber-50 px-3 py-2 text-[11px] text-amber-950">
                  Showing {facilities.length} of {formatIndianNumber(facilityTotal)} facilities in viewport. Zoom in or filter by mode.
                </div>
              )}

              {/* Selected Service Route Inspector */}
              {selectedServiceRoute && (
                <div className="border border-amber-300 bg-white p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="inline-block bg-amber-100 px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase text-amber-900">
                        {selectedServiceRoute.evidence_label}
                      </span>
                      <div className="mt-1 text-xs font-semibold text-stone-900">
                        {selectedServiceRoute.direction_code} · {selectedServiceRoute.stops.length} stops
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() =>
                        handleInspectService(
                          selectedServiceRoute.service_id,
                          routeDirection === 'outbound' ? 'inbound' : 'outbound'
                        )
                      }
                      className="inline-flex items-center gap-1 border border-stone-300 bg-stone-50 px-2 py-1 text-[11px] font-medium text-stone-800 hover:bg-stone-100"
                    >
                      <ArrowLeftRight className="h-3 w-3" />
                      Switch
                    </button>
                  </div>
                  <ol className="mt-3 max-h-56 space-y-1.5 overflow-y-auto border-l-2 border-amber-600 pl-3 text-xs">
                    {selectedServiceRoute.stops.map((st) => (
                      <li key={st.stop_sequence} className="text-stone-800">
                        <span className="mr-1.5 font-mono text-[10px] text-stone-400">{st.stop_sequence}.</span>
                        {st.name_en}
                      </li>
                    ))}
                  </ol>
                  <p className="mt-2.5 border-t border-stone-200 pt-2 text-[11px] text-stone-500">
                    Source: {selectedServiceRoute.source} · Verified {selectedServiceRoute.last_verified_at || 'N/A'}
                  </p>
                </div>
              )}

              {/* Selected Facility Inspector */}
              {selectedFacility && (
                <div className="border border-stone-300 bg-white p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span
                        className="inline-block px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase text-white"
                        style={{ backgroundColor: MODE_META[selectedFacility.mode]?.color || '#475569' }}
                      >
                        {selectedFacility.facility_type_name}
                      </span>
                      <h3 className="mt-1 font-serif text-base font-bold text-stone-900">{selectedFacility.name_en}</h3>
                      {selectedFacility.name_local && (
                        <p className="text-xs text-stone-600">{selectedFacility.name_local}</p>
                      )}
                    </div>
                    {selectedFacility.code && (
                      <span className="border border-stone-300 bg-stone-50 px-1.5 py-0.5 font-mono text-xs font-semibold text-stone-800">
                        {selectedFacility.code}
                      </span>
                    )}
                  </div>

                  {selectedFacility.verified_interchanges && selectedFacility.verified_interchanges.length > 0 && (
                    <div className="mt-2.5 border border-teal-300 bg-teal-50 p-2 text-xs text-teal-900">
                      <div className="font-semibold">Verified Interchange</div>
                      {selectedFacility.verified_interchanges.map((ic) => (
                        <div key={ic.facility_id} className="mt-1">
                          ↔ {ic.facility_name} ({ic.distance_meters}m, {ic.distance_method})
                        </div>
                      ))}
                    </div>
                  )}

                  {selectedFacility.services && selectedFacility.services.length > 0 && (
                    <div className="mt-3">
                      <div className="font-mono text-[10px] font-semibold uppercase tracking-wide text-stone-500">
                        Services Stopping Here
                      </div>
                      <div className="mt-1.5 space-y-1">
                        {selectedFacility.services.map((svc) => (
                          <button
                            key={svc.service_id}
                            type="button"
                            onClick={() => handleInspectService(svc.service_id, 'outbound')}
                            className="flex w-full items-center justify-between border border-stone-200 bg-stone-50 px-2.5 py-1.5 text-left text-xs hover:border-amber-600"
                          >
                            <span className="font-medium text-stone-800">{svc.name_en}</span>
                            <span className="text-[11px] text-amber-800">Route →</span>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {selectedFacility.provenance && (
                    <div className="mt-3 border-t border-stone-200 pt-2 text-[11px] text-stone-500">
                      <div>Source: {selectedFacility.provenance.dataset_name}</div>
                      <div>
                        Status: {selectedFacility.verification_status} ({selectedFacility.last_verified_at || 'Awaiting date'})
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* District Access Link */}
              {selectedDistrict && (
                <Link
                  to={`/district/${selectedDistrict.id}`}
                  className="flex items-center justify-between border border-stone-300 bg-white px-3 py-2 text-xs font-semibold text-stone-900 hover:bg-stone-50"
                >
                  <span>Open District Access Analysis</span>
                  <ExternalLink className="h-3.5 w-3.5" />
                </Link>
              )}

              {/* Metro Lines List when Metro mode is active */}
              {mode === 'metro' && metroLinesGeojson && metroLinesGeojson.features.length > 0 && (
                <div>
                  <div className="mb-1.5 flex items-center justify-between">
                    <h3 className="font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                      Metro Lines ({metroLinesGeojson.features.length})
                    </h3>
                    <Link to="/metro" className="text-[11px] font-semibold text-teal-800 hover:underline">
                      Open 3D Atlas →
                    </Link>
                  </div>
                  <div className="max-h-60 space-y-1.5 overflow-y-auto pr-1">
                    {metroLinesGeojson.features.map((feat, idx) => {
                      const p = (feat.properties || {}) as Record<string, string | number>;
                      return (
                        <button
                          key={`${p.service_id}-${idx}`}
                          type="button"
                          onClick={() => p.service_id && handleInspectService(Number(p.service_id), 'outbound')}
                          className="flex w-full items-center justify-between border border-stone-300 bg-white px-2.5 py-2 text-left text-xs hover:border-teal-700"
                        >
                          <div className="flex min-w-0 items-center gap-2">
                            <span
                              className="h-3 w-3 shrink-0 border border-white shadow-xs"
                              style={{ backgroundColor: String(p.color || '#0F766E') }}
                            />
                            <div className="min-w-0">
                              <div className="truncate font-semibold text-stone-900">{String(p.line_name || '')}</div>
                              <div className="truncate text-[11px] text-stone-500">
                                {String(p.city_name || p.operator_name || '')} · {String(p.stop_count || 0)} stops
                              </div>
                            </div>
                          </div>
                          <span className="ml-2 shrink-0 text-[11px] font-medium text-teal-800">Inspect</span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Villages / Subdistricts / Districts / States Navigation */}
              {villages.length > 0 && (
                <div>
                  <h3 className="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                    Villages ({villages.length})
                  </h3>
                  <div className="max-h-48 divide-y divide-stone-200 overflow-y-auto border border-stone-300 bg-white">
                    {villages.map((v) => (
                      <Link
                        key={v.id}
                        to={`/village/${v.id}`}
                        className="flex items-center justify-between px-3 py-2 text-xs hover:bg-stone-50"
                      >
                        <div>
                          <div className="font-medium text-stone-900">{v.name_en}</div>
                          <div className="text-[11px] text-stone-500">LGD {v.lgd_code}</div>
                        </div>
                        <span className="border border-stone-200 bg-stone-100 px-1.5 py-0.5 text-[10px] font-medium text-stone-700">
                          {v.access_status.replace('_', ' ')}
                        </span>
                      </Link>
                    ))}
                  </div>
                </div>
              )}

              {selectedDistrict && subdistricts.length > 0 && (
                <div>
                  <h3 className="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                    {selectedState?.local_terminology_subdistrict || 'Subdistrict'}s ({subdistricts.length})
                  </h3>
                  <div className="flex flex-wrap gap-1.5">
                    {subdistricts.map((sd) => (
                      <button
                        key={sd.id}
                        type="button"
                        onClick={() => handleSelectSubdistrict(sd)}
                        className={`border px-2.5 py-1 text-xs font-medium ${
                          selectedSubdistrict?.id === sd.id
                            ? 'border-stone-900 bg-stone-900 text-white'
                            : 'border-stone-300 bg-white text-stone-700 hover:bg-stone-100'
                        }`}
                      >
                        {sd.name_en}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {selectedState && !selectedDistrict && districts.length > 0 && (
                <div>
                  <h3 className="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                    Districts ({districts.length})
                  </h3>
                  <div className="grid max-h-56 grid-cols-2 gap-1.5 overflow-y-auto pr-1">
                    {districts.map((d) => (
                      <button
                        key={d.id}
                        type="button"
                        onClick={() => handleSelectDistrict(d)}
                        className="truncate border border-stone-300 bg-white px-2.5 py-1.5 text-left text-xs font-medium text-stone-800 hover:border-stone-500"
                      >
                        {d.name_en}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {!selectedState && states.length > 0 && (
                <div>
                  <h3 className="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                    Jump to State / UT ({states.length})
                  </h3>
                  <div className="grid max-h-48 grid-cols-2 gap-1.5 overflow-y-auto pr-1">
                    {states.map((st) => (
                      <button
                        key={st.id}
                        type="button"
                        onClick={() => handleSelectState(st)}
                        className="truncate border border-stone-300 bg-white px-2 py-1 text-left text-xs font-medium text-stone-800 hover:border-amber-700 hover:bg-amber-50/50"
                      >
                        {st.name_en}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {services.length > 0 && (
                <div>
                  <h3 className="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-600">
                    Services ({services.length})
                  </h3>
                  <div className="space-y-1.5">
                    {services.slice(0, 6).map((svc) => (
                      <button
                        key={svc.id}
                        type="button"
                        onClick={() => handleInspectService(svc.id, 'outbound')}
                        className="flex w-full items-center justify-between border border-stone-300 bg-white px-3 py-2 text-left text-xs hover:border-amber-700"
                      >
                        <div>
                          <div className="font-medium text-stone-900">{svc.name_en}</div>
                          <div className="text-[11px] text-stone-500">{svc.operator?.name_en}</div>
                        </div>
                        <span className="shrink-0 text-[11px] font-medium text-amber-800">Inspect</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {coverage && (
                <div className="border border-stone-300 bg-white p-3">
                  <div className="mb-2 flex items-center gap-1.5 font-mono text-[10px] font-bold uppercase tracking-wider text-stone-700">
                    <Info className="h-3.5 w-3.5 text-stone-500" />
                    <span>{t.dataAvailability}</span>
                  </div>
                  <div className="space-y-1.5">
                    {(coverage.modes || coverage.by_mode || []).map((row) => {
                      const badge = formatAvailabilityLabel(row.facility_locations_status);
                      return (
                        <div key={row.mode} className="flex items-center justify-between text-xs">
                          <span className="font-medium text-stone-700">
                            {MODE_META[row.mode]?.label || row.mode}
                          </span>
                          <span className={`border px-1.5 py-0.5 text-[10px] font-medium ${badge.badgeClass}`}>
                            {badge.symbol} {badge.label}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          </aside>
        )}
      </div>
    </div>
  );
}
