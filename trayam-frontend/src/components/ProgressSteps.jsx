import { useI18n } from "../i18n/useI18n";

export default function ProgressSteps({ step, total = 4 }) {
  const { t } = useI18n();
  return (
    <div className="progress-wrap">
      <div className="progress-meta">
        <span className="step">{t("progress.stepOf", { step, total })}</span>
        <span className="optional">{t("progress.optional")}</span>
      </div>
      <div className="progress-bar" aria-hidden="true">
        {Array.from({ length: total }).map((_, i) => (
          <span key={i} className={i < step ? "on" : ""} />
        ))}
      </div>
    </div>
  );
}
