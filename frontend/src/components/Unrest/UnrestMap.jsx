import { useEffect, useRef } from 'react';

export default function UnrestMap({ events, cameras }) {
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);

  useEffect(() => {
    if (!mapRef.current || mapInstanceRef.current) return;

    const L = window.L;
    if (!L) return;

    const map = L.map(mapRef.current).setView([40.7128, -74.006], 11);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; OpenStreetMap &copy; CARTO',
      maxZoom: 19,
    }).addTo(map);

    mapInstanceRef.current = map;

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapInstanceRef.current;
    const L = window.L;
    if (!map || !L) return;

    // Clear existing markers
    map.eachLayer((layer) => {
      if (layer instanceof L.Marker || layer instanceof L.CircleMarker) {
        map.removeLayer(layer);
      }
    });

    // Add event markers
    if (events) {
      events.forEach((event) => {
        if (event.latitude && event.longitude) {
          const color = event.severity >= 4 ? '#f87171' : event.severity >= 2 ? '#fbbf24' : '#34d399';
          L.circleMarker([event.latitude, event.longitude], {
            radius: 6 + event.severity * 2,
            color,
            fillColor: color,
            fillOpacity: 0.6,
            weight: 2,
          })
            .addTo(map)
            .bindPopup(`<b>${event.title}</b><br>${event.event_type} (Severity: ${event.severity})`);
        }
      });
    }

    // Add camera markers
    if (cameras) {
      cameras.forEach((cam) => {
        const icon = L.divIcon({
          html: '<div style="background:#4f8cff;width:8px;height:8px;border-radius:50%;border:2px solid white;"></div>',
          iconSize: [12, 12],
          className: '',
        });
        L.marker([cam.latitude, cam.longitude], { icon })
          .addTo(map)
          .bindPopup(`<b>${cam.name}</b><br>${cam.source}`);
      });
    }
  }, [events, cameras]);

  return <div ref={mapRef} className="map-container" />;
}
