import {
  Ambulance,
  Baby,
  Brain,
  CircleHelp,
  Flame,
  HeartPulse,
  Stethoscope,
} from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getEmergencyTypes } from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

const iconMap = {
  heart: HeartPulse,
  brain: Brain,
  ambulance: Ambulance,
  flame: Flame,
  baby: Baby,
  stethoscope: Stethoscope,
  help: CircleHelp,
};

function isUnsureType(type) {
  if (!type) return false;
  const id = String(type.id || "").toLowerCase();
  const title = String(type.title || type.name || "").toLowerCase();
  return id === "unsure" || id === "7" || title.includes("not sure");
}

export default function EmergencyScreen() {
  const navigate = useNavigate();
  const { setEmergencyId, setFilters } = useApp();
  const { t, tEmergency } = useI18n();
  const [types, setTypes] = useState([]);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    getEmergencyTypes()
      .then((items) => {
        setTypes(items || []);
        setLoadError("");
      })
      .catch((err) => {
        setLoadError(err.message || t("emergency.loadError"));
        setTypes([]);
      });
  }, []);

  function choose(type, { unsure = false } = {}) {
    const pickUnsure = unsure || isUnsureType(type);
    setEmergencyId(type?.id ?? (pickUnsure ? "unsure" : null));
    setFilters((prev) => ({
      ...prev,
      // "I'm not sure" must not hide hospitals behind a facility filter.
      requiredFacility: pickUnsure ? null : type?.requiredFacility || null,
    }));
    navigate("/location");
  }

  const optionTypes = types.filter((t) => !isUnsureType(t));
  const unsureType =
    types.find((t) => isUnsureType(t)) || {
      id: "unsure",
      title: t("emergency.unsure"),
      requiredFacility: null,
    };

  return (
    <Screen showNav={false}>
      <TopBar backTo="/home" />
      <h1 className="h1">{t("emergency.title")}</h1>
      <p className="sub">{t("emergency.sub")}</p>

      <div className="grid-2" style={{ marginTop: 18 }}>
        {optionTypes.map((type) => {
            const Icon = iconMap[type.icon] || CircleHelp;
            return (
              <button
                key={type.id}
                type="button"
                className="card"
                style={{ textAlign: "left", minHeight: 118 }}
                onClick={() => choose(type)}
              >
                <Icon size={22} color="#243d56" strokeWidth={1.9} />
                <strong
                  style={{
                    display: "block",
                    marginTop: 14,
                    fontSize: 15,
                    lineHeight: 1.3,
                    color: "var(--navy)",
                  }}
                >
                  {tEmergency(type.title)}
                </strong>
              </button>
            );
          })}
      </div>

      {optionTypes.length === 0 && (
        <p className="muted" style={{ marginTop: 12, fontSize: 14 }}>
          {loadError ? t("emergency.loadFallback") : t("emergency.loading")}
        </p>
      )}

      <button
        type="button"
        className="btn"
        style={{
          marginTop: 14,
          background: "#e7f2ea",
          color: "var(--navy)",
          justifyContent: "flex-start",
          paddingLeft: 16,
        }}
        onClick={() => choose(unsureType, { unsure: true })}
      >
        <CircleHelp size={18} />
        {t("emergency.unsure")}
      </button>

      <div className="sticky-footer" style={{ marginTop: 18 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
