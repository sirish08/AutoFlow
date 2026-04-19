import React, { useState } from 'react'
import { Save, Play, Clock, History } from 'lucide-react'
import { useWorkflowStore } from '../../store/workflowStore'
import { workflowApi } from '../../services/api'

export function Header() {
  const {
    currentWorkflow,
    updateWorkflowName,
    saveCurrentWorkflow,
    setShowSchedule,
    setShowRunHistory,
    isExecuting,
    setIsExecuting,
    addRun,
  } = useWorkflowStore()
  const [isEditing, setIsEditing] = useState(false)
  const [editingName, setEditingName] = useState(currentWorkflow?.name || '')
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    if (!currentWorkflow) return

    setIsSaving(true)
    try {
      saveCurrentWorkflow()
      const { currentWorkflow: workflow } = useWorkflowStore.getState()
      if (workflow) {
        await workflowApi.updateWorkflow(workflow.id, workflow)
      }
    } catch (error) {
      console.error('Failed to save workflow:', error)
    } finally {
      setIsSaving(false)
    }
  }

  const handleNameChange = () => {
    updateWorkflowName(editingName)
    setIsEditing(false)
  }

  const handleExecute = async () => {
    if (!currentWorkflow) return

    setIsExecuting(true)
    try {
      await handleSave()
      const run = await workflowApi.executeWorkflow(currentWorkflow.id)
      addRun(run)
    } catch (error) {
      console.error('Failed to execute workflow:', error)
    } finally {
      setIsExecuting(false)
    }
  }

  return (
    <header className="flex items-center justify-between border-b border-slate-700 bg-slate-800 px-6 py-4 shadow-lg">
      {/* Title */}
      <div className="flex-1">
        {isEditing ? (
          <input
            type="text"
            value={editingName}
            onChange={(e) => setEditingName(e.target.value)}
            onBlur={handleNameChange}
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleNameChange()
              if (e.key === 'Escape') setIsEditing(false)
            }}
            autoFocus
            className="input-base max-w-md"
          />
        ) : (
          <h1
            onClick={() => setIsEditing(true)}
            className="cursor-pointer text-2xl font-bold text-white hover:text-blue-400"
          >
            {currentWorkflow?.name || 'Untitled Workflow'}
          </h1>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center gap-3">
        <button
          onClick={handleSave}
          disabled={isSaving}
          className="button-secondary flex items-center gap-2"
          title="Save workflow (Ctrl+S)"
        >
          <Save className="h-4 w-4" />
          Save
        </button>

        <button
          onClick={() => setShowSchedule(true)}
          className="button-secondary flex items-center gap-2"
          title="Configure schedule"
        >
          <Clock className="h-4 w-4" />
          Schedule
        </button>

        <button
          onClick={() => setShowRunHistory(true)}
          className="button-secondary flex items-center gap-2"
          title="View execution history"
        >
          <History className="h-4 w-4" />
          History
        </button>

        <button
          onClick={handleExecute}
          disabled={isExecuting || !currentWorkflow}
          className="button-primary flex items-center gap-2"
          title="Execute workflow"
        >
          <Play className="h-4 w-4" />
          {isExecuting ? 'Running...' : 'Run'}
        </button>
      </div>
    </header>
  )
}
