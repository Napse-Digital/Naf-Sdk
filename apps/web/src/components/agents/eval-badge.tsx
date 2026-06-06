// Pill do estado de eval de um agente (projeção de UI sobre o contrato de eval).
// PASS=success · BLOCKED=danger · SEM BASELINE=warning · SEM MANIFESTO=muted.
import { CheckCircle2, CircleDashed, FileWarning, ShieldAlert, type LucideIcon } from "lucide-react";

import { cn } from "@/lib/utils";
import { EVAL_STATE_META, type EvalDisplayState } from "@/lib/mocks/agents";

const TONE_CLASS: Record<string, string> = {
  success: "bg-success/10 text-success",
  danger: "bg-danger/10 text-danger",
  warning: "bg-warning/10 text-warning",
  muted: "bg-muted text-muted-foreground",
};

const ICONS: Record<EvalDisplayState, LucideIcon> = {
  pass: CheckCircle2,
  blocked: ShieldAlert,
  missing_baseline: FileWarning,
  missing_manifest: CircleDashed,
};

export function EvalBadge({
  state,
  className,
}: {
  state: EvalDisplayState;
  className?: string;
}) {
  const meta = EVAL_STATE_META[state];
  const Icon = ICONS[state];
  return (
    <span
      title={meta.hint}
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium",
        TONE_CLASS[meta.tone],
        className
      )}
    >
      <Icon className="size-3.5" />
      {meta.label}
    </span>
  );
}
