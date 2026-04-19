import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function LLMNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
