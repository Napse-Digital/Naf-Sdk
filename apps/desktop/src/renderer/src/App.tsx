import { useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import type { DeliveryProfile, GitStatus, IntakeEnvironment, IntakePreview, IntakeRiskLevel, ProviderHealth, ProviderSummary, PullRequestDisposition, TaskRecord, TaskStatus, WorkspaceInfo } from '../../shared/contracts'
import GitHubIntegrationPage from './GitHubIntegrationPage'

type PageKey = 'overview' | 'todo' | 'intake' | 'projects' | 'operations' | 'agents' | 'agent-session' | 'agent-chat' | 'review' | 'repositories' | 'branches' | 'organization' | 'customers' | 'knowledge' | 'decisions' | 'approvals' | 'providers' | 'mcp' | 'integrations' | 'governance' | 'quality' | 'finance' | 'assets' | 'settings'
const navGroups: { label: string; items: { key: PageKey; label: string; glyph: string }[] }[] = [
  { label: 'WORK', items: [{ key: 'overview', label: 'Visão geral', glyph: '⌂' }, { key: 'todo', label: 'Todo', glyph: '☷' }, { key: 'intake', label: 'Intake de missões', glyph: '⇢' }, { key: 'projects', label: 'Projetos', glyph: '▦' }, { key: 'operations', label: 'Operações', glyph: '◷' }, { key: 'customers', label: 'Clientes e comercial', glyph: '◉' }] },
  { label: 'ENGINEERING', items: [{ key: 'agents', label: 'Agentes', glyph: '✳' }, { key: 'agent-session', label: 'Execuções', glyph: '⌁' }, { key: 'agent-chat', label: 'Conversas', glyph: '◫' }, { key: 'review', label: 'Review Center', glyph: '⑂' }, { key: 'repositories', label: 'Repositórios', glyph: '⌘' }, { key: 'branches', label: 'Branches e worktrees', glyph: '⑂' }] },
  { label: 'ORGANIZATION', items: [{ key: 'organization', label: 'Organização', glyph: '⌘' }, { key: 'knowledge', label: 'Conhecimento', glyph: '▤' }, { key: 'decisions', label: 'Decisões', glyph: '◇' }, { key: 'approvals', label: 'Aprovações', glyph: '✓' }, { key: 'finance', label: 'Financeiro', glyph: '$' }, { key: 'assets', label: 'Ativos e capacidades', glyph: '⬡' }] },
  { label: 'CONTROL', items: [{ key: 'providers', label: 'Modelos e provedores', glyph: '◌' }, { key: 'mcp', label: 'MCP e ferramentas', glyph: '⌘' }, { key: 'integrations', label: 'Integrações / GitHub', glyph: '↗' }, { key: 'governance', label: 'Governança', glyph: '⛨' }, { key: 'quality', label: 'Qualidade e incidentes', glyph: '⚑' }, { key: 'settings', label: 'Configurações', glyph: '⚙' }] }
]
const pageTitles: Record<PageKey, string> = {
  overview: 'Visão geral', todo: 'Todo', intake: 'Intake de missões', projects: 'Projetos', operations: 'Operações', agents: 'Agentes', 'agent-session': 'Execuções de agentes', 'agent-chat': 'Conversas com agentes', review: 'Review Center', repositories: 'Repositórios', branches: 'Branches e worktrees', organization: 'Organização', customers: 'Clientes e comercial', knowledge: 'Conhecimento', decisions: 'Decisões', approvals: 'Aprovações', providers: 'Modelos e provedores', mcp: 'MCP e ferramentas', integrations: 'Integrações / GitHub', governance: 'Governança', quality: 'Qualidade e incidentes', finance: 'Financeiro', assets: 'Ativos e capacidades', settings: 'Configurações'
}
const statusLabels: Record<TaskStatus, string> = { backlog: 'Backlog', ready: 'Pronta', in_progress: 'Em andamento', blocked: 'Bloqueada', review: 'Em revisão', done: 'Concluída', cancelled: 'Cancelada' }

export default function App() {
  const [page, setPage] = useState<PageKey>('overview')
  const [workspace, setWorkspace] = useState<WorkspaceInfo | null>(null)
  const [git, setGit] = useState<GitStatus | null>(null)
  const [version, setVersion] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [search, setSearch] = useState('')

  async function refreshWorkspace() {
    const current = await window.napse.workspace.current()
    setWorkspace(current)
    if (current) setGit(await window.napse.git.status())
    else setGit(null)
  }
  useEffect(() => { void refreshWorkspace(); void window.napse.app.version().then(setVersion) }, [])
  async function chooseWorkspace(initialize = false) {
    try {
      setBusy(true)
      const selected = initialize ? await window.napse.workspace.initialize() : await window.napse.workspace.select()
      if (selected) { await refreshWorkspace(); setNotice(initialize ? 'Workspace Napse inicializado.' : 'Repositório conectado.') }
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Não foi possível conectar o repositório.') }
    finally { setBusy(false) }
  }

  const allItems = useMemo(() => navGroups.flatMap((group) => group.items), [])
  const filteredItems = allItems.filter((item) => item.label.toLowerCase().includes(search.toLowerCase()))

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand-row"><div className="brand-mark">N</div><div><div className="brand-title">NAPSE</div><div className="brand-subtitle">DIGITAL CONTROL PLANE</div></div><span className="sidebar-more">•••</span></div>
      <button className="workspace-switcher" onClick={() => void chooseWorkspace(false)}><span className="workspace-icon">⌘</span><span className="workspace-copy"><strong>{workspace?.name ?? 'Selecionar workspace'}</strong><small>{workspace ? (workspace.napseInitialized ? 'Workspace ativo' : 'Git conectado · setup pendente') : 'Nenhum repositório conectado'}</small></span><span className="chevron">⌄</span></button>
      <div className="nav-search"><span>⌕</span><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Buscar ou ir para..." /><kbd>⌘ K</kbd></div>
      <nav className="main-nav">
        {search ? <div className="nav-group"><div className="nav-group-label">RESULTADOS</div>{filteredItems.map((item) => <NavButton key={item.key} item={item} active={page === item.key} onClick={() => { setPage(item.key); setSearch('') }} />)}</div> : navGroups.map((group) => <div className="nav-group" key={group.label}><div className="nav-group-label">{group.label}</div>{group.items.map((item) => <NavButton key={item.key} item={item} active={page === item.key} onClick={() => setPage(item.key)} />)}</div>)}
      </nav>
      <div className="sidebar-footer"><div className="connection-line"><span className={`status-dot ${workspace ? 'online' : ''}`}></span><span>{workspace ? 'Git workspace ativo' : 'Aguardando conexão Git'}</span></div><div className="user-row"><div className="user-avatar">N</div><div><strong>Controlador</strong><small>Napse Digital v{version || '0.1.0'}</small></div><span className="sidebar-more">•••</span></div></div>
    </aside>
    <main className="main-area">
      <header className="topbar"><div className="breadcrumbs"><span>NAPSE</span><span className="crumb-sep">/</span><strong>{pageTitles[page]}</strong></div><div className="topbar-actions"><div className="sync-pill"><span className={`status-dot ${workspace ? 'online' : ''}`}></span>{git ? (git.isClean ? 'Working tree limpo' : `${git.staged.length + git.unstaged.length + git.untracked.length} alterações locais`) : 'Git desconectado'}</div><button className="icon-button" title="Atualizar" onClick={() => void refreshWorkspace()}>↻</button><button className="new-button" onClick={() => setPage('todo')}>＋ Nova tarefa</button></div></header>
      <div className="page-content">
        {notice && <div className="notice" role="status">{notice}<button onClick={() => setNotice('')}>Fechar</button></div>}
        {page === 'overview' && <Overview workspace={workspace} git={git} onConnect={() => void chooseWorkspace(false)} onInitialize={() => void chooseWorkspace(true)} onNavigate={setPage} />}
        {page === 'todo' && <TodoPage workspace={workspace} onInitialize={() => void chooseWorkspace(true)} />}
        {page === 'repositories' && <RepositoriesPage workspace={workspace} git={git} onConnect={() => void chooseWorkspace(false)} onInitialize={() => void chooseWorkspace(true)} onRefresh={() => void refreshWorkspace()} />}
        {page === 'providers' && <ProvidersPage />}
        {page === 'integrations' && <GitHubIntegrationPage />}
        {page === 'intake' && <IntakePage />}
        {page === 'settings' && <SettingsPage onInitialize={() => void chooseWorkspace(true)} />}
        {!['overview', 'todo', 'intake', 'repositories', 'providers', 'integrations', 'settings'].includes(page) && <PlaceholderPage page={page} onNavigate={setPage} />}
      </div>
    </main>
    {busy && <div className="busy-overlay"><div className="spinner"/>Processando…</div>}
  </div>
}

function NavButton({ item, active, onClick }: { item: { key: PageKey; label: string; glyph: string }; active: boolean; onClick: () => void }) {
  return <button className={`nav-item ${active ? 'active' : ''}`} onClick={onClick}><span className="nav-glyph">{item.glyph}</span><span>{item.label}</span></button>
}
function PageHeading({ eyebrow, title, description, actions }: { eyebrow?: string; title: string; description: string; actions?: ReactNode }) {
  return <div className="page-heading"><div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1><p>{description}</p></div>{actions && <div className="heading-actions">{actions}</div>}</div>
}
function Overview({ workspace, git, onConnect, onInitialize, onNavigate }: { workspace: WorkspaceInfo | null; git: GitStatus | null; onConnect: () => void; onInitialize: () => void; onNavigate: (page: PageKey) => void }) {
  const [tasks, setTasks] = useState<TaskRecord[]>([])
  useEffect(() => { if (workspace?.napseInitialized) void window.napse.tasks.list().then(setTasks).catch(() => setTasks([])) }, [workspace])
  const pending = tasks.filter((task) => !['done', 'cancelled'].includes(task.status)).length
  return <>
    <PageHeading eyebrow="NAPSE DIGITAL / ORGANIZAÇÃO" title="A organização, em uma visão." description="Acompanhe o estado real da Napse, as atividades e as capacidades em operação. Indicadores só aparecem quando há fonte conectada." actions={<button className="secondary-button" onClick={onConnect}>Conectar repositório</button>} />
    {!workspace && <div className="setup-banner"><div className="setup-icon">⌘</div><div className="setup-copy"><strong>Conecte o repositório canônico da Napse</strong><p>O Git mantém as tarefas e os registros organizacionais. O painel será preenchido a partir dos dados do workspace, sem métricas fictícias.</p><div className="button-row"><button className="primary-button" onClick={onConnect}>Selecionar repositório Git</button><button className="secondary-button" onClick={onInitialize}>Criar workspace Napse</button></div></div></div>}
    {workspace && !workspace.napseInitialized && <div className="setup-banner"><div className="setup-icon">!</div><div className="setup-copy"><strong>O repositório está conectado, mas ainda não tem a estrutura Napse.</strong><p>Inicialize o diretório .napse/ para começar a versionar tarefas, projetos, missões e decisões.</p><button className="primary-button" onClick={onInitialize}>Inicializar workspace</button></div></div>}
    <div className="metric-grid"><Metric label="TAREFAS ABERTAS" value={workspace?.napseInitialized ? String(pending) : '—'} hint={workspace?.napseInitialized ? 'Registros no Git' : 'Fonte não conectada'} /><Metric label="ALTERAÇÕES LOCAIS" value={git ? String(git.staged.length + git.unstaged.length + git.untracked.length) : '—'} hint={git ? (git.isClean ? 'Working tree limpa' : 'Ainda não commitadas') : 'Git indisponível'} /><Metric label="AGENTES ATIVOS" value="—" hint="Runtime ainda não conectado" /><Metric label="APROVAÇÕES PENDENTES" value="—" hint="Governança ainda não conectada" /></div>
    <div className="section-header"><div><h2>Estado operacional</h2><p>Somente informações sustentadas por registros conectados.</p></div><button className="text-button" onClick={() => onNavigate('todo')}>Abrir Todo →</button></div>
    <div className="overview-grid"><div className="panel"><div className="panel-head"><div><h3>Atividade recente</h3><span>Eventos observáveis do workspace</span></div><span className="muted-tag">Git</span></div>{git?.isClean ? <EmptyState title="Nenhuma alteração local" detail="O working tree não apresenta arquivos modificados ou não rastreados." /> : git ? <div className="activity-list">{[...git.staged, ...git.unstaged, ...git.untracked].slice(0, 8).map((file) => <div className="activity-row" key={file}><span className="file-bullet">•</span><span>{file}</span><small>Alteração local</small></div>)}</div> : <EmptyState title="Sem fonte conectada" detail="Conecte o Git para consultar a atividade real." />}</div><div className="panel"><div className="panel-head"><div><h3>Execução e inteligência</h3><span>Agentes, modelos e ferramentas</span></div><button className="text-button" onClick={() => onNavigate('agents')}>Ver agentes →</button></div><EmptyState title="Nenhum runtime de agente conectado" detail="A interface de execução está prevista. Os estados não serão simulados nem inferidos sem integração." /></div></div>
  </>
}
function Metric({ label, value, hint }: { label: string; value: string; hint: string }) { return <div className="metric-card"><div className="metric-label">{label}</div><div className="metric-value">{value}</div><div className="metric-hint">{hint}</div></div> }
function EmptyState({ title, detail }: { title: string; detail: string }) { return <div className="empty-state"><div className="empty-symbol">○</div><strong>{title}</strong><p>{detail}</p></div> }

type IntakeTaskDraft = { key: string; repository: string; title: string; objective: string; criteria: string; dependencies: string[] }

function IntakePage() {
  const [missionTitle, setMissionTitle] = useState('Nova missão Napse')
  const [missionObjective, setMissionObjective] = useState('')
  const [tasks, setTasks] = useState<IntakeTaskDraft[]>([
    { key: 'task_1', repository: 'Napse-Digital/Naf-Sdk', title: '', objective: '', criteria: '', dependencies: [] }
  ])
  const [nextTaskId, setNextTaskId] = useState(2)
  const [risk, setRisk] = useState<IntakeRiskLevel>('medium')
  const [profile, setProfile] = useState<DeliveryProfile>('standard')
  const [pr, setPr] = useState<PullRequestDisposition>('required')
  const [environment, setEnvironment] = useState<IntakeEnvironment>('development')
  const [preview, setPreview] = useState<IntakePreview | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function updateTask(index: number, patch: Partial<IntakeTaskDraft>) {
    setTasks((current) => current.map((task, i) => i === index ? { ...task, ...patch } : task))
    setPreview(null)
  }
  function addTask() {
    setTasks((current) => [...current, {
      key: `task_${nextTaskId}`, repository: '', title: '', objective: '', criteria: '', dependencies: []
    }])
    setNextTaskId((value) => value + 1)
    setPreview(null)
  }
  function removeTask(key: string) {
    setTasks((current) => current.filter((task) => task.key !== key).map((task) => ({
      ...task, dependencies: task.dependencies.filter((dependency) => dependency !== key)
    })))
    setPreview(null)
  }
  async function generatePreview() {
    try {
      setLoading(true)
      setError('')
      setPreview(null)
      const result = await window.napse.intake.preview({
        mission_title: missionTitle,
        mission_objective: missionObjective,
        source: 'desktop',
        tasks: tasks.map((task) => ({
          task_key: task.key,
          repository: task.repository,
          title: task.title,
          objective: task.objective,
          acceptance_criteria: task.criteria.split(/\r?\n/).map((item) => item.trim()).filter(Boolean),
          dependencies: task.dependencies,
          risk_level: risk,
          delivery_profile: profile,
          pr_disposition: isMultiRepo ? 'multi_repo' : pr,
          target_environment: environment
        }))
      })
      setPreview(result)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Não foi possível gerar a prévia no NAF.')
    } finally {
      setLoading(false)
    }
  }
  const repositoryCount = new Set(tasks.map((task) => task.repository.trim()).filter(Boolean)).size
  const isMultiRepo = repositoryCount > 1
  const ready = missionTitle.trim().length >= 3 && missionObjective.trim().length > 0 &&
    tasks.length > 0 && tasks.every((task) => task.repository.trim().length > 0 &&
      task.title.trim().length >= 3 && task.objective.trim().length > 0 &&
      task.criteria.split(/\r?\n/).some((item) => item.trim()))

  return <>
    <PageHeading eyebrow="WORK / INTAKE" title="Analisar antes de criar." description="Transforme uma demanda em uma proposta estruturada. O NAF classifica risco, perfil, PR, dependências e quality gates antes de qualquer escrita no GitHub." />
    <div className="module-layout">
      <section className="panel">
        <div className="panel-head"><div><h3>Proposta da missão</h3><span>QG0 · prévia sem efeitos externos</span></div><span className="muted-tag">NAF</span></div>
        <label>Nome da missão<input value={missionTitle} onChange={(e) => { setMissionTitle(e.target.value); setPreview(null) }} maxLength={180} /></label>
        <label>Objetivo da missão<textarea value={missionObjective} onChange={(e) => { setMissionObjective(e.target.value); setPreview(null) }} rows={3} placeholder="Qual resultado precisa existir ao final?" /></label>
        <div className="section-header"><div><h2>Unidades de trabalho</h2><p>Cada tarefa gera uma Issue no repositório responsável.</p></div><button className="secondary-button compact" onClick={addTask}>＋ Adicionar tarefa</button></div>
        {tasks.map((task, index) => <div className="panel" key={task.key}>
          <div className="panel-head"><div><h3>Tarefa {index + 1}</h3><span>{task.key}</span></div>{tasks.length > 1 && <button className="text-button" onClick={() => removeTask(task.key)}>Remover</button>}</div>
          <label>Repositório (owner/name)<input value={task.repository} onChange={(e) => updateTask(index, { repository: e.target.value })} /></label>
          <label>Título da tarefa<input value={task.title} onChange={(e) => updateTask(index, { title: e.target.value })} maxLength={160} /></label>
          <label>Resultado esperado<textarea value={task.objective} onChange={(e) => updateTask(index, { objective: e.target.value })} rows={2} /></label>
          <label>Critérios de aceite (um por linha)<textarea value={task.criteria} onChange={(e) => updateTask(index, { criteria: e.target.value })} rows={2} placeholder="Ex.: Contrato validado por testes automatizados" /></label>
          {tasks.length > 1 && <label>Depende de (selecione uma ou mais tarefas)<select multiple value={task.dependencies} onChange={(e) => updateTask(index, { dependencies: Array.from(e.target.selectedOptions).map((option) => option.value) })}>{tasks.filter((other) => other.key !== task.key).map((other) => <option key={other.key} value={other.key}>{other.key} · {other.title || other.repository || 'Tarefa sem título'}</option>)}</select></label>}
        </div>)}
        <div className="section-header"><div><h2>Política de entrega</h2><p>Aplicada a cada tarefa; o NAF pode elevar o rigor.</p></div></div>
        <div className="settings-list">
          <div className="settings-row"><div><strong>Risco</strong><p>Impacto potencial da mudança.</p></div><select value={risk} onChange={(e) => { setRisk(e.target.value as IntakeRiskLevel); setPreview(null) }}><option value="low">Baixo</option><option value="medium">Médio</option><option value="high">Alto</option><option value="critical">Crítico</option></select></div>
          <div className="settings-row"><div><strong>Perfil de entrega</strong><p>Profundidade mínima dos gates.</p></div><select value={profile} onChange={(e) => { setProfile(e.target.value as DeliveryProfile); setPreview(null) }}><option value="rapid">Rapid</option><option value="standard">Standard</option><option value="strict">Strict</option></select></div>
          <div className="settings-row"><div><strong>Disposição de PR</strong><p>Para missão com múltiplos repositórios, o NAF exige estratégia multi-repo.</p></div><select value={pr} onChange={(e) => { setPr(e.target.value as PullRequestDisposition); setPreview(null) }} disabled={isMultiRepo}><option value="none">Nenhum</option><option value="draft">Draft</option><option value="required">Obrigatório</option><option value="multi_repo">Multi-repositório</option></select></div>
          <div className="settings-row"><div><strong>Ambiente alvo</strong><p>Contexto de entrega previsto.</p></div><select value={environment} onChange={(e) => { setEnvironment(e.target.value as IntakeEnvironment); setPreview(null) }}><option value="local">Local</option><option value="development">Desenvolvimento</option><option value="staging">Staging</option><option value="production">Produção</option></select></div>
        </div>
        {error && <div className="error-banner" role="alert">{error}</div>}
        <div className="modal-actions"><button className="primary-button" onClick={() => void generatePreview()} disabled={loading || !ready}>{loading ? 'Analisando no NAF…' : 'Gerar prévia de intake'}</button></div>
      </section>
      <section className="panel dependency-panel">
        <div className="panel-head"><div><h3>Limite de autoridade</h3><span>O intake não executa nem grava.</span></div><span className="muted-tag">READ ONLY</span></div>
        <ul className="requirement-list">
          <li>Classificação e plano são gerados pelo NAF.</li>
          <li>Dependências formam um DAG; tarefas independentes podem compartilhar uma camada paralela.</li>
          <li>Issues e Project #1 não são alterados nesta etapa.</li>
          <li>Acesso aos repositórios e ao Project permanece não verificado.</li>
          <li>Qualquer escrita futura exige aprovação e adapter autenticado.</li>
        </ul>
      </section>
    </div>
    {preview && <section className="panel">
      <div className="panel-head"><div><h3>Resultado da análise</h3><span>Prévia recebida e validada pelo processo principal</span></div><span className="connected-badge">PREVIEW VÁLIDO</span></div>
      <div className="repo-stats">
        <div><small>PERFIL MAIS RIGOROSO</small><strong>{preview.plan.tasks.map((task) => task.effective_delivery_profile).sort((a, b) => ['rapid', 'standard', 'strict'].indexOf(b) - ['rapid', 'standard', 'strict'].indexOf(a))[0]}</strong></div>
        <div><small>REPOSITÓRIOS</small><strong>{preview.plan.repositories.length}</strong></div>
        <div><small>HASH DO PLANO</small><strong>{preview.plan_hash.slice(0, 12)}…</strong></div>
        <div><small>POLICY</small><strong>{preview.plan.policy_version}</strong></div>
      </div>
      <div className="section-header"><div><h2>Paralelismo da missão</h2><p>Camadas derivadas das dependências declaradas.</p></div></div>
      <div className="activity-list">{preview.plan.parallel_groups.map((group, index) => <div className="activity-row" key={index}><span className="file-bullet">{index + 1}</span><span>{group.join(' · ')}</span><small>{group.length > 1 ? 'Paralelo' : 'Camada'}</small></div>)}</div>
      {preview.plan.tasks.map((task) => <div className="panel" key={task.task_key}>
        <div className="panel-head"><div><h3>{task.title}</h3><span>{task.repository} · {task.task_key}</span></div><span className="muted-tag">{task.effective_pr_disposition}</span></div>
        <div className="repo-stats">
          <div><small>PERFIL</small><strong>{task.effective_delivery_profile}</strong></div>
          <div><small>RISCO</small><strong>{task.risk_level}</strong></div>
          <div><small>AMBIENTE</small><strong>{task.target_environment}</strong></div>
          <div><small>AUTO-MERGE</small><strong>Não autorizado</strong></div>
        </div>
        <div className="activity-list">{task.required_quality_gates.map((gate) => <div className="activity-row" key={gate}><span className="file-bullet">✓</span><span>{gate}</span><small>Gate</small></div>)}</div>
        {task.required_human_approvals.length > 0 && <><div className="section-header"><div><h2>Aprovações desta tarefa</h2><p>Autorização ainda pendente.</p></div></div><div className="activity-list">{task.required_human_approvals.map((approval) => <div className="activity-row" key={approval}><span className="file-bullet">•</span><span>{approval}</span><small>Pendente</small></div>)}</div></>}
        {task.policy_adjustments.map((adjustment) => <p className="provider-message" key={adjustment}>{adjustment}</p>)}
      </div>)}
      <div className="section-header"><div><h2>Aprovações requeridas</h2><p>Não são concedidas automaticamente.</p></div></div>
      <div className="activity-list">{preview.plan.required_human_approvals.map((approval) => <div className="activity-row" key={approval}><span className="file-bullet">•</span><span>{approval}</span><small>Pendente</small></div>)}</div>
      <div className="info-panel"><strong>Sem escrita no GitHub</strong><p>Esta prévia não criou Issue nem item no Project #1. Repositório: {preview.repository_access_status}. Project: {preview.project_access_status}. Auto-merge autorizado: não.</p></div>
    </section>}
  </>
}

function TodoPage({ workspace, onInitialize }: { workspace: WorkspaceInfo | null; onInitialize: () => void }) {
  const [tasks, setTasks] = useState<TaskRecord[]>([])
  const [showCreate, setShowCreate] = useState(false)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState<'urgent' | 'high' | 'medium' | 'low' | 'none'>('medium')
  const [criteria, setCriteria] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  async function refresh() { if (workspace?.napseInitialized) setTasks(await window.napse.tasks.list()) }
  useEffect(() => { void refresh().catch((e) => setError(e instanceof Error ? e.message : 'Falha ao carregar tarefas.')) }, [workspace])
  async function create() {
    try { setLoading(true); setError(''); await window.napse.tasks.create({ title, description, priority, acceptanceCriteria: criteria.split('\n').map((item) => item.trim()).filter(Boolean) }); setTitle(''); setDescription(''); setCriteria(''); setShowCreate(false); await refresh() }
    catch (e) { setError(e instanceof Error ? e.message : 'Não foi possível criar a tarefa.') }
    finally { setLoading(false) }
  }
  async function changeStatus(id: string, status: TaskStatus) { try { await window.napse.tasks.updateStatus({ id, status }); await refresh(); setError('') } catch (e) { setError(e instanceof Error ? e.message : 'Transição não permitida.'); await refresh() } }
  const grouped = (['backlog', 'ready', 'in_progress', 'blocked', 'review', 'done', 'cancelled'] as TaskStatus[]).map((status) => ({ status, items: tasks.filter((task) => task.status === status) }))
  return <>
    <PageHeading eyebrow="WORK / EXECUÇÃO" title="Todo" description="Tarefas versionadas no repositório Git. O estado do working tree é visível no módulo Repositórios; nenhuma tarefa é persistida apenas em banco local." actions={<button className="primary-button" onClick={() => setShowCreate(true)} disabled={!workspace?.napseInitialized}>＋ Criar tarefa</button>} />
    {!workspace && <div className="setup-banner"><div className="setup-icon">⌘</div><div className="setup-copy"><strong>Conecte o Git para carregar o Todo.</strong><p>As tarefas são arquivos Markdown com metadados YAML em .napse/tasks/.</p></div></div>}
    {workspace && !workspace.napseInitialized && <div className="setup-banner"><div className="setup-icon">!</div><div className="setup-copy"><strong>Inicialize o workspace antes de criar tarefas.</strong><p>Isso cria a estrutura versionada sem sobrescrever arquivos existentes.</p><button className="primary-button" onClick={onInitialize}>Inicializar workspace</button></div></div>}
    {error && <div className="error-banner">{error}</div>}
    {workspace?.napseInitialized && <div className="todo-toolbar"><div className="view-switch"><button className="selected">Board</button><button onClick={() => setError('A visualização em lista está documentada e será ativada no próximo incremento.')}>Lista</button></div><div className="todo-count">{tasks.length} tarefas · fonte: .napse/tasks</div><button className="secondary-button compact" onClick={() => void refresh()}>↻ Atualizar</button></div>}
    {workspace?.napseInitialized && tasks.length === 0 && <EmptyState title="Seu backlog está vazio" detail="Crie a primeira tarefa. Ela será salva como Markdown no repositório selecionado." />}
    {workspace?.napseInitialized && tasks.length > 0 && <div className="board-grid">{grouped.map((group) => <div className="board-column" key={group.status}><div className="column-title"><span className={`column-dot ${group.status}`} />{statusLabels[group.status]}<span className="column-count">{group.items.length}</span></div>{group.items.map((task) => <article className="task-card" key={task.id}><div className="task-card-top"><span className={`priority priority-${task.priority}`}>{task.priority.toUpperCase()}</span><span className="task-id">{task.id}</span></div><strong>{task.title}</strong><p>{task.description || 'Sem descrição.'}</p><div className="task-card-bottom"><span className="task-source">{task.sourcePath}</span><select value={task.status} onChange={(event) => void changeStatus(task.id, event.target.value as TaskStatus)} aria-label={`Status de ${task.title}`}>{Object.entries(statusLabels).map(([value, label]) => <option key={value} value={value} disabled={value === 'done' && !task.canComplete}>{label}{value === 'done' && !task.canComplete ? ' · gate pendente' : ''}</option>)}</select></div></article>)}</div>)}</div>}
    {showCreate && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setShowCreate(false) }}><div className="modal"><div className="modal-head"><div><div className="eyebrow">NOVA TAREFA</div><h2>Criar no Git</h2></div><button className="icon-button" onClick={() => setShowCreate(false)}>×</button></div><label>Título<input autoFocus value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Ex.: Documentar conector MCP" maxLength={180} /></label><label>Contexto<textarea value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Descreva o problema e o resultado esperado..." rows={4} /></label><label>Critérios de aceite<textarea value={criteria} onChange={(e) => setCriteria(e.target.value)} placeholder="Um critério por linha (opcional na criação; obrigatório para concluir)" rows={3} /></label><label>Prioridade<select value={priority} onChange={(e) => setPriority(e.target.value as typeof priority)}><option value="urgent">Urgente</option><option value="high">Alta</option><option value="medium">Média</option><option value="low">Baixa</option><option value="none">Sem prioridade</option></select></label><div className="modal-note">Será criado um arquivo .napse/tasks/task_*.md no working tree. O commit permanece sob controle do usuário.</div><div className="modal-actions"><button className="secondary-button" onClick={() => setShowCreate(false)}>Cancelar</button><button className="primary-button" onClick={() => void create()} disabled={!title.trim() || loading}>{loading ? 'Salvando…' : 'Criar tarefa'}</button></div></div></div>}
  </>
}

