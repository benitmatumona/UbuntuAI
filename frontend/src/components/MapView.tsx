import { useEffect, useRef, useState } from "react";
import maplibregl, { Map as MapLibreMap, Popup } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";

export interface ZoneFeature {
  type: "Feature";
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: {
    id: string;
    name: string;
    category: "electricity" | "water" | "waste";
    severity: number;
    value: number;
    unit: string;
  };
}


export interface ZoneFeatureCollection {
  type: "FeatureCollection";
  features: ZoneFeature[];
}

const CATEGORY_COLORS: Record<string, string> = {
  electricity: "#f59e0b",
  water: "#3b82f6",
  waste: "#10b981",
};

interface MapViewProps {
  zones: ZoneFeatureCollection;
  visibleCategories: string[];
  center?: [number, number];
  zoom?: number;
}

const JOHANNESBURG_CENTER: [number, number] = [28.0473, -26.2041];

export default function MapView({
  zones,
  visibleCategories,
  center = JOHANNESBURG_CENTER,
  zoom = 10,
}: MapViewProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<MapLibreMap | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: {
        version: 8,
        sources: {
          "osm-tiles": {
            type: "raster",
            tiles: [
              "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png",
              "https://b.tile.openstreetmap.org/{z}/{x}/{y}.png",
              "https://c.tile.openstreetmap.org/{z}/{x}/{y}.png",
            ],
            tileSize: 256,
            attribution: "© OpenStreetMap contributors",
          },
        },
        layers: [{ id: "osm-tiles-layer", type: "raster", source: "osm-tiles" }],
      },
      center,
      zoom,
    });

    map.addControl(new maplibregl.NavigationControl(), "top-right");
    map.on("load", () => setLoaded(true));
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loaded) return;

    const filtered = {
      ...zones,
      features: zones.features.filter((f) => visibleCategories.includes(f.properties.category)),
    };

    if (map.getSource("zones")) {
      (map.getSource("zones") as maplibregl.GeoJSONSource).setData(filtered as any);
      return;
    }

    map.addSource("zones", { type: "geojson", data: filtered as any });

    map.addLayer({
      id: "zones-circles",
      type: "circle",
      source: "zones",
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["get", "severity"], 0, 6, 1, 18],
        "circle-color": [
          "match", ["get", "category"],
          "electricity", CATEGORY_COLORS.electricity,
          "water", CATEGORY_COLORS.water,
          "waste", CATEGORY_COLORS.waste,
          "#999999",
        ],
        "circle-opacity": 0.8,
        "circle-stroke-width": 1,
        "circle-stroke-color": "#ffffff",
      },
    });

    const popup = new Popup({ closeButton: false, closeOnClick: false });

    map.on("mouseenter", "zones-circles", (e) => {
      map.getCanvas().style.cursor = "pointer";
      const feature = e.features?.[0];
      if (!feature) return;
      const { name, category, value, unit } = feature.properties as any;
      popup
        .setLngLat((feature.geometry as any).coordinates)
        .setHTML(`<strong>${name}</strong><br/>${category}: ${value} ${unit}`)
        .addTo(map);
    });

    map.on("mouseleave", "zones-circles", () => {
      map.getCanvas().style.cursor = "";
      popup.remove();
    });
  }, [zones, visibleCategories, loaded]);

  return (
    <div
      ref={containerRef}
      className="w-full h-[70vh] rounded-card overflow-hidden border border-line"
    />
  );
}