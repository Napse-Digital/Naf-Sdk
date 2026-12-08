import { afterEach, describe, expect, it, vi } from 'vitest'
import { createIntakePreview } from './naf-intake'

afterEach(() => {
  vi.unstubAllEnvs()
  vi.unstubAllGlobals()
})

const request = {
  mission_title: 'Implement intake preview',
  mission_objective: 'Validate a proposed task before creating GitHub work items.',
  source: 'desktop' as const,
  tasks: [{
    task_key: 'naf_contracts',
    repository: 'Napse-Digital/Naf-Sdk',
    title: 'Add intake contracts',
    objective: 'Define a typed task intake preview.',
    acceptance_criteria: ['The NAF API returns a validated plan.'],
    risk_level: 'medium' as const,
    delivery_profile: 'standard' as const,
    pr_disposition: 'required' as const,
    target_environment: 'development' as const,
    quality_profile_id: 'python_core'
  }]
}

const preview = {
  preview_id: 'preview_0123456789abcdef',
  created_at: '2026-12-06T20:00:00Z',
  plan_hash: 'a'.repeat(64),
  plan: {
    mission_id: 'mission_0123456789abcdef',
    mission_title: request.mission_title,
    mission_objective: request.mission_objective,
    source: 'desktop',
    repositories: ['Napse-Digital/Naf-Sdk'],
    parallel_groups: [['naf_contracts']],
    required_human_approvals: ['create_work_items'],
    tasks: [{
      task_key: 'naf_contracts',
      repository: 'Napse-Digital/Naf-Sdk',
      title: 'Add intake contracts',
      objective: 'Define a typed task intake preview.',
      context: '',
      change_kind: 'code',
      acceptance_criteria: ['The NAF API returns a validated plan.'],
      dependencies: [],
      risk_level: 'medium',
      target_environment: 'development',
      requested_delivery_profile: 'standard',
      effective_delivery_profile: 'standard',
      requested_pr_disposition: 'required',
      effective_pr_disposition: 'required',
      quality_profile_id: 'python_core',
      labels: [],
      required_quality_gates: ['QG0', 'QG1', 'QG1b', 'QG2', 'QG3', 'QG4'],
      required_human_approvals: ['merge'],
      auto_merge_eligible: false,
      auto_merge_authorized: false,
      policy_adjustments: []
    }],
    policy_version: 'sdlc-intake-v1',
    project_target: 'org:Napse-Digital/project:1'
  },
  repository_access_status: 'not_checked',
  project_access_status: 'not_checked',
  commit_requires_approval: true
}

describe('createIntakePreview', () => {
  it('rejects remote NAF endpoints before making a request', async () => {
    vi.stubEnv('NAPSE_NAF_API_URL', 'https://naf.example.com')
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)

    await expect(createIntakePreview(request)).rejects.toThrow('loopback')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('posts the validated request to the local NAF preview endpoint', async () => {
    vi.stubEnv('NAPSE_NAF_API_URL', 'http://127.0.0.1:8000')
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(preview), {
      status: 200,
      headers: { 'content-type': 'application/json' }
    }))
    vi.stubGlobal('fetch', fetchMock)

    await expect(createIntakePreview(request)).resolves.toMatchObject({
      preview_id: preview.preview_id,
      plan_hash: preview.plan_hash,
      commit_requires_approval: true
    })
    expect(fetchMock).toHaveBeenCalledTimes(1)
    expect(String(fetchMock.mock.calls[0][0])).toBe('http://127.0.0.1:8000/v1/intake/preview')
  })

  it('rejects duplicate task keys before calling NAF', async () => {
    vi.stubEnv('NAPSE_NAF_API_URL', 'http://127.0.0.1:8000')
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const duplicate = { ...request, tasks: [request.tasks[0], request.tasks[0]] }

    await expect(createIntakePreview(duplicate)).rejects.toThrow()
    expect(fetchMock).not.toHaveBeenCalled()
  })
})
