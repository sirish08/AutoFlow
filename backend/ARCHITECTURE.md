# AutoFlow Backend Architecture

## Overview
Complete production-quality Python backend for AutoFlow, a local workflow automation app with visual node-based interface, LLM integration, HTTP APIs, file I/O, and task scheduling.

## File Structure

```
autoflow/backend/
├── requirements.txt                 # Dependencies
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app with lifespan, CORS, routers
│   ├── config.py                    # Settings: DB, logging, API keys, scheduler config
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py              # SQLAlchemy models: Workflow, WorkflowRun
│   │   └── db.py                    # Async engine, sessionmaker, create_tables
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── workflow.py              # Pydantic schemas: NodeData, EdgeData, etc.
│   ├── api/
│   │   ├── __init__.py
│   │   ├── workflows.py             # CRUD routes + execute + runs
│   │   ├── nodes.py                 # Node registry endpoint
│   │   └── schedules.py             # Enable/disable/update schedules
│   ├── core/
│   │   ├── __init__.py
│   │   └── scheduler.py             # APScheduler wrapper, cron parsing
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── executor.py              # DAG builder, topological sort, execution
│   │   └── context.py               # ExecutionContext dataclass
│   └── nodes/
│       ├── __init__.py              # Auto-imports all node types
│       ├── registry.py              # Node registry with decorator
│       ├── base.py                  # BaseNode abstract class
│       ├── llm_node.py              # Claude + OpenAI via raw httpx calls
│       ├── http_node.py             # HTTP requests with template substitution
│       ├── file_nodes.py            # FileReadNode, FileWriteNode
│       ├── transform_node.py        # Jinja2, Python expr, JSONPath transforms
│       ├── conditional_node.py      # Branching logic
│       ├── delay_node.py            # async.sleep wrapper
│       └── script_node.py           # Sandboxed Python exec
```

## Key Components

### 1. FastAPI Application (app/main.py)
- CORS middleware (allows all origins)
- Lifespan context manager for startup/shutdown
- Creates database tables on startup
- Starts APScheduler on startup
- Includes routers for workflows, nodes, schedules
- Health check and root endpoints

### 2. Database (app/models/)
**Models:**
- **Workflow**: Stores workflow definitions
  - id (UUID), name, description
  - nodes_json, edges_json (JSON arrays)
  - schedule_type (none/cron/interval)
  - schedule_config (JSON)
  - is_active, created_at, updated_at
  
- **WorkflowRun**: Tracks execution instances
  - id (UUID), workflow_id (FK), status
  - started_at, completed_at
  - result_json (node results), logs_json
  - error_message

**Async Setup:**
- SQLAlchemy with aiosqlite
- AsyncSessionLocal sessionmaker
- get_db() dependency for FastAPI
- create_tables() called on startup

### 3. Workflow Execution (app/engine/)

**ExecutionContext** (context.py):
- node_results: dict[node_id -> result]
- global_variables: dict for workflow-wide variables
- logs: list of log entries
- status, error tracking

**WorkflowExecutor** (executor.py):
- Builds DAG from nodes + edges
- Topologically sorts nodes using Kahn's algorithm
- Executes nodes in order
- Resolves inputs from previous node outputs
- Handles timeouts with asyncio.wait_for()
- Returns ExecutionContext with results

### 4. Node System (app/nodes/)

**Registry (registry.py):**
- Decorator-based registration: @register_node("type_name")
- get_node_class(type) -> Class
- get_all_nodes() -> {type: metadata}

**BaseNode (base.py):**
- Abstract class with execute(context, inputs, config)
- Metadata: node_type, display_name, description
- JSON schemas: input_schema, output_schema, config_schema

**Node Types:**
1. **LLMNode** (llm_node.py)
   - Providers: anthropic, openai
   - Raw httpx calls to APIs
   - Config: model, system_prompt, temperature, max_tokens
   - Input: user_message
   - Output: response text

2. **HttpNode** (http_node.py)
   - Methods: GET, POST, PUT, DELETE, PATCH, HEAD
   - Template substitution with {variable} syntax
   - Config: method, url, headers, body, body_type
   - Output: status_code, headers, body

3. **FileReadNode & FileWriteNode** (file_nodes.py)
   - Async file I/O with aiofiles
   - JSON parsing optional
   - Config: file_path, encoding, create_dirs (write)
   - Paths support ~/ expansion

