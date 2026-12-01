import { ArrowRight } from "lucide-react";
import { useNavigate } from "react-router-dom";
import BrandMark from "../components/BrandMark";
import Screen from "../components/Screen";
import { useI18n } from "../i18n/useI18n";

export default function SplashScreen() {
  const navigate = useNavigate();
  const { t } = useI18n();

  return (
    <Screen showNav={false}>
      <div
        style={{
          minHeight: "72vh",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          textAlign: "center",
          paddingTop: 48,
        }}
      >
        <div style={{ width: "100%", display: "flex", justifyContent: "center" }}>
          <BrandMark size="lg" withWordmark />
        </div>
        <h1 className="h2" style={{ marginTop: 22, maxWidth: 280 }}>
          {t("splash.headline")}
        </h1>
        <div style={{ display: "flex", gap: 8, marginTop: 22 }} aria-hidden="true">
          <span style={{ width: 8, height: 8, borderRadius: 99, background: "#5d7f9b" }} />
          <span style={{ width: 8, height: 8, borderRadius: 99, background: "#c9d5df" }} />
          <span style={{ width: 8, height: 8, borderRadius: 99, background: "#c9d5df" }} />
        </div>
        <p className="muted" style={{ marginTop: 28, fontSize: 13.5 }}>
          {t("splash.reassure")}
        </p>
      </div>

      <div className="stack" style={{ marginTop: 8 }}>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate("/create-card/1")}
        >
          <ArrowRight size={18} />
          {t("splash.getStarted")}
        </button>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate("/home")}
        >
          {t("splash.continue")}
        </button>
        <p className="muted center" style={{ fontSize: 13 }}>
          {t("splash.optional")}
        </p>
      </div>
    </Screen>
  );
}
