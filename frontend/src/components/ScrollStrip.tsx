import { useRef, useState, useEffect, useCallback } from 'react'

interface Props {
  children: React.ReactNode
}

export function ScrollStrip({ children }: Props) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [canScrollLeft, setCanScrollLeft] = useState(false)
  const [canScrollRight, setCanScrollRight] = useState(false)
  const isDragging = useRef(false)
  const startX = useRef(0)
  const scrollLeft = useRef(0)
  const hasMoved = useRef(false)

  const updateArrows = useCallback(() => {
    const el = containerRef.current
    if (!el) return
    setCanScrollLeft(el.scrollLeft > 2)
    setCanScrollRight(el.scrollLeft < el.scrollWidth - el.clientWidth - 2)
  }, [])

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    updateArrows()
    const observer = new ResizeObserver(updateArrows)
    observer.observe(el)
    return () => observer.disconnect()
  }, [updateArrows, children])

  const scroll = (dir: number) => {
    containerRef.current?.scrollBy({ left: dir * 300, behavior: 'smooth' })
  }

  // Mouse drag to scroll
  const onMouseDown = (e: React.MouseEvent) => {
    const el = containerRef.current
    if (!el) return
    isDragging.current = true
    hasMoved.current = false
    startX.current = e.pageX - el.offsetLeft
    scrollLeft.current = el.scrollLeft
    el.style.cursor = 'grabbing'
  }

  const onMouseMove = (e: React.MouseEvent) => {
    if (!isDragging.current) return
    const el = containerRef.current
    if (!el) return
    e.preventDefault()
    const x = e.pageX - el.offsetLeft
    const walk = x - startX.current
    if (Math.abs(walk) > 3) hasMoved.current = true
    el.scrollLeft = scrollLeft.current - walk
  }

  const onMouseUp = () => {
    isDragging.current = false
    const el = containerRef.current
    if (el) el.style.cursor = 'grab'
  }

  // Prevent click on cards after drag
  const onClickCapture = (e: React.MouseEvent) => {
    if (hasMoved.current) {
      e.stopPropagation()
      e.preventDefault()
    }
  }

  return (
    <div className="relative group">
      {/* Left arrow */}
      {canScrollLeft && (
        <button
          onClick={() => scroll(-1)}
          className="absolute left-0 top-1/2 -translate-y-1/2 z-10 w-8 h-8 flex items-center justify-center rounded-full bg-gray-800/90 border border-gray-600 shadow-lg opacity-0 group-hover:opacity-100 transition-opacity hover:bg-gray-700"
        >
          <span className="text-white text-base font-bold">‹</span>
        </button>
      )}

      {/* Scrollable area */}
      <div
        ref={containerRef}
        onScroll={updateArrows}
        onMouseDown={onMouseDown}
        onMouseMove={onMouseMove}
        onMouseUp={onMouseUp}
        onMouseLeave={onMouseUp}
        onClickCapture={onClickCapture}
        className="flex gap-3 overflow-x-auto card-scroll pb-2 cursor-grab select-none"
      >
        {children}
      </div>

      {/* Right arrow */}
      {canScrollRight && (
        <button
          onClick={() => scroll(1)}
          className="absolute right-0 top-1/2 -translate-y-1/2 z-10 w-8 h-8 flex items-center justify-center rounded-full bg-gray-800/90 border border-gray-600 shadow-lg opacity-0 group-hover:opacity-100 transition-opacity hover:bg-gray-700"
        >
          <span className="text-white text-base font-bold">›</span>
        </button>
      )}
    </div>
  )
}
