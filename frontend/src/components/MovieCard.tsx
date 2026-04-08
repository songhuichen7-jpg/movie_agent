import type { MovieRecommendation } from '../types'

interface Props {
  movie: MovieRecommendation
  onClick: () => void
}

export function MovieCard({ movie, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className="w-full text-left flex gap-3 p-2.5 rounded-xl border border-gray-100 bg-white hover:border-blue-300 hover:shadow-md transition-all group"
    >
      {movie.poster_url ? (
        <img
          src={movie.poster_url}
          alt={movie.title}
          className="w-11 h-16 rounded-lg object-cover flex-shrink-0 shadow-sm"
        />
      ) : (
        <div className="w-11 h-16 rounded-lg bg-gray-100 flex-shrink-0 flex items-center justify-center text-gray-300 text-lg">
          🎬
        </div>
      )}
      <div className="flex-1 min-w-0 py-0.5">
        <div className="flex justify-between items-center gap-2">
          <span className="font-medium text-sm text-gray-800 truncate group-hover:text-blue-600 transition-colors">
            {movie.title}
          </span>
          {movie.rating ? (
            <span className="text-xs font-medium text-amber-500 bg-amber-50 px-1.5 py-0.5 rounded flex-shrink-0">
              {movie.rating.toFixed(1)}
            </span>
          ) : null}
        </div>
        {movie.shared_director && (
          <p className="text-xs text-blue-500 mt-0.5">同导演: {movie.shared_director}</p>
        )}
        {movie.matched_content && (
          <p className="text-xs text-gray-400 mt-0.5 line-clamp-1">{movie.matched_content}</p>
        )}
      </div>
    </button>
  )
}
