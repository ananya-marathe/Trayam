import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { getDefaultHealthCard, saveHealthCard } from "../api/dataService";

const AppContext = createContext(null);
const SETTINGS_KEY = "trayam-settings";
const HOME_ADDRESS_KEY = "trayam-home-address";
const LANG_KEY = "trayam-lang";

function readSavedLang() {
  try {
    const v = localStorage.getItem(LANG_KEY);
    return v === "hi" || v === "en" ? v : "en";
  } catch {
    return "en";
  }
}

export function AppProvider({ children }) {
  const [lang, setLang] = useState(readSavedLang);
  const [emergencyId, setEmergencyId] = useState(null);
  const [location, setLocation] = useState(null);
  const [travelMode, setTravelMode] = useState("DRIVE");
  const [filters, setFilters] = useState({
    maxDistanceKm: 5,
    require24x7: false,
    requiredFacility: null,
    requireInsurance: false,
  });
  const [healthCard, setHealthCard] = useState(null);
  const [settings, setSettings] = useState({
    textSize: "default",
    highContrast: false,
    locationAllowed: false,
  });
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    async function load() {
      let homeExtra = {};
      try {
        homeExtra = JSON.parse(localStorage.getItem(HOME_ADDRESS_KEY) || "{}") || {};
      } catch {
        homeExtra = {};
      }

      try {
        const card = await getDefaultHealthCard();
        setHealthCard({ ...card, ...homeExtra });
        setApiError("");
      } catch (err) {
        setApiError(err.message || "Could not reach backend");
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
          homeAddressValidated: false,
          created: false,
          ...homeExtra,
        });
      }

      const savedSettings = localStorage.getItem(SETTINGS_KEY);
      if (savedSettings) {
        setSettings(JSON.parse(savedSettings));
      }
    }
    load();
  }, []);

  useEffect(() => {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
  }, [settings]);

  useEffect(() => {
    try {
      localStorage.setItem(LANG_KEY, lang);
    } catch {
      /* ignore */
    }
    if (typeof document !== "undefined") {
      document.documentElement.lang = lang;
      document.documentElement.dataset.lang = lang;
      document.title = lang === "hi" ? "त्रयम्" : "Trayam";
    }
  }, [lang]);

  useEffect(() => {
    if (!healthCard) return;
    localStorage.setItem(
      HOME_ADDRESS_KEY,
      JSON.stringify({
        homeAddress: healthCard.homeAddress || "",
        homeAddressValidated: Boolean(healthCard.homeAddressValidated),
        homeLat: healthCard.homeLat ?? null,
        homeLng: healthCard.homeLng ?? null,
      })
    );
  }, [healthCard]);

  async function persistHealthCard(nextCard) {
    setHealthCard(nextCard);
    try {
      // Home address is stored locally (no matching Supabase column yet).
      const {
        homeAddress,
        homeAddressValidated,
        homeLat,
        homeLng,
        ...dbCard
      } = nextCard;
      const saved = await saveHealthCard(dbCard);
      const card = {
        ...(saved?.card || { ...dbCard, created: true, source: "supabase" }),
        homeAddress,
        homeAddressValidated,
        homeLat,
        homeLng,
      };
      setHealthCard(card);
      setApiError("");
      return card;
    } catch (err) {
      setApiError(err.message || "Could not save health card");
      throw err;
    }
  }

  const value = useMemo(
    () => ({
      lang,
      setLang,
      toggleLang: () => setLang((l) => (l === "en" ? "hi" : "en")),
      emergencyId,
      setEmergencyId,
      location,
      setLocation,
      travelMode,
      setTravelMode,
      filters,
      setFilters,
      healthCard,
      setHealthCard,
      updateHealthCard: (patch) =>
        setHealthCard((prev) => ({ ...prev, ...patch, created: true })),
      persistHealthCard,
      settings,
      setSettings,
      apiError,
      setApiError,
    }),
    [lang, emergencyId, location, travelMode, filters, healthCard, settings, apiError]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
