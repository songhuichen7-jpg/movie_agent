import { useState, useRef, useEffect } from 'react'
import { MessageBubble } from './MessageBubble'
import { StepIndicator } from './StepIndicator'
import type { ChatMessage, MovieRecommendation, ProcessStep } from '../types'

interface Props {
  messages: ChatMessage[]
  isLoading: boolean
  currentSteps: ProcessStep[]
  onSend: (message: string) => void
  onSelectMovie: (movie: MovieRecommendation) => void
}

export function ChatPanel({ messages, isLoading, currentSteps, onSend, onSelectMovie }: Props) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, currentSteps])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return
    onSend(input.trim())
    setInput('')
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full text-gray-400">
            <p>试试问: "推荐类似盗梦空间的电影"</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble key={i} message={msg} onSelectMovie={onSelectMovie} />
        ))}
        {isLoading && currentSteps.length > 0 && (
          <div className="flex justify-start mb-4">
            <div className="bg-gray-50 border border-gray-200 rounded-lg px-4 py-3 max-w-[85%]">
              <StepIndicator steps={currentSteps} isLive />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="border-t p-4 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入消息..."
          className="flex-1 rounded-lg border border-gray-300 px-4 py-2 focus:outline-none focus:border-blue-500"
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          发送
        </button>
      </form>
    </div>
  )
}
