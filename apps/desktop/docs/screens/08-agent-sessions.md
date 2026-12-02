# UI-08-AGENT-SESSIONS — Agent Sessions / Execution Monitor

**Rota:** `/sessions` e `/sessions/:runId`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Permitir observar agentes de código enquanto trabalham, com evidência de processo e alterações.

## 2. Layout e hierarquia visual

Painel de sessões; status e duração; transcript/log stream; terminal/PTY view; tool calls; file changes; Git branch/worktree; commits; tests; token/cost usage; checkpoints; errors; controls.

## 3. Dados e origem

AgentRun, ProcessHandle, TerminalChunk, ToolExecution, Worktree, GitStatus, Artifact, Trace, CostRecord.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Abrir sessão; enviar instrução/handoff; pause/resume/cancel/retry; abrir terminal; inspecionar diff; abrir PR; anexar evidências.

## 5. Regras de negócio específicas

Somente estados emitidos pelo runtime. Não inferir “concluído” por ausência de logs. PTY no Main process; output sanitizado/limitado. Um agente por worktree de escrita.

## 6. Estados da tela

Runtime disconnected: nenhuma sessão fictícia. Stream caiu: indicar reconexão e último cursor. Process crashed: preservar logs e exit code.

## 7. Eventos e telemetria

agent_run.started/logged/tool_called/checkpointed/failed/completed; process.exited; git.changed.

## 8. Permissões e segurança

Controles de processo e arquivos exigem grant. Kill/cancel é ação auditada.

## 9. Critérios de aceite

AC-SESSION-01: output em tempo real é correlacionado ao run. AC-SESSION-02: arquivos/branch são dados reais. AC-SESSION-03: cancelamento encerra processo ou reporta falha.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
