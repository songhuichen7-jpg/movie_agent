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
  const [streamingText, setStreamingText] = useState('')
  const stepsRef = useRef<ProcessStep[]>([])
  const streamingRef = useRef('')

  const send = useCallback(async (content: string) => {
    const userMsg: ChatMessage = { role: 'user', content }
    setMessages(prev => [...prev, userMsg])
    setIsLoading(true)
    setCurrentSteps([])
    setStreamingText('')
    stepsRef.current = []
    streamingRef.current = ''

    await sendMessage(
      content,
      threadId,
      // onStep
      (step: StepEvent) => {
        const updated: ProcessStep[] = [
          ...stepsRef.current.map(s => ({ ...s, status: 'done' as const })),
          { node: step.node, label: step.label, detail: step.detail, status: 'running' as const },
        ]
        stepsRef.current = updated
        setCurrentSteps([...updated])
      },
      // onToken -- streaming LLM output
      (text: string) => {
        streamingRef.current += text
        setStreamingText(streamingRef.current)
      },
      // onMessage -- final complete message with recommendations
      (data: ChatResponse) => {
        if (!threadId) setThreadId(data.thread_id)
        const finalSteps = stepsRef.current.map(s => ({ ...s, status: 'done' as const }))

        const assistantMsg: ChatMessage = {
          role: 'assistant',
          content: data.reply,
          recommendations: data.recommendations,
          sources: data.sources,
          steps: finalSteps,
        }
        setMessages(prev => [...prev, assistantMsg])
        setLastSources(data.sources)
        setStreamingText('')
        streamingRef.current = ''
      },
      // onDone
      () => {
        setIsLoading(false)
        setCurrentSteps([])
        setStreamingText('')
        streamingRef.current = ''
      },
      // onError
      (error: string) => {
        setMessages(prev => [...prev, { role: 'assistant', content: `错误: ${error}` }])
        setIsLoading(false)
        setCurrentSteps([])
        setStreamingText('')
        streamingRef.current = ''
      },
    )
  }, [threadId])

  const resetChat = useCallback(() => {
    setMessages([])
    setThreadId(null)
    setSelectedMovie(null)
    setLastSources(null)
    setCurrentSteps([])
    setStreamingText('')
  }, [])

  return { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps, streamingText }
}
