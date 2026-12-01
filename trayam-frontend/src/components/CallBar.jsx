import { Phone } from "lucide-react";
import { useI18n } from "../i18n/useI18n";

export default function CallBar({ compact = false, label, sub }) {
  const { t } = useI18n();
  const main = label ?? t("common.call112");
  const detail = sub ?? t("common.call112Sub");

  return (
    <a className={`call-bar${compact ? " compact" : ""}`} href="tel:112">
      <Phone size={18} strokeWidth={2.3} />
      {compact ? (
        <span className="call-copy">
          <strong>{main}</strong>
          <span>{detail}</span>
        </span>
      ) : (
        <span>{main}</span>
      )}
    </a>
  );
}
