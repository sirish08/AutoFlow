import React from 'react'
import { ChevronDown } from 'lucide-react'
import { getNodesByCategory, getNodeIcon, getNodeColor } from '../../utils/nodeRegistry'

export function NodePalette() {
  const grouped = getNodesByCategory()

  const onDragStart = (
    event: React.DragEvent<HTMLDivElement>,
    nodeType: string
  ) => {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setData('application/reactflow', nodeType)
  }

  return (
    <div className="flex h-full w-56 flex-col overflow-y-auto border-r border-slate-700 bg-slate-800 p-4">
      <h3 className="mb-4 text-sm font-semibold uppercase text-slate-400">
        Node Types
      </h3>

      <div className="space-y-4">
        {Object.entries(grouped).map(([category, nodes]) => (
          <div key={category}>
            <details open className="group">
              <summary className="flex cursor-pointer items-center justify-between rounded-lg px-2 py-2 font-medium text-slate-300 transition-colors hover:bg-slate-700">
                <span className="text-xs uppercase tracking-wider">
                  {category}
                </span>
                <ChevronDown className="h-4 w-4 transition-transform group-open:rotate-180" />
              </summary>

              <div className="mt-2 space-y-2">
                {nodes.map((node) => (
                  <div
                    key={node.type}
                    draggable
                    onDragStart={(e) => onDragStart(e, node.type)}
                    className="group cursor-move rounded-lg border border-slate-700 bg-slate-750 p-3 transition-all hover:border-slate-600 hover:bg-slate-700"
                  >
                    <div
                      className={`flex h-10 items-center justify-center rounded-lg bg-gradient-to-br ${getNodeColor(category)} mb-2 text-white shadow-md`}
                    >
                      {getNodeIcon(node.icon)}
                    </div>
                    <p className="text-xs font-medium text-white">
                      {node.label}
                    </p>
                    <p className="text-xs text-slate-400">
                      {node.description}
                    </p>
                  </div>
                ))}
              </div>
            </details>
          </div>
        ))}
      </div>

      <div className="mt-6 rounded-lg border border-blue-700/50 bg-blue-900/30 p-3 text-xs text-blue-300">
        <p className="font-semibold">Tip</p>
        <p className="mt-1">Drag nodes from here onto the canvas to add them.</p>
      </div>
    </div>
  )
}
