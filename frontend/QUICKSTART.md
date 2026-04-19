# AutoFlow Frontend - Quick Start Guide

## 1. Installation (5 minutes)

```bash
# Navigate to the frontend directory
cd /path/to/autoflow/frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The app will be available at `http://localhost:5173`

## 2. Prerequisites

- Node.js 18+ installed
- Backend API running on `http://localhost:8000`
- Modern web browser (Chrome, Firefox, Safari, or Edge)

## 3. First Time Usage

### Create a Workflow
1. Click "New Workflow" button in the sidebar
2. Give it a name by clicking the workflow title
3. You'll see the visual editor with a blank canvas

### Add Nodes
1. Left panel shows "Node Types" grouped by category
2. Drag any node onto the canvas
3. Nodes appear with colored headers:
   - Purple: AI/LLM nodes
   - Blue: HTTP/API nodes
   - Green: File operations
   - Orange: Conditional logic
   - Gray: Utilities (scripts, delays)

### Configure Nodes
1. Click a node to select it
2. Right panel shows "Node Properties"
3. Edit the node configuration fields
4. Changes are saved automatically

### Connect Nodes
1. Drag from output handle (bottom) of one node
2. Drop on input handle (top) of another node
3. A smooth blue connection appears
4. Hover and click X to delete connections

### Run a Workflow
1. Click the "Run" button in the top right
2. Workflow executes on the backend
3. Status updates in real-time
4. Click "History" to see execution details

### Schedule Workflows
1. Click "Schedule" button in the header
2. Choose schedule type:
   - **Cron**: Use cron expressions (e.g., "0 9 * * *" = daily at 9am)
   - **Interval**: Fixed time in seconds
   - **None**: Manual only
3. Toggle "Enable Schedule" to activate
4. Save changes

### View Execution History
1. Click "History" button in the header
2. See list of all workflow runs
3. Click a run to expand and see node-level details
4. View output, errors, and timing

### Save & Delete
1. Click "Save" button to save workflow
2. Workflows auto-save after running
3. Click workflow name in sidebar and press Delete to remove

## 4. Available Node Types

### LLM Node (Purple)
- Call language models (OpenAI, etc.)
- Configure: provider, model, temperature, max tokens
- Takes prompt, returns response

### HTTP Request (Blue)
- Make HTTP calls (GET, POST, PUT, DELETE)
- Configure: method, URL, headers, timeout
- Input: URL/method, Output: status/data

### File Operations (Green)
- **Read File**: Load content from disk
- **Write File**: Save content to disk
- Configure path and encoding

### Conditional (Orange)
- Branch workflow based on condition
- Two outputs: true/false paths
- Configure condition expression

### Python Script (Gray)
- Execute arbitrary Python code
- Configure: code, timeout
- Input/output via variables

### Delay (Gray)
- Pause execution for a duration
- Configure: seconds to wait
- Useful for rate limiting

## 5. Tips & Tricks

### Drag and Drop
- Drag nodes from palette to anywhere on canvas
- Reorganize by dragging existing nodes
- Move the entire view by middle-clicking + dragging

### Zoom and Pan
- Scroll to zoom in/out
- Use the zoom controls in bottom-right corner
- Mini-map helps with navigation on large workflows

### Selection
- Click nodes to select and edit
- Click empty space to deselect
- Delete key removes selected nodes

### Connections
- Valid connections: output → input
- Green handles = valid connection
- Hover over edge and click X to delete
- Can connect to multiple nodes

### Node Properties
- Dynamically generated based on node type
- All config saved with workflow
- Some nodes have advanced options
- Toggle fields are buttons on the right side

### Execution
- Check status in node header (idle/running/success/error)
- Failed nodes show error message
- Duration and output visible in history

### Keyboard Shortcuts
- Save: Ctrl+S (Mac: Cmd+S)
- Delete: Press Delete on selected node
- Escape: Deselect current node

## 6. Common Workflows

### API to LLM Pipeline
1. Add HTTP Request node → set URL to API
2. Connect to LLM node → configure prompt
3. Run and see results in history

### File Processing
1. Add File Read node → set file path
2. Connect to Python Script → process content
3. Connect to File Write → save results
4. Schedule to run daily

### Conditional Logic
1. Add HTTP Request node
2. Connect to Conditional node
3. From true output: Add success action
4. From false output: Add error handling
5. Reconverge at end node

## 7. Troubleshooting

### "Failed to load workflows"
- Check backend is running on http://localhost:8000
- Check browser console for errors (F12)

### Nodes not appearing on canvas
- Ensure you're dragging from the palette
- Drag onto the white/grid area
- Try refreshing the page

### Properties panel not showing
- Click on a node to select it
- Right panel should appear
- Click empty space to deselect

### Workflow not executing
- Check all nodes are properly connected
- Click "Save" before running
- Check backend logs for errors
- View "History" for detailed error messages

### Styling issues
- Clear browser cache (Ctrl+Shift+Delete)
- Hard refresh (Ctrl+F5)
- Ensure Tailwind compiled correctly

## 8. Development

### Build for Production
```bash
npm run build
```
Output goes to `dist/` directory

### Type Checking
```bash
npm run type-check
```

### Linting
```bash
npm run lint
```

## 9. Architecture

- **Frontend**: React 18 with TypeScript
- **State**: Zustand for global state
- **UI**: React Flow for visual editor
- **Styling**: Tailwind CSS
- **API**: Axios for backend communication
- **Build**: Vite for fast development

## 10. Backend API Reference

All API calls are in `src/services/api.ts`

- GET /api/workflows - List all workflows
- POST /api/workflows - Create new
- GET /api/workflows/{id} - Get one
- PUT /api/workflows/{id} - Update
- DELETE /api/workflows/{id} - Delete
- POST /api/workflows/{id}/execute - Run workflow
- GET /api/workflows/{id}/runs - Get history
- GET /api/nodes/registry - Get available nodes
- PUT /api/schedules/{id} - Update schedule

## Next Steps

1. Create a simple 2-node workflow and execute it
2. Explore different node types and their properties
3. Try scheduling a workflow with cron
4. Review execution history to understand data flow
5. Experiment with conditional branching
6. Build more complex multi-step workflows

Enjoy building automation workflows!
