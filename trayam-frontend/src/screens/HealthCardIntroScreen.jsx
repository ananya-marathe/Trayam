import { Plus, ShieldCheck } from "lucide-react";
import { Link, Navigate } from "react-router-dom";
import HeroArt from "../components/HeroArt";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function HealthCardIntroScreen() {
  const { healthCard } = useApp();
  const { t } = useI18n();

  if (healthCard?.created) {
    return <Navigate to="/health-card/view" replace />;
  }

  return (
    <Screen>
      <TopBar backTo="/home" />
      <h1 className="h1">{t("card.introHeading")}</h1>
      <HeroArt type="health" badge={<span style={{ fontSize: 11, fontWeight: 700 }}>B+</span>} />
      <p className="sub center">{t("card.introSub")}</p>
      <p
        className="soft-note center"
        style={{ marginTop: 12, width: "100%", justifyContent: "center" }}
      >
        <span className="chip green">
          <ShieldCheck size={14} />
          {t("card.introChip")}
        </span>
      </p>

      <div className="stack" style={{ marginTop: 24 }}>
        <Link to="/create-card/1" className="btn btn-primary">
          <Plus size={18} />
          {t("card.introCreate")}
        </Link>
        <p className="muted center" style={{ fontSize: 13.5 }}>
          {t("card.introOptional")}
        </p>
      </div>
    </Screen>
  );
}
