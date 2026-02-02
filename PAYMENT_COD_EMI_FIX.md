# Payment, COD & EMI Query Support - Fix Documentation

## Issue Reported
**Problem:** When customers ask "Is COD available?" or "Is EMI option available?", the bot was responding with "I don't have this information" instead of providing the correct answer from the knowledge base.

## Root Cause Analysis

### Problem Identification
1. **Missing Keywords:** The classifier's `general_keywords` list did not include payment-related terms like:
   - "cod" (Cash on Delivery)
   - "emi" (Equated Monthly Installments)
   - "payment", "pay", "installment"
   - "credit card", "debit card", "upi"

2. **Classification Failure:** Queries about payment options were being classified as "unhandled" (confidence: 0.0)

3. **Wrong Response:** The escalation node was triggered, responding with "I don't have this information" even though payment information exists in `product_info.txt`

### Secondary Issue Discovered
During testing, discovered that "Do you have X?" queries were being incorrectly classified as greetings due to substring match with "how do you do" pattern.

## Solution Implemented

### 1. Enhanced Classifier Keywords

**File:** `src/langgraph_flow.py`  
**Function:** `classifier_node()`

Added comprehensive payment and location keywords to `general_keywords`:

```python
general_keywords = [
    'support', 'contact', 'email', 'phone', 'hours', 'help', 
    'customer service', 'reach', 'call',
    
    # Payment keywords (NEW)
    'payment', 'cod', 'cash on delivery',
    'emi', 'installment', 'pay', 
    'credit card', 'debit card', 'upi',
    
    # Shipping & location keywords (NEW)
    'shipping', 'delivery', 
    'store', 'location', 'address', 'branch',
    
    # City names (NEW)
    'mumbai', 'delhi', 'bangalore', 'hyderabad', 'chennai', 'pune'
]
```

### 2. Fixed Greeting Detection

**Problem:** Substring match was causing false positives  
**Solution:** Changed to exact match and prefix match patterns

**Before:**
```python
greeting_contains = ['how are you', 'how r u', 'how do you do', ...]
is_greeting = any(pattern in query for pattern in greeting_contains)  # Substring match
```

**After:**
```python
greeting_phrases = ['how are you', 'how r u', 'good morning', ...]
is_greeting = (
    query in greeting_exact or
    any(query == phrase for phrase in greeting_phrases) or  # Exact match
    any(query.startswith(phrase) for phrase in greeting_phrases) or  # Prefix match
    any(query.startswith(pattern) for pattern in greeting_starts)
)
```

## Test Results

All payment-related queries now work correctly:

| Query | Category | Confidence | Response Status |
|-------|----------|------------|-----------------|
| "Is COD available?" | general | 0.33 | ✅ Correct |
| "Is EMI option available?" | general | 0.33 | ✅ Correct |
| "Do you have cash on delivery?" | general | 0.67 | ✅ Correct |
| "What payment methods do you accept?" | general | 0.67 | ✅ Correct |
| "Can I pay using UPI?" | general | 0.67 | ✅ Correct |
| "Do you have a store in Mumbai?" | general | 0.67 | ✅ Correct |

### Sample Responses

**Query:** "Is COD available?"
```
Response: Yes, Cash on Delivery is available for orders under ₹50,000.
```

**Query:** "Is EMI option available?"
```
Response: Yes, EMI options are available on orders above ₹5,000.
```

**Query:** "What payment methods do you accept?"
```
Response: We accept Credit/Debit Cards (Visa, Mastercard, Amex, RuPay), 
Net Banking, UPI (GPay, PhonePe, Paytm, etc.), EMI options available 
on orders above ₹5,000, and Cash on Delivery available for orders 
under ₹50,000.
```

**Query:** "Do you have a store in Mumbai?"
```
Response: Yes, we have a store in Mumbai: Shop 123, Phoenix Mall, Lower Parel.
```

## Knowledge Base Content

The information is sourced from `data/product_info.txt`:

```
PAYMENT OPTIONS:
- Credit/Debit Cards (Visa, Mastercard, Amex, RuPay)
- Net Banking
- UPI (GPay, PhonePe, Paytm, etc.)
- EMI options available on orders above ₹5,000
- Cash on Delivery available for orders under ₹50,000

STORE LOCATIONS:
- Mumbai: Shop 123, Phoenix Mall, Lower Parel
- Delhi: DLF Cyber Hub, Sector 24, Gurugram
- Bangalore: UB City Mall, Vittal Mallya Road
- Hyderabad: Inorbit Mall, HITEC City
- Chennai: Express Avenue Mall, Royapettah
- Pune: Phoenix Marketcity, Viman Nagar
```

## Impact

### Before Fix
- ❌ Payment queries → "I don't have this information"
- ❌ Store location queries → "I don't have this information"
- ❌ "Do you have X?" → Incorrectly classified as greeting

### After Fix
- ✅ Payment queries → Accurate information from knowledge base
- ✅ Store location queries → Correct store addresses
- ✅ "Do you have X?" → Correctly classified as general/product query
- ✅ Greetings still work without false positives

## Additional Supported Queries

The fix now supports these types of questions:

### Payment Queries
- "Is COD available?"
- "Do you accept cash on delivery?"
- "Can I pay by EMI?"
- "What are the EMI options?"
- "Do you accept credit cards?"
- "Can I pay using UPI?"
- "What payment methods are available?"

### Location Queries
- "Do you have a store in [city]?"
- "Where is your [city] store located?"
- "Store address in [city]"
- "Store locations"

### Shipping Queries
- "What are the shipping charges?"
- "How long does delivery take?"
- "Do you offer free shipping?"

## Files Modified

1. **src/langgraph_flow.py**
   - Updated `classifier_node()` function
   - Added 15+ new keywords to `general_keywords`
   - Fixed greeting detection logic

## Testing

Run comprehensive tests:
```bash
/tmp/test_payment_cod_emi.sh
```

Or test individual queries:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "Is COD available?"}'
```

## Version History

- **v1.3.0** (February 2, 2026) - Added payment & location query support
- **v1.2.0** (February 2, 2026) - Added irrelevant question handling
- **v1.1.0** (February 2, 2026) - Added greeting functionality
- **v1.0.0** (February 1, 2026) - Initial release

## Related Documentation

- `README.md` - Main project documentation
- `GREETING_FEATURE.md` - Greeting functionality
- `IRRELEVANT_QUESTIONS.md` - Irrelevant question handling
- `TESTING_GUIDE.md` - Complete testing guide
