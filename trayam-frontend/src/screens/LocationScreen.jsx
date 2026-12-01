import { Lock, MapPin, LocateFixed } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getApproximateLocation, reverseGeocode } from "../api/dataService";
import CallBar from "../components/CallBar";
import HeroArt from "../components/HeroArt";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

function getPosition(options) {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(Object.assign(new Error("Geolocation is not supported"), { code: 0 }));
      return;
    }
    navigator.geolocation.getCurrentPosition(resolve, reject, options);
  });
}

async function readGpsPosition() {
  try {
    return await getPosition({
      enableHighAccuracy: true,
      timeout: 8000,
      maximumAge: 60000,
    });
  } catch (firstErr) {
    // Permission denied — don't keep waiting.
    if (firstErr?.code === 1) throw firstErr;
    return getPosition({
      enableHighAccuracy: false,
      timeout: 10000,
      maximumAge: 120000,
    });
  }
}

async function readPermissionState() {
  try {
    if (!navigator.permissions?.query) return "unknown";
    const status = await navigator.permissions.query({ name: "geolocation" });
    return status.state; // granted | prompt | denied
  } catch {
    return "unknown";
  }
}

export default function LocationScreen() {
  const navigate = useNavigate();
  const { setLocation, setSettings, setApiError } = useApp();
  const { t } = useI18n();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [permission, setPermission] = useState("unknown");

  useEffect(() => {
    readPermissionState().then(setPermission);
  }, []);

  function goToResults(nextLocation, { allowed = true } = {}) {
    setLocation(nextLocation);
    setSettings((s) => ({ ...s, locationAllowed: allowed }));
    setApiError?.("");
    navigate("/results");
  }

  async function resolveLabel(latitude, longitude, fallbackName = "Current location") {
    let label = {
      name: fallbackName,
      address: `${latitude.toFixed(5)}, ${longitude.toFixed(5)}`,
      source: "device_gps",
    };
    try {
      const geo = await reverseGeocode(latitude, longitude);
      if (geo?.name) {
        label = {
          name: geo.name,
          address: geo.address || label.address,
          placeId: geo.placeId,
          source: geo.source || "device_gps",
        };
      }
    } catch {
      // Coordinates alone are enough for ranking.
    }
    return label;
  }

  async function useNetworkFallback() {
    const approx = await getApproximateLocation();
    if (approx?.lat == null || approx?.lng == null) {
      throw new Error("Approximate location unavailable");
    }
    goToResults(
      {
        id: "approx",
        name: approx.name || "Approximate location",
        state: approx.address || "",
        address: approx.address || "",
        lat: approx.lat,
        lng: approx.lng,
        placeId: approx.placeId,
        source: approx.source || "google_geolocation",
        approximate: true,
      },
      { allowed: true }
    );
  }

  async function useCurrent() {
    setBusy(true);
    setError("");
    setApiError?.("");

    const perm = await readPermissionState();
    setPermission(perm);

    // Browser already blocked location — skip GPS wait and use network estimate.
    if (perm === "denied") {
      try {
        await useNetworkFallback();
        return;
      } catch {
        setError(
          "Location is blocked for this site. In your browser site settings, set Location to Allow, or enter your area manually."
        );
        setBusy(false);
        return;
      }
    }

    try {
      const position = await readGpsPosition();
      const { latitude, longitude } = position.coords;
      const label = await resolveLabel(latitude, longitude);
      goToResults({
        id: "gps",
        name: label.name,
        state: label.address,
        address: label.address,
        lat: latitude,
        lng: longitude,
        placeId: label.placeId,
        source: label.source,
      });
    } catch {
      // No permission popup / GPS timeout (common in Cursor preview & some browsers).
      // Fall through to network approximate location so results still load.
      try {
        await useNetworkFallback();
      } catch {
        setError(
          "This browser did not share GPS (no permission popup). Open Trayam in Chrome/Safari at http://127.0.0.1:5173, allow Location, or enter your area manually."
        );
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/emergency" />
      <HeroArt type="location" />
      <h1 className="h2 center" style={{ marginTop: 8 }}>
        {t("location.title")}
      </h1>
      <p className="sub center">{t("location.sub")}</p>

      <div className="stack" style={{ marginTop: 24 }}>
        <button
          type="button"
          className="btn btn-primary"
          onClick={useCurrent}
          disabled={busy}
          style={{ opacity: busy ? 0.7 : 1 }}
        >
          <LocateFixed size={18} />
          {busy ? t("location.getting") : t("location.useGps")}
        </button>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate("/enter-location")}
          disabled={busy}
        >
          <MapPin size={18} />
          {t("location.enterManually")}
        </button>
      </div>

      {permission === "denied" && !error && (
        <p className="muted" style={{ marginTop: 12, fontSize: 13, textAlign: "center" }}>
          {t("location.denied")}
        </p>
      )}

      {error && (
        <div
          className="card"
          style={{ marginTop: 14, background: "#fff6f4", borderColor: "#f0d2cb" }}
        >
          <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.4, color: "#8a3b2d" }}>
            {error}
          </p>
        </div>
      )}

      <p
        className="soft-note center"
        style={{ marginTop: 14, width: "100%", justifyContent: "center" }}
      >
        <Lock size={14} />
        {t("location.privacyNote")}
      </p>

      <div className="sticky-footer" style={{ marginTop: 28 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
