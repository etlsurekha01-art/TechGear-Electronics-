"""
LangGraph Customer Support Chatbot Workflow

This implements a stateful workflow with:
1. Classifier Node - Categorizes queries into products/returns/general
2. RAG Responder Node - Uses RAG chain to answer queries from knowledge base
3. Escalation Node - Handles unresolved queries with escalation message

Author: TechGear Electronics
Model: Google Gemini 2.0 Flash Lite
"""

import os
from typing import TypedDict, Literal
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
import google.generativeai as genai
from langgraph.graph import StateGraph, END

# Load environment variables
load_dotenv()

# ============================================================================
# STATE DEFINITION
# ============================================================================

class ChatbotState(TypedDict):
    """
    State object that flows through the graph nodes.
    
    Attributes:
        query: User's input question
        category: Classified category (products/returns/general/unhandled)
        response: Final response to user
        retrieved_context: Context retrieved from RAG (if applicable)
        confidence: Classifier confidence score
    """
    query: str
    category: str
    response: str
    retrieved_context: str
    confidence: float


# ============================================================================
# INITIALIZE RAG COMPONENTS
# ============================================================================

def initialize_rag_components():
    """
    Initialize ChromaDB vector store, retriever, and Gemini model.
    
    Returns:
        tuple: (model, retriever) - Gemini model and ChromaDB retriever
    """
    print("🔧 Initializing RAG components...")
    
    # Get API key
    google_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("Gemini_API_KEY")
    if not google_api_key:
        raise ValueError("❌ API key not found in .env file")
    
    # Initialize embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=google_api_key
    )
    
    # Load vector store
    vectorstore = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )
    
    # Create retriever
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 2}
    )
    
    # Configure Gemini
    genai.configure(api_key=google_api_key)
    
    generation_config = {
        "temperature": 0.1,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 1024,
    }
    
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash-lite",
        generation_config=generation_config,
    )
    
    print("✅ RAG components initialized\n")
    return model, retriever

# Initialize global RAG components
MODEL, RETRIEVER = initialize_rag_components()


# ============================================================================
# NODE 1: CLASSIFIER NODE
# ============================================================================

def classifier_node(state: ChatbotState) -> ChatbotState:
    """
    Classifier Node - Categorizes user queries into predefined categories.
    
    Categories:
        - products: Questions about product features, pricing, specifications
        - returns: Questions about return policy, warranty, refunds
        - general: Questions about support contact, hours, general info
        - unhandled: Queries outside the knowledge base scope
    
    Args:
        state: Current chatbot state with user query
        
    Returns:
        Updated state with category and confidence score
    """
    print("🔍 CLASSIFIER NODE")
    print(f"   Query: {state['query']}")
    
    query = state['query'].lower().strip()
    
    # Check for greetings first (before other classifications)
    greeting_exact = ['hi', 'hello', 'hey', 'greetings', 'howdy', 'ok', 'okay', 'k', 'sure', 'alright', 'got it', 'understood']
    greeting_phrases = ['how are you', 'how r u', 'good morning', 'good afternoon', 
                        'good evening', 'whats up', "what's up", "sup", 'hiya', 'yo']
    greeting_starts = ['hi ', 'hello ', 'hey ', 'howdy ', 'hi,', 'hello,', 'hey,']
    
    # Check if query is a greeting or acknowledgment
    # Use exact match for short queries, phrase match for longer ones
    is_greeting = (
        query in greeting_exact or
        any(query == phrase for phrase in greeting_phrases) or
        any(query.startswith(phrase) for phrase in greeting_phrases) or
        any(query.startswith(pattern) for pattern in greeting_starts)
    )
    
    if is_greeting:
        category = "greeting"
        confidence = 1.0
    else:
        # Classification logic with keyword matching
        # Payment keywords have HIGHER priority
        payment_keywords = ['payment', 'cod', 'cash on delivery', 'emi', 'installment', 
                           'pay', 'credit card', 'debit card', 'upi', 'gpay', 'phonepay', 
                           'paytm', 'netbanking', 'net banking']
        
        products_keywords = ['price', 'cost', 'features', 'specs', 'battery', 'warranty', 
                             'smartwatch', 'earbuds', 'power bank', 'product', 'buy', 'purchase']
        returns_keywords = ['return', 'refund', 'exchange', 'money back', 'send back', 
                           'cancel', 'replacement']
        general_keywords = ['support', 'contact', 'email', 'phone', 'hours', 'help', 
                           'customer service', 'reach', 'call',
                           'shipping', 'delivery', 'store', 'location', 'address', 'branch',
                           'mumbai', 'delhi', 'bangalore', 'hyderabad', 'chennai', 'pune']
        
        # Check for payment keywords FIRST (highest priority)
        payment_score = sum(1 for kw in payment_keywords if kw in query)
        
        # If payment keywords found, classify as general (payment policies)
        if payment_score > 0:
            category = "general"
            confidence = min(payment_score / 2.0, 1.0)
        else:
            # Calculate confidence based on keyword matches
            products_score = sum(1 for kw in products_keywords if kw in query)
            returns_score = sum(1 for kw in returns_keywords if kw in query)
            general_score = sum(1 for kw in general_keywords if kw in query)
            
            # Determine category
            max_score = max(products_score, returns_score, general_score)
            
            if max_score == 0:
                category = "unhandled"
                confidence = 0.0
            elif products_score == max_score:
                category = "products"
                confidence = min(products_score / 3.0, 1.0)  # Normalize to 0-1
            elif returns_score == max_score:
                category = "returns"
                confidence = min(returns_score / 3.0, 1.0)
            else:
                category = "general"
                confidence = min(general_score / 3.0, 1.0)
    
    # Update state
    state['category'] = category
    state['confidence'] = confidence
    
    print(f"   Category: {category}")
    print(f"   Confidence: {confidence:.2f}\n")
    
    return state


