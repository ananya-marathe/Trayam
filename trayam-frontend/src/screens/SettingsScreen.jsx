import { Check, LocateFixed } from "lucide-react";
import { useEffect, useState } from "react";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

async function queryPermission() {
  try {
    if (!navigator.permissions?.query) return "unknown";
    const status = await navigator.permissions.query({ name: "geolocation" });
    return status.state;
  } catch {
    return "unknown";
  }
}

export default function SettingsScreen() {
  const { settings, setSettings } = useApp();
  const { lang, setLang, t } = useI18n();
  const [permission, setPermission] = useState("unknown");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  function permissionLabel(state, allowed) {
    if (state === "granted" || allowed) return t("settings.allowed");
    if (state === "denied") return t("settings.denied");
    if (state === "prompt") return t("settings.prompt");
    return t("settings.unsupported");
  }

  useEffect(() => {
    queryPermission().then(setPermission);
  }, []);

  async function requestLocation() {
    setBusy(true);
    setMessage("");
    try {
      if (!navigator.geolocation) {
        throw new Error("This browser does not support location.");
      }
      await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(resolve, reject, {
          enableHighAccuracy: true,
          timeout: 12000,
          maximumAge: 60000,
        });
      });
      const next = await queryPermission();
      setPermission(next);
      setSettings((s) => ({ ...s, locationAllowed: true }));
      setMessage("Location access allowed for Trayam.");
    } catch (err) {
      const next = await queryPermission();
      setPermission(next);
      setSettings((s) => ({ ...s, locationAllowed: false }));
      if (err?.code === 1 || next === "denied") {
        setMessage(
          "Location is blocked. In your browser site settings, set Location to Allow for this site, then try again."
        );
      } else {
        setMessage(
          "Could not get location yet. Try again in Chrome or Safari, or enter your area when searching for care."
        );
      }
    } finally {
      setBusy(false);
    }
  }

  const status = permissionLabel(permission, settings.locationAllowed);

  return (
    <Screen showNav={false}>
      <TopBar backTo="/more" />
      <h1 className="h1">{t("settings.title")}</h1>
      <p className="sub">{t("settings.sub")}</p>

      <section className="settings-section">
        <h2 className="settings-heading">{t("settings.language")}</h2>
        <div className="card settings-card">
          <p className="settings-copy">{t("settings.languageCopy")}</p>
          <div className="segmented" style={{ marginTop: 12 }}>
            <button
              type="button"
              className={lang === "en" ? "on" : ""}
              style={lang === "en" ? { background: "var(--navy)", color: "#fff" } : undefined}
              onClick={() => setLang("en")}
            >
              {lang === "en" && <Check size={14} />} {t("settings.english")}
            </button>
            <button
              type="button"
              className={lang === "hi" ? "on" : ""}
              style={lang === "hi" ? { background: "var(--navy)", color: "#fff" } : undefined}
              onClick={() => setLang("hi")}
            >
              {lang === "hi" && <Check size={14} />} {t("settings.hindi")}
            </button>
          </div>
        </div>
      </section>

      <section className="settings-section">
        <h2 className="settings-heading">{t("settings.location")}</h2>
        <div className="card settings-card">
          <div className="row space-between" style={{ alignItems: "center", gap: 10 }}>
            <strong style={{ fontSize: 15 }}>{t("settings.locationPermission")}</strong>
            <span className={`chip ${status === t("settings.allowed") ? "green" : ""}`}>{status}</span>
          </div>
          <p className="settings-copy">{t("settings.locationCopy")}</p>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ marginTop: 12, width: "100%" }}
            onClick={requestLocation}
            disabled={busy}
          >
            <LocateFixed size={16} />
            {busy
              ? t("common.gettingLocation")
              : status === t("settings.allowed")
                ? t("settings.askLocation")
                : t("settings.askLocation")}
          </button>
          {message && (
            <p className="muted" style={{ margin: "10px 0 0", fontSize: 13, lineHeight: 1.4 }}>
              {message}
            </p>
          )}
        </div>
      </section>

      <section className="settings-section">
        <h2 className="settings-heading">{t("settings.a11y")}</h2>
        <div className="card settings-card">
          <strong className="settings-title">{t("settings.textSize")}</strong>
          <p className="settings-copy">{t("settings.textSizeCopy")}</p>
          <div className="size-options" style={{ marginTop: 12 }}>
            {[
              { id: "small", label: t("settings.sizeSmall"), sampleClass: "size-sample-sm" },
              { id: "default", label: t("settings.sizeDefault"), sampleClass: "size-sample-md" },
              { id: "large", label: t("settings.sizeLarge"), sampleClass: "size-sample-lg" },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={settings.textSize === opt.id ? "on" : ""}
                onClick={() => setSettings((s) => ({ ...s, textSize: opt.id }))}
              >
                <span className={`size-sample ${opt.sampleClass}`}>Aa</span>
                <span className="size-label">{opt.label}</span>
              </button>
            ))}
          </div>
          <p className="text-size-preview">{t("settings.preview")}</p>
        </div>

        <div className="card settings-card high-contrast-row" style={{ marginTop: 10 }}>
          <div className="high-contrast-copy">
            <strong className="settings-title">{t("settings.highContrast")}</strong>
            <p className="settings-copy">{t("settings.highContrastCopy")}</p>
          </div>
          <button
            type="button"
            className={`switch${settings.highContrast ? " on" : ""}`}
            onClick={() =>
              setSettings((s) => ({ ...s, highContrast: !s.highContrast }))
            }
            aria-pressed={settings.highContrast}
            aria-label={t("settings.highContrast")}
          >
            <span />
          </button>
        </div>
      </section>

      <div style={{ marginTop: 20 }}>
        <CallBar />
      </div>
    </Screen>
  );
}
