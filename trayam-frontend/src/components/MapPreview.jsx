import { ExternalLink, Map } from "lucide-react";
import { useI18n } from "../i18n/useI18n";

function osmEmbedUrl(lat, lng, markers = []) {
  const pad = 0.045;
  const points = [{ lat, lng }, ...markers.filter((m) => m?.lat != null && m?.lng != null)];
  const lats = points.map((p) => Number(p.lat));
  const lngs = points.map((p) => Number(p.lng));
  const minLat = Math.min(...lats) - pad;
  const maxLat = Math.max(...lats) + pad;
  const minLng = Math.min(...lngs) - pad;
  const maxLng = Math.max(...lngs) + pad;
  const bbox = `${minLng}%2C${minLat}%2C${maxLng}%2C${maxLat}`;
  // OSM embed supports one marker; pin the user/search point.
  return `https://www.openstreetmap.org/export/embed.html?bbox=${bbox}&layer=mapnik&marker=${lat}%2C${lng}`;
}

function openMapsUrl(lat, lng, label = "Emergency location") {
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${lat},${lng}`)}`;
}

export default function MapPreview({
  label = "AREA",
  lat = null,
  lng = null,
  markers = [],
}) {
  const { t } = useI18n();
  if (lat != null && lng != null) {
    const embedUrl = osmEmbedUrl(Number(lat), Number(lng), markers);
    const openUrl = openMapsUrl(Number(lat), Number(lng), label);
    return (
      <div className="map-preview map-preview-live" aria-label={t("common.openMap")}>
        <iframe
          title={t("common.openMap")}
          src={embedUrl}
          loading="lazy"
          referrerPolicy="no-referrer-when-downgrade"
        />
        <a className="view-map-btn" href={openUrl} target="_blank" rel="noreferrer">
          <ExternalLink size={14} />
          {t("common.openMap")}
        </a>
      </div>
    );
  }

  return (
    <div className="map-preview" aria-label={t("common.openMap")}>
      <div className="road" style={{ left: 0, right: 0, top: "42%", height: 10 }} />
      <div className="road" style={{ top: 0, bottom: 0, left: "48%", width: 10 }} />
      <div
        className="road"
        style={{ left: "18%", top: "18%", width: 90, height: 8, transform: "rotate(28deg)" }}
      />
      <div className="label">{label}</div>
      <span className="map-dot" style={{ left: "46%", top: "48%" }} />
      <button type="button" className="view-map-btn">
        <Map size={14} />
        {t("common.openMap")}
      </button>
    </div>
  );
}
