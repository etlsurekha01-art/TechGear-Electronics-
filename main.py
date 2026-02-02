"""
FastAPI Application for TechGear Electronics Customer Support Chatbot

This FastAPI application provides a REST API endpoint for the LangGraph-based
customer support chatbot. It accepts user queries and returns intelligent
responses using the classifier, RAG, and escalation workflow.

Endpoints:
    POST /chat - Submit a customer query and receive a response

Author: TechGear Electronics
Date: February 2, 2026
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn
from datetime import datetime
import os

# Import LangGraph workflow components
from src.langgraph_flow import build_workflow, run_chatbot
from src.session_manager import session_manager
from src.product_extractor import extract_product_name, extract_product_from_response, is_product_specific_query

# ============================================================================
# FASTAPI APPLICATION SETUP
# ============================================================================

app = FastAPI(
    title="TechGear Electronics Chatbot API",
    description="Customer support chatbot powered by LangGraph and Google Gemini",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ============================================================================
# INITIALIZE LANGGRAPH WORKFLOW
# ============================================================================

# Build the workflow once at startup for better performance
print("🚀 Initializing LangGraph workflow...")
chatbot_workflow = build_workflow()
print("✅ LangGraph workflow ready!\n")

# ============================================================================
# REQUEST & RESPONSE MODELS
# ============================================================================

class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.
    
    Attributes:
        query: User's question or message (required)
        session_id: Optional session ID for conversation continuity
    """
    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Customer query or question",
        example="What is the price of SmartWatch Pro X?"
    )
    session_id: Optional[str] = Field(
        None,
        description="Session ID for conversation context (auto-generated if not provided)",
        example="550e8400-e29b-41d4-a716-446655440000"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the price of SmartWatch Pro X?",
                "session_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.
    
    Attributes:
        query: Original user query
        response: Chatbot's response
        category: Classified category (products/returns/general/unhandled)
        confidence: Classification confidence score (0.0 to 1.0)
        session_id: Session identifier for conversation continuity
        timestamp: Response timestamp
        status: Response status (success/error)
    """
    query: str = Field(..., description="Original user query")
    response: str = Field(..., description="Chatbot response")
    category: str = Field(..., description="Query category")
    confidence: float = Field(..., description="Classification confidence (0.0-1.0)")
    session_id: str = Field(..., description="Session ID for follow-up questions")
    timestamp: str = Field(..., description="Response timestamp")
    status: str = Field(default="success", description="Response status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the price of SmartWatch Pro X?",
                "response": "The price of SmartWatch Pro X is ₹15,999.",
                "category": "products",
                "confidence": 0.67,
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": "2026-02-02T10:30:45.123456",
                "status": "success"
            }
        }


class ErrorResponse(BaseModel):
    """
    Error response model.
    
    Attributes:
        error: Error message
        detail: Detailed error information
        timestamp: Error timestamp
        status: Response status (error)
    """
    error: str
    detail: str
    timestamp: str
    status: str = "error"


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint - Serves the chatbot UI.
    
    Returns:
        FileResponse: The main HTML page
    """
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        return {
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


@app.get("/api")
async def api_info():
    """
    API information endpoint.
    
    Returns:
        dict: API information and available endpoints
    """
    return {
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


@app.get("/health")
async def health_check():
    """
    Health check endpoint with session statistics.
    
    Returns:
        dict: Health status of the API and components including session stats
    """
    session_stats = session_manager.get_session_stats()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "fastapi": "operational",
            "langgraph_workflow": "operational",
            "chromadb": "operational",
            "gemini_llm": "operational",
            "session_manager": "operational"
        },
        "sessions": session_stats
    }


@app.get("/sessions/stats")
async def get_session_stats():
    """
    Get session statistics.
    
    Returns:
        dict: Session statistics including active sessions and conversation turns
    """
    stats = session_manager.get_session_stats()
    return {
        "statistics": stats,
        "timestamp": datetime.now().isoformat()
    }


@app.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "Successful response",
            "content": {
                "application/json": {
                    "example": {
                        "query": "What is the price of SmartWatch Pro X?",
                        "response": "The price of SmartWatch Pro X is ₹15,999.",
                        "category": "products",
                        "confidence": 0.67,
                        "timestamp": "2026-02-02T10:30:45.123456",
                        "status": "success"
                    }
                }
            }
        },
        400: {
            "description": "Bad request",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    },
    summary="Submit a customer query",
    description="Send a customer query and receive an AI-generated response from the chatbot"
)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - Process customer queries through LangGraph workflow with session context.
    
    This endpoint:
    1. Creates or retrieves a conversation session
    2. Adds conversation context from previous turns
    3. Passes query through the LangGraph workflow (Classifier → RAG/Escalation)
    4. Stores the conversation turn in session history
    5. Returns the chatbot response with session ID
    
    Args:
        request: ChatRequest containing the user's query and optional session_id
        
    Returns:
        ChatResponse: Chatbot response with category, confidence, session_id, and timestamp
        
    Raises:
        HTTPException: If query processing fails
        
    Example:
        Request (new session):
            POST /chat
            {
                "query": "Tell me about smartwatches"
            }
            
        Response:
            {
                "query": "Tell me about smartwatches",
                "response": "We have 25 smartwatches...",
                "category": "products",
                "confidence": 0.67,
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": "2026-02-02T10:30:45.123456",
                "status": "success"
            }
            
        Follow-up Request (with session_id):
            POST /chat
            {
                "query": "What is the price?",
                "session_id": "550e8400-e29b-41d4-a716-446655440000"
            }
            
        Follow-up Response:
            {
                "query": "What is the price?",
                "response": "Smartwatch prices range from ₹1,999 to ₹49,999...",
                "category": "products",
                "confidence": 0.67,
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": "2026-02-02T10:31:15.987654",
                "status": "success"
            }
    """
    try:
        # Validate query
        if not request.query or not request.query.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query cannot be empty"
            )
        
        # Get or create session
        session_id = request.session_id
        if not session_id:
            session_id = session_manager.create_session()
            print(f"🆕 Created new session: {session_id}")
        else:
            session = session_manager.get_session(session_id)
            if not session:
                # Session expired or invalid, create new one
                session_id = session_manager.create_session()
                print(f"♻️  Session expired/invalid, created new: {session_id}")
        
        # Get conversation context from session
        session = session_manager.get_session(session_id)
        context = ""
        enhanced_query = request.query
        
        # Extract product name from current query
        current_product = extract_product_name(request.query)
        
        if session and session.conversation_history:
            # Check if this is a product-specific query without product name
            if is_product_specific_query(request.query) and not current_product:
                # Get the product being discussed from session
                product_in_context = session.get_current_product() or session.get_last_mentioned_product()
                
                if product_in_context:
                    # Enhance query with product context
                    enhanced_query = f"Regarding {product_in_context}: {request.query}"
                    print(f"🎯 Product-specific follow-up detected!")
                    print(f"   Product in context: {product_in_context}")
                    print(f"   Enhanced query: {enhanced_query}")
            
            # Check if this looks like a general follow-up question
            elif not current_product:
                follow_up_indicators = ['it', 'this', 'that', 'tell me more', 'what about', 
                                         'more details', 'and', 'also', 'which one']
                is_follow_up = any(indicator in request.query.lower() for indicator in follow_up_indicators)
                
                if is_follow_up:
                    # Get the last product/topic mentioned
                    last_turn = session.conversation_history[-1]
                    last_query = last_turn.user_query
                    last_category = last_turn.category
                    
                    # Enhance the query with context from last question
                    if last_category == 'products':
                        enhanced_query = f"Previous question was about: {last_query}. Now answering: {request.query}"
                        print(f"🔗 Follow-up detected! Referencing: '{last_query[:50]}...'")
        
        # Log the request
        print(f"📨 Session {session_id[:8]}... - Query: {request.query}")
        
        # Process query through LangGraph workflow
        result = run_chatbot(enhanced_query, chatbot_workflow)
        
        # Extract response data
        chatbot_response = result.get('response', 'No response generated')
        category = result.get('category', 'unknown')
        confidence = result.get('confidence', 0.0)
        
        # Extract product name from query or response
        mentioned_product = current_product or extract_product_from_response(chatbot_response)
        
        # Store conversation turn in session
        session_manager.add_conversation_turn(
            session_id=session_id,
            user_query=request.query,
            bot_response=chatbot_response,
            category=category,
            confidence=confidence,
            mentioned_product=mentioned_product
        )
        
        # Log the response
        print(f"✅ Response generated: {chatbot_response[:100]}...")
        print(f"   Category: {category}, Confidence: {confidence:.2f}")
        if mentioned_product:
            print(f"   Product mentioned: {mentioned_product}")
        print(f"   Session turns: {len(session.conversation_history)}\n")
        
        # Build response
        response = ChatResponse(
            query=request.query,
            response=chatbot_response,
            category=category,
            confidence=confidence,
            session_id=session_id,
            timestamp=datetime.now().isoformat(),
            status="success"
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
        
    except Exception as e:
        # Log the error
        print(f"❌ Error processing query: {str(e)}")
        
        # Return error response
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


# ============================================================================
# STARTUP AND SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Startup event - Runs when the FastAPI application starts.
    """
    print("\n" + "="*80)
    print("🚀 TechGear Electronics Chatbot API Starting...")
    print("="*80)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Docs: http://localhost:8000/docs")
    print(f"📊 Health: http://localhost:8000/health")
    print(f"💬 Chat: http://localhost:8000/chat (POST)")
    print("="*80 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Shutdown event - Runs when the FastAPI application stops.
    """
    print("\n" + "="*80)
    print("🛑 TechGear Electronics Chatbot API Shutting Down...")
    print("="*80 + "\n")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    """
    Run the FastAPI application using Uvicorn server.
    
    Usage:
        python main.py
        
    The API will be available at:
        - Local: http://localhost:8000
        - Docs: http://localhost:8000/docs
        - ReDoc: http://localhost:8000/redoc
    """
    print("\n" + "="*80)
    print("Starting TechGear Electronics Chatbot API Server")
    print("="*80 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes (disable in production)
        log_level="info"
    )
