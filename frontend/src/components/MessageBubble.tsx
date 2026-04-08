import type { ChatMessage, MovieRecommendation } from '../types'
import { MovieCard } from './MovieCard'
import { StepIndicator } from './StepIndicator'

interface Props {
  message: ChatMessage
  onSelectMovie: (movie: MovieRecommendation) => void
}

export function MessageBubble({ message, onSelectMovie }: Props) {
  const isUser = message.role === 'user'

  if (isUser) {
    return (
      <div className="flex justify-end mb-4">
        <div className="max-w-[75%] rounded-2xl rounded-br-md bg-blue-600 text-white px-4 py-2.5 shadow-sm">
          <p className="text-sm whitespace-pre-wrap">{message.content}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex justify-start mb-5">
      <div className="max-w-[88%]">
        {message.steps && message.steps.length > 0 && (
          <div className="mb-2 bg-white border border-gray-100 rounded-xl px-3 py-2 shadow-sm">
            <StepIndicator steps={message.steps} />
          </div>
        )}
        <div className="text-sm text-gray-800 leading-relaxed whitespace-pre-wrap">
          {message.content}
        </div>
        {message.recommendations && message.recommendations.length > 0 && (
          <div className="mt-3 grid gap-2">
            {message.recommendations.slice(0, 6).map((movie) => (
              <MovieCard
                key={movie.tmdb_id}
                movie={movie}
                onClick={() => onSelectMovie(movie)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
