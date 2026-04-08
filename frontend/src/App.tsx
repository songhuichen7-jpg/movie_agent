import { useChat } from './hooks/useChat'
import { ChatPanel } from './components/ChatPanel'
import { DetailPanel } from './components/DetailPanel'

export default function App() {
  const { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps } = useChat()

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center shadow-sm">
        <div className="flex items-center gap-2.5">
          <span className="text-xl">🎬</span>
          <h1 className="text-lg font-semibold text-gray-800 tracking-tight">Movie Agent</h1>
        </div>
        <button
          onClick={resetChat}
          className="text-sm text-gray-400 hover:text-gray-600 transition-colors px-3 py-1.5 rounded-md hover:bg-gray-100"
        >
          + 新对话
        </button>
      </header>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-3/5 border-r border-gray-200 bg-white">
          <ChatPanel
            messages={messages}
            isLoading={isLoading}
            currentSteps={currentSteps}
            onSend={send}
            onSelectMovie={setSelectedMovie}
          />
        </div>
        <div className="w-2/5 bg-gray-50">
          <DetailPanel movie={selectedMovie} sources={lastSources} />
        </div>
      </div>
    </div>
  )
}
