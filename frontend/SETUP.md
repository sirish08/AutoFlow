# AutoFlow Frontend Setup

## Project Overview

AutoFlow is a modern, visual workflow automation app built with React 18, React Flow, and Tailwind CSS. It provides a drag-and-drop editor for creating and managing automation workflows.

## Tech Stack

- **React 18** - UI framework
- **React Router v6** - Client-side routing
- **React Flow** - Visual node-based editor
- **Zustand** - State management
- **Tailwind CSS** - Styling
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Axios** - HTTP client
- **Lucide React** - Icon library

## Project Structure

```
autoflow/frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Header.tsx          # Top bar with workflow actions
│   │   │   └── Sidebar.tsx         # Left sidebar with workflow list
│   │   ├── editor/
│   │   │   ├── CustomEdge.tsx      # Styled edge connections
│   │   │   ├── NodePalette.tsx     # Draggable node types panel
│   │   │   └── WorkflowEditor.tsx  # Main React Flow canvas
│   │   ├── nodes/
│   │   │   ├── BaseNode.tsx        # Base component for all nodes
│   │   │   ├── ConditionalNode.tsx # Conditional logic node
│   │   │   ├── DelayNode.tsx       # Delay node
│   │   │   ├── FileNode.tsx        # File operations node
│   │   │   ├── HttpNode.tsx        # HTTP request node
│   │   │   ├── LLMNode.tsx         # LLM call node
│   │   │   ├── ScriptNode.tsx      # Python script execution
│   │   │   └── TransformNode.tsx   # Data transformation node
│   │   └── panels/
│   │       ├── PropertiesPanel.tsx # Node configuration editor
│   │       ├── RunHistoryPanel.tsx # Execution history viewer
│   │       └── ScheduleDialog.tsx  # Scheduling configuration
│   ├── hooks/
│   │   └── useDragAndDrop.ts       # Drag-and-drop functionality
│   ├── services/
│   │   └── api.ts                  # API client for backend
│   ├── store/
│   │   └── workflowStore.ts        # Zustand state management
│   ├── types/
│   │   └── index.ts                # TypeScript type definitions
│   ├── utils/
│   │   └── nodeRegistry.ts         # Node type registry & utilities
│   ├── App.tsx                     # Main app component with routing
│   ├── index.css                   # Tailwind imports & custom styles
│   └── main.tsx                    # React entry point
├── public/
│   └── favicon.svg                 # App icon
├── index.html                      # HTML root
├── vite.config.ts                  # Vite configuration
├── tailwind.config.js              # Tailwind configuration
├── tsconfig.json                   # TypeScript config
├── tsconfig.node.json              # TypeScript node config
├── postcss.config.js               # PostCSS config
├── package.json                    # Dependencies
├── .gitignore                      # Git ignore rules
└── SETUP.md                        # This file
```

## Installation & Development

### Prerequisites
- Node.js 18+ and npm/yarn
- Backend running on `http://localhost:8000`

### Setup Steps

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

The app will be available at `http://localhost:5173` (default Vite port).

## Key Features

### Workflow Management
- Create, edit, and delete workflows
- List all workflows in sidebar
- Edit workflow names inline
- Schedule workflows with cron or interval

### Visual Editor
- Drag-and-drop node palette onto canvas
- 7 built-in node types with icons and colors
- Smooth connections with custom styled edges
- Mini-map for navigation
- Grid background
- Pan and zoom controls

### Node Types
- **LLM** (Purple) - Call language models
- **HTTP Request** (Blue) - Make HTTP calls
- **File Operations** (Green) - Read/write files
- **Conditional** (Orange) - Branch logic
- **Python Script** (Gray) - Execute scripts
- **Delay** (Gray) - Wait for duration

### Properties Panel
- Edit node configurations
- Dynamic form fields based on node type
- Real-time updates
- Status display

### Execution
- Run workflows manually
- View execution history
- See node-level results
- Track timing and errors

### Scheduling
- Cron expression support
- Interval-based scheduling
- Enable/disable scheduling
- Built-in cron examples

## Component Architecture

### State Management (Zustand)
The `workflowStore` manages:
- Workflow list and current workflow
- Node and edge state
- Selected node
- UI state (panels, dialogs)
- Node registry
- Run history

### API Integration
The `api.ts` service provides:
- Workflow CRUD operations
- Workflow execution
- Run history retrieval
- Node registry fetching
- Schedule updates

### Styling
- Dark theme (slate-950 background)
- Color-coded node categories
- Responsive layout
- Smooth transitions
- Custom scrollbars

## Dark Theme Colors

- **Background**: slate-950, slate-900
- **Panels**: slate-800
- **Borders**: slate-700
- **AI Nodes**: purple-600/700
- **HTTP Nodes**: blue-600/700
- **File Nodes**: green-600/700
- **Logic Nodes**: orange-600/700
- **Utility Nodes**: gray-600/700

## API Endpoints Used

- `GET /api/workflows` - List all workflows
- `POST /api/workflows` - Create workflow
- `GET /api/workflows/{id}` - Get workflow
- `PUT /api/workflows/{id}` - Update workflow
- `DELETE /api/workflows/{id}` - Delete workflow
- `POST /api/workflows/{id}/execute` - Execute workflow
- `GET /api/workflows/{id}/runs` - Get run history
- `GET /api/workflows/{id}/runs/{run_id}` - Get specific run
- `GET /api/nodes/registry` - Get available node types
- `PUT /api/schedules/{workflow_id}` - Update schedule

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Future Enhancements

- Undo/redo functionality
- Workflow templates
- Node search/filtering
- Custom node creation
- Advanced expression editor
- Variable system
- Error recovery
- Workflow versioning
- Export/import workflows
- Webhook triggers

## License

MIT
