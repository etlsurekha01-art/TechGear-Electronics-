# Session Management & Conversation Context

## Overview
The TechGear Electronics chatbot now supports **conversation sessions** with **context-aware responses** for follow-up questions. Users can have natural multi-turn conversations without repeating context.

## Feature Description

### What is Session Management?
Session management allows the chatbot to remember conversation history across multiple queries, enabling it to understand and respond to follow-up questions intelligently.

### Before (No Sessions)
```
User: "Tell me about smartwatches"
Bot: "We have 25 smartwatches ranging from ₹1,999 to ₹49,999..."

User: "What is the price?"
Bot: "I don't have that information" ❌
```

### After (With Sessions)
```
User: "Tell me about smartwatches"
Bot: "We have 25 smartwatches ranging from ₹1,999 to ₹49,999..."
Session ID: 7d9da90c-e2cc-4038-ad53-63a0eb718ace

User: "What is the price?"  (same session)
Bot: "Smartwatch prices: Pro X ₹15,999, Elite 2.0 ₹22,999..." ✅
```

## Technical Implementation

### Components Created

#### 1. Session Manager (`src/session_manager.py`)
- **SessionManager**: Manages multiple conversation sessions
- **Session**: Stores conversation history for a single user
- **ConversationTurn**: Represents one Q&A exchange

**Features:**
- Automatic session creation with UUID
- 30-minute session timeout (configurable)
- Thread-safe operations
- Automatic cleanup of expired sessions
- Session statistics tracking

#### 2. Updated API (`main.py`)
- Added `session_id` to `ChatRequest` model (optional)
- Added `session_id` to `ChatResponse` model (auto-generated)
- Enhanced `/chat` endpoint with session handling
- New `/sessions/stats` endpoint for statistics
- Updated `/health` endpoint with session stats

#### 3. Frontend Updates (`static/js/chat.js`)
- Stores `session_id` after first message
- Automatically includes `session_id` in follow-up requests
- Maintains conversation continuity

### How It Works

1. **First Message**: User sends a query without session_id
   - Server creates new session with unique ID
   - Processes query normally
   - Returns response + session_id

2. **Follow-up Message**: User sends query with session_id
   - Server retrieves existing session
   - Checks conversation history
   - Detects if question is a follow-up (contains: "it", "this", "the price", etc.)
   - Enhances query with context from previous question
   - Processes enhanced query
   - Stores conversation turn in history

3. **Session Expiry**: After 30 minutes of inactivity
   - Session automatically expires and is cleaned up
   - Next query creates a new session

## Follow-Up Question Detection

The system detects follow-up questions using these indicators:
- "it" / "this" / "that"
- "the price" / "how much"
- "tell me more" / "more details"
- "what about" / "which one"
- "and" / "also"

When detected, the chatbot references the previous question to provide context-aware responses.

## API Usage

### New Session (First Query)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me about smartwatches"
  }'
```

**Response:**
```json
{
  "query": "Tell me about smartwatches",
  "response": "We offer 25 smartwatches...",
  "category": "products",
  "confidence": 0.67,
  "session_id": "7d9da90c-e2cc-4038-ad53-63a0eb718ace",
  "timestamp": "2026-02-02T10:24:15.123456",
  "status": "success"
}
```

### Follow-up Query (Same Session)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the price?",
    "session_id": "7d9da90c-e2cc-4038-ad53-63a0eb718ace"
  }'
```

**Response:**
```json
{
  "query": "What is the price?",
  "response": "Smartwatch prices: Pro X ₹15,999, Elite 2.0 ₹22,999...",
  "category": "products",
  "confidence": 0.67,
  "session_id": "7d9da90c-e2cc-4038-ad53-63a0eb718ace",
  "timestamp": "2026-02-02T10:24:25.654321",
  "status": "success"
}
```

### Get Session Statistics
```bash
curl http://localhost:8000/sessions/stats
```

**Response:**
```json
{
  "statistics": {
    "active_sessions": 1,
    "total_conversation_turns": 3,
    "avg_turns_per_session": 3.0
  },
  "timestamp": "2026-02-02T10:24:30.259868"
}
```

