import { useState, useCallback, useRef } from 'react'
import { sendMessage } from '../api/chat'
import type { ChatMessage, ChatResponse, MovieRecommendation, ProcessStep, StepEvent } from '../types'

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [threadId, setThreadId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [selectedMovie, setSelectedMovie] = useState<MovieRecommendation | null>(null)
  const [lastSources, setLastSources] = useState<ChatResponse['sources'] | null>(null)
  const [currentSteps, setCurrentSteps] = useState<ProcessStep[]>([])
  const stepsRef = useRef<ProcessStep[]>([])

  const send = useCallback(async (content: string) => {
    const userMsg: ChatMessage = { role: 'user', content }
    setMessages(prev => [...prev, userMsg])
    setIsLoading(true)
    setCurrentSteps([])
    stepsRef.current = []

    await sendMessage(
      content,
      threadId,
      (step: StepEvent) => {
        // Mark previous steps as done, add new step as running
        const updated: ProcessStep[] = [
          ...stepsRef.current.map(s => ({ ...s, status: 'done' as const })),
          { node: step.node, label: step.label, detail: step.detail, status: 'running' as const },
        ]
        stepsRef.current = updated
        setCurrentSteps([...updated])
      },
      (data: ChatResponse) => {
        if (!threadId) setThreadId(data.thread_id)
        // Mark all steps as done
        const finalSteps = stepsRef.current.map(s => ({ ...s, status: 'done' as const }))
        stepsRef.current = finalSteps
        setCurrentSteps([...finalSteps])

        const assistantMsg: ChatMessage = {
          role: 'assistant',
          content: data.reply,
          recommendations: data.recommendations,
          sources: data.sources,
          steps: finalSteps,
        }
        setMessages(prev => [...prev, assistantMsg])
        setLastSources(data.sources)
      },
      () => {
        setIsLoading(false)
        setCurrentSteps([])
      },
      (error: string) => {
        setMessages(prev => [...prev, { role: 'assistant', content: `错误: ${error}` }])
        setIsLoading(false)
        setCurrentSteps([])
      },
    )
  }, [threadId])

  const resetChat = useCallback(() => {
    setMessages([])
    setThreadId(null)
    setSelectedMovie(null)
    setLastSources(null)
    setCurrentSteps([])
  }, [])

  return { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps }
}
