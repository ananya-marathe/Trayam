import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppProvider, useApp } from "./context/AppContext";
import EmergencyScreen from "./screens/EmergencyScreen";
import EnterLocationScreen from "./screens/EnterLocationScreen";
import FirstAidDetailScreen from "./screens/FirstAidDetailScreen";
import FirstAidScreen from "./screens/FirstAidScreen";
import HealthCardIntroScreen from "./screens/HealthCardIntroScreen";
import HealthCardSetupScreen from "./screens/HealthCardSetupScreen";
import HealthCardShareScreen from "./screens/HealthCardShareScreen";
import HealthCardViewScreen from "./screens/HealthCardViewScreen";
import HelplinesScreen from "./screens/HelplinesScreen";
import HomeScreen from "./screens/HomeScreen";
import HospitalDetailScreen from "./screens/HospitalDetailScreen";
import LocationScreen from "./screens/LocationScreen";
import AboutScreen from "./screens/AboutScreen";
import MoreScreen from "./screens/MoreScreen";
import NoInsuranceScreen from "./screens/NoInsuranceScreen";
import PrivacyScreen from "./screens/PrivacyScreen";
import ResultsScreen from "./screens/ResultsScreen";
import SettingsScreen from "./screens/SettingsScreen";
import SplashScreen from "./screens/SplashScreen";
import "./styles/app.css";
import "./styles/components.css";

function AppFrame() {
  const { settings, lang } = useApp();
  const sizeClass =
    settings.textSize === "small"
      ? "text-size-small"
      : settings.textSize === "large"
        ? "text-size-large"
        : "";
  const contrastClass = settings.highContrast ? "high-contrast" : "";
  const langClass = lang === "hi" ? "lang-hi" : "lang-en";

  return (
    <div className="app-shell">
      <div
        className={`phone-frame app-frame ${sizeClass} ${contrastClass} ${langClass}`.trim()}
      >
        <Routes>
          <Route path="/" element={<SplashScreen />} />
          <Route path="/create-card/:step" element={<HealthCardSetupScreen />} />
          <Route path="/home" element={<HomeScreen />} />
          <Route path="/emergency" element={<EmergencyScreen />} />
          <Route path="/location" element={<LocationScreen />} />
          <Route path="/enter-location" element={<EnterLocationScreen />} />
          <Route path="/results" element={<ResultsScreen />} />
          <Route path="/hospital/:id" element={<HospitalDetailScreen />} />
          <Route path="/no-insurance" element={<NoInsuranceScreen />} />
          <Route path="/health-card" element={<HealthCardIntroScreen />} />
          <Route path="/health-card/view" element={<HealthCardViewScreen />} />
          <Route path="/health-card/setup/:step" element={<HealthCardSetupScreen />} />
          <Route path="/health-card/share" element={<HealthCardShareScreen />} />
          <Route path="/first-aid" element={<FirstAidScreen />} />
          <Route path="/first-aid/:id" element={<FirstAidDetailScreen />} />
          <Route path="/helplines" element={<HelplinesScreen />} />
          <Route path="/more" element={<MoreScreen />} />
          <Route path="/settings" element={<SettingsScreen />} />
          <Route path="/privacy" element={<PrivacyScreen />} />
          <Route path="/about" element={<AboutScreen />} />
          <Route path="*" element={<Navigate to="/home" replace />} />
        </Routes>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <AppFrame />
      </BrowserRouter>
    </AppProvider>
  );
}
