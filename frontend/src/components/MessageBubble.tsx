import { useState } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { ChatMessage, MovieRecommendation } from '../types'
import { MovieCard } from './MovieCard'
import { ScrollStrip } from './ScrollStrip'
import { StepIndicator } from './StepIndicator'

interface Props {
  message: ChatMessage
  onSelectMovie: (movie: MovieRecommendation) => void
  selectedMovieId?: number
}

export function MessageBubble({ message, onSelectMovie, selectedMovieId }: Props) {
  const isUser = message.role === 'user'
  const [showAll, setShowAll] = useState(false)

  if (isUser) {
    return (
      <div className="flex justify-end mb-4">
        <div className="max-w-[75%] rounded-2xl rounded-br-md bg-blue-600 text-white px-4 py-2.5 shadow-lg shadow-blue-600/20">
          <p className="text-sm whitespace-pre-wrap">{message.content}</p>
        </div>
      </div>
    )
  }

  const recs = message.recommendations || []
  const INITIAL_SHOW = 10
  const visibleRecs = showAll ? recs : recs.slice(0, INITIAL_SHOW)
  const hasMore = recs.length > INITIAL_SHOW

  return (
    <div className="flex justify-start mb-6">
      <div className="max-w-[92%] space-y-3">
        {/* Steps */}
        {message.steps && message.steps.length > 0 && (
          <div className="bg-gray-800/60 border border-gray-700/50 rounded-xl px-3 py-2">
            <StepIndicator steps={message.steps} />
          </div>
        )}

        {/* Reply text with Markdown */}
        <div className="prose-chat text-sm text-gray-300 leading-relaxed">
          <Markdown remarkPlugins={[remarkGfm]}>{message.content}</Markdown>
        </div>

        {/* Recommendations carousel */}
        {recs.length > 0 && (
          <div className="space-y-2">
            <ScrollStrip>
              {visibleRecs.map((movie) => (
                <MovieCard
                  key={movie.tmdb_id}
                  movie={movie}
                  isSelected={selectedMovieId === movie.tmdb_id}
                  onClick={() => onSelectMovie(movie)}
                />
              ))}
            </ScrollStrip>
            {hasMore && !showAll && (
              <button
                onClick={() => setShowAll(true)}
                className="text-xs text-blue-400 hover:text-blue-300 transition-colors flex items-center gap-1"
              >
                查看全部 {recs.length} 部推荐 →
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
