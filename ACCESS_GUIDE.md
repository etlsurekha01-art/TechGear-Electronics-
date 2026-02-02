# 🚀 TechGear Chatbot - Access Instructions

## ✅ Server is Running!

The TechGear Electronics Customer Support Chatbot is now live and accessible.

---

## 🌐 Access the Web Interface

### Local Access
```
http://localhost:8000
```

### Network Access (if on same network)
```
http://YOUR_IP_ADDRESS:8000
```

To find your IP address:
```bash
hostname -I | awk '{print $1}'
```

---

## 📍 Available Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | 🎨 **Web UI** - Interactive chatbot interface |
| `/chat` | POST | 💬 **Chat API** - Send queries, get responses |
| `/health` | GET | 📊 **Health Check** - System status |
| `/api` | GET | ℹ️ **API Info** - Endpoint documentation |
| `/docs` | GET | 📖 **Swagger UI** - Interactive API docs |
| `/redoc` | GET | 📚 **ReDoc** - Alternative API docs |

---

## 🎮 How to Use the Web UI

### 1. Open the Chatbot
Navigate to `http://localhost:8000` in your browser.

### 2. Start Chatting
You can either:
- **Click Quick Action Buttons** for common queries
- **Type your own question** in the text area at the bottom

### 3. Try These Sample Queries

**Product Information:**
- "What products do you offer?"
- "Tell me about SmartWatch Pro X"
- "What is the price of Wireless Earbuds Elite?"
- "Do you have power banks?"

**Returns & Policies:**
- "What is your return policy?"
- "Can I return a product after 5 days?"
- "How do refunds work?"

**Support & Contact:**
- "How can I contact support?"
- "What are your support hours?"
- "Where can I email for help?"

**Features & Details:**
- "What features does the SmartWatch have?"
- "Tell me about the warranty"
- "Are the earbuds water-resistant?"

---

## 💻 Using the API (Developers)

### Example: Send a Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the price of SmartWatch Pro X?"}'
```

### Python Example
```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "What is the price of SmartWatch Pro X?"}
)

data = response.json()
print(f"Response: {data['response']}")
print(f"Category: {data['category']}")
print(f"Confidence: {data['confidence']}")
```

### JavaScript Example
```javascript
fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query: 'What is the price of SmartWatch Pro X?'})
})
.then(res => res.json())
.then(data => console.log(data));
```

---

## 🔍 What the Chatbot Can Do

### ✅ Intelligent Features

1. **Category Classification**
   - Automatically identifies query type
   - Routes to appropriate handler
   - Shows category badges in UI

2. **RAG-Powered Responses**
   - Retrieves relevant product information
   - Uses ChromaDB vector database
   - Powered by Google Gemini 2.0 Flash Lite

3. **Confidence Scoring**
   - Shows AI confidence (0-100%)
   - Low confidence queries get escalated
   - Visual progress bar in UI

4. **Smart Escalation**
   - Complex queries forwarded to human support
   - Automatic detection of unclear requests
   - Contact information provided

---

## 📊 Understanding the Response

Each chatbot response includes:

```json
{
  "query": "Your original question",
  "response": "The AI-generated answer",
  "category": "products|returns|general|unhandled",
  "confidence": 0.67,
  "timestamp": "2026-02-02T09:18:35.601518",
  "status": "success"
}
```

**Categories:**
- 🔵 **products** - Product info, pricing, features
- 🟡 **returns** - Return policy, refunds, warranty
- 🟢 **general** - Support hours, contact info
- 🔴 **unhandled** - Escalated to human support

**Confidence Levels:**
- 🟢 High (0.7-1.0) - Clear, accurate response
- 🟡 Medium (0.4-0.7) - Reasonable confidence
- 🔴 Low (0.0-0.4) - Escalated to support

---

## 🛠️ Server Management

### Check Server Status
```bash
curl http://localhost:8000/health
```

### View Server Logs
```bash
tail -f server.log
```

### Restart Server
```bash
# Stop
pkill -f "uvicorn main:app"

# Start
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Run in Background
```bash
nohup uvicorn main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
```

---

## 🎨 UI Features

The web interface includes:

- ✨ **Modern Design** - Gradient purple theme
- 💬 **Message History** - Scrollable conversation view
- 🤖 **Typing Indicator** - Animated dots while processing
- 🏷️ **Category Badges** - Visual query classification
- 📊 **Confidence Meter** - Visual confidence display
- 🚀 **Quick Actions** - Pre-configured query buttons
- ⚡ **Real-time Status** - Connection indicator
- 📱 **Responsive** - Works on desktop and mobile
- ⌨️ **Smart Input** - Auto-resize, character counter
- ⏰ **Timestamps** - Message time tracking

---

## 📱 Mobile Access

The UI is fully responsive and works great on mobile devices:

1. **From your phone's browser**, navigate to:
   ```
   http://YOUR_SERVER_IP:8000
   ```

2. **Add to Home Screen** for app-like experience:
   - iOS: Tap Share → Add to Home Screen
   - Android: Tap Menu → Add to Home Screen

---

## 🔒 Security Notes

- ✅ CORS enabled for web access
- ✅ Input validation (1-1000 characters)
- ✅ Error handling for invalid queries
- ⚠️ For production: Use HTTPS and restrict CORS origins

---

## 📞 Need Help?

- 📖 **Full Documentation**: See `README.md`
- 🧪 **Testing Guide**: See `TESTING_GUIDE.md`
- 🐛 **Troubleshooting**: Check `server.log`
- 📧 **Support**: support@techgear.com

---

## 🎯 Quick Tips

1. **First query is slower** - Model initialization takes 2-5 seconds
2. **Use quick actions** - Pre-configured for common queries
3. **Check confidence scores** - Higher = more accurate
4. **Escalated queries** - Automatically forwarded to support
5. **Character limit** - Keep queries under 1000 characters

---

**Enjoy using the TechGear Electronics Chatbot! 🎉**

Server started: February 2, 2026  
Status: ✅ Running  
Port: 8000  
Version: 1.0.0
