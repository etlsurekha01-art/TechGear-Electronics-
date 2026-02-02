# Product-Aware Session Management

## Overview

This feature enables the chatbot to understand and maintain context about specific products across multiple conversation turns. When a customer asks about a product and then follows up with questions like "What is the warranty?" or "What is the price?", the bot automatically understands which product the customer is referring to.

## 🎯 Problem Solved

**Before (Without Product Context):**
```
User: "What is warranty of SmartWatch Mountain Climb?"
Bot:  "The SmartWatch Mountain Climb has a 2-year warranty."

User: "What is the price?"
Bot:  "I don't have that information." ❌
```

**After (With Product-Aware Sessions):**
```
User: "What is warranty of SmartWatch Mountain Climb?"
Bot:  "The SmartWatch Mountain Climb has a 2-year warranty."

User: "What is the price?"
Bot:  "The price is ₹25,999." ✅
```

## 🏗️ Technical Implementation

### 1. Product Name Extraction (`src/product_extractor.py`)

The system uses sophisticated pattern matching to extract product names from:
- User queries
- Bot responses

**Key Functions:**

```python
extract_product_name(text: str) -> Optional[str]
```
Extracts product names using regex patterns for all product categories:
- SmartWatches (Pro X, Elite 2.0, Mountain Climb, etc.)
- Fitness Bands
- Earbuds & Headphones
- Power Banks & Chargers
- Phone Accessories
- Computer Accessories
- Storage & Networking devices

```python
is_product_specific_query(query: str) -> bool
```
Detects if a query is asking about product attributes (price, warranty, features) without mentioning the product name.

**Examples:**
- "What is the warranty?" → True (product-specific, no product name)
- "What is warranty of SmartWatch Pro X?" → False (product name mentioned)
- "How much?" → True
- "Tell me more" → False

### 2. Enhanced Session Storage

**Updated `ConversationTurn` dataclass:**
```python
@dataclass
class ConversationTurn:
    timestamp: datetime
    user_query: str
    bot_response: str
    category: str
    confidence: float
    mentioned_product: Optional[str] = None  # NEW: Product mentioned in this turn
```

**Updated `Session` dataclass:**
```python
@dataclass
class Session:
    session_id: str
    created_at: datetime
    last_activity: datetime
    conversation_history: List[ConversationTurn]
    current_product: Optional[str] = None  # NEW: Currently discussed product
```

**New Session Methods:**
- `get_current_product()` - Returns the product currently being discussed
- `get_last_mentioned_product()` - Searches conversation history for most recent product mention

### 3. Smart Query Enhancement (main.py)

The chat endpoint now performs intelligent query enhancement:

**Step 1: Extract product from current query**
```python
current_product = extract_product_name(request.query)
```

**Step 2: Detect product-specific questions without product name**
```python
if is_product_specific_query(request.query) and not current_product:
    product_in_context = session.get_current_product()
    if product_in_context:
        enhanced_query = f"Regarding {product_in_context}: {request.query}"
```

**Step 3: Process enhanced query through LangGraph**
The enhanced query includes product context, ensuring accurate RAG retrieval.

**Step 4: Store product in session**
```python
mentioned_product = current_product or extract_product_from_response(chatbot_response)
session_manager.add_conversation_turn(
    session_id=session_id,
    user_query=request.query,
    bot_response=chatbot_response,
    category=category,
    confidence=confidence,
    mentioned_product=mentioned_product  # Stored for future reference
)
```

## 📊 Test Results

### Scenario 1: Product Name in First Question

```bash
Test 1: "What is warranty of SmartWatch Mountain Climb?"
Response: "The SmartWatch Mountain Climb has a 2-year warranty."
Product extracted: ✅ SmartWatch Mountain Climb
Session ID: ff99bed5-5349-4868-bd57-46d2f652ee08

Test 2: "What is the price of it?" (same session)
Enhanced query: "Regarding SmartWatch Mountain Climb: What is the price of it?"
Response: "The price of the SmartWatch Mountain Climb is ₹25,999." ✅

Test 3: "Tell me about its features" (same session)
Enhanced query: "Regarding SmartWatch Mountain Climb: Tell me about its features"
Response: (Features of SmartWatch Mountain Climb) ✅
```

