import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function ConditionalNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
