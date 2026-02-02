"""
API Request and Response Examples for TechGear Electronics Chatbot API

This document shows sample API requests and expected responses.
"""

# ============================================================================
# SAMPLE API REQUESTS AND RESPONSES
# ============================================================================

# Example 1: Products Query
print("""
================================================================================
EXAMPLE 1: PRODUCTS QUERY
================================================================================

REQUEST:
--------
POST http://localhost:8000/chat
Content-Type: application/json

{
  "query": "What is the price of SmartWatch Pro X?"
}

EXPECTED RESPONSE:
-----------------
Status Code: 200 OK
Content-Type: application/json

{
  "query": "What is the price of SmartWatch Pro X?",
  "response": "The price of SmartWatch Pro X is ₹15,999.",
  "category": "products",
  "confidence": 0.67,
  "timestamp": "2026-02-02T10:30:45.123456",
  "status": "success"
}

CURL COMMAND:
------------
curl -X POST http://localhost:8000/chat \\
  -H "Content-Type: application/json" \\
  -d '{"query": "What is the price of SmartWatch Pro X?"}'

PYTHON CODE:
-----------
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "What is the price of SmartWatch Pro X?"}
)
print(response.json())
""")

print("""
================================================================================
EXAMPLE 2: RETURNS QUERY
================================================================================

REQUEST:
--------
POST http://localhost:8000/chat
Content-Type: application/json

{
  "query": "What is your return policy?"
}

EXPECTED RESPONSE:
-----------------
Status Code: 200 OK
Content-Type: application/json

{
  "query": "What is your return policy?",
  "response": "Our return policy is 7-day no-questions-asked. Refund in 5-7 business days.",
  "category": "returns",
  "confidence": 0.33,
  "timestamp": "2026-02-02T10:31:12.456789",
  "status": "success"
}

CURL COMMAND:
------------
curl -X POST http://localhost:8000/chat \\
  -H "Content-Type: application/json" \\
  -d '{"query": "What is your return policy?"}'

PYTHON CODE:
-----------
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "What is your return policy?"}
)
print(response.json())
""")

print("""
================================================================================
EXAMPLE 3: GENERAL QUERY (CONTACT SUPPORT)
================================================================================

REQUEST:
--------
POST http://localhost:8000/chat
Content-Type: application/json

{
  "query": "How can I contact customer support?"
}

EXPECTED RESPONSE:
-----------------
Status Code: 200 OK
Content-Type: application/json

{
  "query": "How can I contact customer support?",
  "response": "You can contact customer support by emailing support@techgear.com. Our support hours are Mon-Sat, 9AM-6PM IST.",
  "category": "general",
  "confidence": 0.67,
  "timestamp": "2026-02-02T10:32:05.789012",
  "status": "success"
}

CURL COMMAND:
------------
curl -X POST http://localhost:8000/chat \\
  -H "Content-Type: application/json" \\
  -d '{"query": "How can I contact customer support?"}'

PYTHON CODE:
-----------
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "How can I contact customer support?"}
)
print(response.json())
""")

print("""
================================================================================
EXAMPLE 4: UNHANDLED QUERY (ESCALATION)
================================================================================

REQUEST:
--------
POST http://localhost:8000/chat
Content-Type: application/json

{
  "query": "Do you have any job openings?"
}

EXPECTED RESPONSE:
-----------------
Status Code: 200 OK
Content-Type: application/json

{
  "query": "Do you have any job openings?",
  "response": "Thank you for contacting TechGear Electronics. Your query has been forwarded to support@techgear.com. Our support team will get back to you within 24 hours during business hours (Mon-Sat, 9AM-6PM IST).",
  "category": "unhandled",
  "confidence": 0.0,
  "timestamp": "2026-02-02T10:33:20.345678",
  "status": "success"
}

CURL COMMAND:
------------
curl -X POST http://localhost:8000/chat \\
  -H "Content-Type: application/json" \\
  -d '{"query": "Do you have any job openings?"}'

PYTHON CODE:
-----------
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "Do you have any job openings?"}
)
print(response.json())
""")

print("""
================================================================================
EXAMPLE 5: PRODUCT FEATURES QUERY
================================================================================

REQUEST:
--------
POST http://localhost:8000/chat
Content-Type: application/json

{
  "query": "Tell me about the battery life of wireless earbuds"
}

EXPECTED RESPONSE:
-----------------
Status Code: 200 OK
Content-Type: application/json

{
  "query": "Tell me about the battery life of wireless earbuds",
  "response": "The Wireless Earbuds Elite have a 24-hour battery.",
  "category": "products",
  "confidence": 0.67,
  "timestamp": "2026-02-02T10:34:15.901234",
  "status": "success"
}

CURL COMMAND:
------------
curl -X POST http://localhost:8000/chat \\
  -H "Content-Type: application/json" \\
  -d '{"query": "Tell me about the battery life of wireless earbuds"}'

PYTHON CODE:
-----------
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "Tell me about the battery life of wireless earbuds"}
)
print(response.json())
""")

print("""
================================================================================
ERROR EXAMPLES
================================================================================

EXAMPLE 6: EMPTY QUERY (BAD REQUEST)
------------------------------------

REQUEST:
{
  "query": ""
}

RESPONSE:
Status Code: 400 Bad Request

{
  "error": "Bad Request",
  "detail": "Query cannot be empty",
  "timestamp": "2026-02-02T10:35:00.000000",
  "status": "error"
}

EXAMPLE 7: MISSING QUERY FIELD (VALIDATION ERROR)
-------------------------------------------------

REQUEST:
{
  "message": "Hello"
}

RESPONSE:
Status Code: 422 Unprocessable Entity

{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}

================================================================================
OTHER ENDPOINTS
================================================================================

1. ROOT ENDPOINT
---------------
GET http://localhost:8000/

RESPONSE:
{
  "message": "TechGear Electronics Customer Support Chatbot API",
  "version": "1.0.0",
  "status": "operational",
  "endpoints": {
    "chat": "/chat (POST)",
    "health": "/health (GET)",
    "docs": "/docs (GET)"
  },
  "powered_by": "LangGraph + Google Gemini 2.0 Flash Lite"
}

2. HEALTH CHECK
--------------
GET http://localhost:8000/health

RESPONSE:
{
  "status": "healthy",
  "timestamp": "2026-02-02T10:36:00.000000",
  "components": {
    "fastapi": "operational",
    "langgraph_workflow": "operational",
    "chromadb": "operational",
    "gemini_llm": "operational"
  }
}

3. API DOCUMENTATION
-------------------
Interactive API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

================================================================================
RUNNING THE SERVER
================================================================================

To start the FastAPI server:

python main.py

The server will start on http://localhost:8000

Output:
  ================================================================================
  🚀 TechGear Electronics Chatbot API Starting...
  ================================================================================
  📅 Date: 2026-02-02 10:30:00
  🌐 Docs: http://localhost:8000/docs
  📊 Health: http://localhost:8000/health
  💬 Chat: http://localhost:8000/chat (POST)
  ================================================================================

  INFO:     Started server process [12345]
  INFO:     Waiting for application startup.
  INFO:     Application startup complete.
  INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)

================================================================================
""")

print("="*80)
print("✅ Sample API requests and responses documented above")
print("="*80)
