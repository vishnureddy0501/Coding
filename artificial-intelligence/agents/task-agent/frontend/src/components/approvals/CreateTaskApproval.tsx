import type { Approval } from '../../types'
import { ApprovalShell } from './ApprovalShell'

type ApprovalComponentProps = {
  approval: Approval
  busy: boolean
  onDecision: (approval: Approval, decision: 'approve' | 'reject') => void
}

export function CreateTaskApproval(props: ApprovalComponentProps) {
  const task = props.approval.preview.after
  if (!task) return null

  return (
    <ApprovalShell {...props} label="Create action" title="Create this task?" tone="create">
      <dl className="approval-fields">
        <div><dt>Title</dt><dd>{task.title}</dd></div>
        <div><dt>Due</dt><dd>{task.due_date ?? 'No due date'}</dd></div>
      </dl>
    </ApprovalShell>
  )
}