function RepositoriesPage({ workspace, git, onConnect, onInitialize, onRefresh }: { workspace: WorkspaceInfo | null; git: GitStatus | null; onConnect: () => void; onInitialize: () => void; onRefresh: () => void }) {
  return <><PageHeading eyebrow="ENGINEERING / SOURCE CONTROL" title="Repositórios" description="Conecte os repositórios locais, inspecione o estado Git e acompanhe a base de trabalho do duplo digital." actions={<button className="primary-button" onClick={onConnect}>＋ Conectar repositório</button>} />{!workspace ? <EmptyState title="Nenhum repositório conectado" detail="Selecione uma pasta que já seja um repositório Git ou inicialize um workspace novo." /> : <><div className="repo-card"><div className="repo-card-heading"><div className="repo-icon">⌘</div><div><h3>{workspace.name}</h3><p className="path-text">{workspace.path}</p></div><span className="connected-badge">Conectado</span></div><div className="repo-stats"><div><small>BRANCH</small><strong>{git?.branch ?? '—'}</strong></div><div><small>ESTADO</small><strong>{git?.isClean ? 'Limpo' : 'Alterações locais'}</strong></div><div><small>AHEAD</small><strong>{git?.ahead ?? '—'}</strong></div><div><small>BEHIND</small><strong>{git?.behind ?? '—'}</strong></div></div><div className="repo-actions"><button className="secondary-button" onClick={onRefresh}>Atualizar status</button>{!workspace.napseInitialized && <button className="primary-button" onClick={onInitialize}>Inicializar estrutura Napse</button>}</div></div><div className="panel"><div className="panel-head"><div><h3>Working tree</h3><span>Arquivos alterados detectados pelo Git</span></div><span className="muted-tag">{git?.isClean ? 'CLEAN' : 'DIRTY'}</span></div>{!git || git.isClean ? <EmptyState title="Nenhuma alteração detectada" detail="O diretório de trabalho está limpo ou o status não está disponível." /> : <div className="activity-list">{[...git.staged.map((f) => ({ f, status: 'Staged' })), ...git.unstaged.map((f) => ({ f, status: 'Modificado' })), ...git.untracked.map((f) => ({ f, status: 'Não rastreado' }))].map((item) => <div className="activity-row" key={`${item.f}-${item.status}`}><span className="file-bullet">•</span><span>{item.f}</span><small>{item.status}</small></div>)}</div>}</div></>}</>
}

