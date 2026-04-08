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
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, currentSteps])

  // Auto-resize textarea
  useEffect(() => {
    const el = textareaRef.current
    if (el) {
      el.style.height = 'auto'
      el.style.height = Math.min(el.scrollHeight, 120) + 'px'
    }
  }, [input])

  const handleSubmit = () => {
    if (!input.trim() || isLoading) return
    onSend(input.trim())
    setInput('')
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto px-6 py-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full gap-6">
            <div className="text-5xl">🎬</div>
            <div className="text-center">
              <p className="text-gray-800 font-medium text-lg">Movie Agent</p>
              <p className="text-gray-400 text-sm mt-1">你的 AI 电影推荐助手</p>
            </div>
            <div className="flex flex-wrap gap-2 justify-center max-w-md">
              {['推荐类似盗梦空间的电影', '科幻片入门推荐', '肖申克的救赎和教父对比'].map(q => (
                <button
                  key={q}
                  onClick={() => onSend(q)}
                  className="text-sm px-3 py-1.5 rounded-full border border-gray-200 text-gray-500 hover:border-blue-400 hover:text-blue-600 hover:bg-blue-50 transition-all"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble key={i} message={msg} onSelectMovie={onSelectMovie} />
        ))}
        {isLoading && currentSteps.length > 0 && (
          <div className="flex justify-start mb-4">
            <div className="bg-white border border-gray-100 rounded-2xl px-4 py-3 max-w-[85%] shadow-sm">
              <StepIndicator steps={currentSteps} isLive />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-gray-100 bg-white p-4">
        <div className="relative flex items-end gap-2 max-w-2xl mx-auto">
          <div className="flex-1 relative">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="描述你想看的电影..."
              rows={1}
              className="w-full resize-none rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 pr-12 text-sm focus:outline-none focus:border-blue-400 focus:bg-white focus:ring-2 focus:ring-blue-100 transition-all placeholder:text-gray-400"
              disabled={isLoading}
            />
          </div>
          <button
            onClick={handleSubmit}
            disabled={isLoading || !input.trim()}
            className="flex-shrink-0 w-10 h-10 flex items-center justify-center rounded-xl bg-blue-600 text-white hover:bg-blue-700 disabled:bg-gray-200 disabled:text-gray-400 transition-all shadow-sm"
          >
            {isLoading ? (
              <span className="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="22" y1="2" x2="11" y2="13" />
                <polygon points="22 2 15 22 11 13 2 9 22 2" />
              </svg>
            )}
          </button>
        </div>
        <p className="text-center text-xs text-gray-300 mt-2">Enter 发送 / Shift+Enter 换行</p>
      </div>
    </div>
  )
}
