import { ChevronLeft } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useI18n } from "../i18n/useI18n";

export default function BackButton({ to, label }) {
  const navigate = useNavigate();
  const { t } = useI18n();

  return (
    <button
      type="button"
      className="back-btn"
      onClick={() => (to ? navigate(to) : navigate(-1))}
    >
      <ChevronLeft size={18} strokeWidth={2.4} />
      {label ?? t("common.back")}
    </button>
  );
}
