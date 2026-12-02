import { describe, expect, it } from 'vitest'
import { assertTaskTransition } from '../main/domain/task-rules'

const gate = { acceptanceCriteria: ['Teste passa'], evidenceRefs: ['sha256:abc'], resultStatus: 'approved', approvalId: 'approval_01' }

describe('task business rules', () => {
  it('allows a normal backlog → ready → in_progress flow', () => {
    expect(() => assertTaskTransition('backlog', 'ready', gate)).not.toThrow()
    expect(() => assertTaskTransition('ready', 'in_progress', gate)).not.toThrow()
  })

  it('rejects invalid status jumps', () => {
    expect(() => assertTaskTransition('backlog', 'done', gate)).toThrow('Transição inválida')
  })

  it('requires acceptance criteria before review', () => {
    expect(() => assertTaskTransition('in_progress', 'review', { ...gate, acceptanceCriteria: [] })).toThrow('critérios de aceite')
  })

  it('does not allow done without evidence and human approval', () => {
    expect(() => assertTaskTransition('review', 'done', { ...gate, evidenceRefs: [], approvalId: null })).toThrow('faltam critérios de aceite')
  })

  it('allows done only from review when evidence and approval exist', () => {
    expect(() => assertTaskTransition('review', 'done', gate)).not.toThrow()
  })

  it('does not silently reopen a completed task', () => {
    expect(() => assertTaskTransition('done', 'backlog', gate)).toThrow('Transição inválida')
  })
})
