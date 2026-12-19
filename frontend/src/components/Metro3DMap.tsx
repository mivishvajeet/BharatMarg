import { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import { Box, Compass, Layers, RotateCw } from 'lucide-react';
import { Metro3DNetworkResponse } from '../types';

interface Metro3DMapProps {
  data: Metro3DNetworkResponse;
  theme?: 'light' | 'dark';
  selectedServiceId?: number | null;
  onSelectStation?: (stationProps: Record<string, string | number | boolean | null>) => void;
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
    .replace(/"/g, '&quot;');
}

function elevationLabel(ev: string): string {
  if (ev === 'osm_verified_underground') return 'OSM Verified: Underground';
  if (ev === 'osm_verified_elevated') return 'OSM Verified: Elevated';
  if (ev === 'osm_verified_at_grade') return 'OSM Verified: At-grade';
  return 'Elevation unverified in OSM';
}

export function Metro3DMap({ data, theme = 'light', selectedServiceId = null, onSelectStation }: Metro3DMapProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [ready, setReady] = useState(false);
  const [is3D, setIs3D] = useState(true);
  const [showBuildings, setShowBuildings] = useState(true);
  const appliedThemeRef = useRef(theme);
  const dataRef = useRef(data);
  dataRef.current = data;
  const onSelectRef = useRef(onSelectStation);
  onSelectRef.current = onSelectStation;

  const hydrateLayers = (map: maplibregl.Map, isDark: boolean) => {
    // 1. Add real 3D urban building extrusions if OpenFreeMap vector source exists
    const style = map.getStyle();
    const vectorSourceName = Object.entries(style.sources || {}).find(
      ([, src]) => (src as { type?: string }).type === 'vector'
    )?.[0];

    if (vectorSourceName && !map.getLayer('bharatmarg-3d-buildings')) {
      try {
        map.addLayer({
          id: 'bharatmarg-3d-buildings',
          source: vectorSourceName,
          'source-layer': 'building',
          type: 'fill-extrusion',
          minzoom: 12,
          paint: {
            'fill-extrusion-color': isDark ? '#334155' : '#D6D3D1',
            'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 12],
            'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0],
            'fill-extrusion-opacity': 0.55,
          },
        });
      } catch {
        // Skip gracefully if basemap style lacks 'building' source-layer
      }
    }

    // 2. Metro lines (casing + colored alignment)
    if (!map.getSource('metro3d-lines')) {
      map.addSource('metro3d-lines', { type: 'geojson', data: dataRef.current.lines_geojson });
      map.addLayer({
        id: 'metro3d-lines-casing',
        type: 'line',
        source: 'metro3d-lines',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: {
          'line-color': isDark ? '#0F172A' : '#FFFFFF',
          'line-width': ['interpolate', ['linear'], ['zoom'], 9, 6, 13, 9.5],
          'line-opacity': 0.9,
        },
      });
      map.addLayer({
        id: 'metro3d-lines-color',
        type: 'line',
        source: 'metro3d-lines',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: {
          'line-color': ['coalesce', ['get', 'color'], '#0F766E'],
          'line-width': ['interpolate', ['linear'], ['zoom'], 9, 3.8, 13, 6.2],
          'line-opacity': 0.95,
        },
      });
    }

    // 3. 3D Extruded Station Pillars (illustrative encoding of OSM layer tags)
    if (!map.getSource('metro3d-pillars')) {
      map.addSource('metro3d-pillars', { type: 'geojson', data: dataRef.current.pillars_geojson });
      map.addLayer({
        id: 'metro3d-pillars-layer',
        type: 'fill-extrusion',
        source: 'metro3d-pillars',
        paint: {
          'fill-extrusion-color': ['coalesce', ['get', 'primary_color'], '#0F766E'],
          'fill-extrusion-height': ['coalesce', ['get', 'height_m'], 65],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.92,
        },
      });
    }

    // 4. Station labels at zoom >= 11.4
    if (!map.getSource('metro3d-stations')) {
      map.addSource('metro3d-stations', { type: 'geojson', data: dataRef.current.stations_geojson });
      map.addLayer({
        id: 'metro3d-station-labels',
        type: 'symbol',
        source: 'metro3d-stations',
        minzoom: 11.4,
        layout: {
          'text-field': ['get', 'name_en'],
          'text-size': 10.5,
          'text-offset': [0, 1.3],
          'text-anchor': 'top',
          'text-font': ['Noto Sans Regular', 'Open Sans Regular'],
          'text-optional': true,
        },
        paint: {
          'text-color': isDark ? '#F1F5F9' : '#1C1917',
          'text-halo-color': isDark ? '#0F172A' : '#FFFFFF',
          'text-halo-width': 1.4,
        },
      });
    }
  };

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: STYLE_URLS[theme],
      center: [data.center.lon, data.center.lat],
      zoom: data.center.zoom,
      pitch: 56,
      bearing: -18,
      minZoom: 9,
      maxZoom: 18,
      maxPitch: 75,
      antialias: true,
      dragRotate: true,
      pitchWithRotate: true,
      touchPitch: true,
      attributionControl: { compact: true },
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: true, showZoom: true, visualizePitch: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ maxWidth: 100, unit: 'metric' }), 'bottom-right');

    const popup = new maplibregl.Popup({
      closeButton: false,
      closeOnClick: false,
      offset: 12,
      maxWidth: '290px',
    });

    map.on('load', () => {
      hydrateLayers(map, theme === 'dark');
      setReady(true);
    });

    let rafId: number | null = null;
    let lastPoint: maplibregl.Point | null = null;
    let lastLngLat: maplibregl.LngLat | null = null;

    const onMove = () => {
      rafId = null;
      if (!lastPoint || !lastLngLat) return;
      const layers = ['metro3d-pillars-layer', 'metro3d-lines-color'].filter((id) => Boolean(map.getLayer(id)));
      if (layers.length === 0) return;
      const hits = map.queryRenderedFeatures(
        [[lastPoint.x - 4, lastPoint.y - 4], [lastPoint.x + 4, lastPoint.y + 4]],
        { layers }
      );
      if (hits.length === 0) {
        map.getCanvas().style.cursor = '';
        popup.remove();
        return;
      }
      map.getCanvas().style.cursor = 'pointer';
      const top = hits[0];
      const p = (top.properties || {}) as Record<string, unknown>;
      if (top.layer.id === 'metro3d-pillars-layer') {
        const icBadge = p.is_interchange
          ? '<span style="margin-left:5px;background:#FEF3C7;color:#78350F;padding:1px 5px;font-size:9px;font-weight:700;">INTERCHANGE</span>'
          : '';
        const wc = p.wheelchair ? ` · Wheelchair: ${escapeHtml(p.wheelchair)}` : '';
        const lyr = p.osm_layer !== null && p.osm_layer !== undefined && p.osm_layer !== '' ? ` (OSM layer ${escapeHtml(p.osm_layer)})` : '';
        popup
          .setLngLat([Number(p.lon || lastLngLat.lng), Number(p.lat || lastLngLat.lat)])
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;">
              <div style="font-weight:700;color:#1C1917;">${escapeHtml(p.name_en)}${icBadge}</div>
              <div style="font-size:11px;color:#44403C;margin-top:2px;">${escapeHtml(p.line_names)}</div>
              <div style="font-size:10px;color:#0F766E;font-weight:600;margin-top:2px;">${elevationLabel(String(p.elevation_evidence))}${lyr}${wc}</div>
            </div>`
          )
          .addTo(map);
      } else {
        const color = escapeHtml(p.color || '#0F766E');
        popup
          .setLngLat(lastLngLat)
          .setHTML(
            `<div style="font-size:12px;line-height:1.35;">
              <div style="display:flex;align-items:center;gap:6px;font-weight:700;color:#1C1917;">
                <span style="width:10px;height:10px;background:${color};display:inline-block;"></span>
                ${escapeHtml(p.line_name)}
              </div>
              <div style="font-size:11px;color:#57534E;">${escapeHtml(p.stop_count)} stops · ~${escapeHtml(p.approx_length_km)} km (haversine)</div>
            </div>`
          )
          .addTo(map);
      }
    };

    map.on('mousemove', (e) => {
      lastPoint = e.point;
      lastLngLat = e.lngLat;
      if (rafId === null) rafId = requestAnimationFrame(onMove);
    });
    map.on('mouseout', () => {
      if (rafId !== null) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
      popup.remove();
    });
    map.on('click', (e) => {
      if (!map.getLayer('metro3d-pillars-layer')) return;
      const hits = map.queryRenderedFeatures(e.point, { layers: ['metro3d-pillars-layer'] });
      if (hits.length > 0 && hits[0].properties) {
        onSelectRef.current?.(hits[0].properties as Record<string, string | number | boolean | null>);
      }
    });

    const ro = new ResizeObserver(() => map.resize());
    ro.observe(containerRef.current);

    mapRef.current = map;
    return () => {
      if (rafId !== null) cancelAnimationFrame(rafId);
      ro.disconnect();
      popup.remove();
      map.remove();
      mapRef.current = null;
      setReady(false);
    };
  }, []);

  // Re-hydrate when data changes (switching city!)
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !ready) return;
    (map.getSource('metro3d-lines') as maplibregl.GeoJSONSource | undefined)?.setData(data.lines_geojson);
    (map.getSource('metro3d-pillars') as maplibregl.GeoJSONSource | undefined)?.setData(data.pillars_geojson);
    (map.getSource('metro3d-stations') as maplibregl.GeoJSONSource | undefined)?.setData(data.stations_geojson);
    map.flyTo({
      center: [data.center.lon, data.center.lat],
      zoom: data.center.zoom,
      pitch: is3D ? 56 : 0,
      bearing: is3D ? -18 : 0,
      duration: 650,
    });
  }, [data, ready]);

  // Filter / highlight selected Metro line
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !ready) return;
    if (map.getLayer('metro3d-lines-color')) {
      map.setPaintProperty(
        'metro3d-lines-color',
        'line-opacity',
        selectedServiceId
          ? ['case', ['==', ['get', 'service_id'], selectedServiceId], 1.0, 0.25]
          : 0.95
      );
      map.setPaintProperty(
        'metro3d-lines-color',
        'line-width',
        selectedServiceId
          ? ['case', ['==', ['get', 'service_id'], selectedServiceId], 7.0, 3.0]
          : ['interpolate', ['linear'], ['zoom'], 9, 3.8, 13, 6.2]
      );
    }
  }, [selectedServiceId, ready]);

  // Switch theme
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !ready || appliedThemeRef.current === theme) return;
    appliedThemeRef.current = theme;
    map.once('style.load', () => hydrateLayers(map, theme === 'dark'));
    map.setStyle(STYLE_URLS[theme]);
  }, [theme, ready]);

  // Toggle 3D buildings visibility
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !ready || !map.getLayer('bharatmarg-3d-buildings')) return;
    map.setLayoutProperty('bharatmarg-3d-buildings', 'visibility', showBuildings ? 'visible' : 'none');
  }, [showBuildings, ready]);

  const toggle3D = () => {
    const next = !is3D;
    setIs3D(next);
    mapRef.current?.easeTo({ pitch: next ? 56 : 0, bearing: next ? -18 : 0, duration: 500 });
  };

  const rotateView = () => {
    const map = mapRef.current;
    if (!map) return;
    map.easeTo({ bearing: (map.getBearing() + 45) % 360, duration: 450 });
  };

  return (
    <div className="relative h-[540px] w-full overflow-hidden border border-stone-300 bg-stone-200">
      <div ref={containerRef} className="h-full w-full" aria-label={`Interactive 3D metro map of ${data.city_name}`} />

      {/* Camera & Layer Controls */}
      <div className="absolute left-3 top-3 z-10 flex flex-wrap items-center gap-1.5">
        <button
          type="button"
          onClick={toggle3D}
          className={`inline-flex items-center gap-1.5 border px-2.5 py-1.5 text-[11px] font-semibold shadow-sm ${
            is3D ? 'border-stone-900 bg-stone-900 text-white' : 'border-stone-300 bg-white text-stone-800'
          }`}
        >
          <Box className="h-3.5 w-3.5" />
          {is3D ? '3D Tilt On' : '2D Top-Down'}
        </button>
        <button
          type="button"
          onClick={rotateView}
          className="inline-flex items-center gap-1 border border-stone-300 bg-white/95 px-2.5 py-1.5 text-[11px] font-semibold text-stone-800 shadow-sm hover:bg-white"
          title="Rotate camera 45°"
        >
          <RotateCw className="h-3.5 w-3.5" />
          Rotate
        </button>
        <button
          type="button"
          onClick={() => setShowBuildings((v) => !v)}
          className={`inline-flex items-center gap-1 border px-2.5 py-1.5 text-[11px] font-semibold shadow-sm ${
            showBuildings ? 'border-teal-800 bg-teal-800 text-white' : 'border-stone-300 bg-white text-stone-800'
          }`}
        >
          <Layers className="h-3.5 w-3.5" />
          3D Buildings
        </button>
        <button
          type="button"
          onClick={() =>
            mapRef.current?.flyTo({
              center: [data.center.lon, data.center.lat],
              zoom: data.center.zoom,
              pitch: 56,
              bearing: -18,
              duration: 600,
            })
          }
          className="inline-flex items-center gap-1 border border-stone-300 bg-white/95 px-2.5 py-1.5 text-[11px] font-semibold text-stone-800 shadow-sm hover:bg-white"
        >
          <Compass className="h-3.5 w-3.5" />
          Reset View
        </button>
      </div>

      {/* Honest 3D Elevation Legend */}
      <div className="pointer-events-none absolute bottom-3 left-3 z-10 max-w-[340px] border border-stone-300 bg-[#FAF7F0]/95 p-2.5 text-[10.5px] text-stone-700 shadow-sm">
        <div className="font-mono text-[9.5px] font-bold uppercase tracking-wider text-stone-900">
          3D Station Pillar Encoding (Illustrative)
        </div>
        <div className="mt-1 grid grid-cols-2 gap-x-3 gap-y-0.5">
          <div>Tall pillar = OSM Elevated / Interchange</div>
          <div>Low pillar = OSM Underground</div>
          <div>Mid pillar = OSM At-grade</div>
          <div>Neutral = Elevation unverified</div>
        </div>
        <div className="mt-1 border-t border-stone-200 pt-1 text-[9.5px] text-stone-500">
          Drag with right-click or Ctrl+drag to tilt &amp; orbit. Heights are visual encodings, not measured tunnel depths.
        </div>
      </div>
    </div>
  );
}
