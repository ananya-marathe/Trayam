import {
  Ambulance,
  Ban,
  Clock,
  Droplets,
  Hand,
  Layers,
  PersonStanding,
  Phone,
  Pill,
  Shield,
  ShieldAlert,
  Watch,
  Wind,
} from "lucide-react";
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getFirstAidTopic } from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import TopBar from "../components/TopBar";
import { useI18n } from "../i18n/useI18n";

const stepIcons = {
  hand: Hand,
  person: PersonStanding,
  "shield-alert": ShieldAlert,
  ambulance: Ambulance,
  droplets: Droplets,
  watch: Watch,
  layers: Layers,
  wind: Wind,
  pill: Pill,
  ban: Ban,
  shield: Shield,
  clock: Clock,
  phone: Phone,
};

export default function FirstAidDetailScreen() {
  const { id } = useParams();
  const { t } = useI18n();
  const [topic, setTopic] = useState(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    let alive = true;
    setLoaded(false);
    getFirstAidTopic(id)
      .then((data) => {
        if (alive) setTopic(data);
      })
      .finally(() => {
        if (alive) setLoaded(true);
      });
    return () => {
      alive = false;
    };
  }, [id]);

  if (!loaded) {
    return (
      <Screen showNav={false}>
        <TopBar backTo="/first-aid" />
        <p className="muted">{t("common.loading")}</p>
      </Screen>
    );
  }

  if (!topic) {
    return (
      <Screen showNav={false}>
        <TopBar backTo="/first-aid" />
        <p>{t("firstAid.notFound")}</p>
      </Screen>
    );
  }

  const detailKey = `firstAid.${topic.id}.detail`;
  const warningKey = `firstAid.${topic.id}.warning`;
  const title = t(detailKey);
  const warning = t(warningKey);
  const steps = (topic.steps || []).map((step, index) => ({
    ...step,
    text: t(`firstAid.${topic.id}.step${index + 1}`),
  }));

  return (
    <Screen showNav={false}>
      <TopBar backTo="/first-aid" />
      <h1 className="h1">{title === detailKey ? topic.detailTitle : title}</h1>

      <div className="warn-banner" style={{ marginTop: 14 }}>
        <ShieldAlert size={18} />
        <span>{warning === warningKey ? topic.warning : warning}</span>
      </div>

      <div className="stack" style={{ marginTop: 14 }}>
        {steps.map((step, index) => {
          const Icon = stepIcons[step.icon] || Shield;
          const fallback = topic.steps?.[index]?.text || step.text;
          const label =
            step.text.startsWith("firstAid.") ? fallback : step.text;
          return (
            <div className="step-card" key={`${topic.id}-${index}`}>
              <div className="step-left">
                <span className="step-num">{index + 1}</span>
                <Icon size={18} color="#243d56" />
              </div>
              <p>{label}</p>
            </div>
          );
        })}
      </div>

      <div className="sticky-footer" style={{ marginTop: 18 }}>
        <CallBar />
      </div>
      <p className="demo-note">{t("firstAid.footer")}</p>
    </Screen>
  );
}
