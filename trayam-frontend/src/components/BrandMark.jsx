import { useI18n } from "../i18n/useI18n";

/** Mark: ChatGPT corner icon. Full stacked logo only on Get Started. */
const MARK = "/trayam-mark.png";
const LOGO = "/trayam-logo.png";

/**
 * Small image mark for top corners by default.
 * Full logo only when withWordmark (Get Started).
 */
export default function BrandMark({
  size = "sm",
  withWordmark = false,
  stacked = false,
}) {
  const { lang, t } = useI18n();
  const isHi = lang === "hi";
  const showWordmark = withWordmark || stacked;

  // Corner mark sizes — compact but readable in the top bar
  const iconH = size === "lg" ? 96 : size === "md" ? 40 : 36;

  if (showWordmark) {
    if (isHi) {
      return (
        <div className={`brand-mark brand-mark-stacked brand-mark-${size}`}>
          <img
            src={MARK}
            alt=""
            className="brand-logo-mark"
            decoding="async"
            aria-hidden="true"
          />
          <span className="brand-name brand-name-hi">{t("brand")}</span>
        </div>
      );
    }

    return (
      <div className={`brand-mark brand-mark-stacked brand-mark-${size}`}>
        <img
          src={LOGO}
          alt={t("brand")}
          className="brand-logo-full"
          decoding="async"
        />
      </div>
    );
  }

  return (
    <div className={`brand-mark brand-mark-corner brand-mark-${size}`}>
      <img
        src={MARK}
        alt={t("brand")}
        className="brand-mark-icon"
        width={iconH}
        height={iconH}
        decoding="async"
      />
    </div>
  );
}
