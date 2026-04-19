import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus, Play, Clock } from 'lucide-react'
import { useWorkflowStore } from '../../store/workflowStore'
import { workflowApi } from '../../services/api'

export function Sidebar() {
  const navigate = useNavigate()
  const { workflows, setWorkflows, setCurrentWorkflow } = useWorkflowStore()

  const handleNewWorkflow = async () => {
    try {
      const workflow = await workflowApi.createWorkflow(
        'Untitled Workflow',
        'New workflow'
      )
      setWorkflows([...workflows, workflow])
      navigate(`/workflow/${workflow.id}`)
      setCurrentWorkflow(workflow)
    } catch (error) {
      console.error('Failed to create workflow:', error)
    }
  }

  const handleWorkflowClick = (id: string) => {
    const workflow = workflows.find((w) => w.id === id)
    if (workflow) {
      setCurrentWorkflow(workflow)
      navigate(`/workflow/${id}`)
    }
  }

  return (
    <aside className="flex h-full w-64 flex-col border-r border-slate-700 bg-slate-800">
      {/* Header */}
      <div className="flex items-center gap-2 border-b border-slate-700 px-4 py-4">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-600 to-purple-600">
          <span className="font-bold text-white">⚡</span>
        </div>
        <h1 className="text-lg font-bold text-white">AutoFlow</h1>
      </div>

      {/* New Workflow Button */}
      <div className="border-b border-slate-700 px-4 py-4">
        <button
          onClick={handleNewWorkflow}
          className="button-primary flex w-full items-center justify-center gap-2"
        >
          <Plus className="h-4 w-4" />
          New Workflow
        </button>
      </div>

      {/* Workflows List */}
      <nav className="flex-1 overflow-y-auto px-2 py-4">
        <div className="space-y-2">
          {workflows.map((workflow) => (
            <button
              key={workflow.id}
              onClick={() => handleWorkflowClick(workflow.id)}
              className="w-full rounded-lg px-3 py-2 text-left transition-colors hover:bg-slate-700 active:bg-slate-600"
            >
              <div className="flex items-start justify-between">
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium text-slate-100">
                    {workflow.name}
                  </p>
                  {workflow.description && (
                    <p className="truncate text-xs text-slate-400">
                      {workflow.description}
                    </p>
                  )}
                </div>
              </div>
              {workflow.schedule?.enabled && (
                <div className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                  <Clock className="h-3 w-3" />
                  <span>Scheduled</span>
                </div>
              )}
            </button>
          ))}
        </div>
      </nav>

      {/* Footer */}
      <div className="border-t border-slate-700 px-4 py-4">
        <p className="text-xs text-slate-500">
          {workflows.length} workflow{workflows.length !== 1 ? 's' : ''}
        </p>
      </div>
    </aside>
  )
}
