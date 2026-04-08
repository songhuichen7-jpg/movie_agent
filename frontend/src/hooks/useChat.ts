import { useState, useCallback } from 'react'
import { sendMessage } from '../api/chat'
import type { ChatMessage, ChatResponse, MovieRecommendation } from '../types'

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [threadId, setThreadId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [selectedMovie, setSelectedMovie] = useState<MovieRecommendation | null>(null)
  const [lastSources, setLastSources] = useState<ChatResponse['sources'] | null>(null)

  const send = useCallback(async (content: string) => {
    const userMsg: ChatMessage = { role: 'user', content }
    setMessages(prev => [...prev, userMsg])
    setIsLoading(true)

    await sendMessage(
      content,
      threadId,
      (data: ChatResponse) => {
        if (!threadId) setThreadId(data.thread_id)
        const assistantMsg: ChatMessage = {
          role: 'assistant',
          content: data.reply,
          recommendations: data.recommendations,
          sources: data.sources,
        }
        setMessages(prev => [...prev, assistantMsg])
        setLastSources(data.sources)
      },
      () => setIsLoading(false),
      (error: string) => {
        setMessages(prev => [...prev, { role: 'assistant', content: `错误: ${error}` }])
        setIsLoading(false)
      },
    )
  }, [threadId])

  const resetChat = useCallback(() => {
    setMessages([])
    setThreadId(null)
    setSelectedMovie(null)
    setLastSources(null)
  }, [])

  return { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources }
}
