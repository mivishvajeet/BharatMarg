import { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import { api } from '../lib/api';
import { MODE_META } from '../lib/format';
import { FacilityItem } from '../types';

interface IndiaMapProps {
  facilities: FacilityItem[];
  boundaryGeojson?: GeoJSON.FeatureCollection | null;
  metroLinesGeojson?: GeoJSON.FeatureCollection | null;
  routeOverlay?: {
    geometry: GeoJSON.LineString | null;
    evidence_type: string;
    stops: Array<{ stop_sequence: number; name_en: string; lat: number; lon: number; facility_id: number }>;
  } | null;
  centerTarget?: { lat: number; lon: number; zoom: number } | null;
  onViewportChange: (bbox: string, zoom: number) => void;
  onFacilityClick: (facility: FacilityItem) => void;
  onMetroLineClick?: (serviceId: number) => void;
  onDistrictClick?: (districtId: number) => void;
  onVillageClick?: (villageId: number) => void;
}

// Self-hosted, zero-external-dependency vector basemap style (no external tile servers or copyright overlays)
const LOCAL_ATLAS_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {
    'india-basemap': {
      type: 'geojson',
      data: { type: 'FeatureCollection', features: [] },
    },
    'bhuvan-wms': {
      type: 'raster',
      tiles: ['/api/v1/geography/bhuvan-wms?bbox={bbox-epsg-3857}'],
      tileSize: 256,
      attribution: 'Bhuvan · National Remote Sensing Centre (NRSC), ISRO',
    },
  },
  layers: [
    {
      id: 'background-ocean',
      type: 'background',
      paint: {
        'background-color': '#E8EEF5',
      },
    },
    {
      id: 'india-districts-fill',
      type: 'fill',
      source: 'india-basemap',
      paint: {
        'fill-color': [
          'case',
          ['boolean', ['feature-state', 'hover'], false],
          '#FEF3C7',
          '#FAF9F6',
        ],
      },
    },
    {
      id: 'india-districts-border',
      type: 'line',
      source: 'india-basemap',
      paint: {
        'line-color': '#CBD5E1',
        'line-width': [
          'interpolate',
          ['linear'],
          ['zoom'],
          4, 0.5,
          7, 1.0,
          10, 1.5,
        ],
      },
    },
    {
      id: 'bhuvan-ngmaps-layer',
      type: 'raster',
      source: 'bhuvan-wms',
      paint: {
        'raster-opacity': 0.85,
      },
    },
  ],
};

