import React, { useState } from 'react'
import { X } from 'lucide-react'
import { useWorkflowStore } from '../../store/workflowStore'
import { ScheduleConfig } from '../../types'
import { workflowApi } from '../../services/api'

export function ScheduleDialog() {
  const {
    currentWorkflow,
    showSchedule,
    setShowSchedule,
    updateWorkflowSchedule,
  } = useWorkflowStore()

  const [scheduleType, setScheduleType] = useState<'none' | 'cron' | 'interval'>(
    currentWorkflow?.schedule?.type || 'none'
  )
  const [cronExpression, setCronExpression] = useState(
    currentWorkflow?.schedule?.cronExpression || '0 0 * * *'
  )
  const [intervalSeconds, setIntervalSeconds] = useState(
    currentWorkflow?.schedule?.intervalSeconds || 3600
  )
  const [isEnabled, setIsEnabled] = useState(
    currentWorkflow?.schedule?.enabled || false
  )
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    if (!currentWorkflow) return

    setIsSaving(true)
    try {
      const schedule: ScheduleConfig = {
        type: scheduleType,
        cronExpression: scheduleType === 'cron' ? cronExpression : undefined,
        intervalSeconds: scheduleType === 'interval' ? intervalSeconds : undefined,
        enabled: isEnabled,
      }
      updateWorkflowSchedule(schedule)
      await workflowApi.updateSchedule(currentWorkflow.id, schedule)
      setShowSchedule(false)
    } catch (error) {
      console.error('Failed to save schedule:', error)
    } finally {
      setIsSaving(false)
    }
  }

  if (!showSchedule) return null

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-40 bg-black/50"
        onClick={() => setShowSchedule(false)}
      />

      {/* Dialog */}
      <div className="panel-base fixed left-1/2 top-1/2 z-50 w-96 -translate-x-1/2 -translate-y-1/2 overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-700 px-6 py-4">
          <h2 className="text-lg font-semibold text-white">
            Schedule Workflow
          </h2>
          <button
            onClick={() => setShowSchedule(false)}
            className="rounded-lg p-1 transition-colors hover:bg-slate-700"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content */}
        <div className="space-y-6 px-6 py-4">
          {/* Enable toggle */}
          <div className="flex items-center justify-between">
            <label className="form-label">Enable Schedule</label>
            <button
              onClick={() => setIsEnabled(!isEnabled)}
              className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                isEnabled ? 'bg-blue-600' : 'bg-slate-600'
              }`}
            >
              <span
                className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                  isEnabled ? 'translate-x-6' : 'translate-x-1'
                }`}
              />
            </button>
          </div>

          {isEnabled && (
            <>
              {/* Schedule type */}
              <div>
                <label className="form-label block">Type</label>
                <select
                  value={scheduleType}
                  onChange={(e) =>
                    setScheduleType(e.target.value as 'none' | 'cron' | 'interval')
                  }
                  className="input-base mt-1 w-full"
                >
                  <option value="none">None</option>
                  <option value="cron">Cron</option>
                  <option value="interval">Interval</option>
                </select>
              </div>

              {/* Cron expression */}
              {scheduleType === 'cron' && (
                <div>
                  <label className="form-label block">Cron Expression</label>
                  <input
                    type="text"
                    value={cronExpression}
                    onChange={(e) => setCronExpression(e.target.value)}
                    placeholder="0 0 * * *"
                    className="input-base mt-1 w-full"
                  />
                  <p className="mt-2 text-xs text-slate-400">
                    Format: minute hour day month weekday
                  </p>
                  <div className="mt-2 space-y-1 text-xs text-slate-400">
                    <p>Examples:</p>
                    <ul className="list-inside space-y-1 pl-2">
                      <li>0 0 * * * - Daily at midnight</li>
                      <li>0 9 * * MON - Every Monday at 9am</li>
                      <li>*/15 * * * * - Every 15 minutes</li>
                    </ul>
                  </div>
                </div>
              )}

              {/* Interval */}
              {scheduleType === 'interval' && (
                <div>
                  <label className="form-label block">Interval (seconds)</label>
                  <input
                    type="number"
                    value={intervalSeconds}
                    onChange={(e) => setIntervalSeconds(parseInt(e.target.value))}
                    min="1"
                    className="input-base mt-1 w-full"
                  />
                  <p className="mt-2 text-xs text-slate-400">
                    Workflow will run every {intervalSeconds} seconds
                  </p>
                </div>
              )}
            </>
          )}
        </div>

        {/* Footer */}
        <div className="flex gap-3 border-t border-slate-700 px-6 py-4">
          <button
            onClick={() => setShowSchedule(false)}
            className="button-secondary flex-1"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={isSaving}
            className="button-primary flex-1"
          >
            {isSaving ? 'Saving...' : 'Save'}
          </button>
        </div>
      </div>
    </>
  )
}
