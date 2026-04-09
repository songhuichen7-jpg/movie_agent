import { useChat } from './hooks/useChat'
import { ChatPanel } from './components/ChatPanel'
import { DetailPanel } from './components/DetailPanel'

export default function App() {
  const { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps, streamingText } = useChat()

  return (
    <div className="h-screen flex flex-col bg-gray-950">
      {/* Header */}
      <header className="bg-gray-900/80 backdrop-blur-md border-b border-gray-800 px-6 py-3 flex justify-between items-center z-10">
        <div className="flex items-center gap-2">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path d="M4 4l4 2v12l-4 2V4z" fill="#f59e0b"/>
            <path d="M20 4l-4 2v12l4 2V4z" fill="#f59e0b"/>
            <rect x="8" y="6" width="8" height="12" rx="1" fill="#fbbf24"/>
            <rect x="10" y="9" width="4" height="3" rx="0.5" fill="#1a1a2e"/>
          </svg>
          <span className="text-base font-semibold text-gray-100 tracking-tight">Movie Agent</span>
        </div>
        <button
          onClick={resetChat}
          className="text-xs text-gray-500 hover:text-gray-300 transition-colors px-3 py-1.5 rounded-lg hover:bg-gray-800 border border-transparent hover:border-gray-700"
        >
          + 新对话
        </button>
      </header>

      {/* Main */}
      <div className="flex-1 flex overflow-hidden">
        <div className="w-3/5 border-r border-gray-800">
          <ChatPanel
            messages={messages}
            isLoading={isLoading}
            currentSteps={currentSteps}
            streamingText={streamingText}
            onSend={send}
            onSelectMovie={setSelectedMovie}
            selectedMovieId={selectedMovie?.tmdb_id}
          />
        </div>
        <div className="w-2/5 bg-gray-900/50">
          <DetailPanel movie={selectedMovie} sources={lastSources} />
        </div>
      </div>
    </div>
  )
}
