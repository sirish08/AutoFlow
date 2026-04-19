import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function TransformNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
