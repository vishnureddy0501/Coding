import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { api } from './api'
import { ApprovalQueue } from './components/approvals/ApprovalQueue'
import { RoleSwitcher } from './components/RoleSwitcher'
import { TaskEditForm } from './components/TaskEditForm'
import type { AgentMessage, Approval, Health, Task, TaskChanges, UserRole } from './types'

const ADMIN_SUGGESTIONS = [
  'Show my open tasks',
  'Add “review project notes” for tomorrow',
  'What should I work on next?',
]

const USER_SUGGESTIONS = [
  'Show my open tasks',
  'How many tasks are completed?',
  'What should I work on next?',
]

function formatDueDate(value: string | null) {
  if (!value) return 'No due date'
  return new Intl.DateTimeFormat('en', { day: 'numeric', month: 'short' }).format(
    new Date(`${value}T00:00:00`),
  )
}

function initialRole(): UserRole {
  return window.localStorage.getItem('task-agent-role') === 'user' ? 'user' : 'admin'
}

function welcomeMessage(role: UserRole): AgentMessage {
  return {
    id: `welcome-${role}`,
    role: 'assistant',
    content: role === 'admin'
      ? 'I can propose task changes. You review every action before it runs.'
      : 'I can help you read and understand tasks. Your access is read-only.',
  }
}

function Icon({ name }: { name: 'spark' | 'plus' | 'send' | 'trash' | 'edit' }) {
  const paths = {
    spark: <path d="M12 2l1.5 5.5L19 9l-5.5 1.5L12 16l-1.5-5.5L5 9l5.5-1.5L12 2Zm7 12 .8 2.2L22 17l-2.2.8L19 20l-.8-2.2L16 17l2.2-.8L19 14Z" />,
    plus: <path d="M12 5v14M5 12h14" />,
    send: <path d="m4 4 17 8-17 8 3-8-3-8Zm3 8h14" />,
    trash: <path d="M4 7h16M9 7V4h6v3m3 0-1 14H7L6 7m4 4v6m4-6v6" />,
    edit: <path d="m4 20 4.2-1 10.6-10.6a2 2 0 0 0-2.8-2.8L5.4 16.2 4 20Zm10.6-13 2.8 2.8" />,
  }
  return <svg aria-hidden="true" viewBox="0 0 24 24">{paths[name]}</svg>
}

