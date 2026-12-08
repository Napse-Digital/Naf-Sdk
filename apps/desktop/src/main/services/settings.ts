import { app } from 'electron'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import type { GitHubAuthProfile, ProviderInput, ProviderSummary, WorkspaceInfo } from '../../shared/contracts'
import { encryptSecret, getSecret } from './vault'

type StoredProvider = Omit<ProviderInput, 'apiKey'> & { apiKeyConfigured: boolean }
interface AppSettings {
  activeWorkspace: WorkspaceInfo | null
  providers: StoredProvider[]
  githubClientId?: string
  githubAuthProfile?: GitHubAuthProfile
}
const defaults: AppSettings = {
  activeWorkspace: null,
  githubClientId: undefined,
  githubAuthProfile: undefined,
  providers: [
    { id: 'ollama-local', name: 'Ollama local', kind: 'ollama', baseUrl: 'http://127.0.0.1:11434', enabled: true, apiKeyConfigured: false },
    { id: 'lmstudio-local', name: 'LM Studio local', kind: 'lmstudio', baseUrl: 'http://127.0.0.1:1234', enabled: true, apiKeyConfigured: false },
    { id: 'openai-cloud', name: 'OpenAI', kind: 'openai', baseUrl: 'https://api.openai.com/v1', enabled: false, apiKeyConfigured: false },
    { id: 'anthropic-cloud', name: 'Anthropic', kind: 'anthropic', baseUrl: 'https://api.anthropic.com', enabled: false, apiKeyConfigured: false }
  ]
}

function filePath() { return join(app.getPath('userData'), 'settings.json') }
export async function readSettings(): Promise<AppSettings> {
  try {
    const parsed = JSON.parse(await readFile(filePath(), 'utf8')) as Partial<AppSettings>
    return { ...defaults, ...parsed, providers: parsed.providers ?? defaults.providers }
  } catch {
    return structuredClone(defaults)
  }
}
export async function writeSettings(settings: AppSettings): Promise<void> {
  const path = filePath()
  await mkdir(dirname(path), { recursive: true })
  await writeFile(path, JSON.stringify(settings, null, 2), 'utf8')
}
export async function getWorkspace(): Promise<WorkspaceInfo | null> {
  return (await readSettings()).activeWorkspace
}
export async function setWorkspace(workspace: WorkspaceInfo | null): Promise<void> {
  const settings = await readSettings()
  settings.activeWorkspace = workspace
  await writeSettings(settings)
}
export async function listProviders(): Promise<ProviderSummary[]> {
  const settings = await readSettings()
  return settings.providers.map((provider) => ({ ...provider, local: provider.kind === 'ollama' || provider.kind === 'lmstudio' || provider.kind === 'openai-compatible' && isLoopback(provider.baseUrl) }))
}
export async function saveProvider(input: ProviderInput): Promise<ProviderSummary> {
  const settings = await readSettings()
  const { apiKey, ...publicConfig } = input
  const prior = settings.providers.find((provider) => provider.id === input.id)
  const apiKeyConfigured = Boolean(apiKey?.trim()) || Boolean(prior?.apiKeyConfigured)
  if (apiKey?.trim()) await encryptSecret(`provider:${input.id}`, apiKey.trim())
  const stored: StoredProvider = { ...publicConfig, apiKeyConfigured }
  settings.providers = [...settings.providers.filter((provider) => provider.id !== input.id), stored]
  await writeSettings(settings)
  return { ...stored, local: stored.kind === 'ollama' || stored.kind === 'lmstudio' || stored.kind === 'openai-compatible' && isLoopback(stored.baseUrl) }
}
export async function providerSecret(id: string): Promise<string | undefined> { return getSecret(`provider:${id}`) }
function isLoopback(value: string): boolean {
  try { const host = new URL(value).hostname; return ['localhost', '127.0.0.1', '::1'].includes(host) } catch { return false }
}


export async function getGitHubClientId(): Promise<string | undefined> {
  return (await readSettings()).githubClientId
}
export async function setGitHubClientId(clientId: string): Promise<void> {
  const settings = await readSettings()
  settings.githubClientId = clientId
  await writeSettings(settings)
}
export async function getGitHubAuthProfile(): Promise<GitHubAuthProfile | null> {
  return (await readSettings()).githubAuthProfile ?? null
}
export async function setGitHubAuthProfile(profile: GitHubAuthProfile): Promise<void> {
  const settings = await readSettings()
  settings.githubAuthProfile = profile
  await writeSettings(settings)
}
export async function clearGitHubAuthProfile(): Promise<void> {
  const settings = await readSettings()
  settings.githubAuthProfile = undefined
  await writeSettings(settings)
}
