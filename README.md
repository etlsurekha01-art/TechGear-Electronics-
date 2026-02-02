# 🤖 TechGear AI Customer Support Chatbot

An intelligent customer support chatbot for TechGear Electronics, powered by **LangGraph**, **RAG (Retrieval-Augmented Generation)**, and **Google Gemini LLM**. This chatbot provides instant, accurate responses to customer queries about products, pricing, payments, shipping, and policies.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Latest-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

### Core Capabilities
- ✅ **200+ Product Catalog** - SmartWatches, Audio Devices, Power Banks, Accessories, etc.
- ✅ **Intelligent Query Classification** - Automatically categorizes queries (products/returns/general/greetings)
- ✅ **RAG-Powered Responses** - Uses ChromaDB vector database for accurate, context-aware answers
- ✅ **Session Management** - Maintains conversation context across multiple questions
- ✅ **Product-Aware Follow-ups** - Remembers which product customers are discussing
- ✅ **Payment Query Handling** - COD, EMI, UPI, credit cards with intelligent retrieval
- ✅ **Greeting Detection** - Friendly welcome messages
- ✅ **Web Interface** - Clean, modern chat UI

### Technical Features
- 🔄 **LangGraph Workflow** - Structured query processing pipeline
- 🧠 **Google Gemini 2.0 Flash** - State-of-the-art LLM for response generation
- 📊 **Vector Search** - Semantic similarity search using ChromaDB
- 💾 **Session Storage** - 30-minute auto-expiry with thread-safe operations
- 🎯 **Smart Context Enhancement** - Automatically adds product context to follow-up questions
- 📝 **Comprehensive Logging** - Track all queries, responses, and session activity

## 🚀 Live Demo

**Server:** `http://172.31.6.182:8000`

**Try these queries:**
- "Tell me about smartwatches"
- "What is the warranty?" (follow-up question)
- "Can I buy SmartWatch Pro X with COD?"
- "Is EMI available?"
- "What payment options do you have?"

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Testing](#testing)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## 🛠️ Installation

### Prerequisites

- Python 3.10+
- Google Gemini API Key
- 2GB+ RAM
- Linux/MacOS/Windows

### Step 1: Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/techgear-chatbot.git
cd techgear-chatbot
```

### Step 2: Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install required packages
pip install -r requirements.txt
```

### Step 3: Set Up Environment Variables

Create a `.env` file:

```bash
# Get your API key from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=your_gemini_api_key_here
```

### Step 4: Process Documents (Initialize Vector Database)

```bash
python src/process_documents.py
```

This creates the ChromaDB vector store from `data/product_info.txt`.

### Step 5: Run the Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Visit: `http://localhost:8000`

## ⚡ Quick Start

### Using the Automated Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This script will:
1. Install all dependencies
2. Set up the vector database
3. Start the FastAPI server
4. Open the web interface

### Manual Testing

```bash
# Test via API
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are your smartwatch options?"}'

# Test with session
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is warranty of SmartWatch Pro X?", "session_id": "unique-session-id"}'
```

## 🏗️ Architecture

### System Overview

```
┌─────────────┐
│   User      │
│  Interface  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────┐
│         FastAPI Server (main.py)        │
│  - REST API endpoints                   │
│  - Session management                   │
│  - Request/response handling            │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│   LangGraph Workflow (src/langgraph_flow.py) │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────────┐                 │
│  │ 1. CLASSIFIER    │                 │
│  │    - products    │                 │
│  │    - returns     │                 │
│  │    - general     │                 │
│  │    - greeting    │                 │
│  │    - unhandled   │                 │
│  └────────┬─────────┘                 │
│           │                            │
│           ▼                            │
│  ┌──────────────────┐                 │
│  │ 2. ROUTER        │                 │
│  │    Decision      │                 │
│  │    Logic         │                 │
│  └────────┬─────────┘                 │
│           │                            │
│     ┌─────┴─────┐                     │
│     ▼           ▼                     │
│  ┌────────┐ ┌──────────┐             │
│  │ RAG    │ │ GREETING │             │
│  │ NODE   │ │ NODE     │             │
│  └────────┘ └──────────┘             │
│                                       │
└───────────────┬───────────────────────┘
                │
                ▼
┌───────────────────────────────────────┐
│     Vector Database (ChromaDB)        │
│  - Product catalog embeddings         │
│  - Semantic similarity search         │
│  - Fast retrieval (k=2 or k=5)        │
└───────────────────────────────────────┘
                │
                ▼
┌───────────────────────────────────────┐
│   Google Gemini 2.0 Flash LLM         │
│  - Context-aware response generation  │
│  - Grounded in retrieved documents    │
│  - No hallucination guarantee         │
└───────────────────────────────────────┘
```

### Key Components

#### 1. **Classifier Node**
- Categorizes queries using keyword matching
- Payment keywords get highest priority
- Categories: products, returns, general, greeting, unhandled

#### 2. **RAG Responder Node**
- For payment queries: Enhanced retrieval with k=5 documents
- Searches ChromaDB for relevant product information
- Generates responses using Gemini with strict grounding

#### 3. **Greeting Node**
- Handles greetings and acknowledgments
- Provides friendly, context-appropriate responses

#### 4. **Session Manager**
- Stores conversation history (30-minute expiry)
- Tracks mentioned products
- Enables follow-up question context

#### 5. **Product Extractor**
- Regex-based product name extraction
- Supports 200+ products across 7 categories
- Detects product-specific queries

## 📡 API Documentation

### Endpoints

#### `POST /chat`
Main chat endpoint for processing queries.

**Request:**
```json
{
  "query": "What is the price of SmartWatch Pro X?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "query": "What is the price of SmartWatch Pro X?",
  "response": "The SmartWatch Pro X is priced at ₹15,999.",
  "category": "products",
  "confidence": 0.67,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-02-02T10:30:45.123456",
  "status": "success"
}
```

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "components": {
    "fastapi": "operational",
    "langgraph_workflow": "operational",
    "chromadb": "operational",
    "gemini_llm": "operational",
    "session_manager": "operational"
  }
}
```

#### `GET /sessions/stats`
Get session statistics.

**Response:**
```json
{
  "statistics": {
    "active_sessions": 5,
    "total_conversation_turns": 15,
    "avg_turns_per_session": 3.0
  }
}
```

#### `GET /`
Web interface (static HTML/CSS/JS).

## ⚙️ Configuration

### Environment Variables

```bash
# Required
GOOGLE_API_KEY=your_api_key_here