export default function App() {
  const [role, setRole] = useState<UserRole>(initialRole)
  const [tasks, setTasks] = useState<Task[]>([])
  const [approvals, setApprovals] = useState<Approval[]>([])
  const [health, setHealth] = useState<Health | null>(null)
  const [title, setTitle] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [editingTask, setEditingTask] = useState<Task | null>(null)
  const [resolvingId, setResolvingId] = useState<string | null>(null)
  const [message, setMessage] = useState('')
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [messages, setMessages] = useState<AgentMessage[]>([welcomeMessage(role)])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const chatEndRef = useRef<HTMLDivElement>(null)

  const loadTasks = useCallback(async () => {
    try {
      setTasks(await api.listTasks(role))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not load tasks')
    }
  }, [role])

  const loadApprovals = useCallback(async () => {
    if (role !== 'admin') {
      setApprovals([])
      return
    }
    try {
      setApprovals(await api.listApprovals(role))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not load approvals')
    }
  }, [role])

  useEffect(() => {
    let active = true
    void Promise.all([api.listTasks(role), role === 'admin' ? api.listApprovals(role) : []])
      .then(([items, pending]) => {
        if (!active) return
        setTasks(items)
        setApprovals(pending)
      })
      .catch((caught) => {
        if (active) setError(caught instanceof Error ? caught.message : 'Could not load workspace')
      })
    api.health(role)
      .then((result) => { if (active) setHealth(result) })
      .catch(() => { if (active) setHealth(null) })
    return () => { active = false }
  }, [role])

  useEffect(() => {
    if (typeof chatEndRef.current?.scrollIntoView === 'function') {
      chatEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, busy])

  const openCount = useMemo(() => tasks.filter((task) => !task.completed).length, [tasks])
  const completedCount = tasks.length - openCount
  const suggestions = role === 'admin' ? ADMIN_SUGGESTIONS : USER_SUGGESTIONS

  function addApproval(approval: Approval) {
    setApprovals((current) => [
      ...current.filter((item) => item.id !== approval.id),
      approval,
    ])
  }

  function changeRole(nextRole: UserRole) {
    window.localStorage.setItem('task-agent-role', nextRole)
    setRole(nextRole)
    setEditingTask(null)
    setConversationId(null)
    setMessages([welcomeMessage(nextRole)])
    setError(null)
  }

  async function createTask(event: FormEvent) {
    event.preventDefault()
    if (!title.trim() || role !== 'admin') return
    setError(null)
    try {
      addApproval(await api.requestCreateTask(title.trim(), dueDate || null, role))
      setTitle('')
      setDueDate('')
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not request task creation')
    }
  }

  async function updateTask(task: Task, changes: TaskChanges) {
    if (role !== 'admin') return
    setError(null)
    try {
      addApproval(await api.requestUpdateTask(task.id, changes, role))
      setEditingTask(null)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not request task update')
    }
  }

  async function removeTask(task: Task) {
    if (role !== 'admin') return
    setError(null)
    try {
      addApproval(await api.requestDeleteTask(task.id, role))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not request task deletion')
    }
  }

  async function decideApproval(approval: Approval, decision: 'approve' | 'reject') {
    if (role !== 'admin' || resolvingId) return
    setResolvingId(approval.id)
    setError(null)
    try {
      const resolved = await api.decideApproval(approval.id, decision, role)
      setApprovals((current) => current.filter((item) => item.id !== approval.id))
      if (resolved.status === 'failed') {
        setError(resolved.error ?? 'The approved action could not be completed')
      }
      await loadTasks()
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not submit decision')
      await loadApprovals()
    } finally {
      setResolvingId(null)
    }
  }

  async function sendMessage(text = message) {
    const cleanMessage = text.trim()
    if (!cleanMessage || busy) return
    setMessage('')
    setError(null)
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: 'user', content: cleanMessage },
    ])
    setBusy(true)
    try {
      const response = await api.sendAgentMessage(cleanMessage, conversationId, role)
      setConversationId(response.conversation_id)
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: response.answer,
          tools: response.tools_used.map((tool) => tool.name),
        },
      ])
      await Promise.all([loadTasks(), loadApprovals()])
    } catch (caught) {
      const detail = caught instanceof Error ? caught.message : 'The agent could not respond'
      setMessages((current) => [
        ...current,
        { id: crypto.randomUUID(), role: 'assistant', content: detail },
      ])
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="Local Task Agent home">
          <span className="brand-mark"><Icon name="spark" /></span>
          <span>Local Task Agent</span>
        </a>
        <div className="topbar-actions">
          <RoleSwitcher onChange={changeRole} role={role} />
          <div className="privacy-pill"><span /> Private · runs on your Mac</div>
        </div>
      </header>

      <section className="hero" id="top">
        <div>
          <p className="eyebrow">YOUR QUIET COMMAND CENTER</p>
          <h1>Plan less.<br /><em>Finish more.</em></h1>
          <p className="hero-copy">
            {role === 'admin'
              ? 'Admin mode: propose changes, review the exact action, then approve execution.'
              : 'Read-only mode: explore shared tasks without changing workspace data.'}
          </p>
        </div>
        <div className="stats" aria-label="Task summary">
          <div><strong>{openCount}</strong><span>Open</span></div>
          <div><strong>{completedCount}</strong><span>Done</span></div>
          <div><strong>{tasks.length}</strong><span>Total</span></div>
        </div>
      </section>

      {error && (
        <div className="error-banner" role="alert">
          {error}<button onClick={() => setError(null)}>Dismiss</button>
        </div>
      )}

      {role === 'admin' && (
        <ApprovalQueue
          approvals={approvals}
          onDecision={(approval, decision) => void decideApproval(approval, decision)}
          resolvingId={resolvingId}
        />
      )}

      <section className="workspace">
        <article className="task-panel panel">
          <div className="panel-heading">
            <div><p className="kicker">TODAY'S WORK</p><h2>Your tasks</h2></div>
            <span className="task-count">{role === 'admin' ? 'Admin' : 'Read only'} · {openCount} remaining</span>
          </div>

          {role === 'admin' ? (
            <form className="quick-add" onSubmit={createTask}>
              <label className="sr-only" htmlFor="task-title">Task title</label>
              <input id="task-title" value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Add something worth doing…" maxLength={200} />
              <label className="sr-only" htmlFor="task-due">Due date</label>
              <input id="task-due" type="date" value={dueDate} onChange={(event) => setDueDate(event.target.value)} />
              <button className="icon-button primary" aria-label="Request task creation"><Icon name="plus" /></button>
            </form>
          ) : (
            <div className="read-only-notice">
              <strong>Read-only access</strong>
              <span>An administrator must create, edit, complete, or delete tasks.</span>
            </div>
          )}

          {editingTask && (
            <TaskEditForm
              onCancel={() => setEditingTask(null)}
              onSubmit={(changes) => updateTask(editingTask, changes)}
              task={editingTask}
            />
          )}

          <div className="task-list">
            {tasks.length === 0 ? (
              <div className="empty-state">
                <span>01</span><h3>A clear desk.</h3>
                <p>{role === 'admin' ? 'Propose a task above or ask the agent.' : 'There are no tasks to view.'}</p>
              </div>
            ) : tasks.map((task) => (
              <div className={`task-row ${task.completed ? 'completed' : ''}`} key={task.id}>
                <button
                  className="check"
                  disabled={role !== 'admin'}
                  aria-label={role === 'admin' ? `Request to ${task.completed ? 'reopen' : 'complete'} ${task.title}` : `${task.title} is ${task.completed ? 'complete' : 'open'}`}
                  onClick={() => void updateTask(task, { completed: !task.completed })}
                >
                  {task.completed ? '✓' : ''}
                </button>
                <div className="task-copy">
                  <strong>{task.title}</strong>
                  <span>#{task.id} · {formatDueDate(task.due_date)}</span>
                </div>
                {role === 'admin' && (
                  <div className="task-actions">
                    <button className="edit" aria-label={`Edit ${task.title}`} onClick={() => setEditingTask(task)}><Icon name="edit" /></button>
                    <button className="delete" aria-label={`Request deletion of ${task.title}`} onClick={() => void removeTask(task)}><Icon name="trash" /></button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </article>

        <aside className="agent-panel panel">
          <div className="agent-heading">
            <span className="agent-avatar"><Icon name="spark" /></span>
            <div><p className="kicker">LOCAL AGENT</p><h2>Ask your workspace</h2></div>
            <span className={`status-dot ${health?.ollama === 'ok' ? 'online' : ''}`} title={health?.ollama === 'ok' ? 'Ollama ready' : 'Ollama not ready'} />
          </div>

          <div className="messages" aria-live="polite">
            {messages.map((item) => (
              <div className={`message ${item.role}`} key={item.id}>
                <p>{item.content}</p>
                {item.tools && item.tools.length > 0 && <small>Used {item.tools.join(' → ')}</small>}
              </div>
            ))}
            {busy && <div className="message assistant thinking"><i /><i /><i /></div>}
            <div ref={chatEndRef} />
          </div>

          {messages.length === 1 && (
            <div className="suggestions">
              {suggestions.map((suggestion) => (
                <button key={suggestion} onClick={() => void sendMessage(suggestion)}>{suggestion}</button>
              ))}
            </div>
          )}

          <form className="composer" onSubmit={(event) => { event.preventDefault(); void sendMessage() }}>
            <label className="sr-only" htmlFor="agent-message">Message the agent</label>
            <textarea id="agent-message" value={message} onChange={(event) => setMessage(event.target.value)} onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); void sendMessage() }
            }} placeholder={role === 'admin' ? 'Propose or find a task…' : 'Ask about your tasks…'} rows={2} maxLength={2000} />
            <button className="icon-button primary" type="submit" disabled={busy || !message.trim()} aria-label="Send message"><Icon name="send" /></button>
          </form>
          <p className="model-note">{health ? `${health.model} · ${health.status} · ${role}` : 'Checking local model…'}</p>
        </aside>
      </section>
    </main>
  )
}
