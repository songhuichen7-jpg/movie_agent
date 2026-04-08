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

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })

    // SSE events are separated by double newlines
    const parts = buffer.split('\n\n')
    // Last part may be incomplete
    buffer = parts.pop() || ''

    for (const part of parts) {
      const lines = part.split('\n')
      let eventType = ''
      let dataLines: string[] = []

      for (const line of lines) {
        if (line.startsWith('event: ')) {
          eventType = line.slice(7).trim()
        } else if (line.startsWith('data: ')) {
          dataLines.push(line.slice(6))
        } else if (line.startsWith('data:')) {
          dataLines.push(line.slice(5))
        }
      }

      if (dataLines.length === 0) continue
      const dataStr = dataLines.join('\n')

      if (eventType === 'step') {
        try {
          onStep(JSON.parse(dataStr) as StepEvent)
        } catch { /* ignore */ }
      } else if (eventType === 'message') {
        try {
          onMessage(JSON.parse(dataStr) as ChatResponse)
        } catch (e) {
          console.error('Failed to parse message:', e, dataStr.slice(0, 200))
        }
      } else if (eventType === 'done') {
        onDone()
      } else if (eventType === 'error') {
        onError('Server error')
      }
    }
  }
}
