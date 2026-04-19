import React, { useState } from 'react'
import {
  BaseEdge,
  EdgeLabelRenderer,
  EdgeProps,
  getBezierPath,
  useReactFlow,
} from 'reactflow'
import { X } from 'lucide-react'

export function CustomEdge({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  label,
  selected,
}: EdgeProps) {
  const { deleteElements } = useReactFlow()
  const [isHovered, setIsHovered] = useState(false)
  const [edgePath, labelX, labelY] = getBezierPath({
    sourceX,
    sourceY,
    targetX,
    targetY,
    sourcePosition,
    targetPosition,
  })

  const handleDelete = () => {
    deleteElements({ edges: [{ id }] })
  }

  return (
    <g
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <BaseEdge
        path={edgePath}
        style={{
          stroke: selected ? '#60a5fa' : '#3b82f6',
          strokeWidth: selected ? 2.5 : 2,
        }}
      />
      {/* Wider invisible path for easier hover detection */}
      <path
        d={edgePath}
        fill="none"
        stroke="transparent"
        strokeWidth={20}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      />
      <EdgeLabelRenderer>
        <div
          style={{
            position: 'absolute',
            transform: `translate(-50%, -50%) translate(${labelX}px,${labelY}px)`,
            pointerEvents: 'all',
          }}
          className="flex items-center gap-2"
        >
          {label && (
            <div className="rounded-full bg-slate-700 px-2 py-1 text-xs font-semibold text-white">
              {label}
            </div>
          )}
          {(isHovered || selected) && (
            <button
              onClick={handleDelete}
              className="flex h-5 w-5 items-center justify-center rounded-full bg-red-600 transition-colors hover:bg-red-700"
            >
              <X className="h-3 w-3 text-white" />
            </button>
          )}
        </div>
      </EdgeLabelRenderer>
    </g>
  )
}
