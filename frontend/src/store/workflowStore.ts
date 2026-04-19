import { create } from 'zustand'
import {
  Workflow,
  WorkflowRun,
  NodeRegistry,
  ScheduleConfig,
} from '../types'
import { Node, Edge } from 'reactflow'

interface WorkflowStore {
  // Workflows list
  workflows: Workflow[]
  setWorkflows: (workflows: Workflow[]) => void
  addWorkflow: (workflow: Workflow) => void
  removeWorkflow: (id: string) => void

  // Current workflow
  currentWorkflow: Workflow | null
  setCurrentWorkflow: (workflow: Workflow | null) => void

  // Editor state
  nodes: Node[]
  setNodes: (nodes: Node[]) => void
  edges: Edge[]
  setEdges: (edges: Edge[]) => void

  // Selection
  selectedNodeId: string | null
  setSelectedNodeId: (id: string | null) => void

  // Node registry
  nodeRegistry: NodeRegistry | null
  setNodeRegistry: (registry: NodeRegistry) => void

  // Run history
  runs: WorkflowRun[]
  setRuns: (runs: WorkflowRun[]) => void
  addRun: (run: WorkflowRun) => void
  currentRun: WorkflowRun | null
  setCurrentRun: (run: WorkflowRun | null) => void

  // UI state
  showRunHistory: boolean
  setShowRunHistory: (show: boolean) => void
  showSchedule: boolean
  setShowSchedule: (show: boolean) => void
  isExecuting: boolean
  setIsExecuting: (executing: boolean) => void

  // Actions
  saveCurrentWorkflow: () => void
  updateNodeConfig: (nodeId: string, config: Record<string, unknown>) => void
  updateWorkflowName: (name: string) => void
  updateWorkflowSchedule: (schedule: ScheduleConfig) => void
}

export const useWorkflowStore = create<WorkflowStore>((set, get) => ({
  workflows: [],
  setWorkflows: (workflows) => set({ workflows }),
  addWorkflow: (workflow) =>
    set((state) => ({ workflows: [...state.workflows, workflow] })),
  removeWorkflow: (id) =>
    set((state) => ({
      workflows: state.workflows.filter((w) => w.id !== id),
    })),

  currentWorkflow: null,
  setCurrentWorkflow: (workflow) => {
    set({ currentWorkflow: workflow })
    if (workflow) {
      set({
        nodes: workflow.nodes as unknown as Node[],
        edges: workflow.edges as unknown as Edge[],
      })
    }
  },

  nodes: [],
  setNodes: (nodes) => set({ nodes }),
  edges: [],
  setEdges: (edges) => set({ edges }),

  selectedNodeId: null,
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),

  nodeRegistry: null,
  setNodeRegistry: (registry) => set({ nodeRegistry: registry }),

  runs: [],
  setRuns: (runs) => set({ runs }),
  addRun: (run) =>
    set((state) => ({
      runs: [run, ...state.runs],
      currentRun: run,
    })),
  currentRun: null,
  setCurrentRun: (run) => set({ currentRun: run }),

  showRunHistory: false,
  setShowRunHistory: (show) => set({ showRunHistory: show }),
  showSchedule: false,
  setShowSchedule: (show) => set({ showSchedule: show }),
  isExecuting: false,
  setIsExecuting: (executing) => set({ isExecuting: executing }),

  saveCurrentWorkflow: () => {
    const { currentWorkflow, nodes, edges } = get()
    if (currentWorkflow) {
      const updated: Workflow = {
        ...currentWorkflow,
        nodes: nodes.map((n) => ({
          id: n.id,
          data: n.data,
          position: n.position,
          type: n.type || 'default',
        })),
        edges: edges.map((e) => ({
          source: e.source,
          target: e.target,
          sourceHandle: e.sourceHandle,
          targetHandle: e.targetHandle,
          label: e.label,
        })),
      }
      set({ currentWorkflow: updated })
    }
  },

  updateNodeConfig: (nodeId, config) => {
    const { nodes, currentWorkflow } = get()
    const updatedNodes = nodes.map((n) => {
      if (n.id === nodeId) {
        return {
          ...n,
          data: {
            ...n.data,
            config: { ...(n.data as Record<string, unknown>).config, ...config },
          },
        }
      }
      return n
    })
    set({ nodes: updatedNodes })
    if (currentWorkflow) {
      set({
        currentWorkflow: {
          ...currentWorkflow,
          nodes: updatedNodes.map((n) => ({
            id: n.id,
            data: n.data,
            position: n.position,
            type: n.type || 'default',
          })),
        },
      })
    }
  },

  updateWorkflowName: (name) => {
    const { currentWorkflow } = get()
    if (currentWorkflow) {
      set({ currentWorkflow: { ...currentWorkflow, name } })
    }
  },

  updateWorkflowSchedule: (schedule) => {
    const { currentWorkflow } = get()
    if (currentWorkflow) {
      set({ currentWorkflow: { ...currentWorkflow, schedule } })
    }
  },
}))