# ============================================================================
# NODE 2: RAG RESPONDER NODE
# ============================================================================

def rag_responder_node(state: ChatbotState) -> ChatbotState:
    """
    RAG Responder Node - Uses RAG to generate context-aware responses.
    
    Process:
        1. Retrieve relevant documents from ChromaDB
        2. Assemble context from retrieved documents
        3. Generate response using Gemini with context-only prompt
        4. Return response with source attribution
    
    Args:
        state: Current chatbot state with query and category
        
    Returns:
        Updated state with response and retrieved context
    """
    print("🤖 RAG RESPONDER NODE")
    print(f"   Category: {state['category']}")
    
    query = state['query']
    category = state['category']
    
    try:
        # For general category (includes payments), enhance retrieval with payment-specific keywords
        if category == "general":
            query_lower = query.lower()
            # Check if this is a payment-related query
            payment_keywords = ['cod', 'cash on delivery', 'emi', 'installment', 'payment', 
                              'pay', 'upi', 'credit card', 'debit card', 'net banking']
            
            is_payment_query = any(keyword in query_lower for keyword in payment_keywords)
            
            if is_payment_query:
                # For payment queries, search with payment-focused keywords
                # Search for the exact payment policy section
                search_query = "PAYMENT OPTIONS EMI Cash on Delivery COD UPI credit card"
                print(f"   💳 Payment query detected, searching: '{search_query}'")
                
                # Use a more comprehensive search for payment information
                # Get embeddings
                embeddings = GoogleGenerativeAIEmbeddings(
                    model="models/embedding-001",
                    google_api_key=os.getenv("GOOGLE_API_KEY")
                )
                
                # Load vectorstore
                vectorstore = Chroma(
                    persist_directory="./chroma_db",
                    embedding_function=embeddings
                )
                
                # Create retriever with more documents
                payment_retriever = vectorstore.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 5}
                )
                
                docs = payment_retriever.invoke(search_query)
            else:
                # Regular retrieval for non-payment general queries
                docs = RETRIEVER.invoke(query)
        else:
            # Regular retrieval for other categories
            docs = RETRIEVER.invoke(query)
        
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Store retrieved context in state
        state['retrieved_context'] = context
        
        # Create category-specific prompt
        if category == "products":
            system_instruction = "You are a product specialist for TechGear Electronics. Provide detailed information about products, pricing, and specifications."
        elif category == "returns":
            system_instruction = "You are a returns specialist for TechGear Electronics. Help customers understand our return policy, warranty, and refund process."
        elif category == "general":
            system_instruction = """You are a customer support agent for TechGear Electronics. Provide helpful information about payment methods, shipping, contact details, and general assistance. 

IMPORTANT FOR PAYMENT QUESTIONS:
- EMI/COD/UPI/Payment policies apply to ALL products in our catalog
- When someone asks "Can I buy [Product X] with COD?" answer based on general COD policy
- When someone asks "Can I buy [Product X] on EMI?" answer based on general EMI policy
- Do NOT say you don't have information just because a specific product is mentioned
- The payment policies in the context apply universally to all orders"""
        else:
            system_instruction = "You are a customer support agent for TechGear Electronics."
        
        # Build prompt with context
        prompt = f"""{system_instruction}

Use ONLY the following context to answer the question. If the answer is in the context, provide a clear and concise answer.
If the answer is not in the context, say "I apologize, but I don't have that specific information. Your query has been forwarded to support@techgear.com for further assistance."

PAYMENT QUERY GUIDELINES:
- If asked about COD/Cash on Delivery for ANY product: Use the general COD policy from context
- If asked about EMI/installments for ANY product: Use the general EMI policy from context  
- If asked about UPI/payment methods for ANY product: Use the general payment policy from context
- Payment policies apply to ALL products unless otherwise specified

Do NOT make up information. Do NOT use external knowledge.

Context:
{context}

Question: {query}

Answer (based only on the context above):"""
        
        # Generate response
        response_obj = MODEL.generate_content(prompt)
        response = response_obj.text
        
        state['response'] = response
        
        print(f"   Response generated: {response[:100]}...\n")
        
    except Exception as e:
        print(f"   ❌ Error in RAG: {e}")
        # Fall back to escalation
        state['response'] = "I encountered an issue processing your request. Your query has been forwarded to support@techgear.com for immediate assistance."
    
    return state


