import { NodeProps } from 'reactflow'
import { BaseNode } from './BaseNode'
import { NodeData } from '../../types'

export function ScriptNode(props: NodeProps<NodeData>) {
  return <BaseNode {...props} />
}
