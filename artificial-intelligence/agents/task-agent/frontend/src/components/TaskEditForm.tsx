import { FormEvent, useState } from 'react'
import type { Task, TaskChanges } from '../types'

type TaskEditFormProps = {
  task: Task
  onCancel: () => void
  onSubmit: (changes: TaskChanges) => Promise<void>
}

export function TaskEditForm({ task, onCancel, onSubmit }: TaskEditFormProps) {
  const [title, setTitle] = useState(task.title)
  const [dueDate, setDueDate] = useState(task.due_date ?? '')
  const [submitting, setSubmitting] = useState(false)

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!title.trim() || submitting) return
    setSubmitting(true)
    try {
      await onSubmit({ title: title.trim(), due_date: dueDate || null })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form className="task-edit-form" onSubmit={submit}>
      <div>
        <label htmlFor={`edit-title-${task.id}`}>Task title</label>
        <input
          id={`edit-title-${task.id}`}
          maxLength={200}
          onChange={(event) => setTitle(event.target.value)}
          value={title}
        />
      </div>
      <div>
        <label htmlFor={`edit-due-${task.id}`}>Due date</label>
        <input
          id={`edit-due-${task.id}`}
          onChange={(event) => setDueDate(event.target.value)}
          type="date"
          value={dueDate}
        />
      </div>
      <div className="task-edit-actions">
        <button className="text-button" onClick={onCancel} type="button">Cancel</button>
        <button className="text-button primary-text" disabled={submitting} type="submit">
          {submitting ? 'Requesting…' : 'Review update'}
        </button>
      </div>
    </form>
  )
}
