"""
MCP Tool definitions for expense operations
"""

def get_tool_definitions():
    """
    Define MCP tools that Claude can use
    """
    return [
        {
            "name": "list_expenses",
            "description": "Get a list of expenses. Can filter by category, date range, or get all expenses. Returns expense records with id, amount, description, category, and date.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Filter by category (e.g., 'food', 'transport', 'entertainment'). Optional."
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format. Optional."
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date in YYYY-MM-DD format. Optional."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of expenses to return. Defaults to 100."
                    }
                }
            }
        }
    ]

def execute_tool(tool_name: str, tool_input: dict, db):
    """
    Execute the requested tool
    """
    if tool_name == "list_expenses":
        return list_expenses(tool_input, db)
    else:
        return {"error": f"Unknown tool: {tool_name}"}

def list_expenses(params: dict, db):
    """
    Execute the list_expenses tool
    """
    category = params.get("category")
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    limit = params.get("limit", 100)

    expenses = db.list_expenses(
        category=category,
        start_date=start_date,
        end_date=end_date,
        limit=limit
    )

    # Calculate summary
    total = sum(exp["amount"] for exp in expenses)

    return {
        "expenses": expenses,
        "count": len(expenses),
        "total_amount": round(total, 2),
        "filters_applied": {
            "category": category,
            "start_date": start_date,
            "end_date": end_date
        }
    }