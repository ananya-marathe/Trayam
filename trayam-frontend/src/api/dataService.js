/**
 * Frontend data layer — talks to trayam-backend,
 * which reads/writes the existing Supabase database.
 *
 * No Supabase secret keys are used here.
 */

// Prod/same-domain: leave VITE_API_URL empty so requests go to /api on this host.
// Local dev: default to FastAPI on :8000 when unset.
const _rawApi = import.meta.env.VITE_API_URL;
const API_URL = (
  _rawApi === undefined || _rawApi === null || String(_rawApi).trim() === ""
    ? import.meta.env.PROD
      ? ""
      : "http://127.0.0.1:8000"
    : String(_rawApi)
).replace(/\/$/, "");

async function api(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  let data = null;
  const text = await response.text();
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = { detail: text };
  }

  if (!response.ok) {
    const message = data?.detail || data?.message || `Request failed (${response.status})`;
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }
  return data;
}

export async function getEmergencyTypes() {
  try {
    const items = await api("/api/emergency-types");
    if (Array.isArray(items) && items.length) return items;
  } catch {
    // fall through to sample list so the emergency grid never goes blank
  }
  const { emergencyTypes } = await import("../data/sampleData");
  return emergencyTypes.map((t) => ({ ...t, isSampleData: true }));
}

export async function getSuggestedLocations(query) {
  try {
    const q = query ? `?q=${encodeURIComponent(query)}` : "";
    const data = await api(`/api/locations${q}`);
    if (Array.isArray(data?.items) && data.items.length) return data.items;
  } catch {
    // fall through
  }
  const { suggestedLocations } = await import("../data/sampleData");
  const q = (query || "").trim().toLowerCase();
  const items = suggestedLocations.map((t) => ({ ...t, isSampleData: true }));
  if (!q) return items;
  return items.filter(
    (item) =>
      String(item.name || "").toLowerCase().includes(q) ||
      String(item.state || "").toLowerCase().includes(q)
  );
}

export async function autocompletePlaces(query, limit = 8) {
  const q = `?q=${encodeURIComponent(query || "")}&limit=${limit}`;
  try {
    const data = await api(`/api/places/autocomplete${q}`);
    if (Array.isArray(data?.items) && data.items.length) {
      return {
        items: data.items,
        source: data.source || "google_places",
        googleMaps: data.googleMaps,
      };
    }
  } catch {
    // fall through to city list / sample suggestions
  }
  const items = await getSuggestedLocations(query);
  return {
    items: (items || []).slice(0, limit),
    source: "fallback",
  };
}

export async function getPlaceDetails(placeId) {
  return api(`/api/places/details?place_id=${encodeURIComponent(placeId)}`);
}

export async function getMapEmbed({ lat, lng, zoom = 14, label = "Emergency location" }) {
  const params = new URLSearchParams({
    lat: String(lat),
    lng: String(lng),
    zoom: String(zoom),
    label,
  });
  return api(`/api/maps/embed?${params.toString()}`);
}

export async function getMapsStatus() {
  return api("/api/maps/status");
}

export async function reverseGeocode(lat, lng) {
  return api(`/api/geo/reverse?lat=${encodeURIComponent(lat)}&lng=${encodeURIComponent(lng)}`);
}

export async function getApproximateLocation() {
  // 1) Prefer Google Geolocation via backend (when enabled on the key).
  try {
    return await api("/api/geo/approximate", { method: "POST" });
  } catch {
    // 2) Browser-side IP lookup — works even when Google Geolocation is blocked.
  }

  const response = await fetch("https://ipwho.is/");
  const data = await response.json();
  if (!data?.success || data.latitude == null || data.longitude == null) {
    throw new Error("Approximate location unavailable");
  }

  const city = [data.city, data.region, data.country].filter(Boolean).join(", ");
  let label = {
    name: data.city || "Approximate location",
    address: city || `${data.latitude}, ${data.longitude}`,
  };
  try {
    const geo = await reverseGeocode(data.latitude, data.longitude);
    if (geo?.name) {
      label = {
        name: geo.name,
        address: geo.address || label.address,
      };
    }
  } catch {
    // Keep IP city label.
  }

  return {
    id: "approx-ip",
    name: label.name,
    address: label.address,
    lat: Number(data.latitude),
    lng: Number(data.longitude),
    source: "ipwhois",
    approximate: true,
  };
}

