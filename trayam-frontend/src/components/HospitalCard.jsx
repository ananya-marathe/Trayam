import {
  Clock3,
  MapPin,
  Navigation,
  ShieldAlert,
  ShieldCheck,
  ShieldQuestion,
  Stethoscope,
} from "lucide-react";
import { Link } from "react-router-dom";
import { useI18n } from "../i18n/useI18n";

function insuranceChip(status, networkCount, t) {
  if (status === "yes") {
    return {
      className: "chip green",
      icon: ShieldCheck,
      label: t("results.insuranceYes"),
    };
  }
  if (status === "no") {
    return {
      className: "chip red",
      icon: ShieldAlert,
      label:
        networkCount > 0
          ? t("results.insuranceNo", { n: networkCount })
          : t("results.insuranceNoPlain"),
    };
  }
  return {
    className: "chip warn",
    icon: ShieldQuestion,
    label:
      networkCount > 0
        ? t("results.insuranceNetwork", { n: networkCount })
        : t("results.insuranceUnknown"),
  };
}

export default function HospitalCard({ hospital }) {
  const { t, tName, tFacility } = useI18n();
  const networkCount = (hospital.insurers || []).length;
  const status =
    hospital.insuranceStatus || (hospital.insuranceAccepted ? "yes" : "unknown");
  const insurance = insuranceChip(status, networkCount, t);
  const InsuranceIcon = insurance.icon;
  const requiredLabel = tFacility(hospital.requiredFacility || t("results.emergencyCare"));
  const matchedCare = (hospital.matchedEmergencyFacilities || [])
    .slice(0, 2)
    .map((f) => tFacility(f));
  const careLabel =
    hospital.hasRequired === false
      ? t("results.missing", { label: requiredLabel })
      : matchedCare.length
        ? t("results.has", { label: matchedCare.join(", ") })
        : t("results.has", { label: requiredLabel });

  return (
    <article className={`card hospital-card${hospital.bestMatch ? " best-match" : ""}`}>
      {hospital.bestMatch && (
        <span className="best-match-badge">{t("results.bestMatch")}</span>
      )}
      <h3>{tName(hospital.name)}</h3>

      <div className="priority-stats" aria-label={`${t("results.travelTime")}, ${t("results.distance")}`}>
        <div className="priority-stat">
          <Clock3 size={16} />
          <div>
            <strong>
              {hospital.eta != null ? t("common.min", { n: hospital.eta }) : "—"}
            </strong>
            <span>{t("results.travelTime")}</span>
          </div>
        </div>
        <div className="priority-stat">
          <MapPin size={16} />
          <div>
            <strong>
              {hospital.dist != null ? t("common.km", { n: hospital.dist }) : "—"}
            </strong>
            <span>{t("results.distance")}</span>
          </div>
        </div>
      </div>

      <div className="tag-row priority-tags">
        <span className={`chip ${hospital.hasRequired === false ? "red" : "green"}`}>
          <Stethoscope size={14} />
          {careLabel}
        </span>
        <span className={insurance.className}>
          <InsuranceIcon size={14} />
          {insurance.label}
        </span>
        {hospital.openNow && <span className="chip green">{t("results.openNow")}</span>}
      </div>

      <div className="tag-row">
        {(hospital.facilities || []).slice(0, 3).map((f) => (
          <span className="chip" key={f}>
            {tFacility(f)}
          </span>
        ))}
      </div>

      <div className="row" style={{ gap: 8, marginTop: 14 }}>
        {hospital.navigateUrl && (
          <a
            className="btn btn-primary"
            style={{ flex: 1 }}
            href={hospital.navigateUrl}
            target="_blank"
            rel="noreferrer"
          >
            <Navigation size={16} />
            {t("common.navigate")}
          </a>
        )}
        <Link
          className="btn btn-secondary"
          style={{ flex: 1 }}
          to={`/hospital/${hospital.id}`}
        >
          {t("common.viewDetails")}
        </Link>
      </div>
    </article>
  );
}
