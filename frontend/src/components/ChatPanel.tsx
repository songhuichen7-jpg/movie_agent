import { useState, useRef, useEffect } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { MessageBubble } from './MessageBubble'
import { StepIndicator } from './StepIndicator'
import { SkeletonCards } from './SkeletonCards'
import type { ChatMessage, MovieRecommendation, ProcessStep } from '../types'

interface Props {
  messages: ChatMessage[]
  isLoading: boolean
  currentSteps: ProcessStep[]
  streamingText: string
  onSend: (message: string) => void
  onSelectMovie: (movie: MovieRecommendation) => void
  selectedMovieId?: number
}

const QUICK_PROMPTS = [
  { icon: '🔍', label: '找类似电影', prompt: '推荐类似盗梦空间的电影' },
  { icon: '⚔️', label: '对比两部片', prompt: '对比肖申克的救赎和教父' },
  { icon: '🎭', label: '按类型推荐', prompt: '推荐几部经典科幻电影' },
  { icon: '🌟', label: '高分必看', prompt: '推荐评分最高的动画电影' },
  { icon: '🎬', label: '导演作品', prompt: '诺兰导演的电影有哪些' },
  { icon: '😢', label: '按心情推荐', prompt: '心情低落时适合看什么电影' },
]

export function ChatPanel({ messages, isLoading, currentSteps, streamingText, onSend, onSelectMovie, selectedMovieId }: Props) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, currentSteps])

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
    <div className="flex flex-col h-full bg-gray-950">
      <div className="flex-1 overflow-y-auto px-6 py-4">
        {/* Empty state */}
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full gap-8">
            <div className="text-center space-y-2">
              <div className="text-5xl mb-3">🎬</div>
              <p className="text-lg font-semibold text-gray-200">Movie Agent</p>
              <p className="text-sm text-gray-500">你的 AI 电影推荐助手 — 搜索、对比、发现好片</p>
            </div>
            <div className="grid grid-cols-3 gap-2.5 max-w-md">
              {QUICK_PROMPTS.map(q => (
                <button
                  key={q.label}
                  onClick={() => onSend(q.prompt)}
                  className="flex flex-col items-center gap-1.5 p-3 rounded-xl border border-gray-800 bg-gray-900/50 hover:bg-gray-800 hover:border-gray-600 transition-all group"
                >
                  <span className="text-xl group-hover:scale-110 transition-transform">{q.icon}</span>
                  <span className="text-xs text-gray-400 group-hover:text-gray-200 transition-colors">{q.label}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Messages */}
        {messages.map((msg, i) => (
          <MessageBubble
            key={i}
            message={msg}
            onSelectMovie={onSelectMovie}
            selectedMovieId={selectedMovieId}
          />
        ))}

        {/* Live loading state */}
        {isLoading && (
          <div className="flex justify-start mb-4">
            <div className="max-w-[92%] space-y-3">
              {currentSteps.length > 0 && (
                <div className="bg-gray-800/60 border border-gray-700/50 rounded-xl px-4 py-3">
                  <StepIndicator steps={currentSteps} isLive />
                </div>
              )}
              {/* Streaming text */}
              {streamingText && (
                <div className="prose-chat text-sm text-gray-300 leading-relaxed">
                  <Markdown remarkPlugins={[remarkGfm]}>{streamingText}</Markdown>
                  <span className="inline-block w-1.5 h-4 bg-blue-400 animate-pulse ml-0.5 align-middle" />
                </div>
              )}
              {/* Skeleton cards while no text yet */}
              {!streamingText && <SkeletonCards />}
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-gray-800 bg-gray-900/60 backdrop-blur-md px-4 py-3">
        <div className="relative max-w-2xl mx-auto">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="描述你想看的电影..."
            rows={1}
            className="w-full resize-none rounded-2xl border border-gray-700 bg-gray-800/80 pl-4 pr-12 py-3 text-sm leading-6 text-gray-100 placeholder:text-gray-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all"
            disabled={isLoading}
          />
          <button
            onClick={handleSubmit}
            disabled={isLoading || !input.trim()}
            className="absolute right-2 bottom-2 w-8 h-8 flex items-center justify-center rounded-lg bg-blue-600 text-white hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 transition-all"
          >
            {isLoading ? (
              <span className="inline-block w-3.5 h-3.5 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
            ) : (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            )}
          </button>
        </div>
        <p className="text-center text-[10px] text-gray-600 mt-1.5">Enter 发送 · Shift+Enter 换行</p>
      </div>
    </div>
  )
}
