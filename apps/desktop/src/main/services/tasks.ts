import { randomUUID } from 'node:crypto'
import { readdir, readFile, writeFile, mkdir, rename } from 'node:fs/promises'
import { join } from 'node:path'
import { parse, stringify } from 'yaml'
import { z } from 'zod'
import type { TaskPriority, TaskRecord, TaskStatus } from '../../shared/contracts'
import { getWorkspace } from './settings'
import { assertTaskTransition } from '../domain/task-rules'

const frontmatterSchema = z.object({
  id: z.string().min(1), title: z.string().min(1), status: z.enum(['backlog', 'ready', 'in_progress', 'blocked', 'review', 'done', 'cancelled']).default('backlog'),
  priority: z.enum(['urgent', 'high', 'medium', 'low', 'none']).default('medium'), project_id: z.string().optional(), assignee_id: z.string().optional(), assignee_type: z.enum(['human', 'agent']).optional(),
  labels: z.array(z.string()).default([]), acceptance_criteria: z.array(z.string()).default([]), created_at: z.string().default(''), updated_at: z.string().default(''),
  result_status: z.string().optional(), approval_id: z.string().nullable().optional(), evidence_refs: z.array(z.string()).default([])
})

function parseTask(file: string, raw: string): TaskRecord | null {
  const match = raw.match(/^---\s*\r?\n([\s\S]*?)\r?\n---\s*(?:\r?\n|$)/)
  if (!match) return null
  const result = frontmatterSchema.safeParse(parse(match[1]))
  if (!result.success) throw new Error(`Frontmatter inválido em ${file}: ${result.error.issues.map((issue) => issue.message).join('; ')}`)
  const data = result.data
  return {
    id: data.id,
    title: data.title,
    description: raw.slice(match[0].length).trim(),
    status: data.status,
    priority: data.priority,
    projectId: data.project_id,
    assignee: data.assignee_id ? { type: data.assignee_type ?? 'human', id: data.assignee_id } : undefined,
    labels: data.labels,
    acceptanceCriteria: data.acceptance_criteria,
    canComplete: data.acceptance_criteria.length > 0 && data.result_status === 'approved' && Boolean(data.approval_id) && data.evidence_refs.length > 0,
    createdAt: data.created_at,
    updatedAt: data.updated_at,
    sourcePath: `.napse/tasks/${file}`
  }
}
async function taskDir(): Promise<string> {
  const workspace = await getWorkspace()
  if (!workspace) throw new Error('Selecione um repositório antes de acessar as tarefas.')
  if (!workspace.napseInitialized) throw new Error('Inicialize o workspace Napse neste repositório antes de criar tarefas.')
  const dir = join(workspace.path, '.napse', 'tasks')
  await mkdir(dir, { recursive: true })
  return dir
}
export async function listTasks(): Promise<TaskRecord[]> {
  const dir = await taskDir(); const files = (await readdir(dir)).filter((file) => file.endsWith('.md'))
  const tasks = await Promise.all(files.map(async (file) => parseTask(file, await readFile(join(dir, file), 'utf8'))))
  return tasks.filter((task): task is TaskRecord => Boolean(task)).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
}
export async function createTask(input: { title: string; description?: string; priority?: TaskPriority; acceptanceCriteria?: string[] }): Promise<TaskRecord> {
  if (!input.title.trim()) throw new Error('O título da tarefa é obrigatório.')
  const dir = await taskDir(); const now = new Date().toISOString(); const id = `task_${randomUUID().slice(0, 8)}`
  const criteria = (input.acceptanceCriteria ?? []).map((item) => item.trim()).filter(Boolean)
  const frontmatter = stringify({ id, title: input.title.trim(), status: 'backlog', priority: input.priority ?? 'medium', labels: [], acceptance_criteria: criteria, created_at: now, updated_at: now, schema_version: 1, result_status: 'specified', human_approval_required: true, approval_id: null, evidence_refs: [] })
  const body = `---\n${frontmatter}---\n\n## Contexto\n${input.description?.trim() || '_A ser detalhado._'}\n\n## Resultado esperado\n_A definir._\n\n## Evidências\n- [ ] Critérios de aceite verificados\n`
  const filename = `${id}.md`; await writeFile(join(dir, filename), body, { encoding: 'utf8', flag: 'wx' })
  const parsed = parseTask(filename, body)
  if (!parsed) throw new Error('Não foi possível reler a tarefa recém-criada.')
  return parsed
}
export async function updateTaskStatus(input: { id: string; status: TaskStatus }): Promise<TaskRecord> {
  const dir = await taskDir(); const filename = `${input.id}.md`; const path = join(dir, filename); const raw = await readFile(path, 'utf8')
  const match = raw.match(/^---\s*\r?\n([\s\S]*?)\r?\n---\s*(?:\r?\n|$)/)
  if (!match) throw new Error('O arquivo da tarefa não contém frontmatter válido.')
  const parsed = frontmatterSchema.safeParse(parse(match[1]))
  if (!parsed.success) throw new Error(`Frontmatter inválido em ${filename}: ${parsed.error.issues.map((issue) => issue.message).join('; ')}`)
  const data = parsed.data as Record<string, unknown>
  const current = parsed.data.status
  assertTaskTransition(current, input.status, {
    acceptanceCriteria: parsed.data.acceptance_criteria,
    evidenceRefs: parsed.data.evidence_refs,
    resultStatus: parsed.data.result_status,
    approvalId: parsed.data.approval_id
  })
  data.status = input.status; data.updated_at = new Date().toISOString()
  const body = `---\n${stringify(data)}---\n\n${raw.slice(match[0].length).trimStart()}`
  const tempPath = `${path}.${randomUUID()}.tmp`
  await writeFile(tempPath, body, { encoding: 'utf8', flag: 'wx' })
  await rename(tempPath, path)
  const updatedTask = parseTask(filename, body)
  if (!updatedTask) throw new Error('Falha ao atualizar a tarefa.')
  return updatedTask
}
