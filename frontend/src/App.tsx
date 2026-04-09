import { useChat } from './hooks/useChat'
import { ChatPanel } from './components/ChatPanel'
import { DetailPanel } from './components/DetailPanel'

export default function App() {
  const { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps, streamingText } = useChat()

  return (
    <div className="h-screen flex flex-col bg-gray-950">
      {/* Header */}
      <header className="bg-gray-900/80 backdrop-blur-md border-b border-gray-800 px-6 py-3 flex justify-between items-center z-10">
        <div className="flex items-center gap-2.5">
          <span className="text-xl">🎬</span>
          <h1 className="text-base font-semibold text-gray-100 tracking-tight">Movie Agent</h1>
          <span className="text-xs text-gray-500 border border-gray-700 rounded-full px-2 py-0.5">AI</span>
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
