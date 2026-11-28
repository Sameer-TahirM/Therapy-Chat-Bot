"""
Router module for handling chat queries
"""

import logging
import uuid
from datetime import datetime
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from services.generator import process_query, process_query_stream
from services.enhance_query import enhance_query_with_history
from services.masker import mask_pii
from auth import get_current_user
from backend.session_manager import session_manager

logger = logging.getLogger("router")
query_logger = logging.getLogger("query")

router = APIRouter()


class QueryRequest(BaseModel):
    """Request model for user queries - frontend only sends query and streaming flag"""
    query: str
    streaming: bool = False


class QueryResponse(BaseModel):
    """Response model for chat responses"""
    success: bool
    message: str
    response: str | None = None
    is_valid_query: bool | None = None


async def streaming_with_history_storage(
    stream: AsyncGenerator[str, None],
    user_id: str,
    masked_query: str,
    query_id: str
) -> AsyncGenerator[str, None]:
    """
    Wrapper that streams response while accumulating it for history storage.

    Args:
        stream: The original streaming generator
        user_id: JWT user ID for session storage
        masked_query: The masked user query (PII removed) for storage
        query_id: Query ID for logging

    Yields:
        SSE formatted chunks
    """
    full_response = ""

    async for chunk in stream:
        # Extract content from SSE format for accumulation
        if chunk.startswith("data: ") and not chunk.startswith("data: [DONE]"):
            content = chunk[6:].rstrip("\n")
            full_response += content

        yield chunk

    # After streaming completes, store masked query in history
    if full_response:
        session_manager.add_entry(user_id, masked_query, full_response)
        query_logger.info(f"[{query_id}] 💾 Stored MASKED query in chat history for user '{user_id}'")
        query_logger.info(f"[{query_id}] 📊 User now has {session_manager.get_user_entry_count(user_id)} history entries")


@router.post("/query")
async def handle_query(request: QueryRequest, current_user: str = Depends(get_current_user)):
    """
    Handle user query and return chatbot response.

    Args:
        request: QueryRequest containing:
            - query: The user's question
            - streaming: If True, returns streaming response; if False, returns complete response
        current_user: Authenticated user from JWT token (injected by dependency)

    Returns:
        QueryResponse (JSON) if streaming=False
        StreamingResponse (SSE) if streaming=True
    """
    # Generate unique query ID for tracking
    query_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Get chat history from session manager (managed by backend)
    chat_history = session_manager.get_history(current_user)

    # Log query details
    query_logger.info("=" * 70)
    query_logger.info(f"[{query_id}] NEW QUERY RECEIVED")
    query_logger.info(f"[{query_id}] Timestamp: {timestamp}")
    query_logger.info(f"[{query_id}] Authenticated User: {current_user}")
    query_logger.info(f"[{query_id}] Streaming: {request.streaming}")
    query_logger.info(f"[{query_id}] Query Length: {len(request.query)} chars")
    query_logger.info(f"[{query_id}] " + "=" * 50)
    query_logger.info(f"[{query_id}] 🔵 QUERY BEFORE MASKING:")
    query_logger.info(f"[{query_id}] {request.query}")
    query_logger.info(f"[{query_id}] " + "=" * 50)

    # Log chat history (now retrieved from backend session manager)
    if chat_history:
        query_logger.info(f"[{query_id}] 📜 CHAT HISTORY ({len(chat_history)} entries) - Retrieved from Backend:")
        for i, entry in enumerate(chat_history, 1):
            query_logger.info(f"[{query_id}]   [{i}] Q: {entry['query'][:100]}...")
            query_logger.info(f"[{query_id}]   [{i}] A: {entry['answer'][:100]}...")
        query_logger.info(f"[{query_id}] " + "=" * 50)
    else:
        query_logger.info(f"[{query_id}] 📜 CHAT HISTORY: Empty (new session)")

    logger.info(f"[{query_id}] Received query from '{current_user}' | streaming={request.streaming} | history_entries={len(chat_history)}")

    # Enhance query with chat history if history exists
    query_to_process = request.query
    if chat_history:
        query_to_process = await enhance_query_with_history(request.query, chat_history, query_id)

    if not request.query.strip():
        query_logger.warning(f"[{query_id}] REJECTED: Empty query")
        logger.warning(f"[{query_id}] Empty query received - returning 400 error")
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # Mask the query for storage (remove PII before storing in history)
    masked_query_for_storage = mask_pii(query_to_process)
    query_logger.info(f"[{query_id}] 🔒 Query masked for history storage: {masked_query_for_storage}")

    try:
        if request.streaming:
            query_logger.info(f"[{query_id}] Processing with STREAMING mode")
            logger.info(f"[{query_id}] Processing query with streaming=True")

            # Wrap the stream to store history after completion
            stream = process_query_stream(query_to_process, query_id)
            wrapped_stream = streaming_with_history_storage(
                stream,
                current_user,
                masked_query_for_storage,  # Store MASKED query
                query_id
            )

            return StreamingResponse(
                wrapped_stream,
                media_type="text/event-stream"
            )
        else:
            query_logger.info(f"[{query_id}] Processing with NON-STREAMING mode")
            logger.info(f"[{query_id}] Processing query with streaming=False")
            result = await process_query(query_to_process, query_id)

            # Store MASKED query in chat history
            if result.get('success') and result.get('response'):
                session_manager.add_entry(current_user, masked_query_for_storage, result['response'])
                query_logger.info(f"[{query_id}] 💾 Stored MASKED query in chat history for user '{current_user}'")

            # Log response details with validation status
            query_logger.info(f"[{query_id}] " + "=" * 50)
            query_logger.info(f"[{query_id}] FINAL SUMMARY")
            query_logger.info(f"[{query_id}] " + "=" * 50)

            is_valid = result.get('is_valid_query', None)
            if is_valid is True:
                query_logger.info(f"[{query_id}] ✅ Query Validity: VALID (In Scope)")
            elif is_valid is False:
                query_logger.info(f"[{query_id}] ❌ Query Validity: INVALID (Out of Scope)")
            else:
                query_logger.info(f"[{query_id}] ⚠️ Query Validity: UNKNOWN")

            query_logger.info(f"[{query_id}] Success: {result['success']}")
            query_logger.info(f"[{query_id}] Response Length: {len(result['response']) if result['response'] else 0} chars")
            query_logger.info(f"[{query_id}] Response Preview: {result['response'][:200] if result['response'] else 'None'}...")
            query_logger.info(f"[{query_id}] 📊 User '{current_user}' now has {session_manager.get_user_entry_count(current_user)} history entries")
            query_logger.info(f"[{query_id}] " + "=" * 70)

            return result

    except Exception as e:
        query_logger.error(f"[{query_id}] ERROR: {str(e)}")
        logger.error(f"[{query_id}] Error processing query: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history")
async def clear_history(current_user: str = Depends(get_current_user)):
    """
    Clear chat history for the current user.

    Args:
        current_user: Authenticated user from JWT token

    Returns:
        Success message
    """
    cleared = session_manager.clear_history(current_user)
    if cleared:
        logger.info(f"Chat history cleared for user '{current_user}'")
        return {"success": True, "message": "Chat history cleared"}
    else:
        return {"success": True, "message": "No history to clear"}


@router.get("/history")
async def get_history(current_user: str = Depends(get_current_user)):
    """
    Get chat history for the current user.

    Args:
        current_user: Authenticated user from JWT token

    Returns:
        Chat history entries
    """
    history = session_manager.get_history(current_user)
    return {
        "success": True,
        "user_id": current_user,
        "entry_count": len(history),
        "history": history
    }
