import type { MovieRecommendation, ChatResponse } from '../types'

interface Props {
  movie: MovieRecommendation | null
  sources: ChatResponse['sources'] | null
}

export function DetailPanel({ movie, sources }: Props) {
  if (!movie) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        <p>点击左侧电影卡片查看详情</p>
      </div>
    )
  }

  const graphSource = sources?.graph.find(g => g.tmdb_id === movie.tmdb_id)
  const ragSources = sources?.rag.filter(r => r.tmdb_id === movie.tmdb_id) || []

  return (
    <div className="p-6 space-y-4 overflow-y-auto h-full">
      <div className="flex gap-4">
        {movie.poster_url && (
          <img
            src={movie.poster_url}
            alt={movie.title}
            className="w-32 h-48 rounded-lg object-cover shadow-md flex-shrink-0"
          />
        )}
        <div>
          <h2 className="text-xl font-bold text-gray-900">{movie.title}</h2>
          {movie.rating && (
            <p className="text-yellow-600 font-medium mt-1">评分: {movie.rating}</p>
          )}
        </div>
      </div>

      {graphSource && (
        <div>
          <h3 className="text-sm font-semibold text-gray-600 mb-2">图谱关联</h3>
          <div className="bg-blue-50 rounded p-3 text-sm space-y-1">
            {graphSource.shared_director && <p>同导演: {graphSource.shared_director}</p>}
            {graphSource.shared_genres && (
              <p>共同类型: {graphSource.shared_genres} 个</p>
            )}
            {!graphSource.shared_director && !graphSource.shared_genres && (
              <p>通过知识图谱关联发现</p>
            )}
          </div>
        </div>
      )}

      {ragSources.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-gray-600 mb-2">影评匹配</h3>
          <div className="space-y-2">
            {ragSources.map((r, i) => (
              <div key={i} className="bg-green-50 rounded p-3 text-sm">
                <p className="text-gray-700">{r.matched_content}</p>
                <p className="text-xs text-gray-400 mt-1">来源: {r.source}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {!graphSource && ragSources.length === 0 && (
        <p className="text-gray-400 text-sm">暂无来源数据</p>
      )}
    </div>
  )
}
