import type {
  GitHubAuthProfile,
  GitHubDeviceFlowPoll,
  GitHubDeviceFlowStart,
  GitHubRepositorySummary
} from '../../shared/contracts'

export interface GitHubStoredTokens {
  accessToken: string
  refreshToken?: string
  accessTokenExpiresAt: string
  refreshTokenExpiresAt?: string
}
export interface GitHubTokenStore {
  loadTokens: () => Promise<GitHubStoredTokens | null>
  saveTokens: (tokens: GitHubStoredTokens) => Promise<void>
  clearTokens: () => Promise<void>
  loadProfile: () => Promise<GitHubAuthProfile | null>
  saveProfile: (profile: GitHubAuthProfile) => Promise<void>
  clearProfile: () => Promise<void>
}
interface DeviceCodeResponse {
  device_code?: string
  user_code?: string
  verification_uri?: string
  expires_in?: number
  interval?: number
  error?: string
  error_description?: string
}
interface AccessTokenResponse {
  access_token?: string
  refresh_token?: string
  expires_in?: number
  refresh_token_expires_in?: number
  error?: string
  error_description?: string
}
interface GitHubUserResponse { id: number; login: string }
interface GitHubInstallationResponse { installations?: Array<{ id: number }> }
interface GitHubInstallationRepositoriesResponse {
  total_count?: number
  repositories?: Array<{
    id: number
    name: string
    full_name: string
    private: boolean
    owner: { login: string }
    permissions?: Record<string, string>
  }>
}
interface PendingDeviceFlow {
  deviceCode: string
  intervalSeconds: number
  expiresAtMs: number
  nextPollAtMs: number
}
type FetchLike = typeof fetch

const DEVICE_CODE_URL = 'https://github.com/login/device/code'
const ACCESS_TOKEN_URL = 'https://github.com/login/oauth/access_token'
const API_URL = 'https://api.github.com'
const DEVICE_GRANT_TYPE = 'urn:ietf:params:oauth:grant-type:device_code'

export interface GitHubAuthServiceOptions {
  getClientId: () => Promise<string | undefined>
  store: GitHubTokenStore
  fetchImpl?: FetchLike
  now?: () => number
}
export interface GitHubAuthService {
  startDeviceFlow: () => Promise<GitHubDeviceFlowStart>
  pollDeviceFlow: () => Promise<GitHubDeviceFlowPoll>
  getStatus: () => Promise<{ configured: boolean; clientId: string | null; connected: boolean; profile: GitHubAuthProfile | null }>
  disconnect: () => Promise<void>
  listRepositories: () => Promise<GitHubRepositorySummary[]>
}

function asErrorMessage(payload: { error?: string; error_description?: string }, fallback: string): string {
  return payload.error_description || payload.error || fallback
}

