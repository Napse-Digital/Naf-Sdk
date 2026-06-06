"use client";

// Visão do Chat (/chat): orquestra a thread (lista rolável + input fixo no rodapé),
// digitação simulada do agente, auto-scroll, chips de sugestão e o painel de contexto
// (coluna fixa em xl+, Sheet em telas menores). Dados de lib/mocks/chat (tipados).
import { useEffect, useRef, useState } from "react";
import { Bot, PanelRight, SendHorizontal } from "lucide-react";

import {
  SUGGESTIONS,
  THREAD,
  type ChatMessage,
} from "@/lib/mocks/chat";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import {
  Sheet,
  SheetContent,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { MessageBubble } from "./message-bubble";
import { ContextPanel } from "./context-panel";

// Resposta simulada do agente (canned) — substituir por stream /v1/chat/* quando existir.
function cannedReply(id: string, createdAt: string): ChatMessage {
  return {
    id,
    role: "agent",
    content:
      "Recebido! Estou processando sua solicitação e em instantes trago o resultado consolidado.",
    createdAt,
  };
}

function TypingIndicator() {
  return (
    <div className="flex gap-3">
      <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-accent text-accent-foreground">
        <Bot className="size-4" />
      </span>
      <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-sm border border-border bg-card px-3.5 py-3">
        <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground/60 [animation-delay:-0.3s]" />
        <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground/60 [animation-delay:-0.15s]" />
        <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground/60" />
      </div>
    </div>
  );
}

export function ChatView() {
  const [messages, setMessages] = useState<ChatMessage[]>(THREAD);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [contextOpen, setContextOpen] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const seqRef = useRef(0); // gera ids estáveis sem chamada impura no render

  // Auto-scroll para o fim sempre que a thread cresce ou o agente está digitando.
  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, typing]);

  // Limpa o timer pendente ao desmontar.
  useEffect(() => () => {
    if (timerRef.current) clearTimeout(timerRef.current);
  }, []);

  function send(text: string) {
    const content = text.trim();
    if (!content || typing) return;

    const now = new Date().toISOString();
    const userMessage: ChatMessage = {
      id: `msg_local_${(seqRef.current += 1)}`,
      role: "user",
      content,
      createdAt: now,
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setTyping(true);

    timerRef.current = setTimeout(() => {
      const replyId = `msg_local_${(seqRef.current += 1)}`;
      setMessages((prev) => [...prev, cannedReply(replyId, new Date().toISOString())]);
      setTyping(false);
    }, 700);
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send(input);
    }
  }

  return (
    // Altura fixada (viewport menos a topbar h-16=4rem) para o input ancorar no rodapé.
    <main className="flex h-[calc(100svh-4rem)] min-h-0 flex-1 overflow-hidden">
      {/* Coluna central: thread rolável + input fixo no rodapé */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Barra de ações da thread (toggle do contexto em telas < xl) */}
        <div className="flex items-center justify-end border-b border-border/70 px-4 py-2 xl:hidden">
          <Sheet open={contextOpen} onOpenChange={setContextOpen}>
            <SheetTrigger
              render={
                <Button variant="outline" size="sm" aria-label="Ver contexto" />
              }
            >
              <PanelRight className="size-4" />
              Ver contexto
            </SheetTrigger>
            <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-sm">
              <SheetTitle className="sr-only">Contexto do chat</SheetTitle>
              <ContextPanel />
            </SheetContent>
          </Sheet>
        </div>

        {/* Lista de mensagens (único elemento rolável da coluna) */}
        <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto px-4 py-5 sm:px-6">
          {messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))}
          {typing && <TypingIndicator />}
        </div>

        {/* Rodapé fixo: sugestões + input (irmão da área rolável) */}
        <div className="border-t border-border/70 bg-background/85 px-4 py-3 backdrop-blur-md sm:px-6">
          <div className="mb-2.5">
            <p className="mb-1.5 text-xs font-medium text-muted-foreground">Sugestões para você</p>
            <div className="flex flex-wrap gap-2">
              {SUGGESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  onClick={() => send(suggestion)}
                  disabled={typing}
                  className="rounded-full border border-border bg-card px-3 py-1 text-xs font-medium text-muted-foreground transition-colors hover:border-primary/30 hover:bg-accent hover:text-accent-foreground disabled:pointer-events-none disabled:opacity-50"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-end gap-2">
            <Textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Digite uma mensagem para o agente…"
              rows={1}
              className="max-h-40 min-h-11 flex-1 resize-none rounded-xl bg-card"
            />
            <Button
              type="button"
              size="icon-lg"
              aria-label="Enviar mensagem"
              className="btn-glow size-11 rounded-xl"
              disabled={!input.trim() || typing}
              onClick={() => send(input)}
            >
              <SendHorizontal className="size-5" />
            </Button>
          </div>
        </div>
      </div>

      {/* Painel de contexto: coluna fixa em xl+ */}
      <aside className="hidden w-80 shrink-0 border-l border-border xl:flex">
        <ContextPanel />
      </aside>
    </main>
  );
}
