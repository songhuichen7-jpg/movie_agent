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

  const text = await resp.text()

  // Normalize line endings and split by double newline (handle \r\n and \n)
  const normalized = text.replace(/\r\n/g, '\n')
  const events = normalized.split(/\n\n+/).filter(s => s.trim())

  for (const event of events) {
    const lines = event.split('\n')
    let eventType = ''
    const dataLines: string[] = []

    for (const line of lines) {
      const trimmed = line.trim()
      if (trimmed.startsWith('event:')) {
        eventType = trimmed.slice(6).trim()
      } else if (trimmed.startsWith('data:')) {
        dataLines.push(trimmed.slice(5).trim())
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
        console.error('[SSE] Failed to parse message:', e)
      }
    } else if (eventType === 'done') {
      onDone()
    } else if (eventType === 'error') {
      onError('Server error')
    }
  }

  // If onDone wasn't called by an explicit done event, call it now
  onDone()
}
