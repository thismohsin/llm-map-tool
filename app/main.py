from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import anthropic
import os
from database import Database
from tools import get_tool_definitions, execute_tool

app = FastAPI()
db = Database()

# Initialize Anthropic client
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

class ChatRequest(BaseModel):
    message: str
    conversation_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    tool_calls: list = []

# In-memory conversation storage (simple demo)
conversations = {}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "expense-mcp-demo"}

@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Main chat endpoint - handles natural language queries about expenses
    """
    # Get or create conversation history
    if request.conversation_id not in conversations:
        conversations[request.conversation_id] = []

    history = conversations[request.conversation_id]

    # Add user message to history
    history.append({
        "role": "user",
        "content": request.message
    })

    # Call Claude with MCP tools
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            tools=get_tool_definitions(),
            messages=history
        )

        tool_calls_made = []

        # Process tool calls if Claude wants to use them
        while response.stop_reason == "tool_use":
            # Add assistant response to history
            history.append({
                "role": "assistant",
                "content": response.content
            })

            # Execute each tool call
            tool_results = []
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input
                    tool_use_id = content_block.id

                    print(f"🔧 Claude is calling tool: {tool_name}")
                    print(f"📝 With input: {tool_input}")

                    # Execute the tool
                    result = execute_tool(tool_name, tool_input, db)

                    tool_calls_made.append({
                        "tool": tool_name,
                        "input": tool_input,
                        "result": result
                    })

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": str(result)
                    })

            # Send tool results back to Claude
            history.append({
                "role": "user",
                "content": tool_results
            })

            # Get Claude's final response
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                tools=get_tool_definitions(),
                messages=history
            )

        # Extract text response
        final_response = ""
        for content_block in response.content:
            if hasattr(content_block, "text"):
                final_response += content_block.text

        # Add final assistant response to history
        history.append({
            "role": "assistant",
            "content": response.content
        })

        # Keep history manageable (last 10 messages)
        conversations[request.conversation_id] = history[-10:]

        return ChatResponse(
            response=final_response,
            tool_calls=tool_calls_made
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/expenses")
def get_all_expenses():
    """Direct endpoint to see all expenses (for debugging)"""
    return db.list_expenses()

@app.on_event("startup")
async def startup_event():
    """Initialize database with sample data"""
    db.init_db()
    print("✅ Database initialized")
    print("🚀 Server ready!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
