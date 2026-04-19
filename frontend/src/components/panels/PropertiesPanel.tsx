import React, { useState } from 'react'
import { X } from 'lucide-react'
import { useWorkflowStore } from '../../store/workflowStore'
import { NodeData } from '../../types'

export function PropertiesPanel() {
  const { nodes, selectedNodeId, updateNodeConfig } = useWorkflowStore()
  const selectedNode = nodes.find((n) => n.id === selectedNodeId)
  const nodeData = selectedNode?.data as NodeData | undefined
  const [config, setConfig] = useState(nodeData?.config || {})

  if (!selectedNode || !nodeData) {
    return (
      <div className="flex h-full w-80 flex-col border-l border-slate-700 bg-slate-800 p-6">
        <p className="text-center text-slate-400">Select a node to edit</p>
      </div>
    )
  }

  const handleConfigChange = (key: string, value: unknown) => {
    const newConfig = { ...config, [key]: value }
    setConfig(newConfig)
    updateNodeConfig(selectedNodeId!, newConfig)
  }

  const configEntries = Object.entries(config || {})

  return (
    <aside className="flex h-full w-80 flex-col border-l border-slate-700 bg-slate-800">
      {/* Header */}
      <div className="border-b border-slate-700 px-6 py-4">
        <p className="text-xs uppercase tracking-wider text-slate-400">
          Node Properties
        </p>
        <h3 className="mt-1 text-lg font-semibold text-white">
          {nodeData.label}
        </h3>
        <p className="text-xs text-slate-400">{nodeData.type}</p>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto px-6 py-4">
        <div className="space-y-4">
          {configEntries.length === 0 ? (
            <p className="text-sm text-slate-400">No properties to configure</p>
          ) : (
            configEntries.map(([key, value]) => (
              <div key={key}>
                <label className="form-label block capitalize">
                  {key.replace(/([A-Z])/g, ' $1').toLowerCase()}
                </label>
                <input
                  type={typeof value === 'number' ? 'number' : 'text'}
                  value={
                    typeof value === 'object'
                      ? JSON.stringify(value)
                      : String(value)
                  }
                  onChange={(e) => {
                    try {
                      const parsed =
                        typeof value === 'number'
                          ? parseFloat(e.target.value)
                          : e.target.value
                      handleConfigChange(key, parsed)
                    } catch (err) {
                      handleConfigChange(key, e.target.value)
                    }
                  }}
                  className="input-base mt-1 w-full"
                />
              </div>
            ))
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-slate-700 px-6 py-4">
        <div className="rounded-lg bg-slate-700/30 px-3 py-2 text-xs text-slate-400">
          <p className="font-semibold">Status: {nodeData.status}</p>
          {nodeData.error && (
            <p className="mt-1 text-red-300">{nodeData.error}</p>
          )}
        </div>
      </div>
    </aside>
  )
}
