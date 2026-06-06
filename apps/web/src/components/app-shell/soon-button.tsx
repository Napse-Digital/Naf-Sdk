"use client";

// Botão de ação para recursos ainda não materializados: dispara um toast
// "em breve" em vez de navegar. Mantém a UI honesta sobre o estado real.
import type { ReactNode } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";

interface SoonButtonProps {
  children: ReactNode;
  message: string;
  variant?: "default" | "outline" | "ghost" | "secondary";
  size?: "default" | "sm" | "lg";
  className?: string;
}

export function SoonButton({
  children,
  message,
  variant = "default",
  size = "default",
  className,
}: SoonButtonProps) {
  return (
    <Button
      variant={variant}
      size={size}
      className={className}
      onClick={() => toast.info(message)}
    >
      {children}
    </Button>
  );
}
