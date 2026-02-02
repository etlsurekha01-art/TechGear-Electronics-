"""
Session Management for TechGear Electronics Chatbot

This module handles conversation history and session state management
to enable context-aware responses for follow-up questions.

Author: TechGear Electronics
Date: February 2, 2026
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import uuid
import threading


@dataclass
class ConversationTurn:
    """Represents a single turn in the conversation"""
    timestamp: datetime
    user_query: str
    bot_response: str
    category: str
    confidence: float
    mentioned_product: Optional[str] = None  # Specific product mentioned in this turn


@dataclass
class Session:
    """Represents a conversation session with history"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    conversation_history: List[ConversationTurn] = field(default_factory=list)
    current_product: Optional[str] = None  # Currently discussed product
    
    def add_turn(self, user_query: str, bot_response: str, category: str, confidence: float, mentioned_product: Optional[str] = None):
        """Add a new conversation turn to history"""
        turn = ConversationTurn(
            timestamp=datetime.now(),
            user_query=user_query,
            bot_response=bot_response,
            category=category,
            confidence=confidence,
            mentioned_product=mentioned_product
        )
        self.conversation_history.append(turn)
        self.last_activity = datetime.now()
        
        # Update current product if one was mentioned
        if mentioned_product:
            self.current_product = mentioned_product
    
    def get_context(self, max_turns: int = 3) -> str:
        """
        Get recent conversation context for LLM
        
        Args:
            max_turns: Maximum number of previous turns to include
            
        Returns:
            Formatted conversation history string
        """
        if not self.conversation_history:
            return ""
        
        recent_turns = self.conversation_history[-max_turns:]
        context_lines = ["Previous conversation:"]
        
        for i, turn in enumerate(recent_turns, 1):
            context_lines.append(f"User: {turn.user_query}")
            context_lines.append(f"Assistant: {turn.bot_response[:200]}...")  # Truncate long responses
            context_lines.append("")
        
        return "\n".join(context_lines)
    
    def get_last_query(self) -> Optional[str]:
        """Get the last user query"""
        if self.conversation_history:
            return self.conversation_history[-1].user_query
        return None
    
    def get_last_category(self) -> Optional[str]:
        """Get the category of the last query"""
        if self.conversation_history:
            return self.conversation_history[-1].category
        return None
    
    def get_current_product(self) -> Optional[str]:
        """Get the currently discussed product"""
        return self.current_product
    
    def get_last_mentioned_product(self) -> Optional[str]:
        """Get the last mentioned product from conversation history"""
        # Check backwards through history for the most recent product mention
        for turn in reversed(self.conversation_history):
            if turn.mentioned_product:
                return turn.mentioned_product
        return None


class SessionManager:
    """
    Manages multiple conversation sessions with automatic cleanup
    
    Features:
    - Creates unique session IDs
    - Stores conversation history
    - Automatically removes expired sessions
    - Thread-safe operations
    """
    
    def __init__(self, session_timeout_minutes: int = 30):
        """
        Initialize session manager
        
        Args:
            session_timeout_minutes: Minutes of inactivity before session expires
        """
        self.sessions: Dict[str, Session] = {}
        self.session_timeout = timedelta(minutes=session_timeout_minutes)
        self.lock = threading.Lock()
    
    def create_session(self) -> str:
        """
        Create a new session
        
        Returns:
            session_id: Unique session identifier
        """
        with self.lock:
            session_id = str(uuid.uuid4())
            now = datetime.now()
            self.sessions[session_id] = Session(
                session_id=session_id,
                created_at=now,
                last_activity=now
            )
            return session_id
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """
        Get session by ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session object or None if not found/expired
        """
        with self.lock:
            session = self.sessions.get(session_id)
            
            if session:
                # Check if session expired
                if datetime.now() - session.last_activity > self.session_timeout:
                    del self.sessions[session_id]
                    return None
                    
            return session
    
    def add_conversation_turn(
        self,
        session_id: str,
        user_query: str,
        bot_response: str,
        category: str,
        confidence: float,
        mentioned_product: Optional[str] = None
    ):
        """
        Add a conversation turn to a session
        
        Args:
            session_id: Session identifier
            user_query: User's query
            bot_response: Bot's response
            category: Query category
            confidence: Classification confidence
            mentioned_product: Specific product mentioned in this turn
        """
        with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.add_turn(user_query, bot_response, category, confidence, mentioned_product)
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions (called periodically)"""
        with self.lock:
            now = datetime.now()
            expired = [
                sid for sid, session in self.sessions.items()
                if now - session.last_activity > self.session_timeout
            ]
            for sid in expired:
                del self.sessions[sid]
            
            if expired:
                print(f"🧹 Cleaned up {len(expired)} expired session(s)")
    
    def get_active_session_count(self) -> int:
        """Get count of active sessions"""
        with self.lock:
            return len(self.sessions)
    
    def get_session_stats(self) -> Dict:
        """Get session statistics"""
        with self.lock:
            total_turns = sum(
                len(session.conversation_history)
                for session in self.sessions.values()
            )
            
            return {
                "active_sessions": len(self.sessions),
                "total_conversation_turns": total_turns,
                "avg_turns_per_session": total_turns / len(self.sessions) if self.sessions else 0
            }


# Global session manager instance
session_manager = SessionManager(session_timeout_minutes=30)
