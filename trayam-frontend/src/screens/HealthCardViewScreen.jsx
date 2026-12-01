import { AlertTriangle, Pencil, QrCode, Share2, ShieldPlus } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { getInsurers } from "../api/dataService";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function HealthCardViewScreen() {
  const { healthCard } = useApp();
  const { t } = useI18n();
  const [insurers, setInsurers] = useState([]);

  useEffect(() => {
    getInsurers({ all: true }).then(setInsurers).catch(() => setInsurers([]));
  }, []);

  if (!healthCard) return null;
  if (!healthCard.created) {
    return <Navigate to="/health-card" replace />;
  }

  const insurer =
    insurers.find((i) => String(i.id) === String(healthCard.insurerId))?.name ||
    t("card.notAdded");
  const contact = healthCard.contacts?.[0];
  const relation = contact?.relation
    ? t(`setup.rel.${contact.relation}`) === `setup.rel.${contact.relation}`
      ? contact.relation
      : t(`setup.rel.${contact.relation}`)
    : "";

  return (
    <Screen>
      <TopBar backTo="/home" />
      <h1 className="h1">{t("card.viewHeading")}</h1>

      <div className="health-card-face" style={{ marginTop: 16 }}>
        <div className="card-top">
          <span>{t("card.faceTitle")}</span>
          <ShieldPlus size={18} />
        </div>
        <div className="name-label">{t("card.labelName")}</div>
        <div className="name-value">{healthCard.name || t("card.yourName")}</div>

        <div className="vital-grid">
          <div className="vital-box">
            <div className="label">{t("card.labelBlood")}</div>
            <div className="value">{healthCard.bloodGroup || "—"}</div>
          </div>
          <div className="vital-box allergy">
            <div className="label" style={{ display: "flex", gap: 6, alignItems: "center" }}>
              <AlertTriangle size={14} />
              {t("card.labelAllergies")}
            </div>
            <div className="value">{healthCard.allergies || t("card.noneKnown")}</div>
          </div>
        </div>

        <div className="detail-line">
          <span>{t("card.labelConditions")}</span>
          {healthCard.conditions || t("card.none")}
        </div>
        <div className="detail-line">
          <span>{t("card.labelContact")}</span>
          {contact
            ? `${contact.name} • ${relation || contact.relation}`
            : t("card.notAdded")}
        </div>
        <div className="detail-line">
          <span>{t("card.labelInsurer")}</span>
          {insurer}
        </div>
      </div>

      <div className="stack" style={{ marginTop: 14 }}>
        <Link to="/health-card/setup/1" className="btn btn-secondary">
          <Pencil size={16} />
          {t("card.edit")}
        </Link>
        <div className="grid-2">
          <Link to="/health-card/share" className="btn btn-primary">
            <QrCode size={16} />
            {t("card.showQr")}
          </Link>
          <Link to="/health-card/share" className="btn btn-secondary">
            <Share2 size={16} />
            {t("card.shareCard")}
          </Link>
        </div>
        <p className="soft-note center" style={{ width: "100%", justifyContent: "center" }}>
          {t("card.trustOnly")}
        </p>
      </div>
    </Screen>
  );
}
