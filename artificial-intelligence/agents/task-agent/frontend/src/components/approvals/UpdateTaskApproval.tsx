import type { Approval, TaskPreview } from '../../types'
import { ApprovalShell } from './ApprovalShell'

type ApprovalComponentProps = {
  approval: Approval
  busy: boolean
  onDecision: (approval: Approval, decision: 'approve' | 'reject') => void
}

const labels: Record<keyof TaskPreview, string> = {
  id: 'ID',
  title: 'Title',
  due_date: 'Due date',
  completed: 'Status',
}

function displayValue(field: keyof TaskPreview, value: unknown) {
  if (field === 'completed') return value ? 'Completed' : 'Open'
  if (field === 'due_date') return value == null ? 'No due date' : String(value)
  return String(value ?? '—')
}

export function UpdateTaskApproval(props: ApprovalComponentProps) {
  const before = props.approval.preview.before
  const after = props.approval.preview.after
  if (!before || !after) return null
  const changedFields = (Object.keys(after) as (keyof TaskPreview)[])
    .filter((field) => field !== 'id' && before[field] !== after[field])

  return (
    <ApprovalShell {...props} label="Update action" title={`Update “${before.title}”?`} tone="update">
      <div className="change-list">
        {changedFields.map((field) => (
          <div className="change-row" key={field}>
            <span>{labels[field]}</span>
            <del>{displayValue(field, before[field])}</del>
            <strong>{displayValue(field, after[field])}</strong>
          </div>
        ))}
      </div>
    </ApprovalShell>
  )
}
