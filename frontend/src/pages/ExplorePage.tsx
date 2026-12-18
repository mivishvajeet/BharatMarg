import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { ChevronRight, ExternalLink, Info, List, Map as MapIcon, ArrowLeftRight } from 'lucide-react';
import { IndiaMap } from '../components/IndiaMap';
import { BharatGlyph } from '../components/BharatGlyph';
import { SearchBar } from '../components/SearchBar';
import { Language, translations } from '../i18n/translations';
import { api } from '../lib/api';
import { formatAvailabilityLabel, formatIndianNumber, MODE_META } from '../lib/format';
import { DistrictItem, FacilityItem, SearchResultItem, StateItem, TransportModeCode } from '../types';

interface ExplorePageProps {
  lang: Language;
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
  const [subdistricts, setSubdistricts] = useState<any[]>([]);
  const [selectedSubdistrict, setSelectedSubdistrict] = useState<any | null>(null);
  const [villages, setVillages] = useState<any[]>([]);

  const [facilities, setFacilities] = useState<FacilityItem[]>([]);
  const [facilityTotal, setFacilityTotal] = useState(0);
  const [facilityTruncated, setFacilityTruncated] = useState(false);
  const [selectedFacility, setSelectedFacility] = useState<any | null>(null);

  const [services, setServices] = useState<any[]>([]);
  const [selectedServiceRoute, setSelectedServiceRoute] = useState<any | null>(null);
  const [routeDirection, setRouteDirection] = useState<'outbound' | 'inbound'>('outbound');

  const [metroNetworks, setMetroNetworks] = useState<any[]>([]);
  const [selectedMetroNetwork, setSelectedMetroNetwork] = useState<string>('');
  const [metroLinesGeojson, setMetroLinesGeojson] = useState<GeoJSON.FeatureCollection | null>(null);

  const [coverage, setCoverage] = useState<any | null>(null);
  const [boundaryGeojson, setBoundaryGeojson] = useState<GeoJSON.FeatureCollection | null>(null);
  const [centerTarget, setCenterTarget] = useState<{ lat: number; lon: number; zoom: number } | null>(null);
  const [viewport, setViewport] = useState<{ bbox: string; zoom: number }>({
    bbox: '68,6.5,97.5,37.5',
    zoom: 4.3,
  });
  const [mobileView, setMobileView] = useState<'map' | 'list'>('map');
  const [mapTheme, setMapTheme] = useState<'light' | 'dark'>('light');
  const [showRailCorridors, setShowRailCorridors] = useState<boolean>(
    searchParams.get('rail_lines') === '1' || initialMode === 'rail'
  );
  const [railwayLinesGeojson, setRailwayLinesGeojson] = useState<GeoJSON.FeatureCollection | null>(null);

  // Load color-coded Metro networks & lines when Metro mode is active
  useEffect(() => {
    if (mode !== 'metro') {
      setMetroLinesGeojson(null);
      return;
    }
    api.getMetroNetworks().then((res) => setMetroNetworks(res.items)).catch(() => {});
    api.getMetroLines(selectedMetroNetwork || undefined).then(setMetroLinesGeojson).catch(() => {});
  }, [mode, selectedMetroNetwork]);

