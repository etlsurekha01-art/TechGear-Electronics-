#!/bin/bash

# Test Product-Specific Follow-up Questions with Session Management
# This demonstrates: User asks about warranty, then asks about price
# Bot should understand both questions are about the same product

echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║  🧪 TESTING: Product-Specific Follow-up Questions                       ║"
echo "║                                                                          ║"
echo "║  Scenario: Customer asks about SmartWatch Mountain Climb                ║"
echo "║            1. What is warranty?                                         ║"
echo "║            2. What is the price?                                        ║"
echo "║                                                                          ║"
echo "║  Expected: Bot should understand BOTH questions are about               ║"
echo "║            SmartWatch Mountain Climb using session context              ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
echo ""

BASE_URL="http://localhost:8000"

# Test 1: Ask about warranty of SmartWatch Mountain Climb
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 1: What is warranty of SmartWatch Mountain Climb?"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE1=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is warranty of SmartWatch Mountain Climb?"}')

echo "$RESPONSE1" | python3 -m json.tool
echo ""

# Extract session ID
SESSION_ID=$(echo "$RESPONSE1" | python3 -c "import sys, json; print(json.load(sys.stdin)['session_id'])" 2>/dev/null)
echo "🔑 Session ID: $SESSION_ID"
echo ""

sleep 2

# Test 2: Ask about price (follow-up, same product)
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 2: What is the price of it? (Using session: $SESSION_ID)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE2=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"What is the price of it?\", \"session_id\": \"$SESSION_ID\"}")

echo "$RESPONSE2" | python3 -m json.tool
echo ""

sleep 2

# Test 3: Ask about features (another follow-up)
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 3: Tell me about its features (Using session: $SESSION_ID)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE3=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"Tell me about its features\", \"session_id\": \"$SESSION_ID\"}")

echo "$RESPONSE3" | python3 -m json.tool
echo ""

sleep 2

# Alternative Test: Ask warranty WITHOUT product name first
echo ""
echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║  🧪 ALTERNATIVE SCENARIO: No product name in first question             ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Test 4: General product inquiry
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 4: Tell me about SmartWatch Mountain Climb (New Session)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE4=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about SmartWatch Mountain Climb"}')

echo "$RESPONSE4" | python3 -m json.tool
echo ""

# Extract new session ID
SESSION_ID2=$(echo "$RESPONSE4" | python3 -c "import sys, json; print(json.load(sys.stdin)['session_id'])" 2>/dev/null)
echo "🔑 Session ID: $SESSION_ID2"
echo ""

sleep 2

# Test 5: Ask about warranty WITHOUT mentioning product name
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 5: What is warranty? (Using session: $SESSION_ID2)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE5=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"What is warranty?\", \"session_id\": \"$SESSION_ID2\"}")

echo "$RESPONSE5" | python3 -m json.tool
echo ""

sleep 2

# Test 6: Ask about price WITHOUT mentioning product name
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 TEST 6: What is the price? (Using session: $SESSION_ID2)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

RESPONSE6=$(curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"What is the price?\", \"session_id\": \"$SESSION_ID2\"}")

echo "$RESPONSE6" | python3 -m json.tool
echo ""

# Check session stats
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 SESSION STATISTICS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

curl -s "$BASE_URL/sessions/stats" | python3 -m json.tool

echo ""
echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║  ✅ TESTS COMPLETED                                                     ║"
echo "║                                                                          ║"
echo "║  Summary:                                                                ║"
echo "║  • Session 1: Warranty → Price → Features (with product name)           ║"
echo "║  • Session 2: General → Warranty → Price (without product name)         ║"
echo "║                                                                          ║"
echo "║  The bot should understand the product context in BOTH scenarios!       ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
