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

const STYLE_URLS: Record<'light' | 'dark', string> = {
  light: 'https://tiles.openfreemap.org/styles/positron',
  dark: 'https://tiles.openfreemap.org/styles/dark',
};

function escapeHtml(val: unknown): string {
  return String(val ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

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

  const basemapCacheRef = useRef<GeoJSON.FeatureCollection | null>(null);
  const hoveredDistrictIdRef = useRef<string | number | null>(null);
  const appliedThemeRef = useRef<'light' | 'dark'>(theme);
  const themeRef = useRef<'light' | 'dark'>(theme);
  themeRef.current = theme;

  const latestDataRef = useRef({
    facilities,
    boundaryGeojson,
    metroLinesGeojson,
    metroNetworks,
    railwayLinesGeojson,
    mode,
    routeOverlay,
  });
  latestDataRef.current = {
    facilities,
    boundaryGeojson,
    metroLinesGeojson,
    metroNetworks,
    railwayLinesGeojson,
    mode,
    routeOverlay,
  };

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

  const syncAllSources = (map: maplibregl.Map) => {
    const d = latestDataRef.current;

    const basemapSrc = map.getSource('india-basemap') as maplibregl.GeoJSONSource | undefined;
    if (basemapSrc && basemapCacheRef.current) {
      basemapSrc.setData(basemapCacheRef.current);
    }

    const facSrc = map.getSource('facilities') as maplibregl.GeoJSONSource | undefined;
    if (facSrc) {
      facSrc.setData({
        type: 'FeatureCollection',
        features: d.facilities.map((f) => ({
          type: 'Feature',
          geometry: { type: 'Point', coordinates: [f.lon, f.lat] },
          properties: { ...f },
        })),
      });
    }

    const hubsSrc = map.getSource('metro-city-hubs') as maplibregl.GeoJSONSource | undefined;
    if (hubsSrc) {
      hubsSrc.setData(
        d.mode === 'metro'
          ? {
              type: 'FeatureCollection',
              features: d.metroNetworks.map((hub) => ({
                type: 'Feature',
                geometry: { type: 'Point', coordinates: [hub.center_lon, hub.center_lat] },
                properties: { ...hub },
              })),
            }
          : { type: 'FeatureCollection', features: [] }
      );
    }

    const boundarySrc = map.getSource('admin-boundaries') as maplibregl.GeoJSONSource | undefined;
    if (boundarySrc) {
      boundarySrc.setData(d.boundaryGeojson || { type: 'FeatureCollection', features: [] });
    }

    const metroSrc = map.getSource('metro-lines') as maplibregl.GeoJSONSource | undefined;
    if (metroSrc) {
      metroSrc.setData(d.metroLinesGeojson || { type: 'FeatureCollection', features: [] });
    }

    const railSrc = map.getSource('railway-lines') as maplibregl.GeoJSONSource | undefined;
    if (railSrc) {
      railSrc.setData(d.railwayLinesGeojson || { type: 'FeatureCollection', features: [] });
    }

    const routeSrc = map.getSource('selected-route') as maplibregl.GeoJSONSource | undefined;
    if (routeSrc) {
      routeSrc.setData(
        d.routeOverlay?.geometry
          ? {
              type: 'FeatureCollection',
              features: [
                {
                  type: 'Feature',
                  geometry: d.routeOverlay.geometry,
                  properties: { evidence_type: d.routeOverlay.evidence_type },
                },
              ],
            }
          : { type: 'FeatureCollection', features: [] }
      );
    }

    const stopsSrc = map.getSource('route-stops') as maplibregl.GeoJSONSource | undefined;
    if (stopsSrc) {
      stopsSrc.setData({
        type: 'FeatureCollection',
        features: (d.routeOverlay?.stops || []).map((s) => ({
          type: 'Feature',
          geometry: { type: 'Point', coordinates: [s.lon, s.lat] },
          properties: { ...s },
        })),
      });
    }
  };

  const addAtlasSourcesAndLayers = (map: maplibregl.Map) => {
    if (map.getSource('india-basemap')) return;

    const isDark = themeRef.current === 'dark';
    const labelColor = isDark ? '#F1F5F9' : '#0F172A';
    const haloColor = isDark ? '#0F172A' : '#FFFFFF';
    const casingColor = isDark ? '#0F172A' : '#FFFFFF';

    // 1. Local 758-district India boundary overlay (subtle borders + hover/click-to-select district)
    map.addSource('india-basemap', {
      type: 'geojson',
      data: basemapCacheRef.current || { type: 'FeatureCollection', features: [] },
      generateId: true,
    });
    map.addLayer({
      id: 'india-districts-fill',
      type: 'fill',
      source: 'india-basemap',
      paint: {
        'fill-color': '#B45309',
        'fill-opacity': ['case', ['boolean', ['feature-state', 'hover'], false], 0.09, 0.0],
      },
    });
    map.addLayer({
      id: 'india-districts-border',
      type: 'line',
      source: 'india-basemap',
      paint: {
        'line-color': isDark ? '#475569' : '#94A3B8',
        'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.35, 8, 0.9],
        'line-opacity': isDark ? 0.45 : 0.55,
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
      paint: { 'line-color': isDark ? '#F59E0B' : '#92400E', 'line-width': 1.8, 'line-opacity': 0.85 },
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
        'line-color': isDark ? '#60A5FA' : '#1E3A8A',
        'line-width': ['interpolate', ['linear'], ['zoom'], 4, 1.3, 9, 2.4],
        'line-dasharray': [4, 2],
        'line-opacity': 0.78,
      },
    });

    // 4. Color-coded Metro lines (appear cleanly at city/metro zoom >= 7.0)
    map.addSource('metro-lines', {
      type: 'geojson',
      data: { type: 'FeatureCollection', features: [] },
    });
    map.addLayer({
      id: 'metro-lines-casing',
      type: 'line',
      source: 'metro-lines',
      minzoom: 7.0,
      paint: {
        'line-color': casingColor,
        'line-width': ['interpolate', ['linear'], ['zoom'], 7, 4.5, 10, 6.5, 14, 9],
        'line-opacity': 0.8,
      },
      layout: { 'line-cap': 'round', 'line-join': 'round' },
    });
    map.addLayer({
      id: 'metro-lines-layer',
      type: 'line',
      source: 'metro-lines',
      minzoom: 7.0,
      paint: {
        'line-color': ['coalesce', ['get', 'color'], '#0F766E'],
        'line-width': ['interpolate', ['linear'], ['zoom'], 7, 2.6, 10, 4.2, 14, 5.8],
        'line-opacity': 0.96,
      },
      layout: { 'line-cap': 'round', 'line-join': 'round' },
    });

    // 5. Metro City Hubs (visible at national zoom < 7.5 when Metro mode is active)
    map.addSource('metro-city-hubs', {
      type: 'geojson',
      data: { type: 'FeatureCollection', features: [] },
    });
    map.addLayer({
      id: 'metro-city-hubs-circles',
      type: 'circle',
      source: 'metro-city-hubs',
      maxzoom: 7.5,
      paint: {
        'circle-radius': ['interpolate', ['linear'], ['get', 'line_count'], 1, 8, 5, 12, 17, 17],
        'circle-color': '#0F766E',
        'circle-stroke-width': 2.5,
        'circle-stroke-color': '#FFFFFF',
        'circle-opacity': 0.94,
      },
    });
    map.addLayer({
      id: 'metro-city-hubs-labels',
      type: 'symbol',
      source: 'metro-city-hubs',
      maxzoom: 7.5,
      layout: {
        'text-field': ['concat', ['get', 'city_name'], ' (', ['to-string', ['get', 'line_count']], ')'],
        'text-size': 11,
        'text-offset': [0, 1.55],
        'text-anchor': 'top',
        'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
      },
      paint: {
        'text-color': labelColor,
        'text-halo-color': haloColor,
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
      paint: { 'line-color': '#B45309', 'line-width': 4.5 },
      layout: { 'line-cap': 'round', 'line-join': 'round' },
    });
    map.addLayer({
      id: 'selected-route-dashed',
      type: 'line',
      source: 'selected-route',
      filter: ['==', ['get', 'evidence_type'], 'estimated_road'],
      paint: { 'line-color': '#B45309', 'line-width': 3.5, 'line-dasharray': [2, 2] },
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
        'circle-color': isDark ? '#334155' : '#1E293B',
        'circle-radius': ['step', ['get', 'point_count'], 13, 25, 17, 100, 21],
        'circle-stroke-width': 2,
        'circle-stroke-color': '#FFFFFF',
        'circle-opacity': 0.9,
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

    // Station name labels at city zoom (>= 11.0)
    map.addLayer({
      id: 'facilities-labels',
      type: 'symbol',
      source: 'facilities',
      minzoom: 11.0,
      filter: ['!', ['has', 'point_count']],
      layout: {
        'text-field': ['get', 'name_en'],
        'text-size': 11,
        'text-offset': [0, 1.15],
        'text-anchor': 'top',
        'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
      },
      paint: {
        'text-color': labelColor,
        'text-halo-color': haloColor,
        'text-halo-width': 1.5,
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
        'circle-radius': 6.5,
        'circle-color': '#FFFFFF',
        'circle-stroke-width': 2.5,
        'circle-stroke-color': '#B45309',
      },
    });

    syncAllSources(map);

    if (!basemapCacheRef.current) {
      api.getBasemap()
        .then((geojson) => {
          basemapCacheRef.current = geojson;
          const src = map.getSource('india-basemap') as maplibregl.GeoJSONSource | undefined;
          if (src) src.setData(geojson);
        })
        .catch(() => {});
    }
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
      pitchWithRotate: false,
      touchPitch: false,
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

    const clearDistrictHover = () => {
      if (hoveredDistrictIdRef.current !== null && map.getSource('india-basemap')) {
        map.setFeatureState(
          { source: 'india-basemap', id: hoveredDistrictIdRef.current },
          { hover: false }
        );
        hoveredDistrictIdRef.current = null;
      }
    };

    map.on('load', () => {
      addAtlasSourcesAndLayers(map);
      setMapReady(true);

      const emitBounds = () => {
        const b = map.getBounds();
        const bbox = `${b.getWest().toFixed(4)},${b.getSouth().toFixed(4)},${b.getEast().toFixed(4)},${b.getNorth().toFixed(4)}`;
        callbacksRef.current.onViewportChange(bbox, Number(map.getZoom().toFixed(2)));
      };
      emitBounds();
      map.on('moveend', emitBounds);
    });

    // Unified hover handler with 5px hit-box tolerance for crisp line/marker selection
    map.on('mousemove', (e) => {
      const interactiveLayers = [
        'facilities-circles',
        'metro-city-hubs-circles',
        'facilities-clusters',
        'metro-lines-layer',
        'metro-lines-casing',
        'india-districts-fill',
      ].filter((id) => Boolean(map.getLayer(id)));

      if (interactiveLayers.length === 0) return;

      const bbox: [maplibregl.PointLike, maplibregl.PointLike] = [
        [e.point.x - 5, e.point.y - 5],
        [e.point.x + 5, e.point.y + 5],
      ];
      const hits = map.queryRenderedFeatures(bbox, { layers: interactiveLayers });

      if (hits.length === 0) {
        clearDistrictHover();
        map.getCanvas().style.cursor = '';
        hoverPopup.remove();
        return;
      }

      // Prioritize transport features over background district polygons
      const transportHit = hits.find((h) => h.layer.id !== 'india-districts-fill');
      const top = transportHit || hits[0];
      const layerId = top.layer.id;
      const p = (top.properties || {}) as Record<string, unknown>;

      if (layerId !== 'india-districts-fill') {
        clearDistrictHover();
      }

      if (layerId === 'facilities-circles') {
        map.getCanvas().style.cursor = 'pointer';
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        const badge = p.is_interchange
          ? '<span style="margin-left:5px;background:#FEF3C7;color:#78350F;padding:1px 5px;border-radius:4px;font-size:10px;font-weight:600;">Interchange</span>'
          : '';
        const codeStr = p.code ? ` (${escapeHtml(p.code)})` : '';
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="font-weight:600;color:#0F172A;">${escapeHtml(p.name_en)}${codeStr}${badge}</div><div style="font-size:11px;color:#475569;text-transform:capitalize;">${escapeHtml(p.mode)} · ${escapeHtml(p.facility_type_name)}</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'metro-city-hubs-circles') {
        map.getCanvas().style.cursor = 'pointer';
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="font-weight:700;color:#0F172A;">${escapeHtml(p.city_name)}</div><div style="font-size:11px;color:#475569;">${escapeHtml(p.name_en)}</div><div style="font-size:11px;color:#0F766E;font-weight:600;margin-top:2px;">${escapeHtml(p.line_count)} lines · Opened ${escapeHtml(p.opening_year)} · Click to zoom</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'facilities-clusters') {
        map.getCanvas().style.cursor = 'pointer';
        const coords = (top.geometry as GeoJSON.Point).coordinates;
        hoverPopup
          .setLngLat([coords[0], coords[1]])
          .setHTML(
            `<div style="font-size:12px;font-weight:600;color:#0F172A;">${escapeHtml(p.point_count)} facilities<div style="font-size:10px;font-weight:400;color:#64748B;">Click to zoom in</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'metro-lines-layer' || layerId === 'metro-lines-casing') {
        map.getCanvas().style.cursor = 'pointer';
        const color = escapeHtml(p.color || '#0F766E');
        const opDate = p.opening_date ? ` · Opened ${escapeHtml(String(p.opening_date).slice(0, 4))}` : '';
        hoverPopup
          .setLngLat(e.lngLat)
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;"><div style="display:flex;align-items:center;gap:6px;font-weight:600;color:#0F172A;"><span style="background:${color};width:10px;height:10px;border-radius:9999px;display:inline-block;flex-shrink:0;"></span><span>${escapeHtml(p.line_name || 'Metro Line')}</span></div><div style="font-size:11px;color:#475569;">${escapeHtml(p.operator_name)} · ${escapeHtml(p.stop_count || 0)} stops${opDate}</div><div style="font-size:10px;color:#9A3412;margin-top:2px;">Click line for ordered stations</div></div>`
          )
          .addTo(map);
      } else if (layerId === 'india-districts-fill') {
        if (top.id !== undefined && top.id !== hoveredDistrictIdRef.current) {
          clearDistrictHover();
          hoveredDistrictIdRef.current = top.id;
          map.setFeatureState({ source: 'india-basemap', id: top.id }, { hover: true });
        }
        if (map.getZoom() >= 5.2 && p.district_name) {
          map.getCanvas().style.cursor = 'pointer';
          hoverPopup
            .setLngLat(e.lngLat)
            .setHTML(
              `<div style="font-size:11.5px;line-height:1.3;"><div style="font-weight:600;color:#0F172A;">${escapeHtml(p.district_name)}</div><div style="font-size:10.5px;color:#64748B;">${escapeHtml(p.state_name || 'District')} · Click to explore</div></div>`
            )
            .addTo(map);
        } else {
          map.getCanvas().style.cursor = '';
          hoverPopup.remove();
        }
      }
    });

    map.on('mouseout', () => {
      clearDistrictHover();
      hoverPopup.remove();
    });

    // Unified click handler with 5px hit-box tolerance
    map.on('click', (e) => {
      const clickLayers = [
        'facilities-circles',
        'metro-city-hubs-circles',
        'facilities-clusters',
        'metro-lines-layer',
        'metro-lines-casing',
        'india-districts-fill',
      ].filter((id) => Boolean(map.getLayer(id)));

      const bbox: [maplibregl.PointLike, maplibregl.PointLike] = [
        [e.point.x - 5, e.point.y - 5],
        [e.point.x + 5, e.point.y + 5],
      ];
      const hits = map.queryRenderedFeatures(bbox, { layers: clickLayers });
      if (hits.length === 0) return;

      const transportHit = hits.find((h) => h.layer.id !== 'india-districts-fill');
      const top = transportHit || hits[0];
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
      } else if (layerId === 'metro-lines-layer' || layerId === 'metro-lines-casing') {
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

  // Dynamically switch Light / Dark vector style and re-hydrate all custom layers
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady || appliedThemeRef.current === theme) return;
    appliedThemeRef.current = theme;
    map.once('style.load', () => {
      addAtlasSourcesAndLayers(map);
    });
    map.setStyle(STYLE_URLS[theme]);
  }, [theme, mapReady]);

  // Update facilities GeoJSON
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
        className={`absolute left-3 top-3 z-10 rounded-lg border px-2.5 py-1.5 text-[11px] font-semibold shadow-sm transition-colors ${
          theme === 'dark'
            ? 'border-slate-700 bg-slate-900/90 text-slate-100 hover:bg-slate-800'
            : 'border-slate-300 bg-white/95 text-slate-800 hover:bg-white'
        }`}
        title="Reset to India-wide view"
      >
        India View
      </button>

      {/* Accessible Map Legend */}
      <div
        className={`pointer-events-auto absolute bottom-3 left-3 z-10 hidden rounded-lg border p-2.5 text-[11px] shadow-sm sm:block ${
          theme === 'dark'
            ? 'border-slate-700 bg-slate-900/90 text-slate-200'
            : 'border-slate-200 bg-white/95 text-slate-700'
        }`}
      >
        <div className="mb-1 font-semibold">BharatMarg Atlas Legend</div>
        <div className="grid grid-cols-2 gap-x-3 gap-y-1">
          {Object.entries(MODE_META).map(([key, meta]) => (
            <div key={key} className="flex items-center gap-1.5">
              <span
                className="inline-block h-2.5 w-2.5 rounded-full border border-white shadow-xs"
                style={{ backgroundColor: meta.color }}
              />
              <span>{meta.label}</span>
            </div>
          ))}
        </div>
        <div className={`mt-1.5 border-t pt-1 text-[10px] ${theme === 'dark' ? 'border-slate-700 text-slate-400' : 'border-slate-100 text-slate-500'}`}>
          <div>─── Verified route / Metro line</div>
          <div>- - - Estimated road / Rail corridor</div>
        </div>
      </div>
    </div>
  );
}