### Scenario 2: General Query First, Then Specific Questions

```bash
Test 4: "Tell me about SmartWatch Mountain Climb"
Response: "The SmartWatch Mountain Climb costs ₹25,999..."
Product extracted: ✅ SmartWatch Mountain Climb
Session ID: 7bca69fe-9f2d-4102-bb40-e04f2d200f1f

Test 5: "What is warranty?" (same session, no product name)
Enhanced query: "Regarding SmartWatch Mountain Climb: What is warranty?"
Response: "The SmartWatch Mountain Climb has a 2-year warranty." ✅

Test 6: "What is the price?" (same session, no product name)
Enhanced query: "Regarding SmartWatch Mountain Climb: What is the price?"
Response: "The price is ₹25,999." ✅
```

## 🎯 Use Cases

### 1. **Warranty Inquiries**
```
Customer: "What is warranty of SmartWatch Pro X?"
Bot: "1 year standard, 2 years extended (₹1,999)"

Customer: "What is the price?"
Bot: "₹15,999" ✅ (Understands it's about SmartWatch Pro X)
```

### 2. **Price Comparisons**
```
Customer: "Tell me about wireless earbuds"
Bot: "We have 10 wireless earbuds from ₹1,999 to ₹14,999..."

Customer: "What about the warranty?"
Bot: "Warranties range from 3 months to 2 years..." ✅

Customer: "Show me the cheapest one"
Bot: "Wireless Earbuds Budget at ₹1,999..." ✅
```

### 3. **Feature Exploration**
```
Customer: "SmartWatch Gaming Edition features?"
Bot: "Low latency display, gaming controls, RGB lighting..."

Customer: "Battery life?"
Bot: "SmartWatch Gaming Edition has 5-day battery" ✅

Customer: "Price?"
Bot: "₹16,999" ✅
```

## 🔧 Configuration

### Product Pattern Matching
Product patterns are defined in `src/product_extractor.py`:

```python
PRODUCT_PATTERNS = [
    r"SmartWatch\s+(?:Pro\s+X|Elite\s+2\.0|...)",
    r"Fitness\s+(?:Band\s+(?:Active|Pro\s+Max|...)",
    # Add more patterns as needed
]
```

### Product-Specific Query Detection
Keywords for detecting product-specific questions:

```python
product_specific_patterns = [
    r'\b(?:what|tell|show)\s+(?:is|me)?\s*(?:the)?\s*(?:price|warranty|features)\b',
    r'\b(?:how much|cost)\b',
    r'\b(?:battery|display|color)\b',
    # Expandable list
]
```

## 📝 Files Created/Modified

### New Files:
1. **`src/product_extractor.py`** (200+ lines)
   - Product name extraction using regex patterns
   - Product-specific query detection
   - Support for 200+ products across 6 categories

2. **`test_product_context.sh`** (150+ lines)
   - Comprehensive testing script
   - Tests both scenarios (with/without product name)
   - 6 test cases with session tracking

### Modified Files:
1. **`src/session_manager.py`**
   - Added `mentioned_product` field to `ConversationTurn`
   - Added `current_product` field to `Session`
   - New methods: `get_current_product()`, `get_last_mentioned_product()`

2. **`main.py`**
   - Import `product_extractor` functions
   - Enhanced query processing with product context
   - Product extraction from queries and responses
   - Smart query enhancement for follow-up questions

## 🚀 How It Works: Step-by-Step

1. **User asks about specific product:**
   ```
   "What is warranty of SmartWatch Mountain Climb?"
   ```

2. **System extracts product name:**
   ```python
   current_product = "SmartWatch Mountain Climb"
   ```

3. **Query processed, response generated:**
   ```
   "The SmartWatch Mountain Climb has a 2-year warranty."
   ```

