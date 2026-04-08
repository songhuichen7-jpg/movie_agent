import type { MovieRecommendation } from '../types'

interface Props {
  movie: MovieRecommendation
  onClick: () => void
}

export function MovieCard({ movie, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className="w-full text-left p-3 bg-white rounded-lg border border-gray-200 hover:border-blue-400 hover:shadow-sm transition-all"
    >
      <div className="flex justify-between items-start">
        <span className="font-medium text-gray-900">{movie.title}</span>
        {movie.rating && (
          <span className="text-sm text-yellow-600 font-medium">{movie.rating}</span>
        )}
      </div>
      {movie.shared_director && (
        <p className="text-xs text-gray-500 mt-1">同导演: {movie.shared_director}</p>
      )}
      {movie.matched_content && (
        <p className="text-xs text-gray-400 mt-1 line-clamp-2">{movie.matched_content}</p>
      )}
    </button>
  )
}
