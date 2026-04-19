export type NodeCategory = 'AI' | 'HTTP' | 'File' | 'Logic' | 'Utility'

export interface NodeConfig {
  [key: string]: string | number | boolean | object | unknown
}

export interface NodeType {
  type: string
  category: NodeCategory
  label: string
  description: string
  icon: string
  color: string
  defaultConfig: NodeConfig
  inputSchema?: Record<string, unknown>
  outputSchema?: Record<string, unknown>
}

export interface NodeData {
  type: string
  category: NodeCategory
  label: string
  config: NodeConfig
  status: 'idle' | 'running' | 'success' | 'error'
  error?: string
}

export interface EdgeConfig {
  source: string
  target: string
  sourceHandle?: string
  targetHandle?: string
  condition?: string
  label?: string
}

export interface Workflow {
  id: string
  name: string
  description?: string
  nodes: Array<{
    id: string
    data: NodeData
    position: { x: number; y: number }
    type: string
  }>
  edges: EdgeConfig[]
  schedule?: ScheduleConfig
  createdAt: string
  updatedAt: string
}

export interface ScheduleConfig {
  type: 'none' | 'cron' | 'interval'
  cronExpression?: string
  intervalSeconds?: number
  enabled: boolean
}

export interface WorkflowRun {
  id: string
  workflowId: string
  status: 'pending' | 'running' | 'success' | 'error'
  startTime: string
  endTime?: string
  nodeRuns: Array<{
    nodeId: string
    nodeType: string
    status: 'pending' | 'running' | 'success' | 'error'
    output?: unknown
    error?: string
    duration: number
  }>
  error?: string
}

export interface NodeRegistry {
  [key: string]: NodeType
}
