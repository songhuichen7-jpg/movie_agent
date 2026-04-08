import type { ChatResponse } from '../types'

export async function sendMessage(
  message: string,
  threadId: string | null,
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
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = line.slice(6)
        if (data === '{}') {
          onDone()
          continue
        }
        try {
          const parsed = JSON.parse(data) as ChatResponse
          onMessage(parsed)
        } catch {
          // ignore parse failures
        }
      }
      if (line.startsWith('event: error')) {
        onError('Server error')
      }
    }
  }
}
