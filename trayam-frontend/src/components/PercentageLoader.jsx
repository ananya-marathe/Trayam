import { useId } from "react";
import { useI18n } from "../i18n/useI18n";

/**
 * Hospital-details fallback loader: four-segment spinning ring
 * with a medical plus in the center (matches brand spinner mark).
 */
export default function PercentageLoader({
  label,
  active = true,
}) {
  const { t } = useI18n();
  const maskId = useId().replace(/:/g, "");
  const text = label || t("common.loading");

  return (
    <div className="pct-loader" role="status" aria-live="polite" aria-label={text}>
      <div className={`pct-loader-mark${active ? " is-active" : ""}`} aria-hidden="true">
        <svg className="pct-loader-wheel" viewBox="0 0 100 100" width="88" height="88">
          <defs>
            {/* Quatrefoil / clover hole — lobes point into the crosshair gaps */}
            <mask id={maskId}>
              <rect width="100" height="100" fill="#fff" />
              <circle cx="50" cy="50" r="17" fill="#000" />
              <circle cx="50" cy="33" r="10.5" fill="#000" />
              <circle cx="50" cy="67" r="10.5" fill="#000" />
              <circle cx="33" cy="50" r="10.5" fill="#000" />
              <circle cx="67" cy="50" r="10.5" fill="#000" />
            </mask>
          </defs>

          <g mask={`url(#${maskId})`}>
            {/* Quadrants clockwise from top-left: bright → dark → mid → light */}
            <path d="M50 50 L5 50 A45 45 0 0 1 50 5 Z" fill="#f5f5f5" />
            <path d="M50 50 L50 5 A45 45 0 0 1 95 50 Z" fill="#3a3a3a" />
            <path d="M50 50 L95 50 A45 45 0 0 1 50 95 Z" fill="#6a6a6a" />
            <path d="M50 50 L50 95 A45 45 0 0 1 5 50 Z" fill="#c8c8c8" />

            {/* Crosshair gaps between segments */}
            <line x1="50" y1="4" x2="50" y2="96" stroke="#0b0f1a" strokeWidth="3.4" />
            <line x1="4" y1="50" x2="96" y2="50" stroke="#0b0f1a" strokeWidth="3.4" />
          </g>
        </svg>

        {/* Medical plus stays upright while the ring spins */}
        <span className="pct-loader-plus">
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
            <path
              d="M10.2 3.5h3.6a1.2 1.2 0 0 1 1.2 1.2v4.3h4.3a1.2 1.2 0 0 1 1.2 1.2v3.6a1.2 1.2 0 0 1-1.2 1.2h-4.3v4.3a1.2 1.2 0 0 1-1.2 1.2h-3.6a1.2 1.2 0 0 1-1.2-1.2v-4.3H4.7a1.2 1.2 0 0 1-1.2-1.2v-3.6a1.2 1.2 0 0 1 1.2-1.2h4.3V4.7a1.2 1.2 0 0 1 1.2-1.2z"
              fill="currentColor"
            />
          </svg>
        </span>
      </div>

      <p className="pct-loader-label">{text}</p>
    </div>
  );
}
