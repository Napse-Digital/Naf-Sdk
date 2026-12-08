import { z } from 'zod'
import type { IntakePreview, IntakePreviewRequest } from '../../shared/contracts'

const taskSchema = z.object({
  task_key: z.string().min(2).max(64).regex(/^[a-z][a-z0-9_-]+$/),
  repository: z.string().min(3).max(200).regex(/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/),
  title: z.string().min(3).max(160), objective: z.string().min(1).max(4000),
  context: z.string().max(12000).optional(),
  change_kind: z.enum(['code', 'documentation', 'configuration', 'infrastructure', 'data', 'operations']).optional(),
  acceptance_criteria: z.array(z.string().min(1).max(2000)).min(1).max(30),
  dependencies: z.array(z.string().min(2).max(64)).max(30).optional(),
  risk_level: z.enum(['low', 'medium', 'high', 'critical']).optional(),
  delivery_profile: z.enum(['rapid', 'standard', 'strict']).optional(),
  pr_disposition: z.enum(['none', 'draft', 'required', 'multi_repo']).optional(),
  target_environment: z.enum(['local', 'development', 'staging', 'production']).optional(),
  quality_profile_id: z.string().min(2).max(100).optional(),
  labels: z.array(z.string().min(1).max(50)).max(30).optional()
}).strict()
const requestSchema = z.object({
  mission_title: z.string().min(3).max(180), mission_objective: z.string().min(1).max(6000),
  source: z.enum(['chat', 'desktop', 'cli']).optional(), tasks: z.array(taskSchema).min(1).max(30)
}).strict().superRefine((value, context) => {
  const keys = new Set(value.tasks.map((task) => task.task_key))
  if (keys.size !== value.tasks.length) context.addIssue({ code: 'custom', message: 'task_key duplicado.' })
  for (const task of value.tasks) for (const dependency of task.dependencies ?? []) {
    if (!keys.has(dependency)) context.addIssue({ code: 'custom', message: `Dependência inexistente: ${dependency}` })
  }
})
const approvalSchema = z.enum(['create_work_items', 'human_review', 'merge', 'production_deploy', 'cross_repository_integration'])
const plannedTaskSchema = z.object({
  task_key: z.string(), repository: z.string(), title: z.string(), objective: z.string(), context: z.string(),
  change_kind: z.enum(['code', 'documentation', 'configuration', 'infrastructure', 'data', 'operations']),
  acceptance_criteria: z.array(z.string()), dependencies: z.array(z.string()),
  risk_level: z.enum(['low', 'medium', 'high', 'critical']),
  target_environment: z.enum(['local', 'development', 'staging', 'production']),
  requested_delivery_profile: z.enum(['rapid', 'standard', 'strict']),
  effective_delivery_profile: z.enum(['rapid', 'standard', 'strict']),
  requested_pr_disposition: z.enum(['none', 'draft', 'required', 'multi_repo']),
  effective_pr_disposition: z.enum(['none', 'draft', 'required', 'multi_repo']),
  quality_profile_id: z.string(), labels: z.array(z.string()),
  required_quality_gates: z.array(z.enum(['QG0', 'QG1', 'QG1b', 'QG2', 'QG3', 'QG4', 'QG5'])),
  required_human_approvals: z.array(approvalSchema), auto_merge_eligible: z.boolean(),
  auto_merge_authorized: z.literal(false), policy_adjustments: z.array(z.string())
})
const previewSchema = z.object({
  preview_id: z.string(), created_at: z.string(), plan_hash: z.string().regex(/^[0-9a-f]{64}$/),
  plan: z.object({
    mission_id: z.string(), mission_title: z.string(), mission_objective: z.string(),
    source: z.enum(['chat', 'desktop', 'cli']), repositories: z.array(z.string()),
    parallel_groups: z.array(z.array(z.string())), required_human_approvals: z.array(approvalSchema),
    tasks: z.array(plannedTaskSchema), policy_version: z.string(),
    project_target: z.literal('org:Napse-Digital/project:1')
  }),
  repository_access_status: z.literal('not_checked'), project_access_status: z.literal('not_checked'),
  commit_requires_approval: z.literal(true)
})
function localNafBaseUrl(): URL {
  const url = new URL(process.env.NAPSE_NAF_API_URL ?? 'http://127.0.0.1:8000')
  const loopback = ['127.0.0.1', '::1', '[::1]'].includes(url.hostname)
  if (!loopback || !['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.search || url.hash) {
    throw new Error('NAF deve estar disponível em um endpoint local loopback válido.')
  }
  return new URL(url.toString().replace(/\/$/, '') + '/')
}
export async function createIntakePreview(input: unknown): Promise<IntakePreview> {
  const request = requestSchema.parse(input) as IntakePreviewRequest
  const endpoint = new URL('v1/intake/preview', localNafBaseUrl())
  const response = await fetch(endpoint, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify(request), signal: AbortSignal.timeout(15_000)
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => null) as { detail?: unknown } | null
    const detail = typeof payload?.detail === 'string' ? payload.detail : `HTTP ${response.status}`
    throw new Error(`NAF intake preview falhou: ${detail}`)
  }
  return previewSchema.parse(await response.json()) as IntakePreview
}
