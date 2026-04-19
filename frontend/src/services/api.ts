import axios from 'axios'
import { Workflow, WorkflowRun, NodeRegistry } from '../types'

const api = axios.create({
  baseURL: '/api',
})

// Transform backend workflow response (snake_case + _json fields) to frontend Workflow type
function mapWorkflowFromBackend(data: any): Workflow {
  return {
    id: data.id,
    name: data.name,
    description: data.description,
    nodes: (data.nodes_json || []).map((n: any) => ({
      id: n.id,
      type: 'custom',
      position: n.position || { x: 0, y: 0 },
      data: {
        type: n.type,
        category: n.category || 'Utility',
        label: n.display_name || n.type,
        config: n.config || {},
        status: 'idle' as const,
      },
    })),
    edges: (data.edges_json || []).map((e: any) => ({
      source: e.source,
      target: e.target,
      sourceHandle: e.source_handle,
      targetHandle: e.target_handle,
    })),
    schedule: data.schedule_type !== 'none'
      ? {
          type: data.schedule_type,
          cronExpression: data.schedule_config?.cron,
          intervalSeconds: data.schedule_config?.interval_seconds,
          enabled: data.is_active ?? true,
        }
      : undefined,
    createdAt: data.created_at || '',
    updatedAt: data.updated_at || '',
  }
}

// Transform frontend Workflow to backend format for save/update
function mapWorkflowToBackend(workflow: Workflow) {
  return {
    name: workflow.name,
    description: workflow.description,
    nodes_json: workflow.nodes.map((n) => ({
      id: n.id,
      type: n.data.type,
      display_name: n.data.label,
      position: n.position,
      config: n.data.config || {},
    })),
    edges_json: workflow.edges.map((e) => ({
      id: `${e.source}-${e.target}`,
      source: e.source,
      target: e.target,
      source_handle: e.sourceHandle || 'output',
      target_handle: e.targetHandle || 'input',
    })),
    schedule_type: workflow.schedule?.type || 'none',
    schedule_config: workflow.schedule
      ? {
          cron: workflow.schedule.cronExpression,
          interval_seconds: workflow.schedule.intervalSeconds,
        }
      : null,
  }
}

function mapRunFromBackend(data: any): WorkflowRun {
  return {
    id: data.id,
    workflowId: data.workflow_id,
    status: data.status === 'completed' ? 'success' : data.status,
    startTime: data.started_at || '',
    endTime: data.completed_at,
    nodeRuns: (data.logs_json?.logs || []).map((log: any) => ({
      nodeId: log.node_id,
      nodeType: '',
      status: log.level === 'ERROR' ? 'error' : 'success',
      output: data.result_json?.[log.node_id],
      error: log.level === 'ERROR' ? log.message : undefined,
      duration: 0,
    })),
    error: data.error_message,
  }
}

export const workflowApi = {
  // Workflows
  listWorkflows: async (): Promise<Workflow[]> => {
    const response = await api.get('/workflows')
    return (response.data || []).map(mapWorkflowFromBackend)
  },

  createWorkflow: async (name: string, description?: string): Promise<Workflow> => {
    const response = await api.post('/workflows', {
      name,
      description,
      nodes_json: [],
      edges_json: [],
      schedule_type: 'none',
    })
    return mapWorkflowFromBackend(response.data)
  },

  getWorkflow: async (id: string): Promise<Workflow> => {
    const response = await api.get(`/workflows/${id}`)
    return mapWorkflowFromBackend(response.data)
  },

  updateWorkflow: async (id: string, workflow: Workflow): Promise<Workflow> => {
    const response = await api.put(`/workflows/${id}`, mapWorkflowToBackend(workflow))
    return mapWorkflowFromBackend(response.data)
  },

  deleteWorkflow: async (id: string) => {
    await api.delete(`/workflows/${id}`)
  },

  // Execution
  executeWorkflow: async (id: string): Promise<WorkflowRun> => {
    const response = await api.post(`/workflows/${id}/execute`)
    return mapRunFromBackend(response.data)
  },

  // Run History
  getWorkflowRuns: async (id: string): Promise<WorkflowRun[]> => {
    const response = await api.get(`/workflows/${id}/runs`)
    return (response.data || []).map(mapRunFromBackend)
  },

  getWorkflowRun: async (workflowId: string, runId: string): Promise<WorkflowRun> => {
    const response = await api.get(`/workflows/${workflowId}/runs/${runId}`)
    return mapRunFromBackend(response.data)
  },

  // Node Registry
  getNodeRegistry: async (): Promise<NodeRegistry> => {
    const response = await api.get('/nodes/registry')
    return response.data
  },

  // Schedule
  updateSchedule: async (workflowId: string, schedule: object) => {
    const response = await api.put(`/schedules/${workflowId}`, schedule)
    return response.data
  },
}

export default api
