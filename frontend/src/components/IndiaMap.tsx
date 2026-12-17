import { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import { api } from '../lib/api';
import { MODE_META } from '../lib/format';
import { FacilityItem } from '../types';

export interface MetroNetworkHub {
  operator_id: number;
  code: string;
  city_name: string;
  name_en: string;
  opening_year: number;
  line_count: number;
  center_lat: number;
  center_lon: number;
  zoom: number;
}

interface IndiaMapProps {
  facilities: FacilityItem[];
  boundaryGeojson?: GeoJSON.FeatureCollection | null;
  metroLinesGeojson?: GeoJSON.FeatureCollection | null;
  metroNetworks?: MetroNetworkHub[];
  railwayLinesGeojson?: GeoJSON.FeatureCollection | null;
  mode?: string;
  theme?: 'light' | 'dark';
  routeOverlay?: {
    geometry: GeoJSON.LineString | null;
    evidence_type: string;
    stops: Array<{ stop_sequence: number; name_en: string; lat: number; lon: number; facility_id: number }>;
  } | null;
  centerTarget?: { lat: number; lon: number; zoom: number } | null;
  fitBoundsTarget?: [[number, number], [number, number]] | null;
  onViewportChange: (bbox: string, zoom: number) => void;
  onFacilityClick: (facility: FacilityItem) => void;
  onMetroLineClick?: (serviceId: number) => void;
  onMetroCityClick?: (hub: MetroNetworkHub) => void;
  onDistrictClick?: (districtId: number) => void;
  onVillageClick?: (villageId: number) => void;
  onResetView?: () => void;
}

const STYLE_URLS = {
  light: 'https://tiles.openfreemap.org/styles/positron',
  dark: 'https://tiles.openfreemap.org/styles/dark',
};

export function IndiaMap({
  facilities,
  boundaryGeojson,
  metroLinesGeojson,
  metroNetworks = [],
  railwayLinesGeojson,
  mode = 'all',
  theme = 'light',
  routeOverlay,
  centerTarget,
  fitBoundsTarget,
  onViewportChange,
  onFacilityClick,
  onMetroLineClick,
  onMetroCityClick,
  onDistrictClick,
  onResetView,
}: IndiaMapProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);

  const callbacksRef = useRef({
    onFacilityClick,
    onMetroLineClick,
    onMetroCityClick,
    onDistrictClick,
    onViewportChange,
  });
  callbacksRef.current = {
    onFacilityClick,
    onMetroLineClick,
    onMetroCityClick,
    onDistrictClick,
    onViewportChange,
  };

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: STYLE_URLS[theme],
      center: [78.9629, 22.5937],
      zoom: 4.4,
      minZoom: 3.5,
      maxZoom: 18,
      scrollZoom: true,
      boxZoom: true,
      doubleClickZoom: true,
      dragPan: true,
      touchZoomRotate: true,
      dragRotate: false,
      attributionControl: { compact: true },
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: false, showZoom: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ maxWidth: 110, unit: 'metric' }), 'bottom-right');

    const hoverPopup = new maplibregl.Popup({
      closeButton: false,
      closeOnClick: false,
      offset: 12,
      maxWidth: '280px',
    });

    const addAtlasSourcesAndLayers = () => {
      if (map.getSource('india-basemap')) return;

      // 1. Local 758-district India boundary overlay (subtle borders + click-to-select district)
      map.addSource('india-basemap', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
        generateId: true,
      });
      map.addLayer({
        id: 'india-districts-fill',
        type: 'fill',
        source: 'india-basemap',
        paint: {
          'fill-color': '#B45309',
          'fill-opacity': ['case', ['boolean', ['feature-state', 'hover'], false], 0.08, 0.0],
        },
      });
      map.addLayer({
        id: 'india-districts-border',
        type: 'line',
        source: 'india-basemap',
        paint: {
          'line-color': '#94A3B8',
          'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.35, 8, 0.9],
          'line-opacity': 0.55,
        },
      });

      // 2. Selected state/district boundary highlight
      map.addSource('admin-boundaries', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'admin-boundaries-fill',
        type: 'fill',
        source: 'admin-boundaries',
        paint: { 'fill-color': '#B45309', 'fill-opacity': 0.08 },
      });
      map.addLayer({
        id: 'admin-boundaries-line',
        type: 'line',
        source: 'admin-boundaries',
        paint: { 'line-color': '#92400E', 'line-width': 1.8, 'line-opacity': 0.85 },
      });

      // 3. Optional Indian Railways trunk corridors
      map.addSource('railway-lines', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'railway-lines-layer',
        type: 'line',
        source: 'railway-lines',
        paint: {
          'line-color': '#1E3A8A',
          'line-width': ['interpolate', ['linear'], ['zoom'], 4, 1.3, 9, 2.4],
          'line-dasharray': [4, 2],
          'line-opacity': 0.78,
        },
      });

      // 4. Color-coded Metro lines
      map.addSource('metro-lines', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'metro-lines-casing',
        type: 'line',
        source: 'metro-lines',
        paint: {
          'line-color': '#FFFFFF',
          'line-width': ['interpolate', ['linear'], ['zoom'], 4, 3, 9, 5.5, 13, 7.5],
          'line-opacity': 0.7,
        },
        layout: { 'line-cap': 'round', 'line-join': 'round' },
      });
      map.addLayer({
        id: 'metro-lines-layer',
        type: 'line',
        source: 'metro-lines',
        paint: {
          'line-color': ['coalesce', ['get', 'color'], '#0F766E'],
          'line-width': ['interpolate', ['linear'], ['zoom'], 4, 2, 9, 3.8, 13, 5.2],
          'line-opacity': 0.95,
        },
        layout: { 'line-cap': 'round', 'line-join': 'round' },
      });

      // 5. Metro City Hubs (visible at national zoom < 8 when Metro mode is active)
      map.addSource('metro-city-hubs', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'metro-city-hubs-circles',
        type: 'circle',
        source: 'metro-city-hubs',
        maxzoom: 8.5,
        paint: {
          'circle-radius': ['interpolate', ['linear'], ['get', 'line_count'], 1, 8, 5, 12, 17, 17],
          'circle-color': '#0F766E',
          'circle-stroke-width': 2.5,
          'circle-stroke-color': '#FFFFFF',
          'circle-opacity': 0.92,
        },
      });
      map.addLayer({
        id: 'metro-city-hubs-labels',
        type: 'symbol',
        source: 'metro-city-hubs',
        maxzoom: 8.5,
        layout: {
          'text-field': ['concat', ['get', 'city_name'], ' (', ['to-string', ['get', 'line_count']], ')'],
          'text-size': 11,
          'text-offset': [0, 1.5],
          'text-anchor': 'top',
          'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
        },
        paint: {
          'text-color': '#0F172A',
          'text-halo-color': '#FFFFFF',
          'text-halo-width': 1.5,
        },
      });

      // 6. Selected route overlay (Solid = operator_published, Dashed = estimated_road)
      map.addSource('selected-route', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'selected-route-solid',
        type: 'line',
        source: 'selected-route',
        filter: ['==', ['get', 'evidence_type'], 'operator_published'],
        paint: { 'line-color': '#B45309', 'line-width': 4 },
      });
      map.addLayer({
        id: 'selected-route-dashed',
        type: 'line',
        source: 'selected-route',
        filter: ['==', ['get', 'evidence_type'], 'estimated_road'],
        paint: { 'line-color': '#B45309', 'line-width': 3.2, 'line-dasharray': [2, 2] },
      });

      // 7. Transport facilities (clusters at national zoom <= 7, individual stations at city zoom)
      map.addSource('facilities', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
        cluster: true,
        clusterMaxZoom: 7,
        clusterRadius: 38,
      });
      map.addLayer({
        id: 'facilities-clusters',
        type: 'circle',
        source: 'facilities',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': '#1E293B',
          'circle-radius': ['step', ['get', 'point_count'], 13, 25, 17, 100, 21],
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
          'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
        },
        paint: { 'text-color': '#FFFFFF' },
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
            9, ['case', ['==', ['get', 'is_interchange'], true], 7, 4.8],
            13, ['case', ['==', ['get', 'is_interchange'], true], 8.5, 6],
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
          'circle-stroke-width': ['case', ['==', ['get', 'is_interchange'], true], 2.2, 1.2],
          'circle-stroke-color': '#FFFFFF',
        },
      });

      // Station name labels at city zoom (>= 11.2)
      map.addLayer({
        id: 'facilities-labels',
        type: 'symbol',
        source: 'facilities',
        minzoom: 11.2,
        filter: ['!', ['has', 'point_count']],
        layout: {
          'text-field': ['get', 'name_en'],
          'text-size': 11,
          'text-offset': [0, 1.1],
          'text-anchor': 'top',
          'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
        },
        paint: {
          'text-color': '#1E293B',
          'text-halo-color': '#FFFFFF',
          'text-halo-width': 1.4,
        },
      });

      // 8. Route stops highlight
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

      api.getBasemap()
        .then((geojson) => {
          const src = map.getSource('india-basemap') as maplibregl.GeoJSONSource | undefined;
          if (src) src.setData(geojson);
        })
        .catch(() => {});
    };

    map.on('load', () => {
      addAtlasSourcesAndLayers();
      setMapReady(true);

      const emitBounds = () => {
        const b = map.getBounds();
        const bbox = `${b.getWest().toFixed(4)},${b.getSouth().toFixed(4)},${b.getEast().toFixed(4)},${b.getNorth().toFixed(4)}`;
        callbacksRef.current.onViewportChange(bbox, Number(map.getZoom().toFixed(2)));
      };
      emitBounds();
      map.on('moveend', emitBounds);
    });

    // Unified hover handler across all interactive layers (priority: Station -> City Hub -> Cluster -> Metro Line)
    map.on('mousemove', (e) => {
      const interactiveLayers = [
        'facilities-circles',
        'metro-city-hubs-circles',
        'facilities-clusters',
        'metro-lines-layer',
      ].filter((id) => Boolean(map.getLayer(id)));

      if (interactiveLayers.length === 0) return;
      const hits = map.queryRenderedFeatures(e.point, { layers: interactiveLayers });
      if (hits.length === 0) {
        map.getCanvas().style.cursor = '';
        hoverPopup.remove();
        return;
      }

      map.getCanvas().style.cursor = 'pointer';
      const top = hits[0];
      const layerId = top.layer.id;
      const p = (top.properties || {}) as Record<string, unknown>;

      if (layerId === 'facilities-circles') {
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        const badge = p.is_interchange
          ? '<span style="margin-left:4px;background:#FEF3C7;color:#78350F;padding:1px 4px;border-radius:4px;font-size:10px;">Interchange</span>'
          : '';
        const codeStr = p.code ? ` (${p.code})` : '';
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="font-weight:600;color:#0F172A;">${p.name_en || ''}${codeStr}${badge}</div><div style="font-size:11px;color:#475569;text-transform:capitalize;">${p.mode || ''} · ${p.facility_type_name || ''}</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'metro-city-hubs-circles') {
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="font-weight:700;color:#0F172A;">${p.city_name || ''}</div><div style="font-size:11px;color:#475569;">${p.name_en || ''}</div><div style="font-size:11px;color:#0F766E;margin-top:2px;">${p.line_count || 0} lines · Opened ${p.opening_year || ''} · Click to zoom</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'facilities-clusters') {
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;font-weight:600;color:#0F172A;">${p.point_count || ''} facilities<div style="font-size:10px;font-weight:400;color:#64748B;">Click to zoom in</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'metro-lines-layer') {
        const color = String(p.color || '#0F766E');
        const opDate = p.opening_date ? ` · Opened ${String(p.opening_date).slice(0, 4)}` : '';
        hoverPopup
          .setLngLat(e.lngLat)
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="display:flex;align-items:center;gap:6px;font-weight:600;color:#0F172A;"><span style="background:${color};width:10px;height:10px;border-radius:9999px;display:inline-block;flex-shrink:0;"></span><span>${p.line_name || 'Metro Line'}</span></div><div style="font-size:11px;color:#475569;">${p.operator_name || ''} · ${p.stop_count || 0} stops${opDate}</div><div style="font-size:10px;color:#9A3412;margin-top:2px;">Click line for ordered stations</div></div>`
          )
          .addTo(map);
      }
    });

    map.on('mouseout', () => {
      hoverPopup.remove();
    });

    // Unified click handler
    map.on('click', (e) => {
      const clickLayers = [
        'facilities-circles',
        'metro-city-hubs-circles',
        'facilities-clusters',
        'metro-lines-layer',
        'india-districts-fill',
      ].filter((id) => Boolean(map.getLayer(id)));

      const hits = map.queryRenderedFeatures(e.point, { layers: clickLayers });
      if (hits.length === 0) return;
      const top = hits[0];
      const layerId = top.layer.id;

      if (layerId === 'facilities-circles' && top.properties) {
        callbacksRef.current.onFacilityClick(top.properties as unknown as FacilityItem);
      } else if (layerId === 'metro-city-hubs-circles' && top.properties) {
        callbacksRef.current.onMetroCityClick?.(top.properties as unknown as MetroNetworkHub);
      } else if (layerId === 'facilities-clusters') {
        const clusterId = top.properties?.cluster_id;
        const src = map.getSource('facilities') as maplibregl.GeoJSONSource;
        src.getClusterExpansionZoom(clusterId).then((zoom) => {
          const coords = (top.geometry as GeoJSON.Point).coordinates;
          map.easeTo({ center: [coords[0], coords[1]], zoom });
        }).catch(() => {});
      } else if (layerId === 'metro-lines-layer') {
        const svcId = Number(top.properties?.service_id);
        if (svcId) callbacksRef.current.onMetroLineClick?.(svcId);
      } else if (layerId === 'india-districts-fill') {
        const distId = Number(top.properties?.district_id);
        if (distId) callbacksRef.current.onDistrictClick?.(distId);
      }
    });

    // Keep MapLibre canvas sized properly with its flex container
    const ro = new ResizeObserver(() => {
      map.resize();
    });
    ro.observe(containerRef.current);

    mapRef.current = map;
    return () => {
      ro.disconnect();
      hoverPopup.remove();
      map.remove();
      mapRef.current = null;
      setMapReady(false);
    };
  }, []);

  // Update facilities GeoJSON (hide clustered raw points at national zoom in Metro mode so Metro City Hubs shine)
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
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

  // Update Metro City Hubs when mode === 'metro'
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const src = map.getSource('metro-city-hubs') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    if (mode !== 'metro') {
      src.setData({ type: 'FeatureCollection', features: [] });
      return;
    }
    src.setData({
      type: 'FeatureCollection',
      features: metroNetworks.map((hub) => ({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: [hub.center_lon, hub.center_lat] },
        properties: { ...hub },
      })),
    });
  }, [mode, metroNetworks, mapReady]);

  // Update boundaries GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const src = map.getSource('admin-boundaries') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData(boundaryGeojson || { type: 'FeatureCollection', features: [] });
  }, [boundaryGeojson, mapReady]);

  // Update color-coded Metro lines GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const src = map.getSource('metro-lines') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData(metroLinesGeojson || { type: 'FeatureCollection', features: [] });
  }, [metroLinesGeojson, mapReady]);

  // Update railway lines GeoJSON
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const src = map.getSource('railway-lines') as maplibregl.GeoJSONSource | undefined;
    if (!src) return;
    src.setData(railwayLinesGeojson || { type: 'FeatureCollection', features: [] });
  }, [railwayLinesGeojson, mapReady]);

  // Update route overlay
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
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

  // Fly to center target
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !centerTarget) return;
    map.flyTo({
      center: [centerTarget.lon, centerTarget.lat],
      zoom: centerTarget.zoom,
      duration: 750,
    });
  }, [centerTarget]);

  // Fit bounds
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !fitBoundsTarget) return;
    map.fitBounds(fitBoundsTarget, { padding: 48, duration: 750 });
  }, [fitBoundsTarget]);

  return (
    <div className={`relative h-full min-h-[460px] w-full ${theme === 'dark' ? 'bg-slate-900' : 'bg-slate-100'}`}>
      <div ref={containerRef} className="h-full min-h-[460px] w-full" aria-label="Interactive public transport map of India" />

      <button
        type="button"
        onClick={() => {
          mapRef.current?.flyTo({ center: [78.9629, 22.5937], zoom: 4.4, duration: 700 });
          onResetView?.();
        }}
        className="absolute right-2.5 top-24 z-10 rounded-lg border border-slate-300 bg-white/95 px-2.5 py-1 text-[11px] font-semibold text-slate-800 shadow-sm hover:bg-white"
        title="Reset to India-wide view"
      >
        India View
      </button>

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
          <div>─── Verified route / Metro line</div>
          <div>- - - Estimated road / Rail corridor</div>
        </div>
      </div>
    </div>
  );
}
