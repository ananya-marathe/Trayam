import { Check, HeartPulse, MapPinHouse, ShieldPlus } from "lucide-react";

const icons = {
  shield: ShieldPlus,
  location: MapPinHouse,
  health: HeartPulse,
};

export default function HeroArt({ type = "shield", badge }) {
  const Icon = icons[type] || ShieldPlus;

  return (
    <div className="hero-art" aria-hidden="true">
      <div className="glow" />
      <span className="orb blue" />
      <span className="orb peach" />
      <span className="orb mint" />
      <div className="tile">
        <Icon size={42} strokeWidth={1.8} />
      </div>
      <div className="check">
        {badge || <Check size={18} strokeWidth={2.6} />}
      </div>
    </div>
  );
}
