import { app, ipcMain, shell } from 'electron'
import { z } from 'zod'
import { IPC } from '../shared/ipc-channels'
import { createTask, listTasks, updateTaskStatus } from './services/tasks'
import { currentWorkspace, initializeWorkspace, selectWorkspace } from './services/workspace'
import { readGitStatus } from './services/git'
import { listProviders, saveProvider } from './services/settings'
import { testProvider } from './services/providers'
import { configureGitHubClientId, disconnectGitHub, getGitHubAuthStatus, listGitHubRepositories, pollGitHubDeviceFlow, startGitHubDeviceFlow } from './services/github'
import { createIntakePreview } from './services/naf-intake'

const taskCreateSchema = z.object({ title: z.string().trim().min(1).max(180), description: z.string().max(8000).optional(), priority: z.enum(['urgent', 'high', 'medium', 'low', 'none']).optional(), acceptanceCriteria: z.array(z.string().max(500)).max(30).optional() })
const taskStatusSchema = z.object({ id: z.string().regex(/^task_[a-f0-9-]+$/), status: z.enum(['backlog', 'ready', 'in_progress', 'blocked', 'review', 'done', 'cancelled']) })
const githubClientIdSchema = z.object({ clientId: z.string().trim().min(8).max(128).regex(/^[A-Za-z0-9._-]+$/) })
const providerSchema = z.object({ id: z.string().min(2).max(80), name: z.string().min(2).max(100), kind: z.enum(['ollama', 'lmstudio', 'openai', 'anthropic', 'openai-compatible']), baseUrl: z.string().url(), defaultModel: z.string().max(160).optional(), enabled: z.boolean(), apiKey: z.string().max(500).optional() }).refine((value) => { const url = new URL(value.baseUrl); return url.protocol === 'https:' || (url.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]', '::1'].includes(url.hostname)) }, { message: 'Use HTTPS para providers remotos; HTTP só é permitido em loopback local.' })

function register(channel: string, handler: (...args: any[]) => any) {
  ipcMain.handle(channel, async (event, ...args) => {
    const frameUrl = event.senderFrame?.url ?? ''
    const devUrl = process.env.ELECTRON_RENDERER_URL
    const trusted = devUrl ? frameUrl.startsWith(devUrl) : frameUrl.startsWith('file:')
    if (!trusted) throw new Error('Origem IPC não autorizada.')
    return handler(...args)
  })
}
export function registerIpc(): void {
  register(IPC.appVersion, () => app.getVersion())
  register(IPC.workspaceSelect, () => selectWorkspace())
  register(IPC.workspaceInitialize, () => initializeWorkspace())
  register(IPC.workspaceCurrent, () => currentWorkspace())
  register(IPC.gitStatus, async () => { const workspace = await currentWorkspace(); return workspace ? readGitStatus(workspace.path) : null })
  register(IPC.tasksList, () => listTasks())
  register(IPC.tasksCreate, (input) => createTask(taskCreateSchema.parse(input)))
  register(IPC.tasksUpdateStatus, (input) => updateTaskStatus(taskStatusSchema.parse(input)))
  register(IPC.providersList, () => listProviders())
  register(IPC.providersSave, (input) => saveProvider(providerSchema.parse(input)))
  register(IPC.providersTest, (id: string) => testProvider(id))
  register(IPC.githubStatus, () => getGitHubAuthStatus())
  register(IPC.githubConfigure, (input) => configureGitHubClientId(githubClientIdSchema.parse(input).clientId))
  register(IPC.githubStartDeviceFlow, () => startGitHubDeviceFlow())
  register(IPC.githubPollDeviceFlow, () => pollGitHubDeviceFlow())
  register(IPC.githubDisconnect, () => disconnectGitHub())
  register(IPC.githubRepositories, () => listGitHubRepositories())
  register(IPC.intakePreview, (input) => createIntakePreview(input))
  register(IPC.shellOpenExternal, async (rawUrl: string) => {
    const url = new URL(rawUrl)
    if (url.protocol !== 'https:' || !['github.com', 'docs.github.com', 'platform.openai.com', 'console.anthropic.com'].includes(url.hostname)) throw new Error('URL externa não permitida.')
    await shell.openExternal(url.toString())
  })
}
