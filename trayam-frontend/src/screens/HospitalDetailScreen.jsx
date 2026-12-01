import { Info, LocateFixed, MapPinned, Navigation, Share2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  getApproximateLocation,
  getHospitalById,
  getInsurers,
  getNearbyPlaces,
  rankHospitals,
  reverseGeocode,
} from "../api/dataService";
import CallBar from "../components/CallBar";
import MapPreview from "../components/MapPreview";
import PercentageLoader from "../components/PercentageLoader";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

const PRESENT_PICKUP_ID = "present-location";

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
    if (firstErr?.code === 1) throw firstErr;
    return getPosition({
      enableHighAccuracy: false,
      timeout: 10000,
      maximumAge: 120000,
    });
  }
}

function buildPresentPickup(location) {
  if (location?.lat == null || location?.lng == null) return null;
  const label =
    location.address ||
    location.name ||
    `${Number(location.lat).toFixed(5)}, ${Number(location.lng).toFixed(5)}`;
  return {
    id: PRESENT_PICKUP_ID,
    name: "Present location",
    nameKey: "hospital.presentLocation",
    address: label,
    lat: location.lat,
    lng: location.lng,
    navigateUrl: `https://www.google.com/maps/dir/?api=1&destination=${location.lat},${location.lng}`,
    isPresentLocation: true,
  };
}

function buildShareText({ hospital, location, landmark, healthCard }) {
  const pickupLine = landmark
    ? landmark.isPresentLocation
      ? `Ambulance pickup: Present location — ${landmark.address || "current GPS"}`
      : `Ambulance pickup landmark: ${landmark.name}${
          landmark.address ? ` — ${landmark.address}` : ""
        }`
    : null;
  const lines = [
    "TRAYAM EMERGENCY",
    `Hospital: ${hospital.name}`,
    hospital.address ? `Address: ${hospital.address}` : null,
    hospital.phone ? `Hospital phone: ${hospital.phone}` : null,
    hospital.eta != null ? `ETA: about ${hospital.eta} min` : null,
    location?.name
      ? `Patient/location: ${location.name}${location.address ? ` (${location.address})` : ""}`
      : null,
    location?.lat != null
      ? `GPS: ${Number(location.lat).toFixed(5)}, ${Number(location.lng).toFixed(5)}`
      : null,
    pickupLine,
    healthCard?.homeAddress ? `Home address: ${healthCard.homeAddress}` : null,
    hospital.navigateUrl ? `Navigate: ${hospital.navigateUrl}` : null,
  ];
  return lines.filter(Boolean).join("\n");
}

