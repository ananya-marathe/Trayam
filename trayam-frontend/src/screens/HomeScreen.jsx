import {
  ArrowUpRight,
  BriefcaseMedical,
  Building2,
  ChevronRight,
  IdCard,
  Phone,
} from "lucide-react";
import { Link } from "react-router-dom";
import AppHeader from "../components/AppHeader";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import { useI18n } from "../i18n/useI18n";

export default function HomeScreen() {
  const { t } = useI18n();

  return (
    <Screen>
      <AppHeader showLang />

      <h1 className="h1">{t("home.help")}</h1>
      <p className="sub">{t("home.care")}</p>

      <Link
        to="/emergency"
        className="card"
        style={{
          display: "block",
          marginTop: 22,
          background: "var(--navy)",
          color: "#fff",
          border: "none",
          padding: 18,
          borderRadius: 24,
        }}
      >
        <div className="row space-between">
          <span
            style={{
              width: 42,
              height: 42,
              borderRadius: 14,
              background: "rgba(255,255,255,0.12)",
              display: "grid",
              placeItems: "center",
            }}
          >
            <Building2 size={20} />
          </span>
          <ArrowUpRight size={20} />
        </div>
        <strong style={{ display: "block", marginTop: 18, fontSize: 20 }}>
          {t("home.findCare")}
        </strong>
        <span style={{ display: "block", marginTop: 6, opacity: 0.85, fontSize: 14.5 }}>
          {t("home.findCareSub")}
        </span>
      </Link>

      <div style={{ marginTop: 12 }}>
        <CallBar compact />
      </div>

      <div className="stack" style={{ marginTop: 12 }}>
        <Link to="/health-card" className="menu-row">
          <span className="menu-icon icon-blue">
            <IdCard size={20} />
          </span>
          <span className="menu-text">
            <strong>{t("home.healthCard")}</strong>
          </span>
          <ChevronRight size={18} color="#9aa6b2" />
        </Link>

        <Link to="/first-aid" className="menu-row">
          <span className="menu-icon icon-green">
            <BriefcaseMedical size={20} />
          </span>
          <span className="menu-text">
            <strong>{t("home.firstAid")}</strong>
          </span>
          <ChevronRight size={18} color="#9aa6b2" />
        </Link>

        <Link to="/helplines" className="menu-row">
          <span className="menu-icon icon-blue">
            <Phone size={20} />
          </span>
          <span className="menu-text">
            <strong>{t("home.helplines")}</strong>
          </span>
          <ChevronRight size={18} color="#9aa6b2" />
        </Link>
      </div>
    </Screen>
  );
}