## Test Results

### Conversation Flow Test
```
📱 Test 1: "Tell me about smartwatches"
✅ Session ID: 7d9da90c-e2cc-4038-ad53-63a0eb718ace
   Category: products
   Response: Lists all 25 smartwatches with features

📱 Test 2: "What is the price?" (same session)
🔗 Follow-up detected! Referencing previous question about smartwatches
✅ Category: products
   Response: Lists smartwatch prices (₹15,999, ₹22,999, etc.)

📱 Test 3: "Tell me more about it" (same session)
🔗 Follow-up detected! Referencing smartwatch inquiry
✅ Category: products
   Response: Provides additional smartwatch details

📊 Session Stats:
   - Active sessions: 1
   - Total conversation turns: 3
   - Average turns per session: 3.0
```

## Benefits

1. **Natural Conversations**: Users can ask follow-up questions naturally without repeating context
2. **Better UX**: No need to specify "smartwatch" in every question
3. **Contextual Understanding**: Bot remembers what was discussed
4. **Efficient**: Reduces query length and improves response accuracy
5. **Scalable**: Handles multiple concurrent users with separate sessions

## Use Cases

### Product Inquiries
```
User: "Tell me about power banks"
Bot: "We have 10 power banks from ₹999 to ₹7,999..."

User: "Which one is best for laptops?"
Bot: "Power Bank Pro 30000mAh (₹3,999) and Power Bank Laptop 50000mAh (₹7,999)..."

User: "What about warranty?"
Bot: "Power banks come with 1-2 year warranty..."
```

### Payment Questions
```
User: "Is COD available?"
Bot: "Yes, Cash on Delivery is available for orders under ₹50,000"

User: "What about EMI?"
Bot: "EMI options are available on orders above ₹5,000"

User: "How many installments?"
Bot: [Provides EMI details based on payment context]
```

### Support Inquiries
```
User: "How can I contact support?"
Bot: "Email: support@techgear.com, Phone: 1800-TECHGEAR..."

User: "What are your hours?"
Bot: "Monday to Saturday, 9:00 AM - 6:00 PM IST"

User: "Do you have WhatsApp?"
Bot: "Yes, WhatsApp: +91-98765-43210"
```

## Configuration

### Session Timeout
Default: 30 minutes of inactivity

To change in `src/session_manager.py`:
```python
session_manager = SessionManager(session_timeout_minutes=60)  # 1 hour
```

### Max Context Turns
Default: 3 previous turns

To change in `main.py`:
```python
last_turn = session.conversation_history[-5:]  # Use last 5 turns
```

## Session Storage

**Current Implementation**: In-memory storage
- ✅ Fast and efficient
- ✅ No database required
- ⚠️ Sessions lost on server restart

**Future Enhancement**: Database storage
- Persist sessions across restarts
- Support distributed deployments
- Enable session analytics

## Monitoring

### Health Check (includes session stats)
```bash
curl http://localhost:8000/health
```

### Session Statistics
```bash
curl http://localhost:8000/sessions/stats
```

## Files Modified/Created

### Created
- `src/session_manager.py` - Session management system
- `test_sessions.sh` - Session testing script
- `SESSION_MANAGEMENT.md` - This documentation

### Modified
- `main.py` - Added session handling to chat endpoint
- `static/js/chat.js` - Added session_id storage and transmission

## Version History

- **v1.4.0** (February 2, 2026) - Added session management & conversation context
- **v1.3.0** (February 2, 2026) - Added payment & location query support
- **v1.2.0** (February 2, 2026) - Added irrelevant question handling
- **v1.1.0** (February 2, 2026) - Added greeting functionality
- **v1.0.0** (February 1, 2026) - Initial release

## Related Documentation

- `README.md` - Main project documentation
- `PAYMENT_COD_EMI_FIX.md` - Payment query fixes
- `GREETING_FEATURE.md` - Greeting handling
- `TESTING_GUIDE.md` - Complete testing guide
