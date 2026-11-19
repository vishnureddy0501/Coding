import type { AgentResponse, Approval, Health, Task, TaskChanges, UserRole } from './types'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8011/api/v1'

async function request<T>(path: string, role: UserRole, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'X-Local-Role': role,
      ...options?.headers,
    },
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(payload.detail ?? `Request failed with status ${response.status}`)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const api = {
  listTasks: (role: UserRole) => request<Task[]>('/tasks?status=all', role),
  requestCreateTask: (title: string, dueDate: string | null, role: UserRole) =>
    request<Approval>('/tasks', role, {
      method: 'POST',
      body: JSON.stringify({ title, due_date: dueDate || null }),
    }),
  requestUpdateTask: (id: string, changes: TaskChanges, role: UserRole) =>
    request<Approval>(`/tasks/${id}`, role, {
      method: 'PATCH',
      body: JSON.stringify(changes),
    }),
  requestDeleteTask: (id: string, role: UserRole) =>
    request<Approval>(`/tasks/${id}`, role, { method: 'DELETE' }),
  listApprovals: (role: UserRole) => request<Approval[]>('/approvals', role),
  decideApproval: (id: string, decision: 'approve' | 'reject', role: UserRole) =>
    request<Approval>(`/approvals/${id}/decisions`, role, {
      method: 'POST',
      body: JSON.stringify({ decision }),
    }),
  sendAgentMessage: (message: string, conversationId: string | null, role: UserRole) =>
    request<AgentResponse>('/agent/messages', role, {
      method: 'POST',
      body: JSON.stringify({ message, conversation_id: conversationId }),
    }),
  health: (role: UserRole) => request<Health>('/health/ready', role),
}

