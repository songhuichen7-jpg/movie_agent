import type { ChatMessage, MovieRecommendation } from '../types'
import { MovieCard } from './MovieCard'
import { StepIndicator } from './StepIndicator'

interface Props {
  message: ChatMessage
  onSelectMovie: (movie: MovieRecommendation) => void
}

export function MessageBubble({ message, onSelectMovie }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`max-w-[85%] rounded-lg px-4 py-3 ${
        isUser ? 'bg-blue-600 text-white' : 'bg-gray-50 text-gray-900 border border-gray-200'
      }`}>
        {!isUser && message.steps && message.steps.length > 0 && (
          <StepIndicator steps={message.steps} />
        )}
        <p className="whitespace-pre-wrap">{message.content}</p>
        {message.recommendations && message.recommendations.length > 0 && (
          <div className="mt-3 space-y-2">
            {message.recommendations.slice(0, 5).map((movie) => (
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