4. **Product stored in session:**
   ```python
   session.current_product = "SmartWatch Mountain Climb"
   session.conversation_history.append(turn)
   ```

5. **User asks follow-up without product name:**
   ```
   "What is the price?"
   ```

6. **System detects product-specific query:**
   ```python
   is_product_specific_query("What is the price?") → True
   ```

7. **System retrieves product from session:**
   ```python
   product_in_context = "SmartWatch Mountain Climb"
   ```

8. **Query enhanced with context:**
   ```python
   enhanced_query = "Regarding SmartWatch Mountain Climb: What is the price?"
   ```

9. **Enhanced query processed:**
   ```
   Response: "The price is ₹25,999."
   ```

## 🎯 Supported Product Categories

The system recognizes 200+ products across:
1. **SmartWatches & Wearables** (25 products)
2. **Audio Devices** (40 products)
3. **Power & Charging** (30 products)
4. **Mobile & Tablet Accessories** (35 products)
5. **Computer Accessories** (40 products)
6. **Storage & Memory** (20 products)
7. **Networking & Connectivity** (10 products)

## 📊 Session Statistics

Track product-aware conversations:
```bash
curl http://localhost:8000/sessions/stats
```

Response:
```json
{
    "statistics": {
        "active_sessions": 2,
        "total_conversation_turns": 6,
        "avg_turns_per_session": 3.0
    },
    "timestamp": "2026-02-02T10:38:34.047424"
}
```

## 🔍 Logging & Debugging

Server logs show product extraction in action:

```
📨 Session ff99bed5... - Query: What is warranty of SmartWatch Mountain Climb?
✅ Response generated: The SmartWatch Mountain Climb has a 2-year warranty.
   Product mentioned: SmartWatch Mountain Climb ✅

🎯 Product-specific follow-up detected! ✅
   Product in context: SmartWatch Mountain Climb
   Enhanced query: Regarding SmartWatch Mountain Climb: What is the price?
📨 Session ff99bed5... - Query: What is the price?
✅ Response generated: The price is ₹25,999.
```

## 🌟 Key Features

- ✅ **Automatic Product Extraction** - Recognizes 200+ products from queries/responses
- ✅ **Context Preservation** - Maintains product context across conversation
- ✅ **Smart Query Enhancement** - Adds product context to ambiguous questions
- ✅ **Session-Based** - Each user gets isolated conversation context
- ✅ **Pattern-Based Detection** - Robust regex patterns for product names
- ✅ **Fallback Mechanisms** - Multiple strategies for product extraction
- ✅ **30-Minute Sessions** - Automatic session expiry and cleanup
- ✅ **Thread-Safe** - Handles concurrent user sessions safely

## 🧪 Testing

Run comprehensive product context tests:

```bash
cd /home/labuser/Customer_support
./test_product_context.sh
```

This tests:
1. Warranty → Price → Features (with product name)
2. General inquiry → Warranty → Price (without product name)
3. Session statistics tracking

## 📈 Benefits

1. **Natural Conversation Flow** - Customers don't need to repeat product names
2. **Reduced Friction** - Faster query resolution
3. **Better UX** - More human-like interaction
4. **Higher Accuracy** - Context ensures correct product information
5. **Scalable** - Works with any number of products

## 🔮 Future Enhancements

Potential improvements:
1. **Multi-Product Context** - Track multiple products in comparison queries
2. **Product Category Persistence** - Remember product categories across sessions
3. **Fuzzy Matching** - Handle misspelled product names
4. **Product Aliases** - Support alternative product names
5. **Database Integration** - Store sessions in Redis/PostgreSQL for persistence

## 📚 Version History

- **v1.5.0** (Feb 2, 2026) - Product-Aware Session Management
  - Added product name extraction
  - Enhanced session storage with product context
  - Smart query enhancement for follow-up questions
  - Comprehensive testing suite

---

**Server:** http://172.31.6.182:8000  
**Status:** ✅ Operational  
**Last Updated:** February 2, 2026
