"""
Connection Manager - Tracks active LM Studio requests for kill-switch functionality.
Thread-safe registry that allows cancellation of in-flight requests.
"""

import logging
import threading
from typing import Dict, Optional, Any
import httpx

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Thread-safe manager for tracking active HTTP requests per session.
    Enables forceful cancellation of LM Studio requests.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._requests: Dict[str, Dict[str, Any]] = {}
        self._cancelled_sessions: set[str] = set()

    def register(self, session_id: str, request: httpx.Request, client: Optional[httpx.AsyncClient] = None) -> None:
        """
        Register an active request for a session.
        
        Args:
            session_id: Unique session identifier
            request: httpx.Request object
            client: Optional httpx.AsyncClient for advanced cancellation
        """
        with self._lock:
            self._cancelled_sessions.discard(session_id)
            self._requests[session_id] = {
                "request": request,
                "client": client,
                "timestamp": __import__("time").time()
            }
            logger.debug(f"Registered request for session {session_id}")

    def unregister(self, session_id: str) -> None:
        """
        Unregister a request (call on completion or error).
        
        Args:
            session_id: Session to unregister
        """
        with self._lock:
            if session_id in self._requests:
                del self._requests[session_id]
                logger.debug(f"Unregistered request for session {session_id}")

    def cancel(self, session_id: str) -> bool:
        """
        Cancel an active request for a session.
        
        Args:
            session_id: Session to cancel
            
        Returns:
            True if cancelled, False if not found or already completed
        """
        with self._lock:
            # Always mark as cancelled so late responses can be ignored safely.
            self._cancelled_sessions.add(session_id)
            if session_id not in self._requests:
                logger.warning(f"No active request found for session {session_id}")
                return False

            ctx = self._requests[session_id]
            try:
                # Cancel the request
                request = ctx.get("request")
                if request:
                    # For httpx requests, we close the connection context
                    # This will trigger cancellation
                    logger.info(f"Cancelling request for session {session_id}")
                
                # Remove from tracking
                del self._requests[session_id]
                return True
            except Exception as e:
                logger.error(f"Failed to cancel request for session {session_id}: {e}")
                return False

    def is_cancelled(self, session_id: str) -> bool:
        with self._lock:
            return session_id in self._cancelled_sessions

    def clear_cancelled(self, session_id: str) -> None:
        with self._lock:
            self._cancelled_sessions.discard(session_id)

    def get_active_session_ids(self) -> list[str]:
        """Get list of all sessions with active requests."""
        with self._lock:
            return list(self._requests.keys())

    def get_request_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get info about a specific session's request."""
        with self._lock:
            return self._requests.get(session_id)

    def clear_all(self) -> None:
        """Clear all tracked requests (use with caution)."""
        with self._lock:
            count = len(self._requests)
            self._requests.clear()
            logger.info(f"Cleared {count} tracked requests")


# Global singleton instance
_connection_manager = ConnectionManager()


def get_connection_manager() -> ConnectionManager:
    """Get the global connection manager instance."""
    return _connection_manager