export function IndiaMap({
  facilities,
  boundaryGeojson,
  metroLinesGeojson,
  routeOverlay,
  centerTarget,
  onViewportChange,
  onFacilityClick,
  onMetroLineClick,
  onDistrictClick,
  onVillageClick,
}: IndiaMapProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);
  const callbacksRef = useRef({ onFacilityClick, onMetroLineClick, onDistrictClick, onVillageClick, onViewportChange });
  callbacksRef.current = { onFacilityClick, onMetroLineClick, onDistrictClick, onVillageClick, onViewportChange };

  useEffect(() => {
    callbacksRef.current = { onFacilityClick, onMetroLineClick, onDistrictClick, onVillageClick, onViewportChange };
  }, [onFacilityClick, onDistrictClick, onVillageClick]);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: LOCAL_ATLAS_STYLE,
      center: [78.9629, 22.5937],
      zoom: 4.3,
      minZoom: 3.5,
      maxZoom: 18,
      attributionControl: { compact: true },
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: false, visualizePitch: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ maxWidth: 110, unit: 'metric' }), 'bottom-right');

    map.on('load', () => {
      setMapReady(true);
      // Prefer PostGIS vector tiles; retain the GeoJSON path for SQLite development.
      api.getMapConfig()
        .then((config) => {
          if (!config.vector_tiles_enabled) {
            return api.getBasemap().then((geojson) => {
              const src = map.getSource('india-basemap') as maplibregl.GeoJSONSource | undefined;
              if (src) src.setData(geojson);
            });
          }

          map.addSource('admin-vector-tiles', {
            type: 'vector',
            tiles: [api.getVectorTileTemplate()],
            minzoom: 0,
            maxzoom: config.tile_max_zoom,
            promoteId: {
              states: 'state_id',
              districts: 'district_id',
              subdistricts: 'subdistrict_id',
              villages: 'village_id',
              cities: 'city_id',
            },
          });

          // The legacy GeoJSON source remains available as a local-development fallback.
          map.setLayoutProperty('india-districts-fill', 'visibility', 'none');
          map.setLayoutProperty('india-districts-border', 'visibility', 'none');

          map.addLayer({
            id: 'state-vector-outline',
            type: 'line',
            source: 'admin-vector-tiles',
            'source-layer': 'states',
            minzoom: 3,
            maxzoom: 7,
            paint: {
              'line-color': '#94A3B8',
              'line-width': ['interpolate', ['linear'], ['zoom'], 3, 1.1, 6, 1.8],
              'line-opacity': 0.9,
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'district-vector-fill',
            type: 'fill',
            source: 'admin-vector-tiles',
            'source-layer': 'districts',
            minzoom: 4,
            maxzoom: 11,
            paint: {
              'fill-color': [
                'case',
                ['boolean', ['feature-state', 'hover'], false],
                '#FDE68A',
                '#FAF9F6',
              ],
              'fill-opacity': 0.82,
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'district-vector-line',
            type: 'line',
            source: 'admin-vector-tiles',
            'source-layer': 'districts',
            minzoom: 4,
            maxzoom: 11,
            paint: {
              'line-color': '#CBD5E1',
              'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.45, 8, 1.1, 10, 1.4],
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'subdistrict-vector-line',
            type: 'line',
            source: 'admin-vector-tiles',
            'source-layer': 'subdistricts',
            minzoom: 8,
            maxzoom: 13,
            paint: {
              'line-color': '#A8A29E',
              'line-width': ['interpolate', ['linear'], ['zoom'], 8, 0.6, 12, 1.2],
              'line-dasharray': [2, 1],
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'village-vector-fill',
            type: 'fill',
            source: 'admin-vector-tiles',
            'source-layer': 'villages',
            minzoom: 10,
            maxzoom: 15,
            paint: {
              'fill-color': '#F5E7C8',
              'fill-opacity': 0.38,
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'village-vector-line',
            type: 'line',
            source: 'admin-vector-tiles',
            'source-layer': 'villages',
            minzoom: 10,
            maxzoom: 15,
            paint: {
              'line-color': '#B45309',
              'line-width': ['interpolate', ['linear'], ['zoom'], 10, 0.6, 14, 1.3],
              'line-opacity': 0.85,
            },
          }, 'facilities-clusters');

          map.addLayer({
            id: 'city-vector-points',
            type: 'circle',
            source: 'admin-vector-tiles',
            'source-layer': 'cities',
            minzoom: 5,
            maxzoom: 12,
            paint: {
              'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 2.5, 9, 5.5, 12, 7],
              'circle-color': '#B45309',
              'circle-stroke-color': '#FFFFFF',
              'circle-stroke-width': 1.2,
              'circle-opacity': 0.92,
            },
          }, 'facilities-clusters');

          map.on('click', 'district-vector-fill', (e) => {
            const facilityFeatures = map.queryRenderedFeatures(e.point, { layers: ['facilities-circles'] });
            if (facilityFeatures.length > 0) return;
            const feature = e.features?.[0];
            const districtId = Number(feature?.properties?.district_id);
            if (districtId && callbacksRef.current.onDistrictClick) callbacksRef.current.onDistrictClick(districtId);
          });

          map.on('mousemove', 'district-vector-fill', (e) => {
            const feature = e.features?.[0];
            const id = feature?.id ?? feature?.properties?.district_id;
            if (id !== undefined && id !== null) {
              map.setFeatureState({ source: 'admin-vector-tiles', sourceLayer: 'districts', id: Number(id) }, { hover: true });
            }
          });
          map.on('mouseleave', 'district-vector-fill', () => {
            map.removeFeatureState({ source: 'admin-vector-tiles', sourceLayer: 'districts' }, 'hover');
          });
          map.on('mouseenter', 'district-vector-fill', () => {
            map.getCanvas().style.cursor = 'pointer';
          });
          map.on('mouseleave', 'district-vector-fill', () => {
            map.getCanvas().style.cursor = '';
          });
          map.on('click', 'village-vector-fill', (e) => {
            const feature = e.features?.[0];
            const villageId = Number(feature?.properties?.village_id);
            if (villageId && callbacksRef.current.onVillageClick) callbacksRef.current.onVillageClick(villageId);
          });
          map.on('mouseenter', 'village-vector-fill', () => {
            map.getCanvas().style.cursor = 'pointer';
          });
          map.on('mouseleave', 'village-vector-fill', () => {
            map.getCanvas().style.cursor = '';
          });
        })
        .catch(() => {
          // Preserve the existing map if the capability endpoint is temporarily unavailable.
          api.getBasemap()
            .then((geojson) => {
              const src = map.getSource('india-basemap') as maplibregl.GeoJSONSource | undefined;
              if (src) src.setData(geojson);
            })
            .catch(() => {});
        });

      // Selected state/district highlight overlay
      map.addSource('admin-boundaries', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'admin-boundaries-fill',
        type: 'fill',
        source: 'admin-boundaries',
        paint: {
          'fill-color': '#B45309',
          'fill-opacity': 0.08,
        },
      });
      map.addLayer({
        id: 'admin-boundaries-line',
        type: 'line',
        source: 'admin-boundaries',
        paint: {
          'line-color': '#92400E',
          'line-width': 1.6,
          'line-opacity': 0.85,
        },
      });

      // Route overlay source & layers (Solid = operator_published, Dashed = estimated_road)
      map.addSource('selected-route', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'selected-route-solid',
        type: 'line',
        source: 'selected-route',
        filter: ['==', ['get', 'evidence_type'], 'operator_published'],
        paint: {
          'line-color': '#B45309',
          'line-width': 3.5,
        },
      });
      map.addLayer({
        id: 'selected-route-dashed',
        type: 'line',
        source: 'selected-route',
        filter: ['==', ['get', 'evidence_type'], 'estimated_road'],
        paint: {
          'line-color': '#B45309',
          'line-width': 3,
          'line-dasharray': [2, 2],
        },
      });

      // Color-coded Metro lines source & layer
      map.addSource('metro-lines', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'metro-lines-layer',
        type: 'line',
        source: 'metro-lines',
        paint: {
          'line-color': ['coalesce', ['get', 'color'], '#0F766E'],
          'line-width': ['interpolate', ['linear'], ['zoom'], 4, 2, 9, 3.5, 13, 5],
          'line-opacity': 0.92,
        },
        layout: {
          'line-cap': 'round',
          'line-join': 'round',
        },
      });

      // Facilities source with clustering at national/state zoom
      map.addSource('facilities', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
        cluster: true,
        clusterMaxZoom: 9,
        clusterRadius: 42,
      });
      map.addLayer({
        id: 'facilities-clusters',
        type: 'circle',
        source: 'facilities',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': '#1E293B',
          'circle-radius': ['step', ['get', 'point_count'], 14, 25, 18, 100, 22],
          'circle-stroke-width': 2,
          'circle-stroke-color': '#FFFFFF',
          'circle-opacity': 0.88,
        },
      });
      map.addLayer({
        id: 'facilities-cluster-count',
        type: 'symbol',
        source: 'facilities',
        filter: ['has', 'point_count'],
        layout: {
          'text-field': ['get', 'point_count_abbreviated'],
          'text-size': 11,
        },
        paint: {
          'text-color': '#FFFFFF',
        },
      });
      map.addLayer({
        id: 'facilities-circles',
        type: 'circle',
        source: 'facilities',
        filter: ['!', ['has', 'point_count']],
        paint: {
          'circle-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            4, ['case', ['==', ['get', 'is_interchange'], true], 5.5, 3.5],
            8, ['case', ['==', ['get', 'is_interchange'], true], 7, 5],
            12, ['case', ['==', ['get', 'is_interchange'], true], 9, 6.5],
          ],
          'circle-color': [
            'match',
            ['get', 'mode'],
            'bus', MODE_META.bus.color,
            'rail', MODE_META.rail.color,
            'metro', MODE_META.metro.color,
            'air', MODE_META.air.color,
            'water', MODE_META.water.color,
            '#475569',
          ],
          'circle-stroke-width': 1.2,
          'circle-stroke-color': '#ffffff',
        },
      });

      // Route stops highlight layer
      map.addSource('route-stops', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'route-stops-layer',
        type: 'circle',
        source: 'route-stops',
        paint: {
          'circle-radius': 6,
          'circle-color': '#FFFFFF',
          'circle-stroke-width': 2.5,
          'circle-stroke-color': '#B45309',
        },
      });

      // Click handlers
      map.on('click', 'facilities-clusters', (e) => {
        const feat = e.features?.[0];
        if (!feat) return;
        const clusterId = feat.properties?.cluster_id;
        const src = map.getSource('facilities') as maplibregl.GeoJSONSource;
        src.getClusterExpansionZoom(clusterId).then((zoom) => {
          const coords = (feat.geometry as GeoJSON.Point).coordinates;
          map.easeTo({ center: [coords[0], coords[1]], zoom });
        }).catch(() => {});
      });

      map.on('click', 'metro-lines-layer', (e) => {
        const feat = e.features?.[0];
        const svcId = Number(feat?.properties?.service_id);
        if (svcId && callbacksRef.current.onMetroLineClick) {
          callbacksRef.current.onMetroLineClick(svcId);
        }
      });
      map.on('mouseenter', 'metro-lines-layer', () => {
        map.getCanvas().style.cursor = 'pointer';
      });
      map.on('mouseleave', 'metro-lines-layer', () => {
        map.getCanvas().style.cursor = '';
      });

      map.on('click', 'facilities-circles', (e) => {
        const feat = e.features?.[0];
        if (feat?.properties) {
          callbacksRef.current.onFacilityClick(feat.properties as unknown as FacilityItem);
        }
      });

      map.on('click', 'india-districts-fill', (e) => {
        const facFeatures = map.queryRenderedFeatures(e.point, { layers: ['facilities-circles'] });
        if (facFeatures.length > 0) return;
        const feat = e.features?.[0];
        if (feat?.properties?.district_id && callbacksRef.current.onDistrictClick) {
          callbacksRef.current.onDistrictClick(Number(feat.properties.district_id));
        }
      });

      map.on('mouseenter', 'facilities-circles', () => {
        map.getCanvas().style.cursor = 'pointer';
      });
      map.on('mouseleave', 'facilities-circles', () => {
        map.getCanvas().style.cursor = '';
      });

      const emitBounds = () => {
        const b = map.getBounds();
        const bbox = `${b.getWest().toFixed(4)},${b.getSouth().toFixed(4)},${b.getEast().toFixed(4)},${b.getNorth().toFixed(4)}`;
        callbacksRef.current.onViewportChange(bbox, Number(map.getZoom().toFixed(2)));
      };

      emitBounds();
      map.on('moveend', emitBounds);
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
      setMapReady(false);
    };
  }, []);

  // Update facilities GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const src = map.getSource('facilities') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData({
      type: 'FeatureCollection',
      features: facilities.map((f) => ({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: [f.lon, f.lat] },
        properties: { ...f },
      })),
    });
  }, [facilities, mapReady]);

  // Update boundaries GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const src = map.getSource('admin-boundaries') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData(boundaryGeojson || { type: 'FeatureCollection', features: [] });
  }, [boundaryGeojson, mapReady]);

  // Update color-coded Metro lines GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const src = map.getSource('metro-lines') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData(metroLinesGeojson || { type: 'FeatureCollection', features: [] });
  }, [metroLinesGeojson, mapReady]);

  // Update route overlay
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const routeSrc = map.getSource('selected-route') as maplibregl.GeoJSONSource | undefined;
    const stopsSrc = map.getSource('route-stops') as maplibregl.GeoJSONSource | undefined;
    if (routeSrc) {
      if (routeOverlay?.geometry) {
        routeSrc.setData({
          type: 'FeatureCollection',
          features: [
            {
              type: 'Feature',
              geometry: routeOverlay.geometry,
              properties: { evidence_type: routeOverlay.evidence_type },
            },
          ],
        });
      } else {
        routeSrc.setData({ type: 'FeatureCollection', features: [] });
      }
    }
    if (stopsSrc) {
      stopsSrc.setData({
        type: 'FeatureCollection',
        features: (routeOverlay?.stops || []).map((s) => ({
          type: 'Feature',
          geometry: { type: 'Point', coordinates: [s.lon, s.lat] },
          properties: { ...s },
        })),
      });
    }
  }, [routeOverlay, mapReady]);

  // Fly to center target when selected entity changes
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !centerTarget) return;
    map.flyTo({
      center: [centerTarget.lon, centerTarget.lat],
      zoom: centerTarget.zoom,
      duration: 800,
    });
  }, [centerTarget]);

  return (
    <div className="relative h-full w-full bg-[#E8E5DA]">
      <div ref={containerRef} className="h-full w-full" aria-label="Interactive public transport map of India" />
      <div className="pointer-events-none absolute left-3 top-3 z-10 rounded-xl border border-[#D8CEBE] bg-[#FFFDF8]/95 px-3 py-2 shadow-sm backdrop-blur sm:left-4 sm:top-4">
        <div className="flex items-center gap-2">
          <span className="flex h-7 w-7 items-center justify-center rounded-full border border-amber-700/25 bg-amber-50 text-amber-800">
            <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.5"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="1.4"/><path d="M12 3v7.5M12 13.5V21M3 12h7.5M13.5 12H21M5.6 5.6l5.1 5.1m2.6 2.6 5.1 5.1m0-12.8-5.1 5.1m-2.6 2.6-5.1 5.1"/></svg>
          </span>
          <span><span className="block text-[9px] font-semibold uppercase tracking-[0.18em] text-amber-800">BharatMarg Atlas</span><span className="block font-serif text-sm font-semibold text-slate-900">India, in motion</span></span>
        </div>
      </div>
      {/* Accessible Map Legend */}
      <div className="pointer-events-auto absolute bottom-3 left-3 z-10 hidden rounded-lg border border-slate-200 bg-white/95 p-2.5 text-[11px] shadow-sm sm:block">
        <div className="mb-1 font-semibold text-slate-700">BharatMarg Atlas Legend</div>
        <div className="grid grid-cols-2 gap-x-3 gap-y-1">
          {Object.entries(MODE_META).map(([key, meta]) => (
            <div key={key} className="flex items-center gap-1.5">
              <span
                className="inline-block h-2.5 w-2.5 rounded-full border border-white shadow-xs"
                style={{ backgroundColor: meta.color }}
              />
              <span className="text-slate-700">{meta.label}</span>
            </div>
          ))}
        </div>
        <div className="mt-1.5 border-t border-slate-100 pt-1 text-[10px] text-slate-500">
          <div>─── Verified route geometry</div>
          <div>- - - Estimated road path</div>
        </div>
      </div>
    </div>
  );
}
