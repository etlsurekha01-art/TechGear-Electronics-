# 🧪 TechGear Chatbot - Complete Testing Guide

## 📋 Quick Start Testing

### 1. Start the Server

```bash
cd /home/labuser/Customer_support
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
🚀 TechGear Electronics Chatbot API Starting...
📅 Date: 2026-02-02
🌐 Docs: http://localhost:8000/docs
📊 Health: http://localhost:8000/health
💬 Chat: http://localhost:8000/chat (POST)
INFO: Uvicorn running on http://0.0.0.0:8000
```

### 2. Access the Web UI

Open your browser and navigate to:
```
http://localhost:8000
```

You should see the **TechGear Electronics Customer Support Chatbot** interface with:
- 🎨 Modern gradient design (purple theme)
- 💬 Chat interface with message history
- 🚀 Quick action buttons
- 📊 Real-time connection status
- 🤖 AI-powered responses

---

## 🌐 Web UI Testing

### Interface Features to Test

#### 1. **Quick Action Buttons**
Click on these pre-configured queries:
- 📱 **View Products** - "What products do you offer?"
- 🔄 **Return Policy** - "What is your return policy?"
- 📞 **Contact Support** - "How can I contact support?"
- ⌚ **SmartWatch Info** - "Tell me about the SmartWatch Pro X"

#### 2. **Manual Query Input**
Try typing these queries in the text area:

**Products Category:**
```
What is the price of Wireless Earbuds Elite?
Tell me about Power Bank Ultra
Do you have smartwatches?
```

**Returns Category:**
```
What is your return policy?
Can I return a product after 5 days?
How do I initiate a return?
```

**General Category:**
```
What are your support hours?
How can I contact customer support?
Where can I email for help?
```

**Unhandled/Escalation:**
```
I want to file a complaint
Can you give me a refund immediately?
Random nonsense query xyz123
```

#### 3. **UI Features to Verify**

- ✅ **Typing Indicator**: Watch for animated dots when bot is processing
- ✅ **Message Badges**: Each response shows category (Products, Returns, General, Escalated)
- ✅ **Confidence Score**: Visual progress bar showing AI confidence (0-100%)
- ✅ **Timestamps**: "Just now" or time-based timestamps
- ✅ **Auto-scroll**: Chat automatically scrolls to newest messages
- ✅ **Character Counter**: Shows "0/1000" as you type
- ✅ **Status Indicator**: Green dot = Connected, Red = Offline
- ✅ **Responsive Design**: Resize browser to test mobile view

---

## 🔧 API Testing (Command Line)

### Health Check
```bash
curl http://localhost:8000/health | python3 -m json.tool
```

**Expected Response:**
```json
{
    "status": "healthy",
    "timestamp": "2026-02-02T...",
    "components": {
        "fastapi": "operational",
        "langgraph_workflow": "operational",
        "chromadb": "operational",
        "gemini_llm": "operational"
    }
}
```

### Chat Endpoint Tests

#### Test 1: Product Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the price of SmartWatch Pro X?"}' \
  | python3 -m json.tool
```

**Expected:**
- Category: `products`
- Confidence: ~0.67
- Response includes: "₹15,999"

#### Test 2: Returns Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is your return policy?"}' \
  | python3 -m json.tool
```

**Expected:**
- Category: `returns`
- Confidence: ~0.50
- Response includes: "7-day", "no questions asked"

#### Test 3: General Support Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "How can I contact support?"}' \
  | python3 -m json.tool
```

**Expected:**
- Category: `general`
- Confidence: ~0.67
- Response includes: "support@techgear.com", "Monday to Saturday"

#### Test 4: Escalation Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "I want to file a complaint about a defective product"}' \
  | python3 -m json.tool
```

**Expected:**
- Category: `unhandled`
- Confidence: < 0.30
- Response: "Your query has been forwarded to support@techgear.com"

---

## 🧪 Automated Test Script

Run the complete test suite:

```bash
python3 tests/test_api.py
```

This will test:
1. Health endpoint connectivity
2. Product information queries
3. Return policy queries
4. General support queries
5. Unhandled query escalation
6. Product feature queries

---

## 📊 Interactive API Documentation

FastAPI provides auto-generated documentation:

### Swagger UI
```
http://localhost:8000/docs
```

Features:
- 📖 Interactive API reference
- 🧪 "Try it out" functionality for each endpoint
- 📝 Request/response schemas
- 🔍 Model definitions

### ReDoc
```
http://localhost:8000/redoc
```

Features:
- 📚 Clean documentation layout
- 🔗 Downloadable OpenAPI spec
- 📋 Detailed schema descriptions

---

## 🐛 Troubleshooting

### Issue: Server won't start (Port in use)

**Solution:**
```bash
# Kill any process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn main:app --reload --port 8001
```

### Issue: "Connection Offline" in UI

**Check:**
1. Server is running: `curl http://localhost:8000/health`
2. CORS is enabled (already configured in main.py)
3. Check server logs: `tail -f server.log`

### Issue: Queries returning errors

**Debug:**
```bash
# Check ChromaDB is initialized
ls -la chroma_db/

# Test RAG components directly
python3 src/rag_chain.py

# Check API key in .env
cat .env | grep GEMINI_API_KEY
```

### Issue: Slow responses

**Reasons:**
- First query initializes the model (slower)
- Gemini API latency (1-3 seconds typical)
- Network issues

**Monitor:**
```bash
# Watch server logs in real-time
tail -f server.log
```

---

## 📈 Performance Benchmarks

**Expected Response Times:**
- Health check: < 10ms
- First chat query: 2-5 seconds (model initialization)
- Subsequent queries: 1-3 seconds
- UI load time: < 500ms

**Confidence Scores:**
- Products queries: 0.6 - 0.8
- Returns queries: 0.5 - 0.7
- General queries: 0.6 - 0.8
- Unhandled queries: 0.0 - 0.3 (triggers escalation)

---

## 🔒 Security Testing

### Test API Validation

**Test empty query:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": ""}'
```
**Expected:** 422 Validation Error

**Test oversized query (>1000 chars):**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "'$(python3 -c 'print("x"*1001)')'"}'
```
**Expected:** 422 Validation Error

---

## 📱 Browser Compatibility

Tested and working on:
- ✅ Chrome/Chromium (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Edge (latest)
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

---

## 🎯 Test Checklist

### Before Deployment
- [ ] Server starts without errors
- [ ] Health endpoint returns "healthy"
- [ ] All 6 test queries pass
- [ ] UI loads correctly
- [ ] Quick action buttons work
- [ ] Manual queries work
- [ ] Category badges display correctly
- [ ] Confidence scores show
- [ ] Typing indicator appears
- [ ] Messages auto-scroll
- [ ] API documentation accessible
- [ ] Error handling works (empty queries, etc.)
- [ ] Mobile responsive design works
- [ ] CORS headers present

### Production Readiness
- [ ] Environment variables set
- [ ] ChromaDB initialized with documents
- [ ] Gemini API key valid
- [ ] Proper logging configured
- [ ] Rate limiting implemented (if needed)
- [ ] HTTPS enabled (for production)
- [ ] Domain configured (for production)

---

## 📞 Support

If you encounter issues not covered here:
1. Check server logs: `tail -100 server.log`
2. Verify environment: `python3 --version`, `pip list | grep -E 'fastapi|langchain|chromadb'`
3. Review setup: `cat README.md`
4. Contact: support@techgear.com

---

**Last Updated:** February 2, 2026  
**Version:** 1.0.0  
**Powered by:** Google Gemini 2.0 Flash Lite + LangGraph + FastAPI
