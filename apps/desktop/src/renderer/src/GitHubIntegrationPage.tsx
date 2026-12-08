import { useEffect, useRef, useState } from 'react'
import type {
  GitHubAuthStatus,
  GitHubDeviceFlowStart,
  GitHubRepositorySummary
} from '../../shared/contracts'

export default function GitHubIntegrationPage() {
  const [status, setStatus] = useState<GitHubAuthStatus | null>(null)
  const [clientId, setClientId] = useState('')
  const [device, setDevice] = useState<GitHubDeviceFlowStart | null>(null)
  const [repositories, setRepositories] = useState<GitHubRepositorySummary[]>([])
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const cancelled = useRef(false)

  async function refresh() {
    const next = await window.napse.github.status()
    setStatus(next)
    setClientId(next.clientId ?? '')
    if (next.connected) setRepositories(await window.napse.github.repositories())
    else setRepositories([])
  }

  useEffect(() => {
    cancelled.current = false
    void refresh().catch((reason) => setError(reason instanceof Error ? reason.message : 'Falha ao carregar GitHub.'))
    return () => {
      cancelled.current = true
      if (timer.current) clearTimeout(timer.current)
    }
  }, [])

  async function pollAgain(delaySeconds: number) {
    if (timer.current) clearTimeout(timer.current)
    timer.current = setTimeout(async () => {
      if (cancelled.current) return
      try {
        const result = await window.napse.github.pollDeviceFlow()
        if (result.status === 'pending') {
          setNotice(`Aguardando autorização no GitHub. Próxima verificação em ${result.retryAfterSeconds}s.`)
          void pollAgain(result.retryAfterSeconds)
          return
        }
        setDevice(null)
        setNotice(`GitHub conectado como @${result.profile.login}.`)
        await refresh()
      } catch (reason) {
        setDevice(null)
        setError(reason instanceof Error ? reason.message : 'Falha ao concluir autenticação GitHub.')
      }
    }, Math.max(1, delaySeconds) * 1000)
  }

  async function configureAndConnect() {
    try {
      setBusy(true)
      setError('')
      setNotice('')
      await window.napse.github.configure({ clientId })
      const challenge = await window.napse.github.startDeviceFlow()
      setDevice(challenge)
      setNotice('Insira o código de verificação na página oficial do GitHub. O Desktop fará o polling respeitando o intervalo informado.')
      await window.napse.shell.openExternal(challenge.verificationUri)
      void pollAgain(challenge.intervalSeconds)
      await refresh()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível iniciar o Device Flow.')
    } finally {
      setBusy(false)
    }
  }

  async function disconnect() {
    try {
      setBusy(true)
      await window.napse.github.disconnect()
      setDevice(null)
      setRepositories([])
      setNotice('Credenciais removidas deste dispositivo. Para revogar a autorização remota, remova o acesso do app nas configurações do GitHub.')
      await refresh()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Não foi possível desconectar GitHub.')
    } finally {
      setBusy(false)
    }
  }

  return <>
    <div className="page-heading">
      <div>
        <div className="eyebrow">CONTROL / INTEGRAÇÕES</div>
        <h1>GitHub</h1>
        <p>Autorização da GitHub App no processo Main. Tokens não são enviados ao Renderer.</p>
      </div>
      {status?.connected && <button className="secondary-button" onClick={() => void disconnect()} disabled={busy}>Desconectar</button>}
    </div>
    {error && <div className="error-banner">{error}</div>}
    {notice && <div className="notice" role="status">{notice}</div>}
    <div className="panel">
      <div className="panel-head">
        <div><h3>Autorização da GitHub App</h3><span>{status?.connected ? `Conectado como @${status.profile?.login}` : 'Desconectado'}</span></div>
        <span className="muted-tag">{status?.connected ? 'CONNECTED' : 'NOT CONNECTED'}</span>
      </div>
      {!status?.connected && <>
        <label className="field-label">GitHub App Client ID
          <input value={clientId} onChange={(event) => setClientId(event.target.value)} placeholder="Iv23..." autoComplete="off" />
        </label>
        <p className="metric-hint">O Client ID é público. A GitHub App precisa ter Device Flow habilitado e permissões de leitura de instalações/repositórios. Não use o segredo Actions ADD_TO_PROJECT_TOKEN aqui.</p>
        <button className="primary-button" onClick={() => void configureAndConnect()} disabled={busy || clientId.trim().length < 8}>{busy ? 'Conectando…' : 'Conectar com GitHub'}</button>
      </>}
      {device && <div className="setup-banner">
        <div className="setup-icon">⌁</div>
        <div className="setup-copy">
          <strong>Seu código de verificação</strong>
          <div className="device-code">{device.userCode}</div>
          <p>Expira em {new Date(device.expiresAt).toLocaleTimeString()}.</p>
          <button className="secondary-button" onClick={() => void window.napse.shell.openExternal(device.verificationUri)}>Abrir página de autorização</button>
        </div>
      </div>}
      {status?.connected && <div className="activity-list">
        <div className="activity-row"><strong>Conta</strong><span>@{status.profile?.login}</span></div>
        <div className="activity-row"><strong>Access token expira</strong><span>{status.profile?.accessTokenExpiresAt ? new Date(status.profile.accessTokenExpiresAt).toLocaleString() : '—'}</span></div>
        <div className="activity-row"><strong>Refresh token expira</strong><span>{status.profile?.refreshTokenExpiresAt ? new Date(status.profile.refreshTokenExpiresAt).toLocaleString() : 'Não fornecido'}</span></div>
      </div>}
    </div>
    {status?.connected && <div className="panel">
      <div className="panel-head"><div><h3>Repositórios autorizados</h3><span>Somente repositórios acessíveis pela instalação da GitHub App e pelo usuário conectado</span></div><button className="text-button" onClick={() => void refresh()}>↻ Atualizar</button></div>
      {repositories.length === 0 ? <div className="empty-state"><strong>Nenhum repositório retornado</strong><p>Verifique se a GitHub App está instalada na organização e se o usuário autorizado tem acesso aos repositórios.</p></div> : <div className="activity-list">
        {repositories.map((repository) => <div className="activity-row" key={repository.id}>
          <span><strong>{repository.fullName}</strong><small>{repository.private ? 'Privado' : 'Público'} · instalação {repository.installationId}</small></span>
          <span>{Object.entries(repository.permissions).map(([key, value]) => `${key}: ${value}`).join(' · ') || 'Permissões não informadas'}</span>
        </div>)}
      </div>}
    </div>}
  </>
}
