import type { MovieRecommendation, ChatResponse } from '../types'

interface Props {
  movie: MovieRecommendation | null
  sources: ChatResponse['sources'] | null
}

export function DetailPanel({ movie, sources }: Props) {
  if (!movie) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-300 gap-2">
        <span className="text-4xl">🎥</span>
        <p className="text-sm">点击电影卡片查看详情</p>
      </div>
    )
  }

  const graphSource = sources?.graph.find(g => g.tmdb_id === movie.tmdb_id)
  const ragSources = sources?.rag.filter(r => r.tmdb_id === movie.tmdb_id) || []

  return (
    <div className="p-6 space-y-5 overflow-y-auto h-full">
      <div className="flex gap-5">
        {movie.poster_url ? (
          <img
            src={movie.poster_url}
            alt={movie.title}
            className="w-28 h-42 rounded-xl object-cover shadow-lg flex-shrink-0"
          />
        ) : (
          <div className="w-28 h-42 rounded-xl bg-gray-100 flex-shrink-0 flex items-center justify-center text-4xl text-gray-300">
            🎬
          </div>
        )}
        <div className="pt-1">
          <h2 className="text-xl font-bold text-gray-900 leading-tight">{movie.title}</h2>
          {movie.rating ? (
            <div className="flex items-center gap-1.5 mt-2">
              <span className="text-amber-500">★</span>
              <span className="text-lg font-semibold text-amber-600">{movie.rating.toFixed(1)}</span>
            </div>
          ) : null}
        </div>
      </div>

      {graphSource && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">图谱关联</h3>
          <div className="bg-blue-50 rounded-xl p-3.5 text-sm space-y-1 border border-blue-100">
            {graphSource.shared_director && (
              <div className="flex items-center gap-2">
                <span className="text-blue-400">🎬</span>
                <span className="text-gray-700">同导演: <strong>{graphSource.shared_director}</strong></span>
              </div>
            )}
            {graphSource.shared_genres ? (
              <div className="flex items-center gap-2">
                <span className="text-blue-400">🏷️</span>
                <span className="text-gray-700">共同类型: <strong>{graphSource.shared_genres}</strong> 个</span>
              </div>
            ) : null}
            {!graphSource.shared_director && !graphSource.shared_genres && (
              <p className="text-gray-500">通过知识图谱关联发现</p>
            )}
          </div>
        </div>
      )}

      {ragSources.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">影评匹配</h3>
          <div className="space-y-2">
            {ragSources.map((r, i) => (
              <div key={i} className="bg-emerald-50 rounded-xl p-3.5 text-sm border border-emerald-100">
                <p className="text-gray-700 leading-relaxed">{r.matched_content}</p>
                <p className="text-xs text-gray-400 mt-2">来源: {r.source}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {!graphSource && ragSources.length === 0 && (
        <p className="text-gray-300 text-sm text-center pt-4">暂无来源数据</p>
      )}
    </div>
  )
}