  // Load Indian Railways trunk corridors when toggled or Rail mode is active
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
    api.getNationalCoverage().then((res) => setCoverage(res)).catch(() => {});
  }, []);

  // Load route params if shareable URL /explore/state/21 etc. is visited
  useEffect(() => {
    if (!entityType || !entityId) return;
    const idNum = Number(entityId);
    if (Number.isNaN(idNum)) return;
    if (entityType === 'state') {
      const found = states.find((s) => s.id === idNum);
      if (found) handleSelectState(found);
    } else if (entityType === 'district') {
      api.getGeographyEntity('district', idNum).then((d) => {
        setSelectedDistrict(d);
        if (d.centroid_lat && d.centroid_lon) {
          setCenterTarget({ lat: d.centroid_lat, lon: d.centroid_lon, zoom: 8.5 });
        }
        api.getSubdistricts(d.id).then((sd) => setSubdistricts(sd.items));
      }).catch(() => {});
    }
  }, [entityType, entityId, states]);

  // Fetch viewport facilities with debouncing + AbortController cancellation
  useEffect(() => {
    if (mode === 'metro' && viewport.zoom < 7.2) {
      setFacilities([]);
      setFacilityTotal(0);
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
            limit: 400,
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
  }, [mode, selectedState?.id, selectedDistrict?.id, viewport.bbox, viewport.zoom]);

  // Load services when Bus or All is selected in a state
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
    if (st.centroid_lat && st.centroid_lon) {
      setCenterTarget({ lat: st.centroid_lat, lon: st.centroid_lon, zoom: 6.3 });
    }
    const [dRes, covRes] = await Promise.all([
      api.getDistricts(st.id, true),
      api.getStateCoverage(st.id),
    ]);
    setDistricts(dRes.items);
    setCoverage(covRes);
    const features = dRes.items
      .filter((d: DistrictItem) => d.boundary_geojson)
      .map((d: DistrictItem) => ({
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
    if (d.centroid_lat && d.centroid_lon) {
      setCenterTarget({ lat: d.centroid_lat, lon: d.centroid_lon, zoom: 8.6 });
    }
    const sdRes = await api.getSubdistricts(d.id);
    setSubdistricts(sdRes.items);
    const vRes = await api.getVillages({ districtId: d.id });
    setVillages(vRes.items);
  };

  const handleSelectSubdistrict = async (sd: any) => {
    setSelectedSubdistrict(sd);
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
    setCenterTarget({ lat: 22.5937, lon: 78.9629, zoom: 4.3 });
    api.getNationalCoverage().then(setCoverage).catch(() => {});
  };

  const handleFacilityClick = async (fac: FacilityItem) => {
    const detail = await api.getFacility(fac.id);
    setSelectedFacility(detail);
  };

  const handleInspectService = async (serviceId: number, dir: 'outbound' | 'inbound' = 'outbound') => {
    setRouteDirection(dir);
    const routeData = await api.getServiceRoute(serviceId, dir);
    setSelectedServiceRoute(routeData);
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
      const detail = await api.getFacility(item.id);
      setSelectedFacility(detail);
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
    <div className="flex h-[calc(100dvh-4.25rem)] min-h-[520px] flex-col overflow-hidden">
      {/* Top Control Strip: Search + Compact Mode Selector + Mobile View Toggle */}
      <div className="border-b border-slate-200 bg-white px-3 py-2 sm:px-5">
        <div className="mx-auto flex max-w-[1600px] flex-col gap-2 md:flex-row md:items-center md:justify-between">
          <div className="w-full md:max-w-md lg:max-w-lg">
            <div className="mb-1.5 flex items-center gap-2 text-[9px] font-semibold uppercase tracking-[0.2em] text-slate-500"><span className="inline-block h-px w-5 bg-amber-700" />The living atlas · India in motion</div>
            <SearchBar placeholder={t.searchPlaceholder} onSelect={handleSearchSelect} />
          </div>

          <div className="flex items-center justify-between gap-2 overflow-x-auto">
            <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5" role="group" aria-label="Transport mode filter">
              {modes.map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setMode(m)}
                  className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-md px-2.5 py-1 text-xs font-medium transition-colors ${
                    mode === m
                      ? 'bg-slate-900 text-white shadow-xs'
                      : 'text-slate-700 hover:bg-white'
                  }`}
                >
                  <BharatGlyph name={m === 'all' ? 'chakra' : m === 'bus' ? 'bus' : m === 'rail' || m === 'metro' ? 'rail' : m === 'air' ? 'air' : 'water'} className="h-3.5 w-3.5" />
                  {m === 'all' ? t.allModes : lang === 'mr' ? MODE_META[m].labelMr : MODE_META[m].label}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={() => setShowRailCorridors(!showRailCorridors)}
              className={`inline-flex shrink-0 items-center gap-1 rounded-md border px-2 py-1.5 text-xs font-medium ${
                showRailCorridors || mode === 'rail'
                  ? 'border-blue-900 bg-blue-900 text-white'
                  : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50'
              }`}
              title="Toggle Indian Railways corridors overlay"
            >
              Rail Lines
            </button>

            <button
              type="button"
              onClick={() => setMapTheme(mapTheme === 'light' ? 'dark' : 'light')}
              className="inline-flex shrink-0 items-center gap-1 rounded-md border border-slate-300 bg-white px-2 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              title="Toggle light/dark map theme"
            >
              {mapTheme === 'light' ? 'Dark' : 'Light'}
            </button>

            <button
              type="button"
              onClick={() => setMobileView(mobileView === 'map' ? 'list' : 'map')}
              className="inline-flex shrink-0 items-center gap-1 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 lg:hidden"
            >
              {mobileView === 'map' ? <List className="h-3.5 w-3.5" /> : <MapIcon className="h-3.5 w-3.5" />}
              <span>{mobileView === 'map' ? t.listView : t.mapView}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Metro City / Network Selector Bar when Metro mode is active */}
      {mode === 'metro' && metroNetworks.length > 0 && (
        <div className="border-b border-slate-200 bg-slate-50 px-3 py-1.5 sm:px-5">
          <div className="mx-auto flex max-w-[1600px] items-center gap-1.5 overflow-x-auto text-xs">
            <span className="shrink-0 font-semibold text-slate-600">Metro Systems:</span>
            <button
              type="button"
              onClick={() => {
                setSelectedMetroNetwork('');
                setCenterTarget({ lat: 22.5937, lon: 78.9629, zoom: 4.5 });
              }}
              className={`shrink-0 rounded-md border px-2 py-0.5 font-medium ${
                selectedMetroNetwork === ''
                  ? 'border-teal-700 bg-teal-700 text-white'
                  : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-100'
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
                className={`shrink-0 rounded-md border px-2 py-0.5 font-medium ${
                  selectedMetroNetwork === net.code
                    ? 'border-teal-700 bg-teal-700 text-white'
                    : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-100'
                }`}
              >
                {net.city_name || net.name_en.split(' (')[0]} ({net.line_count})
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Main Split Area: Map + Contextual Information Panel */}
      <div className="relative flex flex-1 overflow-hidden">
        {/* Map Container */}
        <div className={`relative h-full flex-1 ${mobileView === 'list' ? 'hidden lg:block' : 'block'}`}>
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
                const fetched = await api.getGeographyEntity('district', distId);
                if (fetched) handleSelectDistrict(fetched);
              } catch {
                // ignore
              }
            }}
            onVillageClick={(villageId) => navigate(`/village/${villageId}`)}
          />
        </div>

        {/* Contextual Information Panel (Side panel on desktop, full/sheet on mobile list view) */}
        <aside
          className={`w-full overflow-y-auto border-l border-slate-200 bg-white p-4 lg:w-[420px] xl:w-[450px] ${
            mobileView === 'list' ? 'block' : 'hidden lg:block'
          }`}
          aria-label="Selected area information"
        >
          {/* Breadcrumbs */}
          <nav className="mb-3 flex flex-wrap items-center gap-1 text-xs text-slate-500" aria-label="Breadcrumb">
            <button type="button" onClick={handleResetIndia} className="font-medium text-slate-800 hover:underline">
              India
            </button>
            {selectedState && (
              <>
                <ChevronRight className="h-3 w-3" />
                <button
                  type="button"
                  onClick={() => handleSelectState(selectedState)}
                  className="font-medium text-slate-800 hover:underline"
                >
                  {selectedState.name_en}
                </button>
              </>
            )}
            {selectedDistrict && (
              <>
                <ChevronRight className="h-3 w-3" />
                <button
                  type="button"
                  onClick={() => handleSelectDistrict(selectedDistrict)}
                  className="font-medium text-slate-800 hover:underline"
                >
                  {selectedDistrict.name_en}
                </button>
              </>
            )}
            {selectedSubdistrict && (
              <>
                <ChevronRight className="h-3 w-3" />
                <span className="font-medium text-slate-900">{selectedSubdistrict.name_en}</span>
              </>
            )}
          </nav>

          {/* Selected Service Route Inspector */}
          {selectedServiceRoute && (
            <div className="mb-4 rounded-lg border border-amber-200 bg-amber-50/50 p-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="inline-block rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-amber-900">
                    {selectedServiceRoute.evidence_label}
                  </span>
                  <h3 className="mt-1 text-sm font-semibold text-slate-900">
                    Towards {selectedServiceRoute.headsign_en} ({selectedServiceRoute.direction_code})
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() =>
                    handleInspectService(
                      selectedServiceRoute.service_id,
                      routeDirection === 'outbound' ? 'inbound' : 'outbound'
                    )
                  }
                  className="inline-flex items-center gap-1 rounded border border-amber-300 bg-white px-2 py-1 text-[11px] font-medium text-amber-900 hover:bg-amber-50"
                >
                  <ArrowLeftRight className="h-3 w-3" />
                  Switch direction
                </button>
              </div>
              <ol className="mt-2.5 space-y-1.5 border-l-2 border-amber-400 pl-3 text-xs">
                {selectedServiceRoute.stops.map((st: any) => (
                  <li key={st.stop_sequence} className="flex items-center justify-between text-slate-700">
                    <span>
                      <span className="font-mono text-[10px] text-slate-400 mr-1.5">{st.stop_sequence}.</span>
                      {st.name_en}
                    </span>
                  </li>
                ))}
              </ol>
              <p className="mt-2 text-[11px] text-slate-500">
                Source: {selectedServiceRoute.source} · Verified {selectedServiceRoute.last_verified_at || 'N/A'}
              </p>
            </div>
          )}

          {/* Selected Facility Detail */}
          {selectedFacility && (
            <div className="mb-4 rounded-lg border border-slate-200 bg-slate-50 p-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span
                    className="inline-block rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase text-white"
                    style={{ backgroundColor: MODE_META[selectedFacility.mode]?.color || '#475569' }}
                  >
                    {selectedFacility.facility_type_name}
                  </span>
                  <h3 className="mt-1 text-sm font-bold text-slate-900">{selectedFacility.name_en}</h3>
                  {selectedFacility.name_local && (
                    <p className="text-xs text-slate-600">{selectedFacility.name_local}</p>
                  )}
                </div>
                {selectedFacility.code && (
                  <span className="rounded border border-slate-300 bg-white px-1.5 py-0.5 font-mono text-xs font-semibold text-slate-700">
                    {selectedFacility.code}
                  </span>
                )}
              </div>

              {selectedFacility.verified_interchanges?.length > 0 && (
                <div className="mt-2.5 rounded border border-teal-200 bg-teal-50 p-2 text-xs text-teal-900">
                  <div className="font-semibold">Verified Interchange</div>
                  {selectedFacility.verified_interchanges.map((ic: any) => (
                    <div key={ic.facility_id} className="mt-1">
                      ↔ {ic.facility_name} ({ic.distance_meters}m, {ic.distance_method})
                    </div>
                  ))}
                </div>
              )}

              {selectedFacility.services?.length > 0 && (
                <div className="mt-2.5">
                  <div className="text-xs font-semibold text-slate-700">Verified Services Stopping Here</div>
                  <div className="mt-1 space-y-1">
                    {selectedFacility.services.map((svc: any) => (
                      <button
                        key={svc.service_id}
                        type="button"
                        onClick={() => handleInspectService(svc.service_id, 'outbound')}
                        className="flex w-full items-center justify-between rounded border border-slate-200 bg-white px-2.5 py-1.5 text-left text-xs hover:border-amber-400"
                      >
                        <span className="font-medium text-slate-800">{svc.name_en}</span>
                        <span className="text-[11px] text-amber-700">View route →</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {selectedFacility.provenance && (
                <div className="mt-2.5 border-t border-slate-200 pt-2 text-[11px] text-slate-500">
                  <div>Source: {selectedFacility.provenance.dataset_name}</div>
                  <div>
                    Verification: {selectedFacility.verification_status} ({selectedFacility.last_verified_at || 'N/A'})
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Geographic Hierarchy Drilldown */}
          <div className="space-y-4">
            <div className="space-y-1">
              <div className="flex items-center justify-between gap-2">
                <div className="text-[9px] font-semibold uppercase tracking-[0.2em] text-amber-800">
                  Field notes · Geographic index
                </div>
                <span className="shrink-0 rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-slate-600">
                  {formatIndianNumber(facilityTotal)} in view
                </span>
              </div>
              <h2 className="font-serif text-[1.35rem] font-semibold leading-tight tracking-tight text-slate-900">
                {selectedDistrict
                  ? `${selectedDistrict.name_en} District`
                  : selectedState
                  ? `${selectedState.name_en}`
                  : mode === 'metro' && selectedMetroNetwork
                  ? metroNetworks.find((m) => m.code === selectedMetroNetwork)?.name_en || 'Metro Network'
                  : mode === 'metro'
                  ? 'India — Metro & Rapid Transit'
                  : 'India — National Overview'}
              </h2>
              <p className="max-w-[28rem] text-[11px] leading-relaxed text-slate-500">
                {selectedDistrict
                  ? 'A closer look at local settlements, public transport access and the connections that link them.'
                  : selectedState
                  ? 'Move from the state outline into its districts, subdistricts and the everyday journeys between them.'
                  : mode === 'metro'
                  ? 'Click any city hub on the map or select a Metro system above to inspect color-coded alignments and stations.'
                  : 'Begin with the national picture. Select a state, follow its districts, then explore the villages and transport links beneath.'}
              </p>
            </div>
            {facilityTruncated && (
              <div className="rounded-md border border-amber-200 bg-amber-50 px-2.5 py-1.5 text-[11px] text-amber-900">
                Showing {facilities.length} of {formatIndianNumber(facilityTotal)} facilities in this viewport. Zoom in or filter by mode to see all.
              </div>
            )}

            {selectedDistrict && (
              <Link
                to={`/district/${selectedDistrict.id}`}
                className="flex items-center justify-between rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 hover:bg-slate-100"
              >
                <span>Open District Village Access Analysis</span>
                <ExternalLink className="h-3.5 w-3.5" />
              </Link>
            )}

            {/* Villages list when district or subdistrict is selected */}
            {villages.length > 0 && (
              <div>
                <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Villages ({villages.length})
                </h3>
                <div className="max-h-56 divide-y divide-slate-100 overflow-y-auto rounded-lg border border-slate-200">
                  {villages.map((v) => (
                    <Link
                      key={v.id}
                      to={`/village/${v.id}`}
                      className="flex items-center justify-between px-3 py-2 text-xs hover:bg-slate-50"
                    >
                      <div>
                        <div className="font-medium text-slate-900">{v.name_en}</div>
                        <div className="text-[11px] text-slate-500">
                          {v.name_local ? `${v.name_local} · ` : ''}LGD {v.lgd_code}
                        </div>
                      </div>
                      <span
                        className={`rounded border px-1.5 py-0.5 text-[10px] font-medium ${
                          v.access_status === 'confirmed_service'
                            ? 'border-emerald-200 bg-emerald-50 text-emerald-800'
                            : v.access_status === 'confirmed_gap'
                            ? 'border-rose-200 bg-rose-50 text-rose-800'
                            : 'border-slate-200 bg-slate-100 text-slate-700'
                        }`}
                      >
                        {v.access_status.replace('_', ' ')}
                      </span>
                    </Link>
                  ))}
                </div>
              </div>
            )}

            {/* Subdistricts (Talukas) */}
            {selectedDistrict && subdistricts.length > 0 && (
              <div>
                <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  {selectedState?.local_terminology_subdistrict || 'Subdistrict'}s ({subdistricts.length})
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {subdistricts.map((sd) => (
                    <button
                      key={sd.id}
                      type="button"
                      onClick={() => handleSelectSubdistrict(sd)}
                      className={`rounded-md border px-2.5 py-1 text-xs font-medium ${
                        selectedSubdistrict?.id === sd.id
                          ? 'border-slate-900 bg-slate-900 text-white'
                          : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      {sd.name_en}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Districts list when State is selected */}
            {selectedState && !selectedDistrict && districts.length > 0 && (
              <div>
                <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Districts ({districts.length})
                </h3>
                <div className="grid max-h-56 grid-cols-2 gap-1.5 overflow-y-auto pr-1">
                  {districts.map((d) => (
                    <button
                      key={d.id}
                      type="button"
                      onClick={() => handleSelectDistrict(d)}
                      className="truncate rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-left text-xs font-medium text-slate-700 hover:border-slate-400 hover:bg-slate-50"
                    >
                      {d.name_en}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* States quick-select when at National level */}
            {!selectedState && states.length > 0 && (
              <div>
                <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  States & Union Territories ({states.length})
                </h3>
                <div className="grid max-h-52 grid-cols-2 gap-1.5 overflow-y-auto pr-1">
                  {states.map((st) => (
                    <button
                      key={st.id}
                      type="button"
                      onClick={() => handleSelectState(st)}
                      className={`truncate rounded-md border px-2.5 py-1.5 text-left text-xs font-medium hover:border-slate-400 hover:bg-slate-50 ${
                        st.name_en === 'Maharashtra'
                          ? 'border-amber-300 bg-amber-50/60 text-amber-950'
                          : 'border-slate-200 bg-white text-slate-700'
                      }`}
                    >
                      {st.name_en}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Metro Lines Explorer when Metro mode is active */}
            {mode === 'metro' && metroLinesGeojson && metroLinesGeojson.features.length > 0 && (
              <div>
                <div className="mb-1.5 flex items-center justify-between">
                  <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Metro Lines ({metroLinesGeojson.features.length})
                  </h3>
                  {selectedMetroNetwork && (
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedMetroNetwork('');
                        setCenterTarget({ lat: 22.5937, lon: 78.9629, zoom: 4.5 });
                      }}
                      className="text-[11px] font-medium text-teal-700 hover:underline"
                    >
                      All India
                    </button>
                  )}
                </div>
                <div className="max-h-60 space-y-1.5 overflow-y-auto pr-1">
                  {metroLinesGeojson.features.map((feat, idx) => {
                    const p = (feat.properties || {}) as Record<string, any>;
                    return (
                      <button
                        key={`${p.service_id}-${idx}`}
                        type="button"
                        onClick={() => p.service_id && handleInspectService(Number(p.service_id), 'outbound')}
                        className="flex w-full items-center justify-between rounded-lg border border-slate-200 bg-white px-2.5 py-2 text-left text-xs hover:border-teal-500 hover:bg-slate-50"
                      >
                        <div className="flex min-w-0 items-center gap-2">
                          <span
                            className="h-3 w-3 shrink-0 rounded-full border border-white shadow-xs"
                            style={{ backgroundColor: p.color || '#0F766E' }}
                          />
                          <div className="min-w-0">
                            <div className="truncate font-medium text-slate-900">{p.line_name}</div>
                            <div className="truncate text-[11px] text-slate-500">
                              {p.city_name || p.operator_name} · {p.stop_count || 0} stops
                            </div>
                          </div>
                        </div>
                        <span className="ml-2 shrink-0 text-[11px] font-medium text-teal-700">Inspect</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Bus Services list when available */}
            {services.length > 0 && (
              <div>
                <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Verified Services ({services.length})
                </h3>
                <div className="space-y-1.5">
                  {services.slice(0, 6).map((svc) => (
                    <button
                      key={svc.id}
                      type="button"
                      onClick={() => handleInspectService(svc.id, 'outbound')}
                      className="flex w-full items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2 text-left text-xs hover:border-amber-400"
                    >
                      <div>
                        <div className="font-medium text-slate-900">{svc.name_en}</div>
                        <div className="text-[11px] text-slate-500">{svc.operator?.name_en}</div>
                      </div>
                      <span className="shrink-0 text-[11px] font-medium text-amber-700">Inspect</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Data Availability Indicators */}
            {coverage && (
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <div className="mb-2 flex items-center gap-1.5 text-xs font-semibold text-slate-800">
                  <Info className="h-3.5 w-3.5 text-slate-500" />
                  <span>{t.dataAvailability}</span>
                </div>
                <div className="space-y-1.5">
                  {(coverage.modes || coverage.by_mode || []).map((row: any) => {
                    const badge = formatAvailabilityLabel(row.facility_locations_status);
                    return (
                      <div key={row.mode} className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700">
                          {MODE_META[row.mode]?.label || row.mode}
                        </span>
                        <span className={`rounded border px-1.5 py-0.5 text-[10px] font-medium ${badge.badgeClass}`}>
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
      </div>
    </div>
  );
}
