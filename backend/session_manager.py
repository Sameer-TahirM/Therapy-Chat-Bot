"""
Session Manager Module
Manages in-memory chat history storage per user (identified by JWT user ID).
"""

import logging
from typing import Dict, List
from threading import Lock

logger = logging.getLogger("backend.session_manager")


class SessionManager:
    """
    Manages chat history for each user session in-memory.

    Uses JWT user ID as the session key.
    Thread-safe for concurrent access.
    """

    def __init__(self):
        """Initialize the session manager with empty storage."""
        self._sessions: Dict[str, List[Dict[str, str]]] = {}
        self._lock = Lock()
        logger.info("SessionManager initialized")

    def get_history(self, user_id: str) -> List[Dict[str, str]]:
        """
        Get chat history for a user.

        Args:
            user_id: The JWT user ID

        Returns:
            List of query-answer pairs, empty list if no history exists
        """
        with self._lock:
            history = self._sessions.get(user_id, [])
            logger.debug(f"Retrieved history for user '{user_id}': {len(history)} entries")
            return history.copy()  # Return a copy to prevent external modification

    def add_entry(self, user_id: str, query: str, answer: str) -> None:
        """
        Add a query-answer pair to user's chat history.

        Args:
            user_id: The JWT user ID
            query: The user's query
            answer: The AI's response
        """
        with self._lock:
            if user_id not in self._sessions:
                self._sessions[user_id] = []
                logger.info(f"Created new session for user '{user_id}'")

            self._sessions[user_id].append({
                "query": query,
                "answer": answer
            })

            entry_count = len(self._sessions[user_id])
            logger.info(f"Added entry to user '{user_id}' history. Total entries: {entry_count}")

    def clear_history(self, user_id: str) -> bool:
        """
        Clear chat history for a user.

        Args:
            user_id: The JWT user ID

        Returns:
            True if history was cleared, False if user had no history
        """
        with self._lock:
            if user_id in self._sessions:
                del self._sessions[user_id]
                logger.info(f"Cleared history for user '{user_id}'")
                return True
            return False

    def get_session_count(self) -> int:
        """Get the number of active sessions."""
        with self._lock:
            return len(self._sessions)

    def get_user_entry_count(self, user_id: str) -> int:
        """Get the number of history entries for a user."""
        with self._lock:
            return len(self._sessions.get(user_id, []))


# Global singleton instance
session_manager = SessionManager()