4. **TransformNode** (transform_node.py)
   - Modes: jinja2, python, jsonpath
   - Jinja2: Full template rendering
   - Python: Restricted exec with safe builtins
   - JSONPath: Simple $.field.subfield[index] syntax

5. **ConditionalNode** (conditional_node.py)
   - Conditions: equals, not_equals, greater_than, less_than, contains, truthy
   - Output: {branch: "true"} or {branch: "false"}

6. **DelayNode** (delay_node.py)
   - Async sleep for N seconds

7. **ScriptNode** (script_node.py)
   - Executes Python code in restricted environment
   - Available: data, context_vars, builtins (len, range, dict, etc.)
   - Output: result variable

### 5. Scheduling (app/core/scheduler.py)

**WorkflowScheduler:**
- Wraps APScheduler.AsyncIOScheduler
- load_scheduled_workflows(): Loads active schedules from DB on startup
- add_workflow_schedule(workflow): Adds cron or interval job
- Cron parsing: "minute hour day month day_of_week"
- Job execution:
  - Creates WorkflowRun record
  - Executes workflow with executor
  - Updates run with results/status/logs

### 6. API Routes (app/api/)

**Workflows (workflows.py):**
- GET /workflows - List all
- GET /workflows/{id} - Get one
- POST /workflows - Create
- PUT /workflows/{id} - Update
- DELETE /workflows/{id} - Delete
- POST /workflows/{id}/execute - Execute immediately
- POST /workflows/execute - Execute inline (no save)
- GET /workflows/{id}/runs - List runs
- GET /workflows/{id}/runs/{run_id} - Get run details

**Nodes (nodes.py):**
- GET /nodes - Returns all registered node types with schemas

**Schedules (schedules.py):**
- PUT /schedules/{id} - Update schedule
- POST /schedules/{id}/enable - Enable schedule
- POST /schedules/{id}/disable - Disable schedule

### 7. Configuration (app/config.py)

Settings via pydantic-settings:
- db_path: Database location (~/.autoflow/autoflow.db)
- log_level: INFO by default
- anthropic_api_key, openai_api_key: Optional env vars
- scheduler_timezone, scheduler_pool_size, max_concurrent_runs
- execution_timeout_seconds: 3600 default
- http_request_timeout: 30 seconds
- server_host, server_port

## Data Flow

1. **Create Workflow:**
   - POST /workflows with nodes_json, edges_json
   - Saved to SQLite with Workflow model
   - If scheduled, APScheduler job added

2. **Execute Workflow:**
   - POST /workflows/{id}/execute or POST /workflows/execute (inline)
   - WorkflowRun created with status=running
   - ExecutionContext created
   - Executor builds DAG and topologically sorts nodes
   - Each node executes in order, receiving inputs from previous outputs
   - Results stored in context.node_results
   - WorkflowRun updated with final status, results, logs

3. **Scheduled Execution:**
   - APScheduler triggers job at scheduled time
   - _execute_workflow_job() called asynchronously
   - Same execution flow as manual execute
   - WorkflowRun created and persisted

## Key Design Decisions

1. **Async Throughout:** All I/O operations are async (httpx, aiofiles, SQLAlchemy)
2. **DAG Validation:** Topological sort ensures no cycles; fails fast
3. **Raw API Calls:** Direct httpx requests to Anthropic/OpenAI (no SDK bloat)
4. **Sandboxing:** script_node restricts builtins for safety
5. **SQLite:** Simple local database, aiosqlite for async access
6. **Templates:** Jinja2 for flexible data transformation
7. **Decorators:** Node registration via @register_node for clean extensibility
8. **Error Handling:** Comprehensive try/catch with logging throughout

## Production Readiness

✅ Complete error handling with HTTPException returns  
✅ Comprehensive logging with structured log entries  
✅ Async/await patterns throughout  
✅ Database transaction management (commit/rollback)  
✅ Request validation with Pydantic schemas  
✅ CORS configured  
✅ Timeout handling for long-running operations  
✅ JSON serialization for persistence  
✅ Cron expression support for scheduling  

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python -m uvicorn app.main:app --reload

# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

## Environment Variables

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
LOG_LEVEL=INFO
DB_PATH=~/.autoflow/autoflow.db
SERVER_HOST=127.0.0.1
SERVER_PORT=8000
```

## Notes

- All timestamps use UTC
- SQLite boolean stored as '1'/'0' due to lack of native boolean type
- Node results and logs are fully JSON-serializable
- Workflow execution timeout is configurable per instance
- Schedule changes are applied immediately (no restart needed)
