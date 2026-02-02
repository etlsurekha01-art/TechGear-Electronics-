# 🚀 QUICK START GUIDE

## Get Started in 3 Minutes!

### Method 1: Automated Setup (Recommended)

```bash
# 1. Run the setup script
./setup.sh

# 2. Edit .env file with your API key (if not done)
nano .env

# 3. Start the server
uvicorn main:app --reload
```

That's it! Visit http://localhost:8000/docs

---

### Method 2: Manual Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp .env.example .env
nano .env  # Add your API key

# 3. Create vector store
python src/process_documents.py

# 4. Start server
uvicorn main:app --reload
```

---

## 🎯 First API Call

Once the server is running:

### Option A: Use Swagger UI (Easiest)
1. Open http://localhost:8000/docs
2. Click on `POST /chat`
3. Click "Try it out"
4. Enter query: `"What is the price of SmartWatch Pro X?"`
5. Click "Execute"

### Option B: Use cURL
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the price of SmartWatch Pro X?"}'
```

### Option C: Use Python
```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "What is the price of SmartWatch Pro X?"}
)

print(response.json())
```

---

## ✅ Verification Checklist

Run these commands to verify everything works:

```bash
# 1. Check health
curl http://localhost:8000/health

# 2. Run test suite
python tests/test_api.py

# 3. Try interactive mode
python src/interactive_rag.py
```

---

## 📞 Need Help?

- **Documentation**: See `README.md`
- **API Reference**: http://localhost:8000/docs (when server is running)
- **Troubleshooting**: Check README.md "Troubleshooting" section

---

## 🎉 You're All Set!

Your TechGear Electronics Customer Support Chatbot is ready to answer queries about:
- ✅ Product information and pricing
- ✅ Return and refund policies
- ✅ Support hours and contact
- ✅ Product features and specifications
