import { Building2, HeartHandshake, Phone } from "lucide-react";
import { useNavigate } from "react-router-dom";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function NoInsuranceScreen() {
  const navigate = useNavigate();
  const { setFilters } = useApp();
  const { t } = useI18n();

  function showAll() {
    setFilters((prev) => ({ ...prev, requireInsurance: false }));
    navigate("/results");
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/results" />
      <div
        style={{
          width: 64,
          height: 64,
          borderRadius: 18,
          background: "#e8f2ea",
          display: "grid",
          placeItems: "center",
          color: "#3f6b52",
          marginTop: 8,
        }}
      >
        <HeartHandshake size={28} />
      </div>
      <h1 className="h1" style={{ marginTop: 18 }}>
        {t("noIns.heading")}
      </h1>
      <p className="sub">{t("noIns.sub")}</p>

      <div className="stack" style={{ marginTop: 22 }}>
        <button type="button" className="menu-row" onClick={showAll}>
          <span className="menu-icon icon-blue">
            <Building2 size={20} />
          </span>
          <span className="menu-text">
            <strong>{t("noIns.showAll")}</strong>
            <span>{t("noIns.showAllSub")}</span>
          </span>
        </button>

        <a
          className="menu-row"
          href="tel:108"
          style={{ background: "var(--red-soft)", borderColor: "#f0c9c6" }}
        >
          <span className="menu-icon icon-red">
            <Phone size={20} />
          </span>
          <span className="menu-text">
            <strong style={{ color: "var(--red)" }}>{t("noIns.call108")}</strong>
            <span style={{ color: "#b46a67" }}>{t("noIns.call108Sub")}</span>
          </span>
        </a>
      </div>

      <div style={{ marginTop: 18 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
