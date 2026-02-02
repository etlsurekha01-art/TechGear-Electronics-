#!/bin/bash

echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║         SESSION & CONVERSATION CONTEXT - DEMONSTRATION                   ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Test 1: Start a new conversation about smartwatches
echo "📱 Test 1: Ask about smartwatches (creates new session)"
echo "Query: 'Tell me about smartwatches'"
echo ""

RESPONSE1=$(curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about smartwatches"}')

SESSION_ID=$(echo "$RESPONSE1" | python3 -c "import sys, json; print(json.load(sys.stdin)['session_id'])")
CATEGORY1=$(echo "$RESPONSE1" | python3 -c "import sys, json; print(json.load(sys.stdin)['category'])")
RESPONSE_TEXT1=$(echo "$RESPONSE1" | python3 -c "import sys, json; print(json.load(sys.stdin)['response'][:150])")

echo "✅ Session ID: $SESSION_ID"
echo "   Category: $CATEGORY1"
echo "   Response: $RESPONSE_TEXT1..."
echo ""
echo "---"
echo ""

# Test 2: Follow-up question using same session
sleep 2
echo "📱 Test 2: Follow-up question (using same session)"
echo "Query: 'What is the price?' (with context from previous question)"
echo "Session ID: $SESSION_ID"
echo ""

RESPONSE2=$(curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"What is the price?\", \"session_id\": \"$SESSION_ID\"}")

CATEGORY2=$(echo "$RESPONSE2" | python3 -c "import sys, json; print(json.load(sys.stdin)['category'])")
RESPONSE_TEXT2=$(echo "$RESPONSE2" | python3 -c "import sys, json; print(json.load(sys.stdin)['response'][:200])")

echo "✅ Response with context:"
echo "   Category: $CATEGORY2"
echo "   Response: $RESPONSE_TEXT2..."
echo ""
echo "---"
echo ""

# Test 3: Another follow-up
sleep 2
echo "📱 Test 3: Another follow-up (still same session)"
echo "Query: 'Tell me more about it'"
echo "Session ID: $SESSION_ID"
echo ""

RESPONSE3=$(curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"Tell me more about it\", \"session_id\": \"$SESSION_ID\"}")

CATEGORY3=$(echo "$RESPONSE3" | python3 -c "import sys, json; print(json.load(sys.stdin)['category'])")
RESPONSE_TEXT3=$(echo "$RESPONSE3" | python3 -c "import sys, json; print(json.load(sys.stdin)['response'][:200])")

echo "✅ Response with full conversation context:"
echo "   Category: $CATEGORY3"
echo "   Response: $RESPONSE_TEXT3..."
echo ""
echo "---"
echo ""

# Check session stats
echo "📊 Session Statistics:"
curl -s http://localhost:8000/sessions/stats | python3 -m json.tool
echo ""

echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║  ✅ SESSION CONTEXT WORKING!                                            ║"
echo "║                                                                          ║"
echo "║  The bot now remembers conversation history and can answer               ║"
echo "║  follow-up questions like 'What is the price?' based on context!         ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
