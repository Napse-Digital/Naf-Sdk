"use client";

// Sidebar do control plane: marca no topo, navegação com item ativo destacado,
// perfil do usuário no rodapé. Itens ainda sem página disparam toast "em breve".
import Link from "next/link";
import { usePathname } from "next/navigation";
import { toast } from "sonner";
import { LogOut } from "lucide-react";

import { cn } from "@/lib/utils";
import { NAV_ITEMS } from "@/lib/nav";
import { Logo } from "@/components/brand/logo";

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar lg:flex">
      <div className="flex h-16 items-center px-5">
        <Link href="/dashboard" aria-label="Napse — início">
          <Logo />
        </Link>
      </div>

      <nav className="flex-1 space-y-0.5 overflow-y-auto px-3 py-2">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          const Icon = item.icon;
          const className = cn(
            "group relative flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
            active
              ? "bg-sidebar-accent text-sidebar-accent-foreground"
              : "text-sidebar-foreground hover:bg-muted hover:text-foreground"
          );

          const inner = (
            <>
              {active && (
                <span className="absolute top-1/2 left-0 h-5 w-1 -translate-y-1/2 rounded-r-full bg-primary" />
              )}
              <Icon
                className={cn(
                  "size-4.5 shrink-0",
                  active ? "text-primary" : "text-muted-foreground group-hover:text-foreground"
                )}
              />
              <span className="flex-1">{item.label}</span>
              {item.soon && (
                <span className="rounded-full bg-muted px-1.5 py-0.5 text-[10px] font-medium text-muted-foreground">
                  em breve
                </span>
              )}
            </>
          );

          if (item.soon) {
            return (
              <button
                key={item.href}
                type="button"
                onClick={() => toast.info(`${item.label} — em breve`)}
                className={cn(className, "w-full text-left")}
              >
                {inner}
              </button>
            );
          }

          return (
            <Link key={item.href} href={item.href} className={className} aria-current={active ? "page" : undefined}>
              {inner}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-sidebar-border p-3">
        <div className="flex items-center gap-3 rounded-lg px-2 py-2">
          <span className="flex size-9 items-center justify-center rounded-full bg-accent text-sm font-semibold text-accent-foreground">
            KC
          </span>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-foreground">Karla Cruz</p>
            <p className="truncate text-xs text-muted-foreground">Operações · Napse</p>
          </div>
          <button
            type="button"
            onClick={() => toast.info("Sair — em breve")}
            className="rounded-md p-1.5 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            aria-label="Sair"
          >
            <LogOut className="size-4" />
          </button>
        </div>
      </div>
    </aside>
  );
}
