import React from 'react'
import {
  Handle,
  Position,
  NodeProps,
  useReactFlow,
} from 'reactflow'
import { X, CheckCircle2, AlertCircle, Zap } from 'lucide-react'
import { getNodeColor, getNodeIcon } from '../../utils/nodeRegistry'
import { NodeData } from '../../types'
import { useWorkflowStore } from '../../store/workflowStore'

export function BaseNode({
  id,
  data,
  selected,
}: NodeProps<NodeData>) {
  const { deleteElements } = useReactFlow()
  const { selectedNodeId, setSelectedNodeId } = useWorkflowStore()

  const handleDelete = (e: React.MouseEvent) => {
    e.stopPropagation()
    deleteElements({ nodes: [{ id }] })
  }

  const handleClick = () => {
    setSelectedNodeId(id)
  }

  const getStatusIcon = () => {
    switch (data.status) {
      case 'running':
        return <Zap className="h-4 w-4 animate-pulse text-yellow-400" />
      case 'success':
        return <CheckCircle2 className="h-4 w-4 text-green-400" />
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-400" />
      default:
        return null
    }
  }

  const isConditional = data.type === 'conditional'

  return (
    <div
      onClick={handleClick}
      className={`workflow-node w-48 transition-all duration-200 ${
        selected || selectedNodeId === id
          ? 'selected'
          : 'border-slate-700 hover:border-slate-600'
      }`}
    >
      {/* Header */}
      <div
        className={`workflow-node-header bg-gradient-to-r ${getNodeColor(data.category)}`}
      >
        <div className="flex-1">
          <div className="flex items-center gap-2">
            {getNodeIcon(data.type === 'llm' ? 'MessageSquare' :
                          data.type === 'http' ? 'Globe' :
                          data.type === 'file_read' || data.type === 'file_write' ? 'FileText' :
                          data.type === 'conditional' ? 'GitBranch' :
                          data.type === 'script' ? 'Settings' :
                          data.type === 'delay' ? 'Clock' : 'Settings')}
            <div className="min-w-0 flex-1">
              <p className="truncate font-semibold text-sm">{data.label}</p>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {getStatusIcon()}
          <button
            onClick={handleDelete}
            className="rounded-full p-1 transition-colors hover:bg-white/20"
            title="Delete node"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Handles */}
      <Handle
        type="target"
        position={Position.Top}
        className="!bg-blue-500 !h-3 !w-3"
      />

      {!isConditional && (
        <Handle
          type="source"
          position={Position.Bottom}
          className="!bg-blue-500 !h-3 !w-3"
        />
      )}

      {isConditional && (
        <>
          <Handle
            type="source"
            position={Position.Bottom}
            id="true"
            className="!left-1/4 !bg-green-500 !h-3 !w-3"
          />
          <Handle
            type="source"
            position={Position.Bottom}
            id="false"
            className="!left-3/4 !bg-red-500 !h-3 !w-3"
          />
        </>
      )}

      {/* Content */}
      <div className="workflow-node-content max-h-24 overflow-hidden">
        {data.error && (
          <div className="mb-2 rounded-lg bg-red-900/30 px-2 py-1 text-xs text-red-300">
            Error: {data.error}
          </div>
        )}
        <div className="text-xs text-slate-400">
          <p className="font-mono">
            Type: <span className="text-slate-300">{data.type}</span>
          </p>
        </div>
      </div>
    </div>
  )
}
