import BrandMark from "./BrandMark";
import BackButton from "./BackButton";
import { useI18n } from "../i18n/useI18n";

/**
 * Sticky navy header with popped logo.
 * Home: logo + language. Inner screens: back + logo.
 */
export default function AppHeader({
  showBack = false,
  backTo,
  showLang = false,
}) {
  const { toggleLang, lang } = useI18n();

  return (
    <header className="app-header">
      <div className="app-header-inner">
        <div className="app-header-left">
          {showBack ? (
            <BackButton to={backTo} />
          ) : (
            <div className="app-header-logo-pop">
              <BrandMark size="md" />
            </div>
          )}
        </div>

        <div className="app-header-right">
          {showLang ? (
            <button
              type="button"
              className="lang-pill lang-pill-on-navy"
              onClick={toggleLang}
            >
              {lang === "en" ? "EN | हिंदी" : "हिंदी | EN"}
            </button>
          ) : null}
          {showBack ? (
            <div className="app-header-logo-pop app-header-logo-pop-sm">
              <BrandMark size="sm" />
            </div>
          ) : null}
        </div>
      </div>
    </header>
  );
}
