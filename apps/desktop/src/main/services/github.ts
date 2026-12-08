import { encryptSecret, getSecret, removeSecret } from './vault'
import {
  clearGitHubAuthProfile,
  getGitHubAuthProfile,
  getGitHubClientId,
  setGitHubAuthProfile,
  setGitHubClientId
} from './settings'
import { createGitHubAuthService, type GitHubStoredTokens } from '../domain/github-device-flow'

const TOKEN_VAULT_KEY = 'github:user-access-tokens'

const authService = createGitHubAuthService({
  getClientId: getGitHubClientId,
  store: {
    async loadTokens() {
      const raw = await getSecret(TOKEN_VAULT_KEY)
      return raw ? JSON.parse(raw) as GitHubStoredTokens : null
    },
    async saveTokens(tokens) {
      await encryptSecret(TOKEN_VAULT_KEY, JSON.stringify(tokens))
    },
    async clearTokens() {
      await removeSecret(TOKEN_VAULT_KEY)
    },
    loadProfile: getGitHubAuthProfile,
    saveProfile: setGitHubAuthProfile,
    clearProfile: clearGitHubAuthProfile
  }
})

export async function configureGitHubClientId(clientId: string): Promise<void> {
  const normalized = clientId.trim()
  if (!/^[A-Za-z0-9._-]{8,128}$/.test(normalized)) {
    throw new Error('GitHub App Client ID inválido.')
  }
  const status = await authService.getStatus()
  if (status.connected && status.clientId !== normalized) {
    throw new Error('Desconecte a conta GitHub antes de alterar o Client ID.')
  }
  await setGitHubClientId(normalized)
}
export async function getGitHubAuthStatus() {
  return authService.getStatus()
}
export async function startGitHubDeviceFlow() {
  return authService.startDeviceFlow()
}
export async function pollGitHubDeviceFlow() {
  return authService.pollDeviceFlow()
}
export async function disconnectGitHub(): Promise<void> {
  await authService.disconnect()
}
export async function listGitHubRepositories() {
  return authService.listRepositories()
}