# ============================================================================
# NODE 3: GREETING NODE
# ============================================================================

def greeting_node(state: ChatbotState) -> ChatbotState:
    """
    Greeting Node - Handles greetings and acknowledgments.
    
    Provides friendly welcome messages and guidance for users.
    
    Args:
        state: Current chatbot state
        
    Returns:
        Updated state with greeting response
    """
    print("👋 GREETING NODE")
    print(f"   Query: {state['query']}\n")
    
    query = state['query'].lower().strip()
    
    # Different responses based on greeting type
    if any(word in query for word in ['how are you', 'how r u', 'how do you do']):
        greeting_message = """Hello! I'm doing great, thank you for asking! 😊

I'm your TechGear Electronics AI assistant, and I'm here to help you with:

📱 **Product Information** - Prices, features, specifications
🔄 **Returns & Warranty** - Policies, refunds, exchanges  
📞 **Support & Contact** - Hours, locations, assistance

How can I help you today?"""
    
    elif any(word in query for word in ['ok', 'okay', 'k', 'sure', 'alright', 'got it', 'understood']):
        greeting_message = """Great! Is there anything else I can help you with?

I can assist you with:
• Product information and pricing
• Return policy and warranty details
• Support hours and contact information

Feel free to ask me anything! 😊"""
    
    else:
        greeting_message = """Hello! Welcome to TechGear Electronics! 👋

I'm your AI shopping assistant, here to help you find the perfect tech products.

**I can help you with:**
📱 **200+ Products** - Smartwatches, Earbuds, Power Banks, Accessories
💰 **Pricing & Features** - Get detailed product information
🔄 **Returns & Warranty** - 7-day return policy, warranty info
📞 **Support** - Contact details and store locations

**Try asking:**
• "What is the price of SmartWatch Pro X?"
• "Tell me about wireless earbuds"
• "What is your return policy?"
• "How can I contact support?"

What would you like to know?"""
    
    state['response'] = greeting_message
    
    return state


# ============================================================================
# NODE 4: ESCALATION NODE
# ============================================================================

def escalation_node(state: ChatbotState) -> ChatbotState:
    """
    Escalation Node - Handles unresolved or out-of-scope queries.
    
    This node is triggered when:
        - Query is classified as "unhandled"
        - Confidence is too low
        - RAG fails to find relevant information
    
    Args:
        state: Current chatbot state
        
    Returns:
        Updated state with escalation message
    """
    print("⚠️  ESCALATION NODE")
    print(f"   Reason: Category '{state['category']}' requires human support\n")
    
    # Generate escalation message for irrelevant/out-of-scope queries
    escalation_message = (
        "Thank you for contacting TechGear Electronics. "
        "I don't have this information as it's outside my knowledge base. "
        "\n\n"
        "I can help you with:\n"
        "• Product information (smartwatches, audio devices, accessories, etc.)\n"
        "• Return & warranty policies\n"
        "• Support contact details\n"
        "• Store locations and payment methods\n"
        "\n"
        "If you need further assistance, please contact us at support@techgear.com "
        "or call +91-9876543210 (Mon-Sat, 9AM-6PM IST)."
    )
    
    state['response'] = escalation_message
    
    return state


# ============================================================================
# ROUTING LOGIC
# ============================================================================

