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
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="4" width="20" height="16" rx="3" stroke="url(#grad)" strokeWidth="1.8"/>
            <path d="M2 9h20M2 15h20M8 4v16M16 4v16" stroke="url(#grad)" strokeWidth="1.2" opacity="0.5"/>
            <circle cx="12" cy="12" r="3" fill="url(#grad)" opacity="0.9"/>
            <defs>
              <linearGradient id="grad" x1="2" y1="4" x2="22" y2="20" gradientUnits="userSpaceOnUse">
                <stop stopColor="#60a5fa"/>
                <stop offset="1" stopColor="#a78bfa"/>
              </linearGradient>
            </defs>
          </svg>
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