function ProvidersPage() {
  const [providers, setProviders] = useState<ProviderSummary[]>([])
  const [health, setHealth] = useState<Record<string, ProviderHealth>>({})
  const [keys, setKeys] = useState<Record<string, string>>({})
  const [models, setModels] = useState<Record<string, string>>({})
  const [testing, setTesting] = useState<string | null>(null)
  const [error, setError] = useState('')
  useEffect(() => { void window.napse.providers.list().then(setProviders) }, [])
  async function save(provider: ProviderSummary) {
    try { const updated = await window.napse.providers.save({ ...provider, apiKey: keys[provider.id] ?? '', defaultModel: models[provider.id] || provider.defaultModel }); setProviders((current) => current.map((p) => p.id === updated.id ? updated : p)); setKeys((current) => ({ ...current, [provider.id]: '' })); setError('Configuração salva no perfil local. A credencial foi enviada ao processo principal para criptografia.'); }
    catch (e) { setError(e instanceof Error ? e.message : 'Falha ao salvar provedor.') }
  }
  async function test(provider: ProviderSummary) {
    setTesting(provider.id); setError('')
    try { const result = await window.napse.providers.test(provider.id); setHealth((current) => ({ ...current, [provider.id]: result })) }
    catch (e) { setError(e instanceof Error ? e.message : 'Falha ao testar provedor.') }
    finally { setTesting(null) }
  }
  return <><PageHeading eyebrow="CONTROL / MODEL ROUTING" title="Modelos e provedores" description="Conecte runtimes locais e APIs externas. Credenciais são mantidas no cofre criptografado do sistema operacional e nunca no Git." />{error && <div className="notice">{error}<button onClick={() => setError('')}>Fechar</button></div>}<div className="provider-grid">{providers.map((provider) => <div className="provider-card" key={provider.id}><div className="provider-head"><div className={`provider-mark ${provider.local ? 'local' : 'cloud'}`}>{provider.local ? 'L' : 'C'}</div><div className="provider-title"><strong>{provider.name}</strong><small>{provider.local ? 'PROVEDOR LOCAL' : 'PROVEDOR EXTERNO'}</small></div><span className={`provider-status ${health[provider.id]?.ok ? 'healthy' : health[provider.id] ? 'failed' : ''}`}>{health[provider.id] ? (health[provider.id].ok ? 'Online' : 'Falha') : provider.enabled ? 'Configurado' : 'Não testado'}</span></div><label>Endpoint<input value={provider.baseUrl} readOnly /></label><label>Modelo padrão<input value={models[provider.id] ?? provider.defaultModel ?? ''} onChange={(e) => setModels((current) => ({ ...current, [provider.id]: e.target.value }))} placeholder="Nome do modelo (opcional)" /></label>{!provider.local && <label>API key<input type="password" value={keys[provider.id] ?? ''} onChange={(e) => setKeys((current) => ({ ...current, [provider.id]: e.target.value }))} placeholder={provider.apiKeyConfigured ? 'Credencial salva · digite para substituir' : 'Cole a credencial da API'} autoComplete="off" /></label>}<div className="provider-actions"><button className="secondary-button" onClick={() => void save(provider)}>Salvar</button><button className="primary-button" onClick={() => void test(provider)} disabled={testing === provider.id}>{testing === provider.id ? 'Testando…' : 'Testar conexão'}</button></div>{health[provider.id] && <p className={`provider-message ${health[provider.id].ok ? 'ok' : 'error'}`}>{health[provider.id].message}{health[provider.id].models?.length ? ` Modelos: ${health[provider.id].models?.slice(0, 5).join(', ')}` : ''}</p>}</div>)}</div><div className="info-panel"><strong>Separação importante</strong><p>O provedor entrega inferência de modelo. MCP conecta a aplicação a ferramentas, recursos e prompts externos. Configurar OpenAI ou Anthropic não concede acesso automático ao Git, filesystem ou outras ferramentas.</p></div></>
}

