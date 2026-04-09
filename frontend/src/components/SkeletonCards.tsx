export function SkeletonCards() {
  return (
    <div className="flex gap-3 overflow-hidden">
      {[1, 2, 3, 4].map(i => (
        <div key={i} className="flex-shrink-0 w-36 rounded-xl overflow-hidden bg-gray-800/60 border border-gray-700/50">
          <div className="aspect-[2/3] skeleton" />
          <div className="p-2.5 space-y-2">
            <div className="h-3 skeleton rounded w-4/5" />
            <div className="h-2.5 skeleton rounded w-3/5" />
          </div>
        </div>
      ))}
    </div>
  )
}
