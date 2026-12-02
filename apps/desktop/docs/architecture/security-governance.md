# Segurança, autoridade e governança

## 1. Modelo de autoridade

O controlador humano mantém autoridade sobre a representação, policies centrais, identidade e grants. Agentes podem propor; executar somente dentro de delegação explícita.

## 2. Grant tuple

`principal × action × resource × context × limits × validity_period × policy_version`

O grant identifica quem pode executar qual ação, sobre qual recurso, em qual contexto, com quais limites, até quando e sob qual versão de policy.

## 3. Autonomia

- A0: ação humana exclusiva.
- A1: agente prepara proposta e aguarda aprovação prévia.
- A2: agente executa dentro de limites autorizados e recebe auditoria posterior.
- A3: autonomia operacional restrita, de baixo risco e reversível, com monitoramento e escalonamento.
- A4: não existe.

Ações sem classe definida não ganham permissão por default. External writes, policy change, merge e commit/push relevante precisam de grants próprios.

## 4. Electron

Main privilegiado; Renderer não privilegiado. Context isolation, sandbox, Node disabled, CSP restritiva, validação IPC sender/schema, bloqueio de navegação e external links allowlisted. Usar `safeStorage` para credenciais.

## 5. Secrets

Nenhuma credencial em `.napse`, git config compartilhada, task Markdown, logs, events, prompt ou UI state persistido. Renderer vê somente se está configurada, nunca o valor secreto.

## 6. Threat model mínimo

Prompt injection em documento/Issue/PR/MCP; shell injection; path traversal; SSRF; DNS rebinding; agent runaway; credential leakage; unauthorized git write; provider data egress; race/conflict; malicious update.

## 7. Fail-safe

Policy/audit/vault indisponível bloqueia ação sensível. Provider remote não recebe dado sem egress approval. Tool não autorizada não é chamada, mesmo que o modelo a solicite.
