import { Shield, Trash2 } from "lucide-react";
import { getDefaultHealthCard } from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function PrivacyScreen() {
  const { setHealthCard } = useApp();
  const { t } = useI18n();

  async function deleteHealthData() {
    const ok = window.confirm(t("privacy.confirmDelete"));
    if (!ok) return;
    try {
      const sample = await getDefaultHealthCard();
      setHealthCard({
        ...sample,
        created: false,
        homeAddress: "",
        homeAddressValidated: false,
        homeLat: null,
        homeLng: null,
      });
    } catch {
      setHealthCard({
        name: "",
        dateOfBirth: "",
        bloodGroup: "B+",
        abha: "",
        allergies: "",
        conditions: "",
        medicines: "",
        surgeries: "",
        contacts: [{ name: "", relation: "Spouse", phone: "" }],
        insurerId: "",
        policyNumber: "",
        coverageAmount: "",
        homeAddress: "",
        created: false,
      });
    }
    localStorage.removeItem("trayam-health-card");
    localStorage.removeItem("trayam-home-address");
    alert(t("privacy.deleted"));
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/more" />
      <h1 className="h1">{t("more.privacyTitle")}</h1>
      <p className="sub">{t("privacy.sub")}</p>

      <div className="card settings-card" style={{ marginTop: 16 }}>
        <div className="row" style={{ gap: 8, alignItems: "center" }}>
          <Shield size={16} />
          <strong style={{ fontSize: 15 }}>{t("privacy.stores")}</strong>
        </div>
        <ul className="settings-list">
          <li>{t("privacy.stores1")}</li>
          <li>{t("privacy.stores2")}</li>
          <li>{t("privacy.stores3")}</li>
        </ul>
      </div>

      <div className="card settings-card" style={{ marginTop: 10 }}>
        <strong style={{ fontSize: 15 }}>{t("privacy.doesNot")}</strong>
        <ul className="settings-list">
          <li>{t("privacy.doesNot1")}</li>
          <li>{t("privacy.doesNot2")}</li>
          <li>{t("privacy.doesNot3")}</li>
        </ul>
      </div>

      <div className="card settings-card" style={{ marginTop: 10 }}>
        <strong style={{ fontSize: 15 }}>{t("privacy.sharing")}</strong>
        <p className="settings-copy">{t("privacy.sharingBody")}</p>
      </div>

      <button
        type="button"
        className="delete-card"
        style={{ marginTop: 14 }}
        onClick={deleteHealthData}
      >
        <Trash2 size={16} />
        {t("privacy.delete")}
      </button>

      <div style={{ marginTop: 20 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
