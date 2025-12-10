# AURORA API Examples

## Base URL
```
http://localhost:8000
```

## Health Check
```bash
curl http://localhost:8000/system/health
```

Response:
```json
{
  "status": "healthy",
  "database": "connected",
  "message_bus": "running"
}
```

## Create Task
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"command": "show system information"}'
```

Response:
```json
{
  "id": "507f1f77bcf86cd799439011",
  "command": "show system information",
  "intent": "system_info",
  "status": "completed",
  "result": {
    "success": true,
    "data": {...}
  }
}
```

## Get Task
```bash
curl http://localhost:8000/tasks/{task_id}
```

## List Tasks
```bash
curl http://localhost:8000/tasks?limit=10
```

## Agent Status
```bash
curl http://localhost:8000/agents/status
```

Response:
```json
[
  {
    "agent_type": "perception",
    "enabled": true,
    "total_executions": 42,
    "successful_executions": 40,
    "average_execution_time_ms": 125.5
  }
]
```

## System Metrics
```bash
curl http://localhost:8000/system/metrics
```

Response:
```json
{
  "cpu_percent": 15.2,
  "memory_percent": 45.8,
  "disk_percent": 62.3,
  "uptime_seconds": 3600
}
```

## Train ML Model
```bash
curl -X POST http://localhost:8000/ml/train \
  -H "Content-Type: application/json" \
  -d '{"n_iter": 30, "test_split": 0.2}'
```

## Get Active Model
```bash
curl http://localhost:8000/ml/models/active
```

## WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};

ws.send(JSON.stringify({
  type: 'subscribe',
  topics: ['tasks', 'agents']
}));
```

## Example Commands

### File Organization
```json
{"command": "organize my downloads folder by type"}
{"command": "sort files in desktop by date"}
{"command": "clean up my documents folder"}
```

### File Search
```json
{"command": "find all PDF files"}
{"command": "search for images from last month"}
{"command": "locate documents named report"}
```

### System Info
```json
{"command": "show system information"}
{"command": "check CPU usage"}
{"command": "display memory stats"}
```

### App Launch
```json
{"command": "open Chrome"}
{"command": "launch Visual Studio Code"}
{"command": "start Spotify"}
```

## Error Responses

### 404 Not Found
```json
{
  "detail": "Task not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

## Rate Limiting
Currently no rate limiting implemented.

## Authentication
Currently no authentication required (development mode).
