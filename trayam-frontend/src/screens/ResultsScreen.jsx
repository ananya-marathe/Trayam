import {
  ArrowUpDown,
  Bike,
  Car,
  Droplets,
  HeartPulse,
  Pill,
  SlidersHorizontal,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getEmergencyTypes, getNearbyPlaces, rankHospitals } from "../api/dataService";
import CallBar from "../components/CallBar";
import HospitalCard from "../components/HospitalCard";
import MapPreview from "../components/MapPreview";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";
import FilterSheet from "./FilterSheet";

export default function ResultsScreen() {
  const navigate = useNavigate();
  const {
    location,
    emergencyId,
    filters,
    healthCard,
    travelMode,
    setTravelMode,
  } = useApp();
  const { t } = useI18n();
  const [rows, setRows] = useState([]);
  const [topCompare, setTopCompare] = useState([]);
  const [helpers, setHelpers] = useState({ pharmacy: [], blood_bank: [] });
  const [emergency, setEmergency] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const [sortAsc, setSortAsc] = useState(true);
  const [sortBy, setSortBy] = useState("priority");
  const [usedRoutes, setUsedRoutes] = useState(false);
  const [loading, setLoading] = useState(false);
  const [travelWindowNote, setTravelWindowNote] = useState("");
  const [priorityMeta, setPriorityMeta] = useState(null);

  useEffect(() => {
    if (!location) {
      navigate("/location");
      return;
    }

    async function load() {
      setLoading(true);
      try {
        const types = await getEmergencyTypes();
        const current = types.find((t) => String(t.id) === String(emergencyId));
        setEmergency(current);

        const unsure =
          String(emergencyId) === "unsure" ||
          String(emergencyId) === "7" ||
          String(current?.title || current?.name || "")
            .toLowerCase()
            .includes("not sure") ||
          filters.requiredFacility == null;

        const ranked = await rankHospitals({
          location,
          emergencyId,
          insurerId: healthCard?.insurerId,
          requireInsurance: filters.requireInsurance,
          require24x7: filters.require24x7,
          // Unsure = no facility gate; show every nearby hospital.
          requiredFacility: unsure
            ? null
            : filters.requiredFacility || current?.requiredFacility || null,
          maxDistanceKm: filters.maxDistanceKm,
          travelMode,
        });

        const matched = ranked.matched || [];
        const others = ranked.others || [];
        const combined = unsure ? [...matched, ...others] : matched;

        if (filters.requireInsurance && combined.length === 0) {
          navigate("/no-insurance");
          return;
        }

        setRows(combined);
        setTopCompare(ranked.topCompare || combined.slice(0, 3));
        setUsedRoutes(Boolean(ranked.googleMaps?.usedGoogleRoutes));
        setTravelWindowNote(ranked.travelWindowNote || "");
        setPriorityMeta(ranked.priority || null);
        setSortBy("priority");

        try {
          const [pharmacy, blood] = await Promise.all([
            getNearbyPlaces({
              lat: location.lat,
              lng: location.lng,
              kind: "pharmacy",
              limit: 4,
            }),
            getNearbyPlaces({
              lat: location.lat,
              lng: location.lng,
              kind: "blood_bank",
              limit: 3,
            }),
          ]);
          setHelpers({ pharmacy, blood_bank: blood });
        } catch {
          setHelpers({ pharmacy: [], blood_bank: [] });
        }
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [location, emergencyId, filters, healthCard, travelMode, navigate]);

  const sorted =
    sortBy === "priority"
      ? rows
      : [...rows].sort((a, b) => {
          const key = sortBy === "eta" ? "eta" : "dist";
          const av = a[key] ?? 9999;
          const bv = b[key] ?? 9999;
          return sortAsc ? av - bv : bv - av;
        });

  return (
    <Screen showNav={false}>
      <TopBar backTo="/location" />
      <h1 className="h1">{t("results.title")}</h1>
      {location?.name && (
        <p className="muted" style={{ marginTop: 6, fontSize: 13.5 }}>
          Near {location.name}
          {location.address && location.address !== location.name
            ? ` · ${location.address}`
            : ""}
          {location.approximate ? " · approximate" : ""}
        </p>
      )}
      {emergency && (
        <div style={{ marginTop: 12 }}>
          <span className="chip">
            <HeartPulse size={14} />
            {emergency.title}
          </span>
        </div>
      )}

      <div className="travel-mode-row" style={{ marginTop: 14 }}>
        <button
          type="button"
          className={`chip ${travelMode === "DRIVE" ? "on" : ""}`}
          onClick={() => setTravelMode("DRIVE")}
        >
          <Car size={14} />
          Drive
        </button>
        <button
          type="button"
          className={`chip ${travelMode === "TWO_WHEELER" ? "on" : ""}`}
          onClick={() => setTravelMode("TWO_WHEELER")}
        >
          <Bike size={14} />
          Two-wheeler
        </button>
      </div>

      <MapPreview
        label={(location?.name || "AREA").split(",")[0].toUpperCase()}
        lat={location?.lat}
        lng={location?.lng}
        markers={topCompare.length ? topCompare : sorted.slice(0, 5)}
      />

      {travelWindowNote && (
        <div className="card" style={{ marginTop: 12, background: "var(--warn-soft)", borderColor: "#efd7b8" }}>
          <strong style={{ color: "var(--warn)" }}>Wider search</strong>
          <p className="muted" style={{ margin: "6px 0 0", fontSize: 13.5 }}>
            {travelWindowNote}
          </p>
        </div>
      )}

      {topCompare.length > 0 && (
        <section style={{ marginBottom: 16, marginTop: 12 }}>
          <p className="muted" style={{ fontSize: 13.5, fontWeight: 700, marginBottom: 8 }}>
            Best options now
          </p>
          <div className="compare-strip">
            {topCompare.map((h, index) => {
              const status =
                h.insuranceStatus || (h.insuranceAccepted ? "yes" : "unknown");
              const chipClass =
                status === "yes" ? "green" : status === "no" ? "red" : "warn";
              const chipLabel =
                status === "yes"
                  ? "Insurance yes"
                  : status === "no"
                    ? "Insurance no"
                    : "Insurance ?";
              return (
                <Link key={h.id || index} to={`/hospital/${h.id}`} className="compare-card">
                  <span className="compare-rank">{index + 1}</span>
                  <strong>{h.name}</strong>
                  <span className="muted">
                    {h.eta != null ? `${h.eta} min` : "—"} ·{" "}
                    {h.dist != null ? `${h.dist} km` : ""}
                  </span>
                  <div className="tag-row" style={{ marginTop: 6 }}>
                    <span className={`chip ${chipClass}`} style={{ fontSize: 11 }}>
                      {chipLabel}
                    </span>
                    {h.hasRequired !== false && (
                      <span className="chip green" style={{ fontSize: 11 }}>
                        Care ready
                      </span>
                    )}
                  </div>
                </Link>
              );
            })}
          </div>
        </section>
      )}

      <div className="row space-between" style={{ marginBottom: 12 }}>
        <button
          type="button"
          className="chip"
          style={{ background: "#eef1f4" }}
          onClick={() => setShowFilters(true)}
        >
          <SlidersHorizontal size={14} />
          Filter
        </button>
        <button
          type="button"
          className="btn-ghost-link"
          style={{ display: "inline-flex", alignItems: "center", gap: 6 }}
          onClick={() => {
            if (sortBy === "priority") {
              setSortBy("eta");
              setSortAsc(true);
            } else if (sortBy === "eta") {
              setSortBy("dist");
              setSortAsc(true);
            } else {
              setSortBy("priority");
              setSortAsc(true);
            }
          }}
        >
          <ArrowUpDown size={14} />
          {sortBy === "priority"
            ? t("results.sortedPriority")
            : sortBy === "eta"
              ? t("results.sortedEta")
              : t("results.sortedDist")}
        </button>
      </div>
      <p className="muted" style={{ marginTop: -4, marginBottom: 12, fontSize: 12.5 }}>
        {t("results.priority")}
        {usedRoutes
          ? ` Live ${travelMode === "TWO_WHEELER" ? "two-wheeler" : "driving"} times when available.`
          : ""}
        {priorityMeta?.sortSource === "claude" ? " Ranked with Claude." : ""}
      </p>

      <div className="stack">
        {loading && <p className="muted">{t("results.updating")}</p>}
        {sorted.map((h) => (
          <HospitalCard key={h.id} hospital={h} />
        ))}
        {!loading && sorted.length === 0 && (
          <div className="card">
            <strong>{t("results.emptyTitle")}</strong>
            <p className="muted" style={{ marginTop: 6 }}>
              {t("results.emptySub")}
            </p>
          </div>
        )}
      </div>

      {(helpers.pharmacy.length > 0 || helpers.blood_bank.length > 0) && (
        <section style={{ marginTop: 22 }}>
          <h2 className="h2" style={{ fontSize: 20 }}>
            Nearby support
          </h2>
          <p className="muted" style={{ marginTop: 4, fontSize: 13.5 }}>
            Pharmacies and blood banks close to you — secondary to hospital care.
          </p>
          <div className="stack" style={{ marginTop: 12 }}>
            {helpers.pharmacy.map((p) => (
              <a
                key={p.id}
                className="card helper-card"
                href={p.navigateUrl || `tel:${p.phone}`}
                target="_blank"
                rel="noreferrer"
              >
                <div className="row space-between">
                  <strong>
                    <Pill size={14} style={{ marginRight: 6 }} />
                    {p.name}
                  </strong>
                  {p.openNow && <span className="chip green">Open</span>}
                </div>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: 13 }}>
                  Pharmacy · {p.address}
                </p>
              </a>
            ))}
            {helpers.blood_bank.map((p) => (
              <a
                key={p.id}
                className="card helper-card"
                href={p.navigateUrl || `tel:${p.phone}`}
                target="_blank"
                rel="noreferrer"
              >
                <div className="row space-between">
                  <strong>
                    <Droplets size={14} style={{ marginRight: 6 }} />
                    {p.name}
                  </strong>
                  {p.openNow && <span className="chip green">Open</span>}
                </div>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: 13 }}>
                  Blood bank · {p.address}
                </p>
              </a>
            ))}
          </div>
        </section>
      )}

      <div className="sticky-footer" style={{ marginTop: 16 }}>
        <CallBar />
      </div>
      <p className="demo-note">
        Emergency ranking balances travel time, distance, required facilities, and
        insurance. Only hospitals with the needed care are prioritised.
      </p>

      {showFilters && <FilterSheet onClose={() => setShowFilters(false)} />}
    </Screen>
  );
}
