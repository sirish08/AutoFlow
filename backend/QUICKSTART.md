# AutoFlow Backend Quick Start

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# (Optional) Create .env file for configuration
cat > .env << 'EOF'
ANTHROPIC_API_KEY=sk-ant-your-key
OPENAI_API_KEY=sk-your-key
LOG_LEVEL=INFO
DB_PATH=~/.autoflow/autoflow.db
EOF

# Run the server
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Server starts at `http://localhost:8000`

## API Endpoints

### Workflows
```
GET    /workflows                    # List all workflows
GET    /workflows/{id}               # Get workflow details
POST   /workflows                    # Create new workflow
PUT    /workflows/{id}               # Update workflow
DELETE /workflows/{id}               # Delete workflow

POST   /workflows/{id}/execute       # Execute workflow immediately
POST   /workflows/execute            # Execute inline (no save)

GET    /workflows/{id}/runs          # List all runs of a workflow
GET    /workflows/{id}/runs/{run_id} # Get specific run details
```

### Nodes
```
GET    /nodes                        # Get all registered node types with schemas
```

### Schedules
```
PUT    /schedules/{id}               # Update workflow schedule
POST   /schedules/{id}/enable        # Enable schedule
POST   /schedules/{id}/disable       # Disable schedule
```

### Health
```
GET    /health                       # Health check
GET    /                             # API info
GET    /docs                         # Interactive API documentation (Swagger UI)
```

## Creating a Workflow

```bash
curl -X POST http://localhost:8000/workflows \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Workflow",
    "description": "A simple workflow",
    "nodes_json": [
      {
        "id": "node-1",
        "type": "llm",
        "display_name": "Ask Claude",
        "position": {"x": 0, "y": 0},
        "config": {
          "provider": "anthropic",
          "model": "claude-3-sonnet",
          "temperature": 0.7
        }
      }
    ],
    "edges_json": [],
    "schedule_type": "none"
  }'
```

## Executing a Workflow

```bash
# Save and execute a workflow
curl -X POST http://localhost:8000/workflows/{workflow_id}/execute \
  -H "Content-Type: application/json"

# Execute inline without saving
curl -X POST http://localhost:8000/workflows/execute \
  -H "Content-Type: application/json" \
  -d '{
    "nodes_json": [...],
    "edges_json": [...],
    "variables": {"key": "value"}
  }'
```

## Available Node Types

### LLM Node
```json
{
  "type": "llm",
  "display_name": "LLM",
  "config": {
    "provider": "anthropic|openai",
    "model": "claude-3-sonnet|gpt-4",
    "system_prompt": "You are helpful",
    "temperature": 0.7,
    "max_tokens": 1024
  },
  "input": {"user_message": "..."},
  "output": "response text"
}
```

### HTTP Node
```json
{
  "type": "http",
  "config": {
    "method": "GET|POST|PUT|DELETE|PATCH",
    "url": "https://api.example.com/endpoint",
    "headers": {"Authorization": "Bearer token"},
    "body": "request body",
    "body_type": "json|form|text"
  },
  "output": {"status_code": 200, "headers": {...}, "body": {...}}
}
```

### File Read Node
```json
{
  "type": "file_read",
  "config": {
    "file_path": "/path/to/file.txt",
    "encoding": "utf-8",
    "parse_json": false
  },
  "output": {"content": "file contents"}
}
```

### File Write Node
```json
{
  "type": "file_write",
  "config": {
    "file_path": "/path/to/file.txt",
    "encoding": "utf-8",
    "create_dirs": true
  },
  "input": {"input": "content to write"},
  "output": {"path": "...", "bytes_written": 100}
}
```

### Transform Node
```json
{
  "type": "transform",
  "config": {
    "mode": "jinja2|python|jsonpath",
    "template": "{{ data.field }}",
    "expression": "data.field * 2"
  },
  "output": {"result": "transformed data"}
}
```

### Conditional Node
```json
{
  "type": "conditional",
  "config": {
    "condition_type": "equals|not_equals|greater_than|less_than|contains|truthy",
    "compare_value": "value to compare"
  },
  "output": {"branch": "true|false"}
}
```

### Delay Node
```json
{
  "type": "delay",
  "config": {
    "seconds": 5
  },
  "output": {"waited": true, "seconds": 5}
}
```

### Script Node
```json
{
  "type": "script",
  "config": {
    "code": "result = len(data) if isinstance(data, list) else 1"
  },
  "output": {"result": "..."}
}
```

## Scheduling Workflows

### Cron Schedule
```bash
curl -X PUT http://localhost:8000/schedules/{workflow_id} \
  -H "Content-Type: application/json" \
  -d '{
    "schedule_type": "cron",
    "schedule_config": {
      "cron": "0 9 * * *"
    }
  }'
```

Cron format: `minute hour day month day_of_week`
- Every day at 9 AM: `0 9 * * *`
- Every Monday at 8:30 AM: `30 8 * * 1`
- Every 1st of month: `0 0 1 * *`

### Interval Schedule
```bash
curl -X PUT http://localhost:8000/schedules/{workflow_id} \
  -H "Content-Type: application/json" \
  -d '{
    "schedule_type": "interval",
    "schedule_config": {
      "interval_seconds": 3600
    }
  }'
```

## Database

- Default location: `~/.autoflow/autoflow.db` (SQLite)
- Created automatically on first startup
- Tables: `workflows`, `workflow_runs`

## Logging

Log output goes to console with format:
```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

Set `LOG_LEVEL` env var to DEBUG for detailed logs.

## Error Handling

- Invalid node connections (cycles) are detected at execution time
- Workflow execution timeout is 1 hour by default (configurable)
- HTTP requests timeout after 30 seconds (configurable)
- All errors are logged with stack traces
- API returns 500 status with error detail on failures

## Database Schema

### workflows table
- id (UUID, primary key)
- name (text)
- description (text)
- nodes_json (JSON)
- edges_json (JSON)
- schedule_type (text: none, cron, interval)
- schedule_config (JSON)
- is_active (text: '1' or '0')
- created_at (timestamp)
- updated_at (timestamp)

### workflow_runs table
- id (UUID, primary key)
- workflow_id (UUID, foreign key)
- status (text: pending, running, completed, failed)
- started_at (timestamp)
- completed_at (timestamp)
- result_json (JSON: node results)
- error_message (text)
- logs_json (JSON: execution logs)

## Troubleshooting

### API Keys not working
- Ensure `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` env vars are set
- Check API key format and validity

### Database locked
- Close other connections to the database
- Check file permissions on `~/.autoflow/autoflow.db`

### Node not found
- Ensure the node type in `nodes_json` matches a registered type
- Check available types with `GET /nodes`

### Workflow timeout
- Increase `EXECUTION_TIMEOUT_SECONDS` env var
- Break large workflows into smaller ones
