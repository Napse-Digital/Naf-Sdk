# UI-09-AGENT-CHAT — Agent Conversation

**Rota:** `/agents/:id/chat` ou painel contextual  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Conversar com agente sem perder vínculo com a tarefa, missão e execução.

## 2. Layout e hierarquia visual

Transcript; contexto anexado; provider/model selecionado; tool permissions indicator; composer; attachments/reference picker; run state; output/evidence panel.

## 3. Dados e origem

Conversation, Message, AgentRun, ContextPack, ModelProfile, ToolGrant, Task/Mission references.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Enviar mensagem; anexar tarefa/contexto; criar tarefa a partir de mensagem; pedir plano; delegar; interromper; salvar decisão; handoff.

## 5. Regras de negócio específicas

Mensagens não concedem permissão. Tool call continua passando pelo policy engine. External provider recebe apenas dados liberados pela egress policy.

## 6. Estados da tela

Provider offline: rascunho pode ser salvo localmente, mas não fingir resposta. Context stale: alertar e reconstruir antes de executar.

## 7. Eventos e telemetria

conversation.message_created; model.requested; model.delta; tool.proposed; approval.required.

## 8. Permissões e segurança

Conversas herdam classificação do contexto anexado, não permissões amplas.

## 9. Critérios de aceite

AC-CHAT-01: cada mensagem identifica provider/model/run. AC-CHAT-02: mensagens não elevam autonomia.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
