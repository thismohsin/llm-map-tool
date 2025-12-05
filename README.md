# Expense MCP Demo

This project provides a containerized expense management service and an interactive CLI client using Docker Compose.

## Quick Start

To start the backend service and run the interactive client:

```sh
# Start the backend service in the background
# (wait a few seconds for it to become healthy)
docker-compose up -d expense-mcp

# Run the interactive CLI client
# (type commands like 'db', 'health', 'exit', etc.)
docker-compose run --rm client
```

## API Usage (with curl)

You can also interact with the backend service directly using HTTP requests:

```sh
# Health check
curl http://localhost:8000/health

# Get all expenses
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{"message": "What are my expenses?", "conversation_id": "demo"}'

# Ask about specific category
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{"message": "How much did I spend on food?", "conversation_id": "demo"}'

# Ask about time range
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{"message": "Show me expenses from last week", "conversation_id": "demo"}'

# Follow-up question (uses conversation history)
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{"message": "What about transport expenses?", "conversation_id": "demo"}'
```

---

**Notes:**
- The client is interactive only when run with `docker-compose run --rm client`.
- The backend service must be running and healthy before starting the client.
- Use the same `conversation_id` for follow-up questions to maintain context.
