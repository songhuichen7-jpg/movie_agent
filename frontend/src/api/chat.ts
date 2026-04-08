import type { ChatResponse, StepEvent } from '../types'

export async function sendMessage(
  message: string,
  threadId: string | null,
  onStep: (step: StepEvent) => void,
  onMessage: (data: ChatResponse) => void,
  onDone: () => void,
  onError: (error: string) => void,
) {
  const resp = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, thread_id: threadId }),
  })

  if (!resp.ok) {
    onError(`HTTP ${resp.status}`)
    return
  }

  const reader = resp.body?.getReader()
  if (!reader) return

  const decoder = new TextDecoder()
  let buffer = ''
  let currentEvent = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      if (line.startsWith('event: ')) {
        currentEvent = line.slice(7).trim()
      } else if (line.startsWith('data: ')) {
        const data = line.slice(6)

        if (currentEvent === 'step') {
          try {
            const step = JSON.parse(data) as StepEvent
            onStep(step)
          } catch { /* ignore */ }
        } else if (currentEvent === 'message') {
          try {
            const parsed = JSON.parse(data) as ChatResponse
            onMessage(parsed)
          } catch { /* ignore */ }
        } else if (currentEvent === 'done') {
          onDone()
        } else if (currentEvent === 'error') {
          onError('Server error')
        }

        currentEvent = ''
      }
    }
  }
}
