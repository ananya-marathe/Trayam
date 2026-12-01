import AppHeader from "./AppHeader";
import BackButton from "./BackButton";

/** Sticky navy top bar used on inner screens. */
export default function TopBar({ showBack = true, backTo, right }) {
  if (!right) {
    return <AppHeader showBack={showBack} backTo={backTo} />;
  }

  return (
    <header className="app-header">
      <div className="app-header-inner">
        <div className="app-header-left">
          {showBack ? <BackButton to={backTo} /> : <div />}
        </div>
        <div className="app-header-right">{right}</div>
      </div>
    </header>
  );
}
