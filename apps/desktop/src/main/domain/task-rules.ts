import type { TaskStatus } from '../../shared/contracts'

export interface TaskGateState {
  acceptanceCriteria: string[]
  evidenceRefs: string[]
  resultStatus?: string
  approvalId?: string | null
}

const transitions: Record<TaskStatus, TaskStatus[]> = {
  backlog: ['ready', 'cancelled'],
  ready: ['backlog', 'in_progress', 'blocked', 'cancelled'],
  in_progress: ['ready', 'review', 'blocked', 'cancelled'],
  blocked: ['ready', 'in_progress', 'cancelled'],
  review: ['in_progress', 'blocked', 'done'],
  done: [],
  cancelled: ['backlog']
}

export function assertTaskTransition(current: TaskStatus, next: TaskStatus, gate: TaskGateState): void {
  if (current !== next && !transitions[current].includes(next)) {
    throw new Error(`Transição inválida: ${current} → ${next}. Reabra ou replaneje a tarefa por um fluxo explícito.`)
  }
  if (next === 'review' && gate.acceptanceCriteria.length === 0) {
    throw new Error('Adicione critérios de aceite antes de enviar a tarefa para revisão.')
  }
  if (next === 'done') {
    const approved = gate.resultStatus === 'approved' && Boolean(gate.approvalId)
    if (gate.acceptanceCriteria.length === 0 || gate.evidenceRefs.length === 0 || !approved) {
      throw new Error('A tarefa não pode ser concluída: faltam critérios de aceite, evidências e aprovação humana registrada. Esse gate será habilitado no módulo de Results & Approvals.')
    }
  }
}
