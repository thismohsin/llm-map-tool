#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}======================================${NC}"
echo -e "${BLUE}  Expense MCP Demo - Test Script${NC}"
echo -e "${BLUE}======================================${NC}\n"

# Check if service is healthy
echo -e "${YELLOW}1. Checking service health...${NC}"
curl -s http://localhost:8080/health | jq '.'
echo ""

# Test 1: Simple question about expenses
echo -e "${YELLOW}2. Test: 'What are my expenses?'${NC}"
curl -s -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are my expenses?",
    "conversation_id": "test-1"
  }' | jq '.'
echo -e "\n"

# Test 2: Ask about food expenses
echo -e "${YELLOW}3. Test: 'How much did I spend on food?'${NC}"
curl -s -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How much did I spend on food?",
    "conversation_id": "test-2"
  }' | jq '.'
echo -e "\n"

# Test 3: Ask about last week
echo -e "${YELLOW}4. Test: 'Show me expenses from last week'${NC}"
curl -s -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me expenses from last week",
    "conversation_id": "test-3"
  }' | jq '.'
echo -e "\n"

# Test 4: Direct database access (for verification)
echo -e "${YELLOW}5. Direct database check (all expenses):${NC}"
curl -s http://localhost:8080/expenses | jq '.'
echo -e "\n"

echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}  Tests completed!${NC}"
echo -e "${GREEN}======================================${NC}"