function SettingsPage({ onInitialize }: { onInitialize: () => void }) { return <><PageHeading eyebrow="CONTROL / APPLICATION" title="Configurações" description="Preferências locais, workspace, segurança, atualizações e configurações do aplicativo." /><div className="settings-list"><div className="settings-row"><div><strong>Workspace canônico</strong><p>Inicialize a estrutura .napse em um repositório Git.</p></div><button className="secondary-button" onClick={onInitialize}>Selecionar / inicializar</button></div><div className="settings-row"><div><strong>Credenciais</strong><p>Armazenadas com Electron safeStorage. Não são versionadas nem exportadas junto das tarefas.</p></div><span className="muted-tag">LOCAL VAULT</span></div><div className="settings-row"><div><strong>Segurança Electron</strong><p>Renderer isolado, Node desabilitado, IPC limitado por canal e validação de origem.</p></div><span className="connected-badge">ATIVO NO SHELL</span></div><div className="settings-row"><div><strong>Atualizações e releases</strong><p>Instaladores serão gerados pelo pipeline de release após configuração do repositório.</p></div><span className="muted-tag">PLANEJADO</span></div></div></> }

function PlaceholderPage({ page, onNavigate }: { page: PageKey; onNavigate: (page: PageKey) => void }) {
  const details: Record<string, { title: string; intro: string; next: string[]; dependencies: string }> = {
    projects: { title: 'Projetos', intro: 'Projetos conectam clientes, demandas, missões, entregáveis e resultados.', next: ['Lista filtrável e visualização por status', 'Detalhe com timeline, milestones, tarefas e evidências', 'Relações navegáveis para cliente, missão e repositório'], dependencies: 'Modelo canônico de Project e leitura dos arquivos versionados.' },
    operations: { title: 'Operações', intro: 'Visão do pipeline operacional da Napse e das missões em execução.', next: ['Demandas e discovery', 'Missões, workflows e dependências', 'Pausar, retomar, cancelar e replanejar com trilha de eventos'], dependencies: 'Operational Core, estados, workflow runs e auditoria.' },
    agents: { title: 'Agentes', intro: 'Catálogo e painel de acompanhamento de agentes e capacidades computacionais.', next: ['Agentes registrados, versões e owners', 'Modelo, runtime, permissões e capacidade', 'Ativar, suspender e avaliar sob política'], dependencies: 'Agent Registry e adapters de runtime. Nenhum agente é presumido ativo.' },
    'agent-chat': { title: 'Conversas com agentes', intro: 'Conversas persistentes vinculadas ao agente, tarefa, missão, contexto autorizado e provider/model selecionado.', next: ['Enviar instruções e acompanhar streaming', 'Anexar tarefa, projeto e contexto', 'Criar tarefas a partir da conversa com confirmação', 'Inspecionar tools propostas e gates de autorização'], dependencies: 'Model Provider Router, Conversation Store, Context Builder e Agent Runtime. Mensagens não concedem permissões.' },
    branches: { title: 'Branches e worktrees', intro: 'Inspecione trabalho paralelo de humanos e agentes sem misturar diretórios de execução.', next: ['Branches, ahead/behind e commits', 'Worktrees associadas a tarefas e agent runs', 'Compare, diff e estado dirty', 'Remover ou integrar worktree com proteção'], dependencies: 'Git adapter, worktree registry e Agent Runtime. Um writer por worktree.' },
    integrations: { title: 'Integrações / GitHub', intro: 'Conecte uma conta GitHub e selecione os repositórios que a Napse Digital poderá consultar ou alterar dentro de escopos autorizados.', next: ['OAuth Device Flow ou loopback redirect', 'Perfil e seleção de repositórios', 'Issues, PRs, checks e review threads', 'Escopos, rate limits, sincronização e revogação'], dependencies: 'GitHub OAuth App/GitHub App registration, token vault e GitHub REST API adapter. O Client ID deve ser configurado pelo owner; nenhum client secret pode ser embutido no binário.' },
    'agent-session': { title: 'Execuções de agentes', intro: 'Inspeção do trabalho enquanto os agentes de código estão trabalhando.', next: ['Sessões e terminais por agente', 'Stream de logs, tool calls, checkpoints e custo', 'Arquivos modificados, branch, worktree, commits e testes', 'Pausar, interromper, retomar e enviar instruções'], dependencies: 'Process supervisor, PTY, adapters CLI e correlação de eventos.' },
    review: { title: 'Review Center', intro: 'Revisão de alterações e Pull Requests antes de aceitar ou integrar resultados.', next: ['PRs, branches e checks de CI', 'Diff por arquivo, discussão e comentários', 'Análise independente de critérios, riscos e testes', 'Aprovar, solicitar mudanças ou bloquear merge'], dependencies: 'GitHub integration, Git local e evaluator. Merge exige autoridade explícita.' },
    organization: { title: 'Organização', intro: 'Mapa de entidades, relações, estrutura, recursos e estado da empresa.', next: ['Pessoas, times, clientes, projetos e recursos', 'Relações com procedência e temporalidade', 'Navegação entre realidade e evidências'], dependencies: 'Organizational Registry e projeções canônicas.' },
    customers: { title: 'Clientes e comercial', intro: 'Representação do relacionamento comercial e do ciclo de demanda até o contrato.', next: ['Clientes, contatos e interações', 'Leads, oportunidades, ofertas e contratos', 'Políticas de comunicação e dados por cliente'], dependencies: 'Customer & Market context e conectores comerciais autorizados.' },
    knowledge: { title: 'Conhecimento', intro: 'Documentos, afirmações, fontes, memórias e context packs com procedência.', next: ['Pesquisa e busca por relações', 'Claims classificados como fatos, observações, hipóteses ou interpretações', 'Context packs por domínio, projeto e capacidade', 'Conflitos, validade e freshness'], dependencies: 'Source Registry, Context Builder e camada de memória.' },
    decisions: { title: 'Decisões', intro: 'Registro de decisões organizacionais, alternativas, fundamentos e consequências.', next: ['Decisão e responsável', 'Alternativas e evidências consideradas', 'Escopo, validade, supersession e revisão'], dependencies: 'Decision Registry e Event Ledger versionados em Git.' },
    approvals: { title: 'Aprovações', intro: 'Fila de decisões humanas requeridas por política ou delegação.', next: ['Contexto, diff, evidências e risco', 'Aprovar, rejeitar ou solicitar revisão', 'Escopo da autorização e trilha imutável'], dependencies: 'Approval Service, Policy Engine e autoridade do controlador.' },
    mcp: { title: 'MCP e ferramentas', intro: 'Conexão a servidores MCP locais e remotos para disponibilizar ferramentas, recursos e prompts.', next: ['Servidores stdio e Streamable HTTP', 'Catálogo de ferramentas e schema de entrada', 'Permissões por tool, dados e contexto', 'Inspecionar chamadas, resultado, timeout e erro'], dependencies: 'MCP client SDK v2 e tool policy enforcement. Não confundir MCP com LLM provider.' },
    governance: { title: 'Governança', intro: 'Controle de identidade, policies, grants, autonomia e auditoria.', next: ['Principals humanos, agentes e integrações', 'Autonomia A0–A3 por ação/recurso/contexto', 'Concessão, expiração e revogação de grants', 'Políticas e eventos de auditoria'], dependencies: 'Authorization Service e Policy Engine. Escrita não autorizada falha fechada.' },
    quality: { title: 'Qualidade e incidentes', intro: 'Saúde de workflows, ferramentas, agentes e resultados.', next: ['Incidentes, falhas e dead letters', 'Scorecard de agentes e evals independentes', 'Correlação de logs, traces, custo e recuperação'], dependencies: 'Observability Plane, evaluator e event correlation.' },
    finance: { title: 'Financeiro', intro: 'Visibilidade econômica da Napse e custo de produção de inteligência.', next: ['Receitas, custos e margens quando fonte for conectada', 'Custo por missão, execução e resultado aprovado', 'Budgets, limites e alertas de consumo'], dependencies: 'Conectores financeiros autorizados e cost ledger. Valores não aparecem sem fonte.' },
    assets: { title: 'Ativos e capacidades', intro: 'Catálogo de capacidades reutilizáveis, skills, componentes, playbooks e templates.', next: ['Candidatos originados de execuções verificadas', 'Evals, proprietário, versão e manutenção', 'Promoção, reutilização, revisão e depreciação'], dependencies: 'Learning & Asset Plane. Promoção exige repetibilidade, evidência e owner.' }
  }
  const item = details[page]
  return <><PageHeading eyebrow="NAPSE DIGITAL / MÓDULO" title={item.title} description={item.intro} /><div className="module-layout"><div className="panel"><div className="panel-head"><div><h3>Escopo desta tela</h3><span>Requisitos da SPEC v1.0</span></div><span className="muted-tag">DOCUMENTADO</span></div><ul className="requirement-list">{item.next.map((line) => <li key={line}>{line}</li>)}</ul></div><div className="panel dependency-panel"><div className="eyebrow">DEPENDÊNCIAS</div><strong>{item.dependencies}</strong><p>Esta tela aparece na navegação, mas ainda não está conectada a um backend de produção. O scaffold não inventa registros, métricas ou estados operacionais.</p><button className="text-button" onClick={() => onNavigate('settings')}>Ver configurações →</button></div></div><div className="implementation-note"><strong>Estado de implementação</strong><span>Interface documentada · integração e regras de domínio pendentes de incrementos seguintes.</span></div></>
}
