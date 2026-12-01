import { QrCode, Siren } from "lucide-react";
import BrandMark from "../components/BrandMark";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useI18n } from "../i18n/useI18n";

export default function AboutScreen() {
  const { t } = useI18n();
  return (
    <Screen showNav={false}>
      <TopBar backTo="/more" />
      <h1 className="h1">{t("about.title")}</h1>
      <p className="sub">{t("about.sub")}</p>

      <div className="card settings-card" style={{ marginTop: 16 }}>
        <p className="settings-copy" style={{ marginTop: 0 }}>
          {t("about.intro")}
        </p>
      </div>

      <div className="stack" style={{ marginTop: 12 }}>
        <div className="card settings-card">
          <div className="row" style={{ gap: 10, alignItems: "flex-start" }}>
            <span className="menu-icon icon-blue">
              <Siren size={18} />
            </span>
            <div>
              <strong style={{ fontSize: 15 }}>{t("about.matching")}</strong>
              <p className="settings-copy">{t("about.matchingBody")}</p>
            </div>
          </div>
        </div>

        <div className="card settings-card">
          <div className="row" style={{ gap: 10, alignItems: "flex-start" }}>
            <span className="menu-icon icon-mint">
              <QrCode size={18} />
            </span>
            <div>
              <strong style={{ fontSize: 15 }}>{t("about.healthCard")}</strong>
              <p className="settings-copy">{t("about.healthCardBody")}</p>
            </div>
          </div>
        </div>
      </div>

      <div className="center" style={{ marginTop: 24 }}>
        <div style={{ display: "inline-flex" }}>
          <BrandMark size="md" />
        </div>
        <p className="muted" style={{ marginTop: 8, fontSize: 13.5 }}>
          {t("about.footer")}
        </p>
      </div>

      <div style={{ marginTop: 20 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
