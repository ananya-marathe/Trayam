import { useCallback } from "react";
import { useApp } from "../context/AppContext";
import { translate } from "./dictionary";
import {
  localizeEmergencyTitle,
  localizeFacilityName,
  localizeProperName,
} from "./transliterate";

export function useI18n() {
  const { lang, setLang, toggleLang } = useApp();

  const t = useCallback((key, vars) => translate(lang, key, vars), [lang]);
  const tName = useCallback((name) => localizeProperName(name, lang), [lang]);
  const tFacility = useCallback((name) => localizeFacilityName(name, lang), [lang]);
  const tEmergency = useCallback((name) => localizeEmergencyTitle(name, lang), [lang]);

  return { lang, setLang, toggleLang, t, tName, tFacility, tEmergency };
}
