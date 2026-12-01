import { Check, ChevronRight, MapPin, Search } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  autocompletePlaces,
  getPlaceDetails,
  getSuggestedLocations,
} from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useApp } from "../context/AppContext";
import { useI18n } from "../i18n/useI18n";

export default function EnterLocationScreen() {
  const navigate = useNavigate();
  const { setLocation, location, setApiError } = useApp();
  const { t, tName } = useI18n();
  const [query, setQuery] = useState("");
  const [options, setOptions] = useState([]);
  const [selected, setSelected] = useState(location);
  const [source, setSource] = useState("supabase");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getSuggestedLocations()
      .then((items) => {
        setOptions(items || []);
        setSource("supabase");
      })
      .catch(() => setOptions([]));
  }, []);

  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      getSuggestedLocations().then((items) => {
        setOptions(items || []);
        setSource("supabase");
      });
      return undefined;
    }

    const handle = setTimeout(async () => {
      setLoading(true);
      try {
        const result = await autocompletePlaces(q);
        if (result.items?.length) {
          setOptions(result.items);
          setSource(result.source || "google_places");
        } else {
          const fallback = await getSuggestedLocations(q);
          setOptions(fallback || []);
          setSource("fallback");
        }
        setApiError?.("");
      } catch (err) {
        try {
          const fallback = await getSuggestedLocations(q);
          setOptions(fallback || []);
          setSource("fallback");
        } catch {
          setOptions([]);
        }
        setApiError?.(err.message || "Place search failed");
      } finally {
        setLoading(false);
      }
    }, 280);

    return () => clearTimeout(handle);
  }, [query, setApiError]);

  async function confirm() {
    if (!selected) return;
    try {
      let next = selected;
      if (selected.placeId && (selected.lat == null || selected.lng == null)) {
        next = await getPlaceDetails(selected.placeId);
      }
      if (next?.lat == null || next?.lng == null) {
        throw new Error("Could not resolve coordinates for that place");
      }
      setLocation(next);
      setApiError?.("");
      navigate("/results");
    } catch (err) {
      setApiError?.(err.message || "Could not confirm location");
      alert(err.message || "Could not confirm location");
    }
  }

  return (
    <Screen showNav={false}>
      <TopBar backTo="/location" />
      <h1 className="h1">{t("enterLoc.heading")}</h1>

      <div className="search-box" style={{ marginTop: 16 }}>
        <Search size={18} />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={t("enterLoc.searchPh")}
          autoComplete="off"
        />
      </div>

      <p className="muted" style={{ marginTop: 18, fontSize: 13.5, fontWeight: 700 }}>
        {loading
          ? t("enterLoc.searching")
          : source === "google_places"
            ? t("enterLoc.google")
            : t("enterLoc.suggested")}
      </p>

      <div className="stack" style={{ marginTop: 10 }}>
        {options.map((item) => (
          <button
            key={item.id || item.placeId || item.name}
            type="button"
            className="menu-row"
            onClick={() => setSelected(item)}
            style={
              selected?.id === item.id || selected?.placeId === item.placeId
                ? { boxShadow: "inset 0 0 0 1.5px #b7cedd" }
                : undefined
            }
          >
            <span className="menu-icon icon-blue">
              <MapPin size={18} />
            </span>
            <span className="menu-text">
              <strong>{tName(item.name)}</strong>
              <span>{tName(item.state || item.address || item.description || "")}</span>
            </span>
            <ChevronRight size={18} color="#9aa6b2" />
          </button>
        ))}
        {!loading && options.length === 0 && (
          <p className="muted" style={{ fontSize: 14 }}>
            {t("enterLoc.none")}
          </p>
        )}
      </div>

      <p className="muted center" style={{ marginTop: 18, fontSize: 13.5 }}>
        {t("enterLoc.hint")}
      </p>

      <div className="stack" style={{ marginTop: 14 }}>
        <button
          type="button"
          className="btn btn-primary"
          onClick={confirm}
          disabled={!selected}
          style={{ opacity: selected ? 1 : 0.55 }}
        >
          <Check size={18} />
          {t("enterLoc.confirm")}
        </button>
        <CallBar />
      </div>
    </Screen>
  );
}
