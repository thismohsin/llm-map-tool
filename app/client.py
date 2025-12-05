#!/usr/bin/env python3
"""
Interactive CLI client for Expense MCP Demo
"""
import requests
import json
import sys
import os
import time
from datetime import datetime

API_URL = os.environ.get("EXPENSE_API_URL", "http://localhost:8080")
CONVERSATION_ID = f"cli-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

# Colors
GREEN = '\033[0;32m'
BLUE = '\033[0;34m'
YELLOW = '\033[1;33m'
CYAN = '\033[0;36m'
RED = '\033[0;31m'
BOLD = '\033[1m'
NC = '\033[0m'  # No Color

def print_banner():
    print(f"\n{CYAN}{'='*60}{NC}")
    print(f"{CYAN}{BOLD}   💰 Expense MCP Demo - Interactive Chat Client{NC}")
    print(f"{CYAN}{'='*60}{NC}")
    print(f"{YELLOW}Ask me about your expenses in natural language!{NC}")
    print(f"{YELLOW}Examples:{NC}")
    print(f"  • What are my expenses?")
    print(f"  • How much did I spend on food?")
    print(f"  • Show me expenses from last week")
    print(f"  • What did I spend on transport?")
    print(f"\n{YELLOW}Commands:{NC}")
    print(f"  • {BOLD}exit{NC} or {BOLD}quit{NC} - Exit the chat")
    print(f"  • {BOLD}health{NC} - Check service health")
    print(f"  • {BOLD}db{NC} - Show all expenses (direct database query)")
    print(f"{CYAN}{'='*60}{NC}\n")

def check_health():
    """Check if the service is healthy"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"{GREEN}✓{NC} Service is {GREEN}healthy{NC}")
            print(f"  Status: {data.get('status')}")
            print(f"  Service: {data.get('service')}")
            return True
        else:
            print(f"{RED}✗ Service returned status code: {response.status_code}{NC}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"{RED}✗ Cannot connect to service: {e}{NC}")
        print(f"{YELLOW}Make sure the service is running with: docker-compose up{NC}")
        return False

def wait_for_service(timeout=30, interval=2):
    start = time.time()
    while time.time() - start < timeout:
        if check_health():
            return True
        time.sleep(interval)
    return False

def show_database():
    """Show all expenses directly from database"""
    try:
        response = requests.get(f"{API_URL}/expenses", timeout=5)
        if response.status_code == 200:
            expenses = response.json()
            print(f"\n{CYAN}📊 Database Contents ({len(expenses)} expenses):{NC}")
            print(f"{CYAN}{'─'*60}{NC}")

            total = 0
            for exp in expenses:
                total += exp['amount']
                print(f"  ${exp['amount']:>7.2f} | {exp['category']:>15} | {exp['date']} | {exp['description']}")

            print(f"{CYAN}{'─'*60}{NC}")
            print(f"  {BOLD}Total: ${total:.2f}{NC}")
            print()
        else:
            print(f"{RED}✗ Failed to fetch expenses{NC}")
    except requests.exceptions.RequestException as e:
        print(f"{RED}✗ Error: {e}{NC}")

def send_message(message):
    """Send a message to the chat API"""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": message,
                "conversation_id": CONVERSATION_ID
            },
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()

            # Show tool calls if any (for transparency)
            if data.get('tool_calls'):
                print(f"\n{YELLOW}🔧 Tools called:{NC}")
                for tool_call in data['tool_calls']:
                    print(f"  • {tool_call['tool']}")
                    if tool_call.get('input'):
                        print(f"    Input: {json.dumps(tool_call['input'], indent=6)}")
                print()

            # Show Claude's response
            print(f"{GREEN}🤖 Claude:{NC}")
            print(f"{data['response']}\n")

        else:
            print(f"{RED}✗ Error: {response.status_code}{NC}")
            print(f"{response.text}\n")

    except requests.exceptions.Timeout:
        print(f"{RED}✗ Request timed out. The service might be processing a complex query.{NC}\n")
    except requests.exceptions.RequestException as e:
        print(f"{RED}✗ Connection error: {e}{NC}\n")
    except json.JSONDecodeError:
        print(f"{RED}✗ Invalid JSON response from server{NC}\n")

def main():
    print_banner()

    # Wait for service health on startup
    print(f"{YELLOW}Waiting for service to become healthy...{NC}")
    if not wait_for_service():
        print(f"\n{RED}Cannot proceed without a healthy service. Exiting.{NC}\n")
        sys.exit(1)

    print(f"\n{GREEN}✓ Connected! Ready to chat.{NC}")
    print(f"{CYAN}{'─'*60}{NC}\n")

    # Main chat loop
    while True:
        try:
            # Get user input
            user_input = input(f"{BLUE}You:{NC} ").strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print(f"\n{CYAN}👋 Goodbye!{NC}\n")
                break

            elif user_input.lower() == 'health':
                check_health()
                print()
                continue

            elif user_input.lower() == 'db':
                show_database()
                continue

            elif user_input.lower() == 'help':
                print_banner()
                continue

            # Send message to API
            send_message(user_input)

        except KeyboardInterrupt:
            print(f"\n\n{CYAN}👋 Goodbye!{NC}\n")
            break
        except EOFError:
            print(f"\n\n{CYAN}👋 Goodbye!{NC}\n")
            break

if __name__ == "__main__":
    main()