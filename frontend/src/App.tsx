import React, { useEffect, useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { ReactFlowProvider } from 'reactflow'
import { useWorkflowStore } from './store/workflowStore'
import { workflowApi } from './services/api'
import { Sidebar } from './components/common/Sidebar'
import { Header } from './components/common/Header'
import { WorkflowEditor } from './components/editor/WorkflowEditor'
import { PropertiesPanel } from './components/panels/PropertiesPanel'
import { RunHistoryPanel } from './components/panels/RunHistoryPanel'
import { ScheduleDialog } from './components/panels/ScheduleDialog'

function ListPage() {
  return (
    <div className="flex h-full flex-col items-center justify-center bg-gradient-to-br from-slate-950 to-slate-900">
      <div className="text-center">
        <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br from-blue-600 to-purple-600 shadow-lg">
          <span className="text-2xl">⚡</span>
        </div>
        <h1 className="text-4xl font-bold text-white">AutoFlow</h1>
        <p className="mt-2 text-slate-400">
          Visual workflow automation for everyone
        </p>
        <p className="mt-4 text-slate-500">
          Create your first workflow using the sidebar, or select an existing one.
        </p>
      </div>
    </div>
  )
}

function EditorPage() {
  const { currentWorkflow, selectedNodeId } = useWorkflowStore()

  return (
    <ReactFlowProvider>
      <div className="flex h-full flex-1 overflow-hidden">
        <div className="flex flex-1 flex-col">
          <Header />
          <WorkflowEditor />
        </div>
        {selectedNodeId && <PropertiesPanel />}
        <RunHistoryPanel />
        <ScheduleDialog />
      </div>
    </ReactFlowProvider>
  )
}

export function App() {
  const { setWorkflows, setNodeRegistry, workflows } = useWorkflowStore()
  const [isLoading, setIsLoading] = useState(true)
  const [backendError, setBackendError] = useState<string | null>(null)

  useEffect(() => {
    const loadData = async () => {
      try {
        const [workflowsData, registryData] = await Promise.all([
          workflowApi.listWorkflows(),
          workflowApi.getNodeRegistry(),
        ])
        setWorkflows(workflowsData)
        setNodeRegistry(registryData)
      } catch (error: any) {
        console.error('Failed to load data:', error)
        if (error?.code === 'ERR_NETWORK' || error?.message?.includes('Network')) {
          setBackendError('Cannot connect to backend. Make sure the backend server is running on port 8000.')
        } else {
          // Backend is reachable but returned an error — still let the app load
          setWorkflows([])
        }
      } finally {
        setIsLoading(false)
      }
    }
    loadData()
  }, [setWorkflows, setNodeRegistry])

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-950">
        <div className="text-center">
          <div className="mb-4 h-12 w-12 animate-spin rounded-full border-4 border-slate-600 border-t-blue-500" />
          <p className="text-slate-400">Loading...</p>
        </div>
      </div>
    )
  }

  if (backendError) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-950">
        <div className="text-center max-w-md">
          <div className="mb-4 text-4xl">⚠️</div>
          <h1 className="text-xl font-bold text-white mb-2">Backend Not Running</h1>
          <p className="text-slate-400 mb-4">{backendError}</p>
          <pre className="text-left bg-slate-800 rounded-lg p-4 text-sm text-slate-300 mb-4">
{`cd autoflow/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000 --reload`}
          </pre>
          <button
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-500"
          >
            Retry Connection
          </button>
        </div>
      </div>
    )
  }

  return (
    <Router>
      <div className="flex h-screen overflow-hidden bg-slate-950">
        <Sidebar />
        <Routes>
          <Route path="/" element={<ListPage />} />
          <Route path="/workflow/:id" element={<EditorPage />} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </div>
    </Router>
  )
}

export default App
