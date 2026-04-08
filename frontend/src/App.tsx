import { useChat } from './hooks/useChat'
import { ChatPanel } from './components/ChatPanel'
import { DetailPanel } from './components/DetailPanel'

export default function App() {
  const { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources, currentSteps } = useChat()

  return (
    <div className="h-screen flex flex-col bg-white">
      <header className="border-b px-6 py-3 flex justify-between items-center">
        <h1 className="text-lg font-bold text-gray-900">Movie Agent</h1>
        <button
          onClick={resetChat}
          className="text-sm text-gray-500 hover:text-gray-700"
        >
          新对话
        </button>
      </header>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-1/2 border-r">
          <ChatPanel
            messages={messages}
            isLoading={isLoading}
            currentSteps={currentSteps}
            onSend={send}
            onSelectMovie={setSelectedMovie}
          />
        </div>
        <div className="w-1/2">
          <DetailPanel movie={selectedMovie} sources={lastSources} />
        </div>
      </div>
    </div>
  )
}
