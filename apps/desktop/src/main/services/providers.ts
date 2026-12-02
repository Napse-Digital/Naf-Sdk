import type { ProviderHealth, ProviderInput, ProviderKind } from '../../shared/contracts'
import { listProviders, providerSecret } from './settings'

function endpointFor(kind: ProviderKind, baseUrl: string): string {
  const base = baseUrl.replace(/\/+$/, '')
  if (kind === 'ollama') return `${base}/api/tags`
  if (kind === 'anthropic') return `${base}/v1/models`
  return `${base}/models`
}
export async function testProvider(providerId: string): Promise<ProviderHealth> {
  const provider = (await listProviders()).find((item) => item.id === providerId)
  if (!provider) throw new Error('Provedor não encontrado.')
  const apiKey = await providerSecret(providerId)
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (provider.kind === 'anthropic') {
    if (apiKey) headers['x-api-key'] = apiKey
    headers['anthropic-version'] = '2023-06-01'
  } else if (apiKey) headers.Authorization = `Bearer ${apiKey}`
  const controller = new AbortController(); const timeout = setTimeout(() => controller.abort(), 6000)
  try {
    const response = await fetch(endpointFor(provider.kind, provider.baseUrl), { headers, signal: controller.signal })
    if (!response.ok) return { providerId, ok: false, checkedAt: new Date().toISOString(), message: `HTTP ${response.status}: ${response.statusText}` }
    const payload = await response.json() as { models?: Array<{ name?: string; id?: string }>; data?: Array<{ id?: string }>; model?: string[] }
    const models = provider.kind === 'ollama'
      ? (payload.models ?? []).map((model) => model.name ?? '').filter(Boolean)
      : (payload.data ?? []).map((model) => model.id ?? '').filter(Boolean)
    return { providerId, ok: true, checkedAt: new Date().toISOString(), message: `Conexão respondendo${models.length ? ` · ${models.length} modelos detectados` : ''}.`, models }
  } catch (error) {
    const message = error instanceof Error ? error.name === 'AbortError' ? 'Tempo limite ao conectar.' : error.message : 'Falha desconhecida.'
    return { providerId, ok: false, checkedAt: new Date().toISOString(), message }
  } finally { clearTimeout(timeout) }
}
