import {
  ChevronRight,
  Info,
  Phone,
  Settings,
  ShieldCheck,
} from "lucide-react";
import { Link } from "react-router-dom";
import BrandMark from "../components/BrandMark";
import Screen from "../components/Screen";
import { useI18n } from "../i18n/useI18n";

export default function MoreScreen() {
  const { t } = useI18n();
  const links = [
    {
      to: "/settings",
      title: t("more.settings"),
      desc: t("more.settingsDesc"),
      icon: Settings,
      tone: "icon-blue",
    },
    {
      to: "/privacy",
      title: t("more.privacyTitle"),
      desc: t("more.privacyDesc"),
      icon: ShieldCheck,
      tone: "icon-mint",
    },
    {
      to: "/about",
      title: t("more.about"),
      desc: t("more.aboutDesc"),
      icon: Info,
      tone: "icon-blue",
    },
    {
      to: "/helplines",
      title: t("helplines.title"),
      desc: t("more.helplinesDesc"),
      icon: Phone,
      tone: "icon-red",
    },
  ];

  return (
    <Screen>
      <h1 className="h1">{t("more.title")}</h1>
      <p className="sub">{t("more.sub")}</p>

      <div className="stack" style={{ marginTop: 18 }}>
        {links.map((item) => {
          const Icon = item.icon;
          return (
            <Link key={item.to} to={item.to} className="menu-row">
              <span className={`menu-icon ${item.tone}`}>
                <Icon size={18} />
              </span>
              <span className="menu-text">
                <strong>{item.title}</strong>
                <span>{item.desc}</span>
              </span>
              <ChevronRight size={18} color="#9aa6b2" />
            </Link>
          );
        })}
      </div>

      <div className="center" style={{ marginTop: 28 }}>
        <div style={{ display: "inline-flex" }}>
          <BrandMark size="md" />
        </div>
        <p className="muted" style={{ marginTop: 8, fontSize: 13.5 }}>
          {t("more.madeFor")}
        </p>
      </div>
    </Screen>
  );
}
