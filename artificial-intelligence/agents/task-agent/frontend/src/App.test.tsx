import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, expect, test, vi } from 'vitest'
import App from './App'

beforeEach(() => {
  window.localStorage.clear()
  vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input)
    const body = url.includes('/health/')
      ? { status: 'ok', database: 'ok', ollama: 'ok', model: 'qwen3:4b-instruct' }
      : []
    return new Response(JSON.stringify(body), { status: 200, headers: { 'Content-Type': 'application/json' } })
  }))
})

test('renders the task workspace and local agent', async () => {
  render(<App />)
  expect(screen.getByRole('heading', { name: /plan less/i })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'Your tasks' })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'Ask your workspace' })).toBeInTheDocument()
  expect(await screen.findByText('qwen3:4b-instruct · ok · admin')).toBeInTheDocument()
})

test('read-only role removes every task mutation control', async () => {
  render(<App />)

  fireEvent.click(screen.getByRole('button', { name: 'Read only' }))

  expect(await screen.findByText('Read-only access')).toBeInTheDocument()
  expect(screen.queryByLabelText('Request task creation')).not.toBeInTheDocument()
  expect(screen.getByText(/administrator must create, edit, complete, or delete/i)).toBeInTheDocument()
})

