import type { ReactNode } from 'react'
import type { Approval } from '../../types'

type ApprovalShellProps = {
  approval: Approval
  tone: 'create' | 'update' | 'delete'
  label: string
  title: string
  children: ReactNode
  busy: boolean
  onDecision: (approval: Approval, decision: 'approve' | 'reject') => void
}

export function ApprovalShell({
  approval,
  tone,
  label,
  title,
  children,
  busy,
  onDecision,
}: ApprovalShellProps) {
  const expires = new Intl.DateTimeFormat('en', {
    hour: 'numeric',
    minute: '2-digit',
  }).format(new Date(approval.expires_at))

  return (
    <article className={`approval-card approval-${tone}`}>
      <div className="approval-card-heading">
        <div>
          <p className="approval-kind">{label}</p>
          <h3>{title}</h3>
        </div>
        <span className="approval-status">Needs review</span>
      </div>
      {children}
      <div className="approval-footer">
        <small>Expires at {expires}</small>
        <div>
          <button
            className="approval-reject"
            disabled={busy}
            onClick={() => onDecision(approval, 'reject')}
            type="button"
          >
            Reject
          </button>
          <button
            className="approval-approve"
            disabled={busy}
            onClick={() => onDecision(approval, 'approve')}
            type="button"
          >
            {busy ? 'Working…' : 'Approve'}
          </button>
        </div>
      </div>
    </article>
  )
}
