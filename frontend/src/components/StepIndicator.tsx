import type { ProcessStep } from '../types'

interface Props {
  steps: ProcessStep[]
  isLive?: boolean
}

const NODE_ICONS: Record<string, string> = {
  entity_extract: '🔍',
  intent_router: '🧭',
  graph_node: '🕸️',
  rag_node: '📚',
  followup_node: '💬',
  response_node: '✍️',
}

export function StepIndicator({ steps, isLive: _isLive = false }: Props) {
  if (steps.length === 0) return null

  return (
    <div className="space-y-1.5 my-2">
      {steps.map((step, i) => (
        <div key={i} className="flex items-center gap-2 text-xs">
          <span className="w-4 text-center flex-shrink-0">
            {step.status === 'running' ? (
              <span className="inline-block w-3 h-3 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
            ) : (
              <span className="text-green-500">✓</span>
            )}
          </span>
          <span className="flex-shrink-0">{NODE_ICONS[step.node] || '⚙️'}</span>
          <span className={step.status === 'running' ? 'text-blue-600 font-medium' : 'text-gray-500'}>
            {step.label}
          </span>
          {step.detail && step.status === 'done' && (
            <span className="text-gray-400 truncate">— {step.detail}</span>
          )}
        </div>
      ))}
    </div>
  )
}