export function createGitHubAuthService(options: GitHubAuthServiceOptions): GitHubAuthService {
  const fetchImpl = options.fetchImpl ?? fetch
  const now = options.now ?? Date.now
  let pending: PendingDeviceFlow | null = null

  async function getClientId(): Promise<string> {
    const clientId = (await options.getClientId())?.trim()
    if (!clientId) throw new Error('github_client_id_not_configured')
    return clientId
  }

  async function postTokenForm(body: URLSearchParams): Promise<AccessTokenResponse> {
    const response = await fetchImpl(ACCESS_TOKEN_URL, {
      method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
      signal: AbortSignal.timeout(15000)
    })
    const payload = await response.json() as AccessTokenResponse
    if (!response.ok) throw new Error(asErrorMessage(payload, `github_oauth_http_${response.status}`))
    return payload
  }

  async function apiGet<T>(path: string, accessToken: string): Promise<T> {
    const response = await fetchImpl(`${API_URL}${path}`, {
      headers: {
        Accept: 'application/vnd.github+json',
        Authorization: `Bearer ${accessToken}`,
        'X-GitHub-Api-Version': '2022-11-28'
      },
      signal: AbortSignal.timeout(15000)
    })
    if (!response.ok) {
      if (response.status === 401) throw new Error('github_authorization_expired_or_revoked')
      throw new Error(`github_api_http_${response.status}`)
    }
    return await response.json() as T
  }

  async function getValidAccessToken(): Promise<string> {
    const tokens = await options.store.loadTokens()
    if (!tokens) throw new Error('github_not_connected')
    const expiry = Date.parse(tokens.accessTokenExpiresAt)
    if (Number.isFinite(expiry) && expiry - now() > 60000) return tokens.accessToken
    if (!tokens.refreshToken) {
      await options.store.clearTokens()
      await options.store.clearProfile()
      throw new Error('github_access_token_expired_reconnect_required')
    }
    const refreshExpiry = tokens.refreshTokenExpiresAt ? Date.parse(tokens.refreshTokenExpiresAt) : Number.POSITIVE_INFINITY
    if (refreshExpiry <= now()) {
      await options.store.clearTokens()
      await options.store.clearProfile()
      throw new Error('github_refresh_token_expired_reconnect_required')
    }
    const clientId = await getClientId()
    const refreshed = await postTokenForm(new URLSearchParams({
      client_id: clientId,
      grant_type: 'refresh_token',
      refresh_token: tokens.refreshToken,
      scope: 'offline_access'
    }))
    if (!refreshed.access_token || !refreshed.expires_in) {
      await options.store.clearTokens()
      await options.store.clearProfile()
      throw new Error(asErrorMessage(refreshed, 'github_token_refresh_failed'))
    }
    const nextTokens: GitHubStoredTokens = {
      accessToken: refreshed.access_token,
      refreshToken: refreshed.refresh_token ?? tokens.refreshToken,
      accessTokenExpiresAt: new Date(now() + refreshed.expires_in * 1000).toISOString(),
      refreshTokenExpiresAt: refreshed.refresh_token_expires_in
        ? new Date(now() + refreshed.refresh_token_expires_in * 1000).toISOString()
        : tokens.refreshTokenExpiresAt
    }
    await options.store.saveTokens(nextTokens)
    const profile = await options.store.loadProfile()
    if (profile) {
      await options.store.saveProfile({
        ...profile,
        accessTokenExpiresAt: nextTokens.accessTokenExpiresAt,
        refreshTokenExpiresAt: nextTokens.refreshTokenExpiresAt
      })
    }
    return nextTokens.accessToken
  }

  async function startDeviceFlow(): Promise<GitHubDeviceFlowStart> {
    const clientId = await getClientId()
    const response = await fetchImpl(DEVICE_CODE_URL, {
      method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ client_id: clientId, scope: 'offline_access' }),
      signal: AbortSignal.timeout(15000)
    })
    const payload = await response.json() as DeviceCodeResponse
    if (!response.ok || !payload.device_code || !payload.user_code || !payload.verification_uri || !payload.expires_in) {
      throw new Error(asErrorMessage(payload, `github_device_flow_start_failed_http_${response.status}`))
    }
    const timestamp = now()
    const intervalSeconds = Math.max(1, payload.interval ?? 5)
    pending = {
      deviceCode: payload.device_code,
      intervalSeconds,
      expiresAtMs: timestamp + payload.expires_in * 1000,
      nextPollAtMs: timestamp + intervalSeconds * 1000
    }
    return {
      userCode: payload.user_code,
      verificationUri: payload.verification_uri,
      expiresAt: new Date(pending.expiresAtMs).toISOString(),
      intervalSeconds
    }
  }

  async function pollDeviceFlow(): Promise<GitHubDeviceFlowPoll> {
    if (!pending) throw new Error('github_device_flow_not_started')
    const timestamp = now()
    if (timestamp >= pending.expiresAtMs) {
      pending = null
      throw new Error('github_device_flow_expired')
    }
    if (timestamp < pending.nextPollAtMs) {
      return {
        status: 'pending',
        retryAfterSeconds: Math.max(1, Math.ceil((pending.nextPollAtMs - timestamp) / 1000)),
        expiresAt: new Date(pending.expiresAtMs).toISOString()
      }
    }
    const clientId = await getClientId()
    const payload = await postTokenForm(new URLSearchParams({
      client_id: clientId,
      device_code: pending.deviceCode,
      grant_type: DEVICE_GRANT_TYPE
    }))
    if (payload.error === 'authorization_pending') {
      pending.nextPollAtMs = now() + pending.intervalSeconds * 1000
      return { status: 'pending', retryAfterSeconds: pending.intervalSeconds, expiresAt: new Date(pending.expiresAtMs).toISOString() }
    }
    if (payload.error === 'slow_down') {
      pending.intervalSeconds += 5
      pending.nextPollAtMs = now() + pending.intervalSeconds * 1000
      return { status: 'pending', retryAfterSeconds: pending.intervalSeconds, expiresAt: new Date(pending.expiresAtMs).toISOString() }
    }
    if (payload.error) {
      const error = payload.error
      pending = null
      throw new Error(`github_device_flow_${error}`)
    }
    if (!payload.access_token || !payload.expires_in) {
      pending = null
      throw new Error('github_device_flow_invalid_token_response')
    }
    const accessTokenExpiresAt = new Date(now() + payload.expires_in * 1000).toISOString()
    const refreshTokenExpiresAt = payload.refresh_token_expires_in
      ? new Date(now() + payload.refresh_token_expires_in * 1000).toISOString()
      : undefined
    const tokens: GitHubStoredTokens = {
      accessToken: payload.access_token,
      refreshToken: payload.refresh_token,
      accessTokenExpiresAt,
      refreshTokenExpiresAt
    }
    const user = await apiGet<GitHubUserResponse>('/user', tokens.accessToken)
    const profile: GitHubAuthProfile = {
      userId: user.id,
      login: user.login,
      connectedAt: new Date(now()).toISOString(),
      accessTokenExpiresAt,
      refreshTokenExpiresAt
    }
    await options.store.saveTokens(tokens)
    await options.store.saveProfile(profile)
    pending = null
    return { status: 'authorized', profile }
  }

  async function getStatus() {
    const clientId = await options.getClientId()
    const tokens = await options.store.loadTokens()
    const profile = await options.store.loadProfile()
    return {
      configured: Boolean(clientId?.trim()),
      clientId: clientId?.trim() || null,
      connected: Boolean(tokens?.accessToken && profile),
      profile
    }
  }

  async function disconnect(): Promise<void> {
    pending = null
    await options.store.clearTokens()
    await options.store.clearProfile()
  }

  async function listRepositories(): Promise<GitHubRepositorySummary[]> {
    const accessToken = await getValidAccessToken()
    const installations = await apiGet<GitHubInstallationResponse>('/user/installations?per_page=100&page=1', accessToken)
    const output: GitHubRepositorySummary[] = []
    for (const installation of installations.installations ?? []) {
      let installationCount = 0
      for (let page = 1; page <= 100; page += 1) {
        const response = await apiGet<GitHubInstallationRepositoriesResponse>(
          `/user/installations/${installation.id}/repositories?per_page=100&page=${page}`,
          accessToken
        )
        const repositories = response.repositories ?? []
        installationCount += repositories.length
        output.push(...repositories.map((repository) => ({
          id: repository.id,
          name: repository.name,
          fullName: repository.full_name,
          owner: repository.owner.login,
          private: repository.private,
          installationId: installation.id,
          permissions: repository.permissions ?? {}
        })))
        if (repositories.length < 100 || installationCount >= (response.total_count ?? 0)) break
      }
    }
    return output.sort((left, right) => left.fullName.localeCompare(right.fullName))
  }

  return { startDeviceFlow, pollDeviceFlow, getStatus, disconnect, listRepositories }
}