export default function HospitalDetailScreen() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { location, setLocation, setSettings, emergencyId, healthCard, travelMode } =
    useApp();
  const { t, tName, tFacility } = useI18n();
  const [hospital, setHospital] = useState(null);
  const [status, setStatus] = useState("loading"); // loading | ready | missing
  const [insurers, setInsurers] = useState([]);
  const [landmarks, setLandmarks] = useState([]);
  const [landmarksLoading, setLandmarksLoading] = useState(false);
  const [pickup, setPickup] = useState(null);
  const [locBusy, setLocBusy] = useState(false);
  const [locError, setLocError] = useState("");

  useEffect(() => {
    getInsurers().then(setInsurers).catch(() => setInsurers([]));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");
    setHospital(null);

    async function load() {
      try {
        const base = await getHospitalById(id);
        if (!base) {
          if (!cancelled) setStatus("missing");
          return;
        }
        let found = base;
        if (location) {
          try {
            const ranked = await rankHospitals({
              location,
              emergencyId,
              insurerId: healthCard?.insurerId,
              travelMode,
            });
            found =
              [...(ranked.matched || []), ...(ranked.others || [])].find(
                (h) => String(h.id) === String(id)
              ) || base;
          } catch {
            found = base;
          }
        }
        if (cancelled) return;
        setHospital(found);
        setStatus("ready");
      } catch {
        if (!cancelled) setStatus("missing");
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [id, location, emergencyId, healthCard, travelMode]);

  // Pickup landmarks near the user's location (not the hospital).
  useEffect(() => {
    let cancelled = false;
    const present = buildPresentPickup(location);
    setPickup(present);
    setLandmarks([]);

    if (location?.lat == null || location?.lng == null) {
      setLandmarksLoading(false);
      return undefined;
    }

    setLandmarksLoading(true);
    getNearbyPlaces({
      lat: location.lat,
      lng: location.lng,
      kind: "landmark",
      limit: 5,
    })
      .then((spots) => {
        if (cancelled) return;
        setLandmarks(spots || []);
      })
      .catch(() => {
        if (!cancelled) setLandmarks([]);
      })
      .finally(() => {
        if (!cancelled) setLandmarksLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [location]);

  if (status === "loading" || (!hospital && status !== "missing")) {
    return (
      <Screen showNav={false}>
        <TopBar backTo="/results" />
        <PercentageLoader label={t("hospital.loading")} active />
      </Screen>
    );
  }

  if (status === "missing" || !hospital) {
    return (
      <Screen showNav={false}>
        <TopBar backTo="/results" />
        <div className="card" style={{ marginTop: 18 }}>
          <strong>{t("hospital.notFound")}</strong>
          <p className="muted" style={{ margin: "8px 0 0", fontSize: 14, lineHeight: 1.4 }}>
            {t("hospital.notFoundSub")}
          </p>
        </div>
      </Screen>
    );
  }

  const savedInsurerId =
    healthCard?.insurerId != null && healthCard.insurerId !== ""
      ? String(healthCard.insurerId)
      : "";
  const insurerName =
    insurers.find((i) => String(i.id) === savedInsurerId)?.name ||
    (savedInsurerId ? "Saved insurer" : "");
  const hospitalInsurerIds = (hospital.insurers || []).map(String);
  const networkInsurers = insurers
    .filter((i) => hospitalInsurerIds.includes(String(i.id)))
    .map((i) => ({
      id: String(i.id),
      name: String(i.name || "")
        .replace(
          /\s+(General Insurance( Company)? Limited|Insurance( Company)? Limited|Health Insurance Limited|and Allied Insurance Company Limited)$/i,
          ""
        )
        .trim() || String(i.name || "Insurer"),
    }))
    .sort((a, b) => a.name.localeCompare(b.name));

  let insuranceStatus =
    hospital.insuranceStatus ||
    (hospital.insuranceAccepted ? "yes" : null);
  if (!insuranceStatus) {
    if (!savedInsurerId) insuranceStatus = "unknown";
    else if (!hospitalInsurerIds.length) insuranceStatus = "unknown";
    else insuranceStatus = hospitalInsurerIds.includes(savedInsurerId) ? "yes" : "no";
  }

  const insuranceHeadline =
    !savedInsurerId
      ? networkInsurers.length
        ? t("hospital.insNetworkTitle")
        : t("hospital.insNoData")
      : insuranceStatus === "yes"
        ? t("hospital.insAccepted")
        : insuranceStatus === "no"
          ? t("hospital.insNotListed")
          : t("hospital.insCheck");

  const insuranceCardStyle =
    insuranceStatus === "yes"
      ? { background: "var(--green-soft)", borderColor: "#d7e8dc" }
      : insuranceStatus === "no"
        ? { background: "var(--warn-soft)", borderColor: "#efd7b8" }
        : { background: "#eef1f4", borderColor: "#e5e8ec" };

  const insuranceHeadlineColor =
    insuranceStatus === "yes"
      ? "var(--green)"
      : insuranceStatus === "no"
        ? "var(--warn)"
        : "var(--navy)";

  const navigateUrl =
    hospital.navigateUrl ||
    `https://www.google.com/maps/dir/?api=1&destination=${hospital.lat},${hospital.lng}&travelmode=driving`;
  const presentPickup = buildPresentPickup(location);
  const pickupOptions = presentPickup ? [presentPickup, ...landmarks] : landmarks;

  async function shareEmergency() {
    const text = buildShareText({
      hospital,
      location,
      landmark: pickup,
      healthCard,
    });
    const contact = healthCard?.contacts?.[0];
    if (navigator.share) {
      try {
        await navigator.share({ title: "Trayam emergency", text });
        return;
      } catch {
        // fall through
      }
    }
    if (contact?.phone) {
      window.location.href = `sms:${contact.phone}?body=${encodeURIComponent(text)}`;
      return;
    }
    try {
      await navigator.clipboard.writeText(text);
      alert("Emergency details copied. Paste them into a message to your contact.");
    } catch {
      navigate("/health-card/share");
    }
  }

  async function applyLocation(next) {
    setLocation(next);
    setSettings((s) => ({ ...s, locationAllowed: true }));
    setLocError("");
  }

  async function allowLocation() {
    setLocBusy(true);
    setLocError("");
    try {
      const position = await readGpsPosition();
      const { latitude, longitude } = position.coords;
      let name = "Current location";
      let address = `${latitude.toFixed(5)}, ${longitude.toFixed(5)}`;
      try {
        const geo = await reverseGeocode(latitude, longitude);
        if (geo?.name) {
          name = geo.name;
          address = geo.address || address;
        }
      } catch {
        // Coordinates alone are enough.
      }
      await applyLocation({
        id: "gps",
        name,
        state: address,
        address,
        lat: latitude,
        lng: longitude,
        source: "device_gps",
      });
    } catch (err) {
      try {
        const approx = await getApproximateLocation();
        if (approx?.lat == null || approx?.lng == null) throw err;
        await applyLocation({
          id: "approx",
          name: approx.name || "Approximate location",
          state: approx.address || "",
          address: approx.address || "",
          lat: approx.lat,
          lng: approx.lng,
          placeId: approx.placeId,
          source: approx.source || "google_geolocation",
          approximate: true,
        });
      } catch {
        setLocError(
          err?.code === 1
            ? "Location is blocked. Allow it in your browser site settings, then try again."
            : "Could not get your location. Try again, or enter your area manually."
        );
      }
    } finally {
      setLocBusy(false);
    }
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/results" />
      <MapPreview
        label={(hospital.area || hospital.city || "AREA").toUpperCase()}
        lat={hospital.lat}
        lng={hospital.lng}
      />

      <div className="row space-between" style={{ alignItems: "flex-start" }}>
        <div>
          <h1 className="h2">{tName(hospital.name)}</h1>
          <p className="muted" style={{ marginTop: 6 }}>
            {hospital.dist != null
              ? `${t("common.km", { n: hospital.dist })} · ${t("common.aboutMin", { n: hospital.eta })}`
              : tName(hospital.area)}
          </p>
        </div>
        {hospital.openNow && <span className="chip green">{t("results.openNow")}</span>}
      </div>

      <div className="stack" style={{ marginTop: 16 }}>
        <a className="btn btn-primary" href={navigateUrl} target="_blank" rel="noreferrer">
          <Navigation size={16} />
          {t("common.navigateNow")}
        </a>
        {hospital.phone ? (
          <a className="btn btn-secondary" href={`tel:${hospital.phone}`}>
            {t("common.callHospital")}
          </a>
        ) : (
          <button type="button" className="btn btn-secondary" disabled>
            {t("common.phoneMissing")}
          </button>
        )}
      </div>

      <div className="card" style={{ marginTop: 16 }}>
        <p className="muted" style={{ margin: 0, fontWeight: 700, fontSize: 13 }}>
          {t("hospital.facilities")}
        </p>
        <div className="tag-row">
          {(hospital.facilities || []).map((f) => (
            <span className="chip" key={f}>
              {tFacility(f)}
            </span>
          ))}
          {(hospital.facilities || []).length === 0 && (
            <p className="muted" style={{ margin: 0, fontSize: 13.5 }}>
              {t("hospital.facilitiesIncomplete")}
            </p>
          )}
        </div>
      </div>

      <div className="card" style={{ marginTop: 12 }}>
        <p className="muted" style={{ margin: 0, fontSize: 13, fontWeight: 700 }}>
          {t("hospital.address")}
        </p>
        <p style={{ margin: "8px 0 0", fontSize: 14.5, lineHeight: 1.4 }}>
          {tName(hospital.address)}
        </p>
      </div>

      <div className="card" style={{ marginTop: 12, ...insuranceCardStyle }}>
        <p className="muted" style={{ margin: 0, fontSize: 13, fontWeight: 700 }}>
          {t("hospital.insurance")}
        </p>
        <p style={{ margin: "8px 0 0", fontWeight: 700, color: insuranceHeadlineColor }}>
          {insuranceHeadline}
        </p>
        {insurerName ? (
          <p className="muted" style={{ margin: "4px 0 0", fontSize: 13.5 }}>
            {t("hospital.yourInsurer", { name: tName(insurerName) })}
          </p>
        ) : (
          <p className="muted" style={{ margin: "4px 0 0", fontSize: 13.5 }}>
            {t("hospital.saveInsurerHint")}
          </p>
        )}
        {networkInsurers.length > 0 ? (
          <>
            <p className="muted" style={{ margin: "10px 0 6px", fontSize: 12.5, fontWeight: 700 }}>
              {t("hospital.knownNetwork", { n: networkInsurers.length })}
            </p>
            <div className="tag-row" style={{ marginTop: 0 }}>
              {networkInsurers.map((i) => (
                <span className="chip" key={i.id}>
                  {tName(i.name)}
                </span>
              ))}
            </div>
          </>
        ) : (
          <p className="muted" style={{ margin: "8px 0 0", fontSize: 12.5, lineHeight: 1.35 }}>
            {t("hospital.noNetworkData")}
          </p>
        )}
      </div>

      <div className="card" style={{ marginTop: 12 }}>
        <p className="muted" style={{ margin: 0, fontWeight: 700, fontSize: 13 }}>
          <MapPinned size={14} style={{ marginRight: 6 }} />
          {t("hospital.pickup")}
        </p>
        <p className="muted" style={{ margin: "6px 0 0", fontSize: 13, lineHeight: 1.35 }}>
          {t("hospital.pickupSub")}
        </p>
        {location?.lat == null || location?.lng == null ? (
          <div className="stack" style={{ marginTop: 12 }}>
            <p className="muted" style={{ margin: 0, fontSize: 13.5 }}>
              {t("hospital.allowLocPickup")}
            </p>
            <button
              type="button"
              className="btn btn-primary"
              onClick={allowLocation}
              disabled={locBusy}
            >
              <LocateFixed size={16} />
              {locBusy ? t("common.gettingLocation") : t("common.allowLocation")}
            </button>
            <Link to="/enter-location" className="btn btn-secondary">
              {t("common.enterArea")}
            </Link>
            {locError && (
              <p className="muted" style={{ margin: 0, fontSize: 13, color: "var(--red)" }}>
                {locError}
              </p>
            )}
          </div>
        ) : (
          <div className="stack" style={{ marginTop: 10 }}>
            {pickupOptions.map((spot) => (
              <button
                key={spot.id}
                type="button"
                className="menu-row"
                onClick={() => setPickup(spot)}
                style={
                  pickup?.id === spot.id
                    ? { boxShadow: "inset 0 0 0 1.5px #b7cedd" }
                    : undefined
                }
              >
                <span className="menu-text">
                  <strong>{spot.nameKey ? t(spot.nameKey) : tName(spot.name)}</strong>
                  <span>{tName(spot.address)}</span>
                </span>
              </button>
            ))}
            {landmarksLoading && (
              <p className="muted" style={{ margin: 0, fontSize: 13 }}>
                {t("common.loading")}
              </p>
            )}
            {!landmarksLoading && landmarks.length === 0 && (
              <p className="muted" style={{ margin: 0, fontSize: 13.5 }}>
                {t("hospital.presentLocation")}
              </p>
            )}
            {pickup?.navigateUrl && !pickup?.isPresentLocation && (
              <a
                className="btn btn-secondary"
                href={pickup.navigateUrl}
                target="_blank"
                rel="noreferrer"
              >
                {t("common.navigate")}
              </a>
            )}
          </div>
        )}
      </div>

      <p className="soft-note" style={{ marginTop: 16, color: "var(--muted)" }}>
        <Info size={14} />
        {t("common.callAhead")}
      </p>

      <div className="stack" style={{ marginTop: 12 }}>
        <button type="button" className="btn btn-soft" onClick={shareEmergency}>
          <Share2 size={16} />
          {t("common.shareLocationHospital")}
        </button>
        <CallBar />
      </div>
    </Screen>
  );
}
