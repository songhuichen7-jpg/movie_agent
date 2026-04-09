import { useEffect, useState } from 'react'
import type { MovieRecommendation, ChatResponse } from '../types'

interface MovieDetail {
  tmdb_id: number
  title: string
  overview: string
  rating: number | null
  poster_url: string | null
  directors: string[]
  actors: string[]
  genres: string[]
}

interface Props {
  movie: MovieRecommendation | null
  sources: ChatResponse['sources'] | null
}

export function DetailPanel({ movie, sources }: Props) {
  const [detail, setDetail] = useState<MovieDetail | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!movie) { setDetail(null); return }
    setLoading(true)
    fetch(`/api/movie/${movie.tmdb_id}`)
      .then(r => r.json())
      .then(setDetail)
      .catch(() => setDetail(null))
      .finally(() => setLoading(false))
  }, [movie?.tmdb_id])

  if (!movie) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-600 gap-3">
        <span className="text-5xl opacity-40">🎥</span>
        <p className="text-sm text-gray-500">点击电影卡片查看详情</p>
      </div>
    )
  }

  const graphSource = sources?.graph.find(g => g.tmdb_id === movie.tmdb_id)
  const ragSources = sources?.rag.filter(r => r.tmdb_id === movie.tmdb_id) || []
  const posterUrl = detail?.poster_url || movie.poster_url
  const rating = detail?.rating || movie.rating

  return (
    <div className="overflow-y-auto h-full">
      {/* Hero poster */}
      <div className="relative">
        {posterUrl ? (
          <div className="relative h-72 overflow-hidden">
            <img src={posterUrl} alt={movie.title} className="w-full h-full object-cover blur-sm scale-110 opacity-40" />
            <div className="absolute inset-0 bg-gradient-to-b from-transparent via-gray-900/60 to-gray-900" />
            <div className="absolute bottom-0 left-0 right-0 p-6 flex gap-4 items-end">
              <img src={posterUrl} alt={movie.title} className="w-24 h-36 rounded-lg object-cover shadow-2xl flex-shrink-0 ring-1 ring-white/10" />
              <div className="pb-1">
                <h2 className="text-xl font-bold text-white leading-tight drop-shadow-lg">{movie.title}</h2>
                {rating ? (
                  <div className="flex items-center gap-1.5 mt-1.5">
                    <span className="text-amber-400 text-sm">★</span>
                    <span className="text-base font-semibold text-amber-400">{rating.toFixed(1)}</span>
                  </div>
                ) : null}
              </div>
            </div>
          </div>
        ) : (
          <div className="p-6">
            <h2 className="text-xl font-bold text-white">{movie.title}</h2>
          </div>
        )}
      </div>

      <div className="px-6 py-4 space-y-5">
        {/* Genres & metadata */}
        {loading ? (
          <div className="space-y-3">
            <div className="h-3 skeleton rounded w-3/4" />
            <div className="h-3 skeleton rounded w-1/2" />
            <div className="h-20 skeleton rounded" />
          </div>
        ) : detail ? (
          <>
            {/* Genre tags */}
            {detail.genres.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {detail.genres.map(g => (
                  <span key={g} className="text-[11px] px-2 py-0.5 rounded-full bg-gray-800 text-gray-400 border border-gray-700">
                    {g}
                  </span>
                ))}
              </div>
            )}

            {/* Directors & actors */}
            <div className="space-y-2">
              {detail.directors.length > 0 && (
                <div className="flex items-start gap-2 text-sm">
                  <span className="text-gray-500 flex-shrink-0 w-10">导演</span>
                  <span className="text-gray-300">{detail.directors.join('、')}</span>
                </div>
              )}
              {detail.actors.length > 0 && (
                <div className="flex items-start gap-2 text-sm">
                  <span className="text-gray-500 flex-shrink-0 w-10">主演</span>
                  <span className="text-gray-300">{detail.actors.join('、')}</span>
                </div>
              )}
            </div>

            {/* Overview */}
            {detail.overview && (
              <div>
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">剧情简介</h3>
                <p className="text-sm text-gray-400 leading-relaxed">{detail.overview}</p>
              </div>
            )}
          </>
        ) : null}

        {/* Graph source */}
        {graphSource && (
          <div>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">图谱关联</h3>
            <div className="bg-violet-500/10 rounded-xl p-3.5 text-sm space-y-1.5 border border-violet-500/20">
              {graphSource.shared_director && (
                <div className="flex items-center gap-2">
                  <span className="text-violet-400">🎬</span>
                  <span className="text-gray-300">同导演: <strong className="text-violet-300">{graphSource.shared_director}</strong></span>
                </div>
              )}
              {graphSource.shared_genres ? (
                <div className="flex items-center gap-2">
                  <span className="text-violet-400">🏷️</span>
                  <span className="text-gray-300">共同类型: <strong className="text-violet-300">{graphSource.shared_genres}</strong> 个</span>
                </div>
              ) : null}
              {!graphSource.shared_director && !graphSource.shared_genres && (
                <p className="text-gray-500">通过知识图谱关联发现</p>
              )}
            </div>
          </div>
        )}

        {/* RAG sources */}
        {ragSources.length > 0 && (
          <div>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">影评匹配</h3>
            <div className="space-y-2">
              {ragSources.map((r, i) => (
                <div key={i} className="bg-emerald-500/10 rounded-xl p-3.5 text-sm border border-emerald-500/20">
                  <p className="text-gray-300 leading-relaxed">{r.matched_content}</p>
                  <p className="text-xs text-gray-500 mt-2">来源: {r.source}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {!graphSource && ragSources.length === 0 && !loading && (
          <p className="text-gray-600 text-sm text-center pt-4">暂无来源数据</p>
        )}
      </div>
    </div>
  )
}
