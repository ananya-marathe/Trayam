import { BriefcaseMedical, Home, IdCard, Menu } from "lucide-react";
import { NavLink } from "react-router-dom";
import { useI18n } from "../i18n/useI18n";

export default function BottomNav() {
  const { t } = useI18n();
  const items = [
    { to: "/home", label: t("nav.home"), icon: Home },
    { to: "/health-card", label: t("nav.card"), icon: IdCard },
    { to: "/first-aid", label: t("nav.firstAid"), icon: BriefcaseMedical },
    { to: "/more", label: t("nav.more"), icon: Menu },
  ];

  return (
    <nav className="bottom-nav" aria-label={t("nav.main")}>
      {items.map(({ to, label, icon: Icon }) => (
        <NavLink
          key={to}
          to={to}
          className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}
        >
          <Icon size={20} strokeWidth={2.1} />
          <span>{label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