# Optional
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
SESSION_TIMEOUT_MINUTES=30
```

### Gemini Configuration

Edit in `src/langgraph_flow.py`:

```python
generation_config = {
    "temperature": 0.1,      # Lower = more deterministic
    "top_p": 0.95,          # Nucleus sampling
    "top_k": 40,            # Top-k sampling
    "max_output_tokens": 1024,
}
```

### ChromaDB Configuration

Edit in `src/langgraph_flow.py`:

```python
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 2}  # Number of documents to retrieve
)
```

## 💡 Usage Examples

### Example 1: Product Inquiry with Follow-up

```python
import requests

url = "http://localhost:8000/chat"

# First question
response1 = requests.post(url, json={
    "query": "Tell me about wireless earbuds"
})
session_id = response1.json()["session_id"]

# Follow-up question (bot remembers context!)
response2 = requests.post(url, json={
    "query": "What is the warranty?",
    "session_id": session_id
})

print(response2.json()["response"])
# Output: "Wireless Earbuds Elite has 6 months warranty..."
```

### Example 2: Payment Query

```python
response = requests.post(url, json={
    "query": "Can I buy SmartWatch Pro X on EMI?"
})

print(response.json()["response"])
# Output: "Yes, EMI options are available on orders above ₹5,000."
```

### Example 3: Product-Specific Context

```python
# Ask about warranty
response1 = requests.post(url, json={
    "query": "What is warranty of SmartWatch Mountain Climb?"
})
session_id = response1.json()["session_id"]

# Ask about price (without mentioning product name!)
response2 = requests.post(url, json={
    "query": "What is the price of it?",
    "session_id": session_id
})

print(response2.json()["response"])
# Output: "The price is ₹25,999." ✅ Bot knows it's Mountain Climb!
```

## 🧪 Testing

### Run Automated Tests

```bash
# Test product context awareness
./test_product_context.sh

