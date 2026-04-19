import React, { useCallback } from 'react'
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  Connection,
  NodeTypes,
  EdgeTypes,
  applyNodeChanges,
  applyEdgeChanges,
  NodeChange,
  EdgeChange,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { useWorkflowStore } from '../../store/workflowStore'
import { NodePalette } from './NodePalette'
import { CustomEdge } from './CustomEdge'
import { BaseNode } from '../nodes/BaseNode'
import { useDragAndDrop } from '../../hooks/useDragAndDrop'

const nodeTypes: NodeTypes = {
  custom: BaseNode,
  default: BaseNode,
}

const edgeTypes: EdgeTypes = {
  custom: CustomEdge,
}

export function WorkflowEditor() {
  const { nodes, edges, setNodes, setEdges, setSelectedNodeId } = useWorkflowStore()
  const { onDragOver, onDrop } = useDragAndDrop()

  const onNodesChange = useCallback(
    (changes: NodeChange[]) => {
      const updated = applyNodeChanges(changes, nodes as any)
      setNodes(updated as any)

      // Track selection
      for (const change of changes) {
        if (change.type === 'select' && change.selected) {
          setSelectedNodeId(change.id)
        }
      }
    },
    [nodes, setNodes, setSelectedNodeId]
  )

  const onEdgesChange = useCallback(
    (changes: EdgeChange[]) => {
      const updated = applyEdgeChanges(changes, edges as any)
      setEdges(updated as any)
    },
    [edges, setEdges]
  )

  const onConnect = useCallback(
    (connection: Connection) => {
      if (!connection.source || !connection.target) return
      const newEdge = {
        id: `e-${connection.source}-${connection.target}-${Date.now()}`,
        source: connection.source,
        target: connection.target,
        sourceHandle: connection.sourceHandle,
        targetHandle: connection.targetHandle,
        type: 'custom',
      }
      setEdges([...edges, newEdge] as any)
    },
    [edges, setEdges]
  )

  const onPaneClick = useCallback(() => {
    setSelectedNodeId(null)
  }, [setSelectedNodeId])

  return (
    <div className="flex h-full flex-1 overflow-hidden">
      <NodePalette />
      <div className="flex-1" onDragOver={onDragOver} onDrop={onDrop}>
        <ReactFlow
          nodes={nodes as any}
          edges={edges as any}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onPaneClick={onPaneClick}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          fitView
          defaultEdgeOptions={{ type: 'custom' }}
        >
          <Background color="#334155" gap={12} />
          <Controls className="!bg-slate-800 !border-slate-700" />
          <MiniMap
            className="!bg-slate-800 !border-slate-700"
            nodeColor={(node: any) => {
              const data = node.data
              if (!data) return '#64748b'
              const colors: Record<string, string> = {
                AI: '#a855f7',
                HTTP: '#3b82f6',
                File: '#22c55e',
                Logic: '#f97316',
                Utility: '#64748b',
              }
              return colors[data.category] || '#64748b'
            }}
          />
        </ReactFlow>
      </div>
    </div>
  )
}
