import { Check } from "lucide-react";
import { useEffect, useState } from "react";
import { getEmergencyTypes } from "../api/dataService";
import CallBar from "../components/CallBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function FilterSheet({ onClose }) {
  const { filters, setFilters } = useApp();
  const { t, tFacility } = useI18n();
  const [draft, setDraft] = useState(filters);
  const [facilities, setFacilities] = useState([]);

  const distanceOptions = [
    { label: t("filter.within5"), value: 5 },
    { label: t("filter.within10"), value: 10 },
    { label: t("filter.anyDistance"), value: null },
  ];

  useEffect(() => {
    getEmergencyTypes()
      .then((types) => {
        setFacilities(
          Array.from(new Set(types.map((e) => e.requiredFacility).filter(Boolean)))
        );
      })
      .catch(() => setFacilities([]));
  }, []);

  function apply() {
    setFilters(draft);
    onClose();
  }

  function clear() {
    const reset = {
      maxDistanceKm: null,
      require24x7: false,
      requiredFacility: null,
      requireInsurance: false,
    };
    setDraft(reset);
    setFilters(reset);
    onClose();
  }

  return (
    <div className="sheet-overlay" onClick={onClose}>
      <div className="sheet" onClick={(e) => e.stopPropagation()}>
        <div className="sheet-head">
          <h2 className="h2">{t("filter.heading")}</h2>
          <button type="button" onClick={onClose}>
            {t("filter.close")}
          </button>
        </div>
        <p className="muted" style={{ marginTop: 0, fontSize: 14 }}>
          {t("filter.sub")}
        </p>

        <p style={{ marginTop: 18, fontWeight: 700 }}>{t("filter.distanceLabel")}</p>
        <div className="segmented" style={{ marginTop: 8 }}>
          {distanceOptions.map((opt) => (
            <button
              key={String(opt.value)}
              type="button"
              className={draft.maxDistanceKm === opt.value ? "on" : ""}
              onClick={() => setDraft((d) => ({ ...d, maxDistanceKm: opt.value }))}
            >
              {opt.label}
            </button>
          ))}
        </div>

        <div className="toggle-row">
          <strong>{t("filter.require24Full")}</strong>
          <button
            type="button"
            className={`check-box${draft.require24x7 ? " on" : ""}`}
            onClick={() =>
              setDraft((d) => ({ ...d, require24x7: !d.require24x7 }))
            }
            aria-pressed={draft.require24x7}
          >
            {draft.require24x7 && <Check size={14} strokeWidth={3} />}
          </button>
        </div>

        <div className="field">
          <label htmlFor="facility">{t("filter.facility")}</label>
          <select
            id="facility"
            value={draft.requiredFacility || ""}
            onChange={(e) =>
              setDraft((d) => ({
                ...d,
                requiredFacility: e.target.value || null,
              }))
            }
          >
            <option value="">{t("filter.any")}</option>
            {facilities.map((f) => (
              <option key={f} value={f}>
                {tFacility(f)}
              </option>
            ))}
          </select>
        </div>

        <div className="toggle-row">
          <div>
            <strong>{t("filter.insurance")}</strong>
            <p className="muted" style={{ margin: "4px 0 0", fontSize: 13.5 }}>
              {t("filter.useSavedIns")}
            </p>
          </div>
          <button
            type="button"
            className={`check-box${draft.requireInsurance ? " on" : ""}`}
            onClick={() =>
              setDraft((d) => ({ ...d, requireInsurance: !d.requireInsurance }))
            }
            aria-pressed={draft.requireInsurance}
          >
            {draft.requireInsurance && <Check size={14} strokeWidth={3} />}
          </button>
        </div>

        <div className="stack" style={{ marginTop: 10 }}>
          <button type="button" className="btn btn-primary" onClick={apply}>
            {t("filter.apply")}
          </button>
          <button type="button" className="btn-ghost-link" onClick={clear}>
            {t("filter.clearFull")}
          </button>
          <CallBar />
        </div>
      </div>
    </div>
  );
}
