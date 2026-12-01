import { Download, IdCard, Share2 } from "lucide-react";
import { QRCodeSVG } from "qrcode.react";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

function buildPayload(card, t) {
  const contact = card?.contacts?.[0];
  return [
    t("card.faceTitle"),
    `${t("card.labelName")}: ${card?.name || ""}`,
    `${t("card.labelBlood")}: ${card?.bloodGroup || ""}`,
    `${t("card.labelAllergies")}: ${card?.allergies || t("card.noneKnown")}`,
    `${t("card.labelConditions")}: ${card?.conditions || t("card.none")}`,
    `${t("setup.medicines")}: ${card?.medicines || t("card.none")}`,
    contact
      ? `${t("card.labelContact")}: ${contact.name} (${contact.relation}) ${contact.phone || ""}`
      : `${t("card.labelContact")}: —`,
    t("card.qrChip"),
  ].join("\n");
}

export default function HealthCardShareScreen() {
  const { healthCard } = useApp();
  const { t } = useI18n();
  const payload = buildPayload(healthCard, t);

  async function shareLink() {
    if (navigator.share) {
      try {
        await navigator.share({
          title: t("card.shareTitleText"),
          text: payload,
        });
      } catch {
        /* user cancelled */
      }
    } else {
      await navigator.clipboard?.writeText(payload);
      alert(t("card.copied"));
    }
  }

  function saveHint() {
    alert(t("card.qrDemo"));
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/health-card/view" />
      <h1 className="h1">{t("card.shareHeading")}</h1>
      <p className="sub">{t("card.shareSub")}</p>

      <div className="qr-card" style={{ marginTop: 18 }}>
        <div className="row" style={{ justifyContent: "center", gap: 8 }}>
          <IdCard size={18} color="#243d56" />
          <strong>{healthCard?.name || t("card.introTitle")}</strong>
        </div>
        <div className="qr-wrap">
          <QRCodeSVG value={payload} size={180} fgColor="#243d56" bgColor="#ffffff" />
        </div>
        <span className="chip" style={{ background: "#f1ebe3", color: "#8a7a68" }}>
          {t("card.qrChip")}
        </span>
      </div>

      <div className="stack" style={{ marginTop: 16 }}>
        <button type="button" className="btn btn-primary" onClick={shareLink}>
          <Share2 size={16} />
          {t("card.shareLink")}
        </button>
        <button type="button" className="btn btn-secondary" onClick={saveHint}>
          <Download size={16} />
          {t("card.saveQr")}
        </button>
        <p className="muted center" style={{ fontSize: 13.5 }}>
          {t("card.trustOnly")}
        </p>
      </div>
    </Screen>
  );
}
