import type { Approval } from '../../types'
import { ApprovalShell } from './ApprovalShell'

type ApprovalComponentProps = {
  approval: Approval
  busy: boolean
  onDecision: (approval: Approval, decision: 'approve' | 'reject') => void
}

export function DeleteTaskApproval(props: ApprovalComponentProps) {
  const task = props.approval.preview.before
  if (!task) return null

  return (
    <ApprovalShell {...props} label="Destructive action" title={`Delete “${task.title}”?`} tone="delete">
      <p className="delete-warning">This permanently removes the task and cannot be undone.</p>
      <dl className="approval-fields">
        <div><dt>Task ID</dt><dd>{task.id}</dd></div>
        <div><dt>Status</dt><dd>{task.completed ? 'Completed' : 'Open'}</dd></div>
      </dl>
    </ApprovalShell>
  )
}
