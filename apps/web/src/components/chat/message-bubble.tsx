// Bolha de mensagem do Chat (/chat): renderiza mensagem do agente (avatar + balão
// claro à esquerda) ou do usuário (balão verde à direita). Se houver plano, mostra
// o bloco "Plano de execução sugerido" com status por etapa. Presentacional.
import { Bot, Check, Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";
import type { ChatMessage, PlanStep } from "@/lib/mocks/chat";

// Tom semântico por status da etapa (mesma convenção das demais páginas).
const STEP_META: Record<
  PlanStep["status"],
  { dot: string; label: string; labelTone: string }
> = {
  done: { dot: "bg-success", label: "Concluído", labelTone: "text-success" },
  running: { dot: "bg-primary", label: "Em andamento", labelTone: "text-primary" },
  pending: { dot: "bg-muted-foreground/40", label: "Pendente", labelTone: "text-muted-foreground" },
};

function PlanBlock({ steps }: { steps: PlanStep[] }) {
  return (
    <div className="mt-3 rounded-xl border border-border bg-background/60 p-3">
      <p className="mb-2.5 text-xs font-semibold tracking-tight text-foreground">
        Plano de execução sugerido
      </p>
      <ol className="space-y-2.5">
        {steps.map((step, i) => {
          const meta = STEP_META[step.status];
          return (
            <li key={step.id} className="flex gap-2.5">
              <span className="relative flex flex-col items-center">
                <span
                  className={cn(
                    "flex size-5 shrink-0 items-center justify-center rounded-full text-[10px] font-semibold",
                    step.status === "done" && "bg-success/15 text-success",
                    step.status === "running" && "bg-primary/15 text-primary",
                    step.status === "pending" && "bg-muted text-muted-foreground"
                  )}
                >
                  {step.status === "done" ? (
                    <Check className="size-3" />
                  ) : step.status === "running" ? (
                    <Loader2 className="size-3 animate-spin" />
                  ) : (
                    i + 1
                  )}
                </span>
                {i < steps.length - 1 && <span className="mt-1 w-px flex-1 bg-border" />}
              </span>
              <div className="min-w-0 pb-0.5">
                <div className="flex items-center gap-2">
                  <p className="text-sm font-medium text-foreground">{step.label}</p>
                  <span className={cn("text-[11px] font-medium", meta.labelTone)}>
                    {meta.label}
                  </span>
                </div>
                <p className="text-xs text-muted-foreground">{step.detail}</p>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  // timeZone fixo evita divergência SSR/CSR (hydration) entre TZ do servidor e do browser.
  const time = new Date(message.createdAt).toLocaleTimeString("pt-BR", {
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "America/Sao_Paulo",
  });

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="flex max-w-[80%] flex-col items-end gap-1">
          <div className="rounded-2xl rounded-br-sm bg-primary px-3.5 py-2.5 text-sm text-primary-foreground">
            <p className="whitespace-pre-wrap break-words">{message.content}</p>
          </div>
          <span className="px-1 text-[11px] text-muted-foreground">{time}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-3">
      <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-accent text-accent-foreground">
        <Bot className="size-4" />
      </span>
      <div className="flex min-w-0 max-w-[85%] flex-col gap-1">
        <div className="rounded-2xl rounded-tl-sm border border-border bg-card px-3.5 py-2.5 text-sm text-card-foreground">
          <p className="whitespace-pre-wrap break-words">{message.content}</p>
          {message.plan && <PlanBlock steps={message.plan} />}
        </div>
        <span className="px-1 text-[11px] text-muted-foreground">{time}</span>
      </div>
    </div>
  );
}
