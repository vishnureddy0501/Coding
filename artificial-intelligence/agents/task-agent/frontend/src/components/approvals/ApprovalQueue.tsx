import type { ComponentType } from 'react'
import type { Approval } from '../../types'
import { CreateTaskApproval } from './CreateTaskApproval'
import { DeleteTaskApproval } from './DeleteTaskApproval'
import { UpdateTaskApproval } from './UpdateTaskApproval'

type ApprovalRendererProps = {
  approval: Approval
  busy: boolean
  onDecision: (approval: Approval, decision: 'approve' | 'reject') => void
}

type ApprovalQueueProps = {
  approvals: Approval[]
  resolvingId: string | null
  onDecision: ApprovalRendererProps['onDecision']
}

const approvalRegistry: Record<Approval['action'], ComponentType<ApprovalRendererProps>> = {
  create_task: CreateTaskApproval,
  update_task: UpdateTaskApproval,
  delete_task: DeleteTaskApproval,
}

export function ApprovalQueue({ approvals, resolvingId, onDecision }: ApprovalQueueProps) {
  if (approvals.length === 0) return null

  return (
    <section className="approval-section" aria-labelledby="approval-title">
      <div className="approval-section-heading">
        <div>
          <p className="kicker">HUMAN IN THE LOOP</p>
          <h2 id="approval-title">Review pending actions</h2>
        </div>
        <span>{approvals.length} pending</span>
      </div>
      <div className="approval-grid">
        {approvals.map((approval) => {
          const Renderer = approvalRegistry[approval.action]
          return (
            <Renderer
              approval={approval}
              busy={resolvingId === approval.id}
              key={approval.id}
              onDecision={onDecision}
            />
          )
        })}
      </div>
    </section>
  )
}
