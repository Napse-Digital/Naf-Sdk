# Acceptance Matrix

| ID | Requisito | Teste/evidência | Gate |
|---|---|---|---|
| AC-I0-01 | App abre offline | E2E sem rede | I0 |
| AC-I0-02 | Selecionar repo Git | Repo temporário, status branch | I0 |
| AC-I0-03 | Inicializar `.napse/` sem overwrite | Repo com arquivo preexistente; diff | I0 |
| AC-I0-04 | Criar tarefa Git | Arquivo task frontmatter; parse de volta | I0 |
| AC-I0-05 | Atualizar tarefa | status YAML alterado; git diff | I0 |
| AC-I0-06 | Renderer isolado | Verificação de nodeIntegration/contextIsolation/IPC | I0 |
| AC-I0-07 | Provider health | Ollama/LM Studio mock + endpoints configurados | I0 |
| AC-I0-08 | Secret não vaza | Busca em renderer/files/logs/Git; teste vault | I0 |
| AC-I1-01 | GitHub auth | GitHub App Device Flow: pending/slow_down/expired/denied, access+refresh token vault e revogação | I1 |
| AC-I1-02 | PR diff | Fixture/PR real com SHA e checks | I1 |
| AC-I1-03 | Review stale | Alterar head SHA invalida review | I1 |
| AC-I2-01 | Local model streaming | Modelo local testado; chunks e cancel | I2 |
| AC-I2-02 | Sem cloud fallback | Derrubar local; verificar nenhum request externo | I2 |
| AC-I3-01 | MCP stdio | Server fixture válido/invalid stdout | I3 |
| AC-I3-02 | MCP HTTP | Streamable HTTP + invalid origin/SSRF tests | I3 |
| AC-I3-03 | Tool grant | Tool write sem grant é negada | I3 |
| AC-I4-01 | Agent observe | CLI fixture produz logs/status/tool events | I4 |
| AC-I4-02 | Worktree isolada | Dois agentes não compartilham working tree | I4 |
| AC-I5-01 | Resultado verificável | Produced vs verified vs approved distintos | I5 |
| AC-I7-01 | Revogação | Revogar grant bloqueia próxima chamada | I7 |
| AC-I8-01 | KPI provenance | Drill down até origem/evento/evidência | I8 |

Nenhum gate é fechado apenas por screenshot, mock visual ou documentação. Cada item exige teste executado em ambiente descrito.
