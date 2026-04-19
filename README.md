# AutoFlow — Local Workflow Automation Platform

A visual, drag-and-drop workflow automation app that runs entirely on your local machine. Build agent workflows that automate tasks using LLMs, HTTP APIs, file operations, and more.

## Features

- **Visual Workflow Editor** — Drag-and-drop node-based interface built with React Flow
- **8 Built-in Node Types** — LLM (Claude/OpenAI), HTTP Request, File Read/Write, Data Transform, Conditional Branch, Python Script, Delay
- **Scheduling** — Run workflows on cron schedules or at fixed intervals
- **Execution Engine** — DAG-based execution with topological sorting and data piping between nodes
- **Run History** — Track all workflow executions with detailed per-node logs
- **100% Local** — No cloud dependencies; everything runs on your machine

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy + SQLite, APScheduler
- **Frontend:** React 18, TypeScript, React Flow, Zustand, Tailwind CSS, Vite

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Setup

```bash
# Clone the repo
git clone https://github.com/sirish08/autoflow.git
cd autoflow

# Backend
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env   # Edit to add API keys if using LLM nodes

# Start backend
uvicorn app.main:app --port 8000 --reload
```

In a second terminal:

```bash
# Frontend
cd autoflow/frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser.

Or use the one-command launcher:

```bash
./start.sh        # Mac/Linux
start.bat          # Windows
```

## Project Structure

```
autoflow/
├── backend/
│   ├── app/
│   │   ├── api/          # REST API routes
│   │   ├── core/         # Scheduler
│   │   ├── engine/       # DAG executor
│   │   ├── models/       # SQLAlchemy models
│   │   ├── nodes/        # Agent node implementations
│   │   └── schemas/      # Pydantic schemas
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── hooks/        # Custom hooks
│   │   ├── services/     # API client
│   │   ├── store/        # Zustand state
│   │   ├── types/        # TypeScript types
│   │   └── utils/        # Node registry
│   └── package.json
├── start.sh              # One-command launcher
└── .env.example          # Environment config template
```

## License

MIT
