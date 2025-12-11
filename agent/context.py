"""Context management for conversations."""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from utils.logger import logger


class ConversationContext:
    """Manages conversation context and history."""
    
    def __init__(self, user_id: str, max_history: int = 10):
        """
        Initialize conversation context.
        
        Args:
            user_id: Unique identifier for the user
            max_history: Maximum number of messages to keep in history
        """
        self.user_id = user_id
        self.max_history = max_history
        self.messages: List[Dict] = []
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
        self.state: Dict = {}
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """
        Add a message to the conversation history.
        
        Args:
            role: Message role ('user' or 'assistant')
            content: Message content
            metadata: Optional metadata (e.g., tools used, intent)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.messages.append(message)
        self.last_activity = datetime.now()
        
        # Keep only last max_history messages
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
    
    def get_history(self, include_system: bool = False) -> List[Dict]:
        """
        Get conversation history in OpenAI format.
        
        Args:
            include_system: Whether to include system message
            
        Returns:
            List of message dictionaries
        """
        history = []
        
        if include_system:
            history.append({
                "role": "system",
                "content": "Eres un asesor comercial de Kavak México."
            })
        
        for msg in self.messages:
            history.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return history
    
    def get_recent_messages(self, n: int = 5) -> List[Dict]:
        """
        Get the most recent n messages.
        
        Args:
            n: Number of messages to return
            
        Returns:
            List of recent messages
        """
        return self.messages[-n:] if len(self.messages) > n else self.messages
    
    def update_state(self, key: str, value):
        """
        Update conversation state.
        
        Args:
            key: State key
            value: State value
        """
        self.state[key] = value
        self.last_activity = datetime.now()
    
    def get_state(self, key: str, default=None):
        """
        Get state value.
        
        Args:
            key: State key
            default: Default value if key not found
            
        Returns:
            State value or default
        """
        return self.state.get(key, default)
    
    def clear_state(self):
        """Clear all state."""
        self.state = {}
    
    def is_stale(self, max_age_minutes: int = 30) -> bool:
        """
        Check if context is stale (inactive for too long).
        
        Args:
            max_age_minutes: Maximum age in minutes
            
        Returns:
            True if stale
        """
        age = datetime.now() - self.last_activity
        return age > timedelta(minutes=max_age_minutes)


class ContextManager:
    """Manages multiple conversation contexts."""
    
    def __init__(self, max_contexts: int = 1000):
        """
        Initialize context manager.
        
        Args:
            max_contexts: Maximum number of contexts to keep in memory
        """
        self.contexts: Dict[str, ConversationContext] = {}
        self.max_contexts = max_contexts
    
    def get_context(self, user_id: str) -> ConversationContext:
        """
        Get or create context for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            ConversationContext instance
        """
        if user_id not in self.contexts:
            # Clean up stale contexts if we're at capacity
            if len(self.contexts) >= self.max_contexts:
                self._cleanup_stale_contexts()
            
            self.contexts[user_id] = ConversationContext(user_id)
            logger.info(f"Created new context for user {user_id}")
        
        return self.contexts[user_id]
    
    def _cleanup_stale_contexts(self):
        """Remove stale contexts to free up memory."""
        stale_keys = [
            user_id for user_id, context in self.contexts.items()
            if context.is_stale()
        ]
        
        for key in stale_keys:
            del self.contexts[key]
            logger.info(f"Removed stale context for user {key}")
    
    def remove_context(self, user_id: str):
        """
        Remove a context.
        
        Args:
            user_id: User identifier
        """
        if user_id in self.contexts:
            del self.contexts[user_id]
            logger.info(f"Removed context for user {user_id}")


# Global context manager instance
_context_manager = ContextManager()


def get_context_manager() -> ContextManager:
    """Get global context manager instance."""
    return _context_manager

