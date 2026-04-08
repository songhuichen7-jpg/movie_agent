export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  recommendations?: MovieRecommendation[]
  sources?: {
    graph: GraphResult[]
    rag: RagResult[]
  }
  steps?: ProcessStep[]
}

export interface ProcessStep {
  node: string
  label: string
  detail?: string
  status: 'running' | 'done'
}

export interface MovieRecommendation {
  tmdb_id: number
  title: string
  rating?: number
  poster_url?: string
  matched_content?: string
  source?: string
  shared_director?: string
  shared_genres?: number
}

export interface GraphResult {
  tmdb_id: number
  title: string
  rating?: number
  poster_url?: string
  movie?: string
  shared_director?: string
  shared_genres?: number
}

export interface RagResult {
  tmdb_id: number
  title: string
  matched_content: string
  source: string
}

export interface ChatResponse {
  thread_id: string
  reply: string
  recommendations: MovieRecommendation[]
  sources: {
    graph: GraphResult[]
    rag: RagResult[]
  }
}

export interface StepEvent {
  node: string
  label: string
  detail?: string
}
