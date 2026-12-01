import BottomNav from "./BottomNav";

export default function Screen({ children, showNav = true, className = "" }) {
  return (
    <div className={`screen${showNav ? "" : " no-nav"} ${className}`.trim()}>
      <div className="screen-pad">{children}</div>
      {showNav && <BottomNav />}
    </div>
  );
}
