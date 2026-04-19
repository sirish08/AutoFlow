import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function DelayNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