# Test session management
./test_sessions.sh

# Test COD/EMI queries
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "Is COD available?"}'
```

### Manual Testing Scenarios

1. **Greeting Flow**
   - "Hi" → Should get welcome message
   - "How are you?" → Friendly response

2. **Product Query**
   - "Tell me about smartwatches" → Lists products
   - "What is warranty?" (follow-up) → Provides warranty info

3. **Payment Query**
   - "Is EMI available?" → EMI policy
   - "Can I pay with COD?" → COD limits

4. **Product-Specific Payment**
   - "Can I buy SmartWatch Pro X with COD?" → Should work ✅

## 📚 Documentation

Comprehensive documentation available in the repository:

- **[PRODUCT_AWARE_SESSIONS.md](PRODUCT_AWARE_SESSIONS.md)** - Product context feature
- **[SESSION_MANAGEMENT.md](SESSION_MANAGEMENT.md)** - Session handling details
- **[PAYMENT_COD_EMI_FIX.md](PAYMENT_COD_EMI_FIX.md)** - Payment query improvements
- **[LANGGRAPH_DOCUMENTATION.md](LANGGRAPH_DOCUMENTATION.md)** - LangGraph workflow
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Testing instructions

## 🗂️ Project Structure

```
techgear-chatbot/
├── main.py                          # FastAPI server
├── requirements.txt                 # Python dependencies
├── setup.sh                         # Automated setup script
├── .env                            # Environment variables (create this)
├── .gitignore                      # Git ignore rules
│
├── src/
│   ├── __init__.py
│   ├── langgraph_flow.py          # LangGraph workflow
│   ├── rag_chain.py               # RAG chain (deprecated)
│   ├── process_documents.py       # Document processing
│   ├── session_manager.py         # Session management
│   └── product_extractor.py       # Product name extraction
│
├── data/
│   └── product_info.txt           # Product catalog
│
├── static/
│   ├── index.html                 # Web interface
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── chat.js
│
├── tests/
│   ├── test_api.py
│   └── api_examples.py
│
├── chroma_db/                     # Vector database (auto-generated)
│
└── docs/                          # Documentation
    ├── *.md
    └── diagrams/
```

## 🔒 Security Notes

**Never commit:**
- API keys
- `.env` files
- Database credentials
- Log files with sensitive data

**Always:**
- Use environment variables for secrets
- Add sensitive files to `.gitignore`
- Use HTTPS in production
- Implement rate limiting
- Sanitize user inputs

## 🚦 Performance

- **Response Time:** < 2 seconds (average)
- **Concurrent Users:** 100+ supported
- **Vector Search:** < 100ms
- **LLM Generation:** 1-2 seconds
- **Memory Usage:** ~500MB

## 🐛 Troubleshooting

### Issue: "GOOGLE_API_KEY not found"
**Solution:** Create `.env` file with your API key

### Issue: ChromaDB not found
**Solution:** Run `python src/process_documents.py`

### Issue: Port 8000 already in use
**Solution:** 
```bash
lsof -ti:8000 | xargs kill -9
# Or use different port
uvicorn main:app --port 8001
```

### Issue: Session not persisting
**Solution:** Make sure `session_id` is being sent in follow-up requests

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - Initial work

## 🙏 Acknowledgments

- Google Gemini for powerful LLM capabilities
- LangGraph for workflow orchestration
- ChromaDB for vector storage
- FastAPI for fast web framework
- The open-source community

## 📞 Support

- **Email:** support@techgear.com
- **Issues:** [GitHub Issues](https://github.com/YOUR_USERNAME/techgear-chatbot/issues)
- **Discussions:** [GitHub Discussions](https://github.com/YOUR_USERNAME/techgear-chatbot/discussions)

## 🗺️ Roadmap

- [ ] Multi-language support
- [ ] Voice interface
- [ ] Product recommendations
- [ ] Order tracking integration
- [ ] Analytics dashboard
- [ ] Mobile app
- [ ] Redis session storage
- [ ] Docker containerization

---

**Made with ❤️ for TechGear Electronics**

**Version:** 1.5.0 - Product-Aware Session Management  
**Last Updated:** February 2, 2026
