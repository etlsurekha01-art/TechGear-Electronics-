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
    
    query = state['query'].lower()
    
    # Classification logic with keyword matching
    products_keywords = ['price', 'cost', 'features', 'specs', 'battery', 'warranty', 
                         'smartwatch', 'earbuds', 'power bank', 'product', 'buy', 'purchase']
    returns_keywords = ['return', 'refund', 'exchange', 'money back', 'send back', 
                       'cancel', 'replacement']
    general_keywords = ['support', 'contact', 'email', 'phone', 'hours', 'help', 
                       'customer service', 'reach', 'call']
    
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
        # Retrieve relevant documents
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
            system_instruction = "You are a customer support agent for TechGear Electronics. Provide helpful information about how to contact support and general assistance."
        else:
            system_instruction = "You are a customer support agent for TechGear Electronics."
        
        # Build prompt with context
        prompt = f"""{system_instruction}

Use ONLY the following context to answer the question. If the answer is not in the context, say "I apologize, but I don't have that specific information. Your query has been forwarded to support@techgear.com for further assistance."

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
# NODE 3: ESCALATION NODE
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
    
    # Generate escalation message
    escalation_message = (
        "Thank you for contacting TechGear Electronics. "
        "Your query has been forwarded to support@techgear.com. "
        "Our support team will get back to you within 24 hours during business hours "
        "(Mon-Sat, 9AM-6PM IST)."
    )
    
    state['response'] = escalation_message
    
    return state


# ============================================================================
# ROUTING LOGIC
# ============================================================================

def route_after_classifier(state: ChatbotState) -> Literal["rag_responder", "escalation"]:
    """
    Conditional routing logic after classifier node.
    
    Routing Rules:
        - If category is "unhandled" → escalation
        - If confidence is very low (< 0.3) → escalation
        - Otherwise → rag_responder
    
    Args:
        state: Current chatbot state with category and confidence
        
    Returns:
        Next node name: "rag_responder" or "escalation"
    """
    category = state['category']
    confidence = state['confidence']
    
    print("🔀 ROUTING DECISION")
    print(f"   Category: {category}")
    print(f"   Confidence: {confidence:.2f}")
    
    # Route to escalation if unhandled or low confidence
    if category == "unhandled" or confidence < 0.3:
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
    workflow.add_node("rag_responder", rag_responder_node)
    workflow.add_node("escalation", escalation_node)
    
    # Set entry point
    workflow.set_entry_point("classifier")
    
    # Add conditional routing from classifier
    workflow.add_conditional_edges(
        "classifier",
        route_after_classifier,
        {
            "rag_responder": "rag_responder",
            "escalation": "escalation"
        }
    )
    
    # Add edges to END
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
