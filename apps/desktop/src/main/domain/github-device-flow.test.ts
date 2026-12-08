import { describe, expect, it, vi } from 'vitest'
import { createGitHubAuthService, type GitHubStoredTokens, type GitHubTokenStore } from './github-device-flow'
import type { GitHubAuthProfile } from '../../shared/contracts'

function createStore() {
  let tokens: GitHubStoredTokens | null = null
  let profile: GitHubAuthProfile | null = null
  const store: GitHubTokenStore = {
    loadTokens: async () => tokens,
    saveTokens: async (value) => { tokens = value },
    clearTokens: async () => { tokens = null },
    loadProfile: async () => profile,
    saveProfile: async (value) => { profile = value },
    clearProfile: async () => { profile = null }
  }
  return { store, getTokens: () => tokens, getProfile: () => profile }
}

function jsonResponse(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), { status, headers: { 'Content-Type': 'application/json' } })
}

describe('GitHub App Device Flow', () => {
  it('starts Device Flow and exposes only the user code, never the device code', async () => {
    const store = createStore()
    const fetchImpl = vi.fn<typeof fetch>().mockResolvedValue(jsonResponse({
      device_code: 'device-secret-code',
      user_code: 'ABCD-EFGH',
      verification_uri: 'https://github.com/login/device',
      expires_in: 900,
      interval: 5
    }))
    const service = createGitHubAuthService({
      getClientId: async () => 'Iv23.exampleClientId',
      store: store.store,
      fetchImpl
    })

    const result = await service.startDeviceFlow()

    expect(result.userCode).toBe('ABCD-EFGH')
    expect(result.verificationUri).toBe('https://github.com/login/device')
    expect(JSON.stringify(result)).not.toContain('device-secret-code')
    expect(fetchImpl).toHaveBeenCalledTimes(1)
  })

  it('respects the server polling interval and handles authorization_pending', async () => {
    const store = createStore()
    let now = 1000
    const fetchImpl = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(jsonResponse({
        device_code: 'device-secret-code',
        user_code: 'ABCD-EFGH',
        verification_uri: 'https://github.com/login/device',
        expires_in: 900,
        interval: 5
      }))
      .mockResolvedValueOnce(jsonResponse({ error: 'authorization_pending' }))
    const service = createGitHubAuthService({
      getClientId: async () => 'Iv23.exampleClientId',
      store: store.store,
      fetchImpl,
      now: () => now
    })

    await service.startDeviceFlow()
    const early = await service.pollDeviceFlow()
    expect(early.status).toBe('pending')
    if (early.status === 'pending') expect(early.retryAfterSeconds).toBe(5)
    expect(fetchImpl).toHaveBeenCalledTimes(1)

    now += 5000
    const pending = await service.pollDeviceFlow()
    expect(pending.status).toBe('pending')
    expect(fetchImpl).toHaveBeenCalledTimes(2)
  })

  it('adds five seconds after slow_down', async () => {
    const store = createStore()
    let now = 1000
    const fetchImpl = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(jsonResponse({
        device_code: 'device-secret-code',
        user_code: 'ABCD-EFGH',
        verification_uri: 'https://github.com/login/device',
        expires_in: 900,
        interval: 5
      }))
      .mockResolvedValueOnce(jsonResponse({ error: 'slow_down' }))
    const service = createGitHubAuthService({
      getClientId: async () => 'Iv23.exampleClientId',
      store: store.store,
      fetchImpl,
      now: () => now
    })

    await service.startDeviceFlow()
    now += 5000
    const pending = await service.pollDeviceFlow()
    expect(pending.status).toBe('pending')
    if (pending.status === 'pending') expect(pending.retryAfterSeconds).toBe(10)
  })

  it('stores tokens only in the injected secure store and returns profile, not token', async () => {
    const store = createStore()
    let now = 1000
    const fetchImpl = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(jsonResponse({
        device_code: 'device-secret-code',
        user_code: 'ABCD-EFGH',
        verification_uri: 'https://github.com/login/device',
        expires_in: 900,
        interval: 5
      }))
      .mockResolvedValueOnce(jsonResponse({
        access_token: 'ghu_access_secret',
        refresh_token: 'ghr_refresh_secret',
        expires_in: 28800,
        refresh_token_expires_in: 15897600
      }))
      .mockResolvedValueOnce(jsonResponse({ id: 123, login: 'napse-user' }))
    const service = createGitHubAuthService({
      getClientId: async () => 'Iv23.exampleClientId',
      store: store.store,
      fetchImpl,
      now: () => now
    })

    await service.startDeviceFlow()
    now += 5000
    const result = await service.pollDeviceFlow()

    expect(result.status).toBe('authorized')
    expect(store.getTokens()?.accessToken).toBe('ghu_access_secret')
    expect(store.getProfile()?.login).toBe('napse-user')
    expect(JSON.stringify(result)).not.toContain('ghu_access_secret')
    expect(JSON.stringify(result)).not.toContain('ghr_refresh_secret')
  })

  it('fails explicitly when the user denies authorization', async () => {
    const store = createStore()
    let now = 1000
    const fetchImpl = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(jsonResponse({
        device_code: 'device-secret-code',
        user_code: 'ABCD-EFGH',
        verification_uri: 'https://github.com/login/device',
        expires_in: 900,
        interval: 5
      }))
      .mockResolvedValueOnce(jsonResponse({ error: 'access_denied' }))
    const service = createGitHubAuthService({
      getClientId: async () => 'Iv23.exampleClientId',
      store: store.store,
      fetchImpl,
      now: () => now
    })

    await service.startDeviceFlow()
    now += 5000
    await expect(service.pollDeviceFlow()).rejects.toThrow('github_device_flow_access_denied')
  })
})
