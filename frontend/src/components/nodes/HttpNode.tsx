import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function HttpNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
