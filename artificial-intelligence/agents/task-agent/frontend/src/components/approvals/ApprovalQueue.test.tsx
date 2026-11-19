import { render, screen } from '@testing-library/react'
import { expect, test, vi } from 'vitest'
import type { Approval } from '../../types'
import { ApprovalQueue } from './ApprovalQueue'

const baseApproval = {
  status: 'pending',
  requested_by: 'local-admin',
  created_at: '2026-11-15T10:00:00Z',
  expires_at: '2026-11-15T10:15:00Z',
  resolved_by: null,
  error: null,
  result: null,
  payload: {},
} satisfies Partial<Approval>

const approvals: Approval[] = [
  {
    ...baseApproval,
    id: 'create-1',
    action: 'create_task',
    preview: { after: { title: 'New task', due_date: null, completed: false } },
  } as Approval,
  {
    ...baseApproval,
    id: 'update-1',
    action: 'update_task',
    preview: {
      before: { id: 'task-1', title: 'Old task', due_date: null, completed: false },
      after: { id: 'task-1', title: 'New title', due_date: null, completed: false },
    },
  } as Approval,
  {
    ...baseApproval,
    id: 'delete-1',
    action: 'delete_task',
    preview: {
      before: { id: 'task-2', title: 'Delete me', due_date: null, completed: false },
    },
  } as Approval,
]

test('renders a dedicated review component for every protected task action', () => {
  render(<ApprovalQueue approvals={approvals} onDecision={vi.fn()} resolvingId={null} />)

  expect(screen.getByRole('heading', { name: 'Create this task?' })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'Update “Old task”?' })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'Delete “Delete me”?' })).toBeInTheDocument()
})
