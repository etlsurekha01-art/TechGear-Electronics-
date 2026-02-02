# 🚀 QUICK REFERENCE CARD

## 📍 ACCESS URLs (SAVE THIS!)

```
🌐 WEB UI:     http://172.31.6.182:8000
💬 CHAT API:   http://172.31.6.182:8000/chat
📊 HEALTH:     http://172.31.6.182:8000/health
📖 API DOCS:   http://172.31.6.182:8000/docs
```

## ⚡ QUICK COMMANDS

### Check Server Status
```bash
curl http://172.31.6.182:8000/health
```

### Send a Chat Query
```bash
curl -X POST http://172.31.6.182:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the price of SmartWatch Pro X?"}'
```

### View Server Logs
```bash
tail -f /home/labuser/Customer_support/server.log
```

### Restart Server
```bash
pkill -f "uvicorn main:app"
cd /home/labuser/Customer_support
nohup uvicorn main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
```

## 📦 DATABASE INFO

- **Total Products:** 200+
- **Document Chunks:** 74
- **Categories:** 6 (Wearables, Audio, Power, Mobile, Computer, Storage)
- **Location:** `/home/labuser/Customer_support/chroma_db/`

## 🎯 SAMPLE QUERIES

**Products:**
- "What is the price of SmartWatch Pro X?"
- "Tell me about Gaming Headset RGB Pro"
- "Do you have wireless earbuds?"

**Returns:**
- "What is your return policy?"
- "Can I return after 5 days?"

**Support:**
- "How can I contact support?"
- "What are your store locations?"

## 🛠️ PROJECT STRUCTURE

```
/home/labuser/Customer_support/
├── main.py                 # FastAPI server
├── src/
│   ├── process_documents.py
│   ├── rag_chain.py
│   └── langgraph_flow.py
├── data/product_info.txt   # 200+ products
├── chroma_db/              # Vector database
├── static/                 # Web UI files
└── docs/                   # Documentation
```

## 📞 SUPPORT

- **Email:** support@techgear.com
- **Phone:** 1800-832-4432
- **Hours:** Mon-Sat, 9AM-6PM IST

## ✅ STATUS

- ✅ Server: RUNNING on port 8000
- ✅ Database: 74 chunks indexed
- ✅ API: All endpoints operational
- ✅ UI: Live and accessible
- ✅ Tests: All passing

## 🎊 YOU'RE ALL SET!

Open your browser and go to:
**http://172.31.6.182:8000**

Happy Chatting! 🎉
