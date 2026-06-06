// Marca Napse — símbolo (trefoil) + wordmark. Reutilizável em nav, footer, login.
import { cn } from "@/lib/utils";

export function LogoMark({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 40 40"
      className={className}
      role="img"
      aria-label="Napse"
      fill="none"
    >
      <defs>
        <linearGradient
          id="napse-mark"
          x1="6"
          y1="4"
          x2="34"
          y2="36"
          gradientUnits="userSpaceOnUse"
        >
          <stop stopColor="#6ee7b7" />
          <stop offset="0.5" stopColor="#10b981" />
          <stop offset="1" stopColor="#047857" />
        </linearGradient>
        <radialGradient id="napse-gloss" cx="0.5" cy="0.28" r="0.72">
          <stop stopColor="#ffffff" stopOpacity="0.55" />
          <stop offset="0.55" stopColor="#ffffff" stopOpacity="0" />
        </radialGradient>
      </defs>
      {/* lóbulos do trevo */}
      <g fill="url(#napse-mark)">
        <circle cx="20" cy="12.5" r="9.6" />
        <circle cx="11.7" cy="26.5" r="9.6" />
        <circle cx="28.3" cy="26.5" r="9.6" />
      </g>
      {/* gloss premium por lóbulo */}
      <g fill="url(#napse-gloss)">
        <circle cx="20" cy="12.5" r="9.6" />
        <circle cx="11.7" cy="26.5" r="9.6" />
        <circle cx="28.3" cy="26.5" r="9.6" />
      </g>
      {/* recorte central → leitura de anel/hélice */}
      <circle cx="20" cy="21.6" r="4.4" fill="var(--background, #f6f9f8)" />
    </svg>
  );
}

export function Logo({
  className,
  markClassName,
  showWord = true,
}: {
  className?: string;
  markClassName?: string;
  showWord?: boolean;
}) {
  return (
    <span className={cn("inline-flex items-center gap-2", className)}>
      <LogoMark className={cn("h-7 w-7", markClassName)} />
      {showWord && (
        <span className="text-xl font-semibold tracking-tight text-slate-800">
          napse
        </span>
      )}
    </span>
  );
}
