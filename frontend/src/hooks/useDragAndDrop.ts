import { useCallback } from 'react'
import { useReactFlow } from 'reactflow'
import { useWorkflowStore } from '../store/workflowStore'
import { getNodeType } from '../utils/nodeRegistry'

export function useDragAndDrop() {
  const reactFlowInstance = useReactFlow()
  const { nodes, setNodes } = useWorkflowStore()

  const onDragOver = useCallback((event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    event.dataTransfer.dropEffect = 'move'
  }, [])

  const onDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault()

      const type = event.dataTransfer.getData('application/reactflow')
      if (!type) {
        return
      }

      const nodeType = getNodeType(type)
      if (!nodeType) {
        console.error('Unknown node type:', type)
        return
      }

      // Use screenToFlowPosition (v11+) with fallback to project (v10)
      let position: { x: number; y: number }
      if (reactFlowInstance.screenToFlowPosition) {
        position = reactFlowInstance.screenToFlowPosition({
          x: event.clientX,
          y: event.clientY,
        })
      } else if ((reactFlowInstance as any).project) {
        position = (reactFlowInstance as any).project({
          x: event.clientX,
          y: event.clientY,
        })
      } else {
        // Fallback — just use client coordinates offset
        const bounds = (event.target as HTMLElement).getBoundingClientRect()
        position = {
          x: event.clientX - bounds.left,
          y: event.clientY - bounds.top,
        }
      }

      const newNode = {
        id: `${type}-${Date.now()}`,
        data: {
          type,
          category: nodeType.category,
          label: nodeType.label,
          config: { ...nodeType.defaultConfig },
          status: 'idle' as const,
        },
        position,
        type: 'custom',
      }

      setNodes([...nodes, newNode as any])
    },
    [reactFlowInstance, nodes, setNodes]
  )

  return { onDragOver, onDrop }
}
