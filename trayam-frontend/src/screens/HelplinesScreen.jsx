import { MapPin, Phone } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHelplines } from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

function helplineLabel(line, t) {
  if (line.number === "112") return t("helplines.national");
  if (line.number === "108") return t("helplines.ambulance");
  return line.label;
}

export default function HelplinesScreen() {
  const { location } = useApp();
  const { t, tName } = useI18n();
  const [helplines, setHelplines] = useState([]);

  useEffect(() => {
    getHelplines().then(setHelplines).catch(() => setHelplines([]));
  }, []);

  return (
    <Screen showNav={false}>
      <TopBar backTo="/more" />
      <h1 className="h1">{t("helplines.title")}</h1>
      <p className="sub">{t("helplines.sub")}</p>
      {helplines.some((h) => h.isSampleData) && (
        <p className="demo-note">{t("helplines.sampleNote")}</p>
      )}

      <div className="stack" style={{ marginTop: 18 }}>
        {helplines.map((line) => (
          <a key={line.id} className="card row space-between" href={`tel:${line.number}`}>
            <div>
              <div style={{ fontSize: 28, fontWeight: 700, color: "var(--red)" }}>
                {line.number}
              </div>
              <strong style={{ display: "block", marginTop: 4 }}>
                {helplineLabel(line, t)}
              </strong>
              <span style={{ color: "var(--red)", fontSize: 13.5 }}>
                {t("helplines.tapToCall")}
              </span>
            </div>
            <span className="menu-icon icon-red">
              <Phone size={18} />
            </span>
          </a>
        ))}
      </div>

      <div className="card" style={{ marginTop: 14, background: "var(--blue-soft)", borderColor: "#d7e6f0" }}>
        <div className="row" style={{ gap: 8 }}>
          <Phone size={16} />
          <strong>{t("helplines.localSupport")}</strong>
        </div>
        <p className="muted" style={{ margin: "8px 0 12px", fontSize: 14.5 }}>
          {location
            ? t("helplines.showingFor", { name: tName(location.name) })
            : t("helplines.needLocation")}
        </p>
        <Link to="/enter-location" className="btn btn-secondary">
          <MapPin size={16} />
          {location ? t("helplines.changeLocation") : t("helplines.setLocation")}
        </Link>
      </div>

      <p className="muted center" style={{ marginTop: 12, fontSize: 13.5 }}>
        {t("helplines.varyNote")}
      </p>

      <div className="sticky-footer" style={{ marginTop: 18 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
