import type { MovieRecommendation } from '../types'

interface Props {
  movie: MovieRecommendation
  isSelected?: boolean
  onClick: () => void
}

function RatingStars({ rating }: { rating: number }) {
  const stars = Math.round(rating / 2)
  return (
    <div className="flex items-center gap-1">
      <div className="flex gap-0.5">
        {[1, 2, 3, 4, 5].map(i => (
          <span key={i} className={`text-xs ${i <= stars ? 'text-amber-400' : 'text-gray-700'}`}>★</span>
        ))}
      </div>
      <span className="text-xs font-medium text-amber-400/80">{rating.toFixed(1)}</span>
    </div>
  )
}

function SourceTag({ movie }: { movie: MovieRecommendation }) {
  if (movie.shared_director) {
    return <span className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/20 text-violet-300 border border-violet-500/30">🎬 同导演</span>
  }
  if (movie.shared_genres && movie.shared_genres > 0) {
    return <span className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded-full bg-blue-500/20 text-blue-300 border border-blue-500/30">🏷️ 类型相似</span>
  }
  if (movie.source === 'review') {
    return <span className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">📝 影评匹配</span>
  }
  if (movie.source === 'overview') {
    return <span className="inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">📖 剧情相似</span>
  }
  return null
}

export function MovieCard({ movie, isSelected, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className={`flex-shrink-0 w-36 text-left rounded-xl overflow-hidden transition-all group
        ${isSelected
          ? 'ring-2 ring-blue-500 shadow-lg shadow-blue-500/20'
          : 'hover:ring-1 hover:ring-gray-600 hover:shadow-lg hover:shadow-black/30'
        }
        bg-gray-800/60 border border-gray-700/50 hover:border-gray-600`}
    >
      {/* Poster */}
      <div className="relative aspect-[2/3] bg-gray-800 overflow-hidden">
        {movie.poster_url ? (
          <img
            src={movie.poster_url}
            alt={movie.title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-3xl text-gray-600">🎬</div>
        )}
        {/* Rating overlay */}
        {movie.rating ? (
          <div className="absolute top-1.5 right-1.5 bg-black/70 backdrop-blur-sm rounded-md px-1.5 py-0.5 text-[10px] font-bold text-amber-400">
            ★ {movie.rating.toFixed(1)}
          </div>
        ) : null}
      </div>

      {/* Info */}
      <div className="p-2.5 space-y-1.5">
        <p className="text-xs font-medium text-gray-200 leading-tight line-clamp-2 group-hover:text-white transition-colors">
          {movie.title}
        </p>
        {movie.rating ? <RatingStars rating={movie.rating} /> : null}
        <SourceTag movie={movie} />
      </div>
    </button>
  )
}