export async function getNearbyPlaces({ lat, lng, kind = "pharmacy", limit = 6 }) {
  const params = new URLSearchParams({
    lat: String(lat),
    lng: String(lng),
    kind,
    limit: String(limit),
  });
  const data = await api(`/api/places/nearby?${params.toString()}`);
  return data.items || [];
}

export async function validateAddress(address, regionCode = "IN") {
  return api("/api/address/validate", {
    method: "POST",
    body: JSON.stringify({ address, region_code: regionCode }),
  });
}

export async function getInsurers({ all = false } = {}) {
  try {
    const items = await api(`/api/insurers${all ? "?all=true" : ""}`);
    if (Array.isArray(items) && items.length) return items;
  } catch {
    // fall through
  }
  const { insurers } = await import("../data/sampleData");
  return insurers.map((i) => ({ ...i, isSampleData: true }));
}

export async function getFirstAidTopics() {
  const data = await api("/api/first-aid");
  // Table not in Supabase yet — keep UI usable with explicit sample flag
  if (data?.available === false) {
    const { firstAidTopics } = await import("../data/sampleData");
    return firstAidTopics.map((t) => ({ ...t, isSampleData: true, missingTable: true }));
  }
  return data.items || data || [];
}

export async function getFirstAidTopic(id) {
  try {
    return await api(`/api/first-aid/${encodeURIComponent(id)}`);
  } catch {
    const { firstAidTopics } = await import("../data/sampleData");
    const topic = firstAidTopics.find((t) => t.id === id) || null;
    return topic ? { ...topic, isSampleData: true, missingTable: true } : null;
  }
}

export async function getHelplines() {
  const data = await api("/api/helplines");
  if (data?.available === false) {
    return [
      { id: "112", number: "112", label: "National Emergency", hint: "Tap to call", isSampleData: true },
      { id: "108", number: "108", label: "Ambulance", hint: "Tap to call", isSampleData: true },
    ];
  }
  return data.items || data || [];
}

export async function getDefaultHealthCard() {
  const card = await api("/api/health-card");
  if (!card || card.created === false) {
    return {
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
      created: false,
      source: "supabase",
    };
  }
  return card;
}

export async function saveHealthCard(card) {
  return api("/api/health-card", {
    method: "PUT",
    body: JSON.stringify(card),
  });
}

export async function rankHospitals({
  location,
  emergencyId,
  insurerId,
  requireInsurance = false,
  require24x7 = false,
  requiredFacility = null,
  maxDistanceKm = null,
  travelMode = "DRIVE",
  enrichPlaces = true,
}) {
  if (!location?.lat || !location?.lng) {
    return { matched: [], others: [], isSampleData: false, source: "supabase" };
  }

  return api("/api/rank", {
    method: "POST",
    body: JSON.stringify({
      lat: location.lat,
      lng: location.lng,
      emergency_id: emergencyId != null ? String(emergencyId) : null,
      insurer_id: insurerId != null && insurerId !== "" ? String(insurerId) : null,
      require_insurance: requireInsurance,
      require_24x7: require24x7,
      required_facility: requiredFacility,
      max_distance_km: maxDistanceKm,
      travel_mode: travelMode || "DRIVE",
      enrich_places: enrichPlaces,
    }),
  });
}

export async function getHospitalById(id) {
  return api(`/api/hospitals/${encodeURIComponent(id)}`);
}
