# UI-01-APP-SHELL — App Shell & Global Navigation

**Rota:** `/` + navegação global  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Ser a estrutura permanente de navegação, contexto e controle da aplicação.

## 2. Layout e hierarquia visual

Sidebar persistente; seletor de workspace; grupos Work/Engineering/Organization/Control; busca global; topbar com breadcrumb, sync/health, aprovações e quick-create; conteúdo principal; inspector contextual opcional.

## 3. Dados e origem

Workspace ativo, principals, contagem de aprovações, estado Git, health dos conectores e comandos disponíveis.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Trocar workspace; abrir busca/command palette; quick-create task/mission; abrir notificações; acessar settings; abrir links externos allowlisted.

## 5. Regras de negócio específicas

Workspace não é dado organizacional: troca de repo não altera os registros. Ações indisponíveis devem ser ocultadas/desabilitadas por capability e permission. Nenhum módulo pode exibir indicadores simulados como reais.

## 6. Estados da tela

Sem workspace: call-to-action para conectar/inicializar. Offline: manter navegação local. Erro de módulo: preservar shell e exibir retry.

## 7. Eventos e telemetria

App bootstrap, workspace.changed, connection.health_changed, notification.created.

## 8. Permissões e segurança

Permissões de UI são projeção; Core revalida autorização em toda mutação.

## 9. Critérios de aceite

AC-SHELL-01: shell abre sem internet. AC-SHELL-02: navegação mantém contexto. AC-SHELL-03: origem/health do workspace é visível.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
