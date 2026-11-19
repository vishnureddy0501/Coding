export type Task = {
  id: string
  title: string
  due_date: string | null
  completed: boolean
  created_at: string
  updated_at: string
}

export type UserRole = 'admin' | 'user'

export type TaskChanges = {
  title?: string
  due_date?: string | null
  completed?: boolean
}

export type TaskPreview = {
  id?: string
  title: string
  due_date: string | null
  completed: boolean
}

export type Approval = {
  id: string
  action: 'create_task' | 'update_task' | 'delete_task'
  status: 'pending' | 'executing' | 'approved' | 'rejected' | 'failed' | 'expired'
  payload: Record<string, unknown>
  preview: {
    before?: TaskPreview
    after?: TaskPreview
  }
  requested_by: string
  created_at: string
  expires_at: string
  resolved_by: string | null
  error: string | null
  result: Record<string, unknown> | null
}

export type AgentMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  tools?: string[]
}

export type AgentResponse = {
  conversation_id: string
  answer: string
  tools_used: { name: string; ok: boolean }[]
}

export type Health = {
  status: string
  database: string
  ollama: string
  model: string
}

