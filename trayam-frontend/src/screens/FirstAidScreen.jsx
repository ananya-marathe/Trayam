import {
  Baby,
  Bandage,
  Brain,
  Flame,
  ShieldAlert,
  Wind,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getFirstAidTopics } from "../api/dataService";
import CallBar from "../components/CallBar";
import Screen from "../components/Screen";
import { useI18n } from "../i18n/useI18n";

const icons = {
  bandage: Bandage,
  flame: Flame,
  wind: Wind,
  "shield-alert": ShieldAlert,
  brain: Brain,
  baby: Baby,
};

export default function FirstAidScreen() {
  const [topics, setTopics] = useState([]);
  const { t } = useI18n();

  useEffect(() => {
    getFirstAidTopics().then(setTopics);
  }, []);

  return (
    <Screen>
      <h1 className="h1">{t("firstAid.title")}</h1>

      <div className="grid-2" style={{ marginTop: 16 }}>
        {topics.map((topic) => {
          const Icon = icons[topic.icon] || Bandage;
          const titleKey = `firstAid.${topic.id}.title`;
          const title = t(titleKey);
          return (
            <Link key={topic.id} to={`/first-aid/${topic.id}`} className="topic-card">
              <span className="topic-icon">
                <Icon size={16} />
              </span>
              <strong>{title === titleKey ? topic.title : title}</strong>
            </Link>
          );
        })}
      </div>

      <div className="warn-banner" style={{ marginTop: 16 }}>
        <ShieldAlert size={18} />
        <span>{t("firstAid.warn")}</span>
      </div>

      <div style={{ marginTop: 12 }}>
        <CallBar />
      </div>
      <p className="demo-note">{t("firstAid.demo")}</p>
    </Screen>
  );
}
