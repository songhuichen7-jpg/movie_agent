import type { ChatResponse, StepEvent } from '../types'

export async function sendMessage(
  message: string,
  threadId: string | null,
  onStep: (step: StepEvent) => void,
  onToken: (text: string) => void,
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
    buffer = buffer.replace(/\r\n/g, '\n')

    const parts = buffer.split('\n\n')
    buffer = parts.pop() || ''

    for (const part of parts) {
      if (!part.trim()) continue
      const lines = part.split('\n')
      let eventType = ''
      const dataLines: string[] = []

      for (const line of lines) {
        if (line.startsWith('event:')) {
          eventType = line.slice(6).trim()
        } else if (line.startsWith('data:')) {
          dataLines.push(line.slice(5).trim())
        }
      }

      if (dataLines.length === 0) continue
      const dataStr = dataLines.join('')

      if (eventType === 'step') {
        try { onStep(JSON.parse(dataStr)) } catch { /* skip */ }
      } else if (eventType === 'token') {
        try {
          const { text } = JSON.parse(dataStr)
          if (text) onToken(text)
        } catch { /* skip */ }
      } else if (eventType === 'message') {
        try { onMessage(JSON.parse(dataStr)) } catch (e) {
          console.error('[SSE] message parse error:', e)
        }
      } else if (eventType === 'done') {
        onDone()
      } else if (eventType === 'error') {
        onError('Server error')
      }
    }
  }
}
