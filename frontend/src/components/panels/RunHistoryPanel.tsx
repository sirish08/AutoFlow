import React from 'react'
import { X, ChevronDown } from 'lucide-react'
import { useWorkflowStore } from '../../store/workflowStore'
import { WorkflowRun } from '../../types'

function RunHistoryItem({ run, isExpanded, onToggle }: {
  run: WorkflowRun
  isExpanded: boolean
  onToggle: () => void
}) {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'badge-success'
      case 'error':
        return 'badge-error'
      case 'running':
        return 'badge-warning'
      default:
        return 'badge-info'
    }
  }

  const formatTime = (dateString: string) => {
    return new Date(dateString).toLocaleTimeString()
  }

  const duration =
    run.endTime
      ? new Date(run.endTime).getTime() - new Date(run.startTime).getTime()
      : null

  return (
    <div className="rounded-lg border border-slate-700 bg-slate-750">
      <button
        onClick={onToggle}
        className="w-full px-4 py-3 text-left transition-colors hover:bg-slate-700"
      >
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className={`badge ${getStatusColor(run.status)}`}>
                {run.status}
              </span>
              <span className="text-xs text-slate-400">
                {formatTime(run.startTime)}
              </span>
            </div>
            {duration && (
              <p className="mt-1 text-xs text-slate-500">
                Duration: {(duration / 1000).toFixed(2)}s
              </p>
            )}
          </div>
          <ChevronDown
            className={`h-4 w-4 transition-transform ${
              isExpanded ? 'rotate-180' : ''
            }`}
          />
        </div>
      </button>

      {isExpanded && (
        <div className="border-t border-slate-700 px-4 py-3">
          <div className="space-y-2">
            {run.nodeRuns.map((nodeRun) => (
              <div key={nodeRun.nodeId} className="rounded bg-slate-900 p-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono text-slate-300">
                    {nodeRun.nodeId}
                  </span>
                  <span
                    className={`badge ${
                      nodeRun.status === 'success'
                        ? 'badge-success'
                        : nodeRun.status === 'error'
                          ? 'badge-error'
                          : 'badge-info'
                    }`}
                  >
                    {nodeRun.status}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  {nodeRun.nodeType}
                </p>
                {nodeRun.error && (
                  <p className="mt-1 text-xs text-red-400">{nodeRun.error}</p>
                )}
                {nodeRun.output && (
                  <pre className="mt-1 overflow-x-auto rounded bg-slate-950 p-2 text-xs text-slate-300">
                    {JSON.stringify(nodeRun.output, null, 2).substring(0, 200)}
                  </pre>
                )}
              </div>
            ))}
          </div>
          {run.error && (
            <div className="mt-3 rounded-lg bg-red-900/30 px-3 py-2 text-xs text-red-300">
              {run.error}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export function RunHistoryPanel() {
  const { showRunHistory, setShowRunHistory, runs } = useWorkflowStore()
  const [expandedRunId, setExpandedRunId] = React.useState<string | null>(null)

  if (!showRunHistory) return null

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-40 bg-black/50"
        onClick={() => setShowRunHistory(false)}
      />

      {/* Panel */}
      <div className="panel-base fixed right-0 top-0 z-50 flex h-screen w-96 flex-col overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-700 px-6 py-4">
          <h2 className="text-lg font-semibold text-white">Run History</h2>
          <button
            onClick={() => setShowRunHistory(false)}
            className="rounded-lg p-1 transition-colors hover:bg-slate-700"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto px-4 py-4">
          {runs.length === 0 ? (
            <p className="text-center text-slate-400">No execution history</p>
          ) : (
            <div className="space-y-2">
              {runs.map((run) => (
                <RunHistoryItem
                  key={run.id}
                  run={run}
                  isExpanded={expandedRunId === run.id}
                  onToggle={() =>
                    setExpandedRunId(
                      expandedRunId === run.id ? null : run.id
                    )
                  }
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </>
  )
}