def route_after_classifier(state: ChatbotState) -> Literal["greeting", "rag_responder", "escalation"]:
    """
    Conditional routing logic after classifier node.
    
    Routing Rules:
        - If category is "greeting" → greeting
        - If category is "unhandled" → escalation
        - If confidence is very low (< 0.3) → escalation
        - Otherwise → rag_responder
    
    Args:
        state: Current chatbot state with category and confidence
        
    Returns:
        Next node name: "greeting", "rag_responder", or "escalation"
    """
    category = state['category']
    confidence = state['confidence']
    
    print("🔀 ROUTING DECISION")
    print(f"   Category: {category}")
    print(f"   Confidence: {confidence:.2f}")
    
    # Route to greeting if it's a greeting
    if category == "greeting":
        print(f"   → Routing to GREETING\n")
        return "greeting"
    # Route to escalation if unhandled or low confidence
    elif category == "unhandled" or confidence < 0.3:
        print(f"   → Routing to ESCALATION\n")
        return "escalation"
    else:
        print(f"   → Routing to RAG RESPONDER\n")
        return "rag_responder"


# ============================================================================
# BUILD LANGGRAPH WORKFLOW
# ============================================================================

def build_workflow() -> StateGraph:
    """
    Build the LangGraph workflow with all nodes and edges.
    
    Workflow Structure:
        START → classifier → [conditional routing]
                              ↓                ↓
                        rag_responder    escalation
                              ↓                ↓
                            END              END
    
    Returns:
        Compiled StateGraph ready for execution
    """
    print("🏗️  Building LangGraph workflow...\n")
    
    # Create the graph
    workflow = StateGraph(ChatbotState)
    
    # Add nodes
    workflow.add_node("classifier", classifier_node)
    workflow.add_node("greeting", greeting_node)
    workflow.add_node("rag_responder", rag_responder_node)
    workflow.add_node("escalation", escalation_node)
    
    # Set entry point
    workflow.set_entry_point("classifier")
    
    # Add conditional routing from classifier
    workflow.add_conditional_edges(
        "classifier",
        route_after_classifier,
        {
            "greeting": "greeting",
            "rag_responder": "rag_responder",
            "escalation": "escalation"
        }
    )
    
    # Add edges to END
    workflow.add_edge("greeting", END)
    workflow.add_edge("rag_responder", END)
    workflow.add_edge("escalation", END)
    
    # Compile the graph
    app = workflow.compile()
    
    print("✅ Workflow built successfully\n")
    return app


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def run_chatbot(query: str, app: StateGraph) -> dict:
    """
    Execute the chatbot workflow for a given query.
    
    Args:
        query: User's question
        app: Compiled LangGraph workflow
        
    Returns:
        Final state with response
    """
    print("="*80)
    print(f"USER QUERY: {query}")
    print("="*80 + "\n")
    
    # Initialize state
    initial_state = {
        "query": query,
        "category": "",
        "response": "",
        "retrieved_context": "",
        "confidence": 0.0
    }
    
    # Run the workflow
    final_state = app.invoke(initial_state)
    
    return final_state


def main():
    """
    Main function to demonstrate the LangGraph workflow with example queries.
    """
    print("\n" + "="*80)
    print("LANGGRAPH CUSTOMER SUPPORT CHATBOT")
    print("TechGear Electronics")
    print("="*80 + "\n")
    
    # Build the workflow
    app = build_workflow()
    
    # Example queries covering all categories
    test_queries = [
        # Products category
        "What is the price of SmartWatch Pro X?",
        
        # Returns category
        "What is your return policy?",
        
        # General category
        "How can I contact customer support?",
        
        # Unhandled query (should escalate)
        "Do you have any job openings?",
        
        # Products with features
        "Tell me about the battery life of wireless earbuds",
        
        # Low confidence query (should escalate)
        "What's your opinion on smartphones?"
    ]
    
    # Process each query
    for i, query in enumerate(test_queries, 1):
        final_state = run_chatbot(query, app)
        
        # Display results
        print("="*80)
        print("RESULT")
        print("="*80)
        print(f"Query:      {final_state['query']}")
        print(f"Category:   {final_state['category']}")
        print(f"Confidence: {final_state['confidence']:.2f}")
        print(f"\nResponse:\n{final_state['response']}")
        print("\n" + "="*80 + "\n")
        
        if i < len(test_queries):
            print("\n" + "~"*80 + "\n")
    
    print("\n" + "="*80)
    print("✅ ALL QUERIES PROCESSED")
    print("="*80)
    print("\nWorkflow Summary:")
    print("  • Classifier: Categorizes queries into products/returns/general/unhandled")
    print("  • RAG Responder: Generates context-aware responses using ChromaDB + Gemini")
    print("  • Escalation: Handles unresolved queries with support forwarding")
    print("  • Conditional Routing: Routes based on category and confidence")


if __name__ == "__main__":
    main()
