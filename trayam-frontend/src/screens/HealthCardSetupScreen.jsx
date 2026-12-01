import { ArrowRight, Check, HeartHandshake, Phone, Plus } from "lucide-react";
import { useEffect, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { getInsurers } from "../api/dataService";
import ProgressSteps from "../components/ProgressSteps";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";
import {
  validateBasicDetails,
  validateEmergencyContacts,
} from "../utils/validation";

function FieldError({ message, t }) {
  if (!message) return null;
  const text = t ? t(message) : message;
  return (
    <p className="field-error" role="alert">
      {text === message && message.startsWith("validation.") ? message : text}
    </p>
  );
}

export default function HealthCardSetupScreen() {
  const { step } = useParams();
  const current = Number(step) || 1;
  const navigate = useNavigate();
  const location = useLocation();
  const { healthCard, setHealthCard, persistHealthCard } = useApp();
  const { t } = useI18n();
  const [insurers, setInsurers] = useState([]);
  const [insurerQuery, setInsurerQuery] = useState("");
  const [insurerOpen, setInsurerOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState({});

  const isSignUp = location.pathname.startsWith("/create-card");
  const basePath = isSignUp ? "/create-card" : "/health-card/setup";

  useEffect(() => {
    setErrors({});
  }, [current]);

  useEffect(() => {
    Promise.all([getInsurers(), getInsurers({ all: true })])
      .then(([linked, all]) => {
        setInsurers(linked || []);
        const selected = (all || []).find(
          (i) => String(i.id) === String(healthCard?.insurerId || "")
        );
        if (selected) setInsurerQuery(selected.name);
      })
      .catch(() => setInsurers([]));
  }, [healthCard?.insurerId]);

  if (!healthCard) {
    return (
      <Screen showNav={false}>
        <p className="muted">Loading…</p>
      </Screen>
    );
  }

  function validateStep(stepNum = current) {
    if (stepNum === 1) return validateBasicDetails(healthCard);
    if (stepNum === 3) return validateEmergencyContacts(healthCard.contacts);
    return {};
  }

  async function finish({ skipValidation = false } = {}) {
    if (!skipValidation) {
      const basic = validateBasicDetails(healthCard);
      const contacts = validateEmergencyContacts(healthCard.contacts);
      const all = { ...basic, ...contacts };
      if (Object.keys(all).length) {
        setErrors(all);
        if (Object.keys(basic).length) {
          navigate(`${basePath}/1`);
        } else if (Object.keys(contacts).length) {
          navigate(`${basePath}/3`);
        }
        return;
      }
    }

    setSaving(true);
    try {
      await persistHealthCard({ ...healthCard, created: true });
      navigate(isSignUp ? "/home" : "/health-card/view");
    } catch (err) {
      alert(err.message || t("setup.saveError"));
    } finally {
      setSaving(false);
    }
  }

  function next() {
    const stepErrors = validateStep(current);
    if (Object.keys(stepErrors).length) {
      setErrors(stepErrors);
      return;
    }
    setErrors({});
    if (current >= 4) {
      finish();
      return;
    }
    navigate(`${basePath}/${current + 1}`);
  }

  function patch(fields) {
    setHealthCard((prev) => ({ ...prev, ...fields }));
    setErrors((prev) => {
      const nextErrors = { ...prev };
      Object.keys(fields).forEach((key) => {
        delete nextErrors[key];
      });
      return nextErrors;
    });
  }

  function patchContact(index, fields) {
    const contacts = [...(healthCard.contacts || [{}])];
    contacts[index] = { ...(contacts[index] || {}), ...fields };
    setHealthCard((prev) => ({ ...prev, contacts }));
    setErrors((prev) => {
      const nextErrors = { ...prev };
      delete nextErrors.contacts;
      if ("name" in fields) delete nextErrors[`contactName-${index}`];
      if ("phone" in fields) delete nextErrors[`contactPhone-${index}`];
      return nextErrors;
    });
  }

  function addContact() {
    setHealthCard((prev) => ({
      ...prev,
      contacts: [
        ...(prev.contacts || []),
        { name: "", relation: "Friend", phone: "" },
      ],
    }));
  }

  const backTo =
    current === 1
      ? isSignUp
        ? "/"
        : "/health-card"
      : `${basePath}/${current - 1}`;

  const insurerMatches = insurers.filter((i) => {
    const q = insurerQuery.trim().toLowerCase();
    if (!q) return true;
    return String(i.name || "").toLowerCase().includes(q);
  });

  const hasBannerError = Boolean(errors.contacts);

  return (
    <Screen showNav={false}>
      <TopBar backTo={backTo} />
      <ProgressSteps step={current} />

      {current === 1 && (
        <>
          <h1 className="h2">{t("setup.basicTitle")}</h1>
          <p className="sub">{t("setup.basicSub")}</p>
          <div style={{ marginTop: 18 }}>
            <div className="field">
              <label htmlFor="name">{t("setup.name")}</label>
              <input
                id="name"
                className={errors.name ? "field-invalid" : undefined}
                aria-invalid={Boolean(errors.name)}
                value={healthCard.name || ""}
                onChange={(e) => patch({ name: e.target.value })}
                placeholder={t("setup.namePh")}
                autoComplete="name"
              />
              <FieldError t={t} message={errors.name} />
            </div>
            <div className="field">
              <label htmlFor="dob">{t("setup.dob")}</label>
              <input
                id="dob"
                type="date"
                className={errors.dateOfBirth ? "field-invalid" : undefined}
                aria-invalid={Boolean(errors.dateOfBirth)}
                value={healthCard.dateOfBirth || ""}
                onChange={(e) => patch({ dateOfBirth: e.target.value })}
                max={new Date().toISOString().slice(0, 10)}
              />
              <FieldError t={t} message={errors.dateOfBirth} />
            </div>
            <div className="field">
              <label htmlFor="blood">{t("setup.blood")}</label>
              <select
                id="blood"
                className={errors.bloodGroup ? "field-invalid" : undefined}
                aria-invalid={Boolean(errors.bloodGroup)}
                value={healthCard.bloodGroup || "B+"}
                onChange={(e) => patch({ bloodGroup: e.target.value })}
              >
                {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>
              <FieldError t={t} message={errors.bloodGroup} />
            </div>
            <div className="field">
              <label htmlFor="abha">{t("setup.abha")}</label>
              <input
                id="abha"
                className={errors.abha ? "field-invalid" : undefined}
                aria-invalid={Boolean(errors.abha)}
                inputMode="numeric"
                placeholder={t("setup.abhaPh")}
                value={healthCard.abha || ""}
                onChange={(e) => patch({ abha: e.target.value })}
              />
              <FieldError t={t} message={errors.abha} />
            </div>
            <div className="field">
              <label htmlFor="homeAddress">{t("setup.address")}</label>
              <input
                id="homeAddress"
                className={errors.homeAddress ? "field-invalid" : undefined}
                aria-invalid={Boolean(errors.homeAddress)}
                placeholder={t("setup.addressPh")}
                value={healthCard.homeAddress || ""}
                onChange={(e) => patch({ homeAddress: e.target.value })}
                autoComplete="street-address"
              />
              <FieldError t={t} message={errors.homeAddress} />
            </div>
          </div>
        </>
      )}

      {current === 2 && (
        <>
          <h1 className="h2">{t("setup.medicalTitle")}</h1>
          <p className="sub">{t("setup.medicalSub")}</p>
          <div style={{ marginTop: 18 }}>
            <div className="field">
              <label htmlFor="allergies">{t("setup.allergies")}</label>
              <input
                id="allergies"
                value={healthCard.allergies || ""}
                onChange={(e) => patch({ allergies: e.target.value })}
                placeholder={t("setup.allergiesPh")}
              />
            </div>
            <div className="field">
              <label htmlFor="conditions">{t("setup.conditions")}</label>
              <input
                id="conditions"
                value={healthCard.conditions || ""}
                onChange={(e) => patch({ conditions: e.target.value })}
                placeholder={t("setup.conditionsPh")}
              />
            </div>
            <div className="field">
              <label htmlFor="meds">{t("setup.medicines")}</label>
              <input
                id="meds"
                value={healthCard.medicines || ""}
                onChange={(e) => patch({ medicines: e.target.value })}
                placeholder={t("setup.medicinesPh")}
              />
            </div>
            <div className="field">
              <label htmlFor="surgeries">{t("setup.surgeries")}</label>
              <input
                id="surgeries"
                value={healthCard.surgeries || ""}
                onChange={(e) => patch({ surgeries: e.target.value })}
                placeholder={t("setup.surgeriesPh")}
              />
            </div>
          </div>
        </>
      )}

      {current === 3 && (
        <>
          <h1 className="h2">{t("setup.contactsTitle")}</h1>
          <p className="sub">{t("setup.contactsSub")}</p>
          {hasBannerError && (
            <p className="form-error-banner" role="alert">
              {t(errors.contacts)}
            </p>
          )}
          <div style={{ marginTop: 18 }}>
            {(healthCard.contacts?.length ? healthCard.contacts : [{}]).map(
              (contact, index) => (
                <div key={index} style={{ marginBottom: index > 0 ? 8 : 0 }}>
                  {index > 0 && (
                    <p className="muted" style={{ fontWeight: 700, fontSize: 13.5 }}>
                      {t("setup.contactN", { n: index + 1 })}
                    </p>
                  )}
                  <div className="field">
                    <label htmlFor={`cname-${index}`}>{t("setup.contactName")}</label>
                    <input
                      id={`cname-${index}`}
                      className={
                        errors[`contactName-${index}`] ? "field-invalid" : undefined
                      }
                      aria-invalid={Boolean(errors[`contactName-${index}`])}
                      value={contact.name || ""}
                      onChange={(e) => patchContact(index, { name: e.target.value })}
                      placeholder={t("setup.contactNamePh")}
                      autoComplete="name"
                    />
                    <FieldError t={t} message={errors[`contactName-${index}`]} />
                  </div>
                  <div className="field">
                    <label htmlFor={`relation-${index}`}>{t("setup.relation")}</label>
                    <select
                      id={`relation-${index}`}
                      value={contact.relation || "Spouse"}
                      onChange={(e) =>
                        patchContact(index, { relation: e.target.value })
                      }
                    >
                      {["Spouse", "Parent", "Child", "Sibling", "Friend", "Other"].map(
                        (r) => (
                          <option key={r} value={r}>
                            {t(`setup.rel.${r}`)}
                          </option>
                        )
                      )}
                    </select>
                  </div>
                  <div className="field">
                    <label htmlFor={`cphone-${index}`}>{t("setup.mobile")}</label>
                    <div className="input-with-icon">
                      <input
                        id={`cphone-${index}`}
                        className={
                          errors[`contactPhone-${index}`] ? "field-invalid" : undefined
                        }
                        aria-invalid={Boolean(errors[`contactPhone-${index}`])}
                        type="tel"
                        inputMode="tel"
                        autoComplete="tel"
                        value={contact.phone || ""}
                        onChange={(e) =>
                          patchContact(index, { phone: e.target.value })
                        }
                        placeholder={t("setup.mobilePh")}
                      />
                      <Phone className="end-icon" size={16} />
                    </div>
                    <FieldError t={t} message={errors[`contactPhone-${index}`]} />
                  </div>
                </div>
              )
            )}
            <button type="button" className="btn btn-secondary" onClick={addContact}>
              <Plus size={16} />
              {t("setup.addContact")}
            </button>
            <p className="soft-note" style={{ marginTop: 12 }}>
              <HeartHandshake size={16} />
              {t("setup.trustNote")}
            </p>
          </div>
        </>
      )}

      {current === 4 && (
        <>
<h1 className="h2">{t("setup.insuranceTitle")}</h1>
<p className="sub">{t("setup.insuranceSub")}</p>
          <div style={{ marginTop: 18 }}>
            <div className="field" style={{ position: "relative" }}>
<label htmlFor="insurer">{t("setup.provider")}</label>
              <input
                id="insurer"
                value={insurerQuery}
placeholder={t("setup.providerPh")}
                autoComplete="off"
                onFocus={() => setInsurerOpen(true)}
                onBlur={() => {
                  setTimeout(() => setInsurerOpen(false), 150);
                }}
                onChange={(e) => {
                  setInsurerQuery(e.target.value);
                  setInsurerOpen(true);
                  patch({ insurerId: "" });
                }}
              />
              {insurerOpen && (
                <div
                  className="card"
                  style={{
                    position: "absolute",
                    zIndex: 20,
                    left: 0,
                    right: 0,
                    top: "100%",
                    marginTop: 4,
                    maxHeight: 220,
                    overflowY: "auto",
                    padding: 6,
                  }}
                >
                  {insurerMatches.slice(0, 40).map((i) => (
                    <button
                      key={i.id}
                      type="button"
                      className="menu-row"
                      style={{ padding: "10px 12px", marginBottom: 2 }}
                      onMouseDown={(e) => e.preventDefault()}
                      onClick={() => {
                        patch({ insurerId: String(i.id) });
                        setInsurerQuery(i.name);
                        setInsurerOpen(false);
                      }}
                    >
                      <span className="menu-text">
                        <strong style={{ fontSize: 14 }}>{i.name}</strong>
                      </span>
                    </button>
                  ))}
                  {insurers.length === 0 && (
                    <p className="muted" style={{ margin: 8, fontSize: 13 }}>
                      {t("card.noInsurers")}
                    </p>
                  )}
                  {insurers.length > 0 && insurerMatches.length === 0 && (
                    <p className="muted" style={{ margin: 8, fontSize: 13 }}>
                      {t("card.noInsurerMatch")}
                    </p>
                  )}
                </div>
              )}
            </div>
            <div className="field">
<label htmlFor="policy">{t("setup.policy")}</label>
              <input
                id="policy"
placeholder={t("setup.policyPh")}
                value={healthCard.policyNumber || ""}
                onChange={(e) => patch({ policyNumber: e.target.value })}
              />
            </div>
            <div className="field">
<label htmlFor="coverage">{t("setup.coverage")}</label>
              <input
                id="coverage"
                value={healthCard.coverageAmount || ""}
                onChange={(e) => patch({ coverageAmount: e.target.value })}
placeholder={t("setup.coveragePh")}
              />
            </div>
            <div
              className="card"
              style={{ background: "var(--green-soft)", borderColor: "#d7e8dc" }}
            >
<strong style={{ color: "var(--green)" }}>{t("setup.insHelpful")}</strong>
              <p className="muted" style={{ margin: "6px 0 0", fontSize: 14 }}>
                {t("setup.insHelpfulBody")}
              </p>
            </div>
          </div>
        </>
      )}

      <div className="stack" style={{ marginTop: 22 }}>
        <button type="button" className="btn btn-primary" onClick={next} disabled={saving}>
          {current === 4 ? <Check size={18} /> : <ArrowRight size={18} />}
          {saving
            ? t("setup.saving")
            : current === 4
              ? t("setup.saveCard")
              : t("setup.next")}
        </button>
        <button
          type="button"
          className="btn-ghost-link"
          onClick={() => finish({ skipValidation: true })}
          disabled={saving}
        >
          {t("setup.finishLater")}
        </button>
        <p className="muted center" style={{ fontSize: 13 }}>
          {t("setup.noCardNeeded")}
        </p>
      </div>
    </Screen>
  );
}
