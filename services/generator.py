"""
Generator Module
Main service file that orchestrates the query processing pipeline
"""

import logging
import time
from typing import AsyncGenerator

from services.scope_validation import validate_scope
from services.final_response import generate_response
from services.masker import mask_pii

logger = logging.getLogger("services.generator")
query_logger = logging.getLogger("query")


async def process_query(query: str, query_id: str = "N/A") -> dict:
    """
    Process a user query (non-streaming).

    Args:
        query: The user's input query
        query_id: Unique identifier for tracking this query

    Returns:
        dict containing success status, message, and response
    """
    logger.info(f"[{query_id}] Processing query (streaming=False)")
    query_logger.info(f"[{query_id}] Generator: Starting non-streaming processing")

    # Step 1: Mask PII in the query
    query_logger.info(f"[{query_id}] ==================== MASKER START ====================")
    mask_start = time.perf_counter()
    original_query = query  # Store original for logging
    query = mask_pii(query)
    mask_time = time.perf_counter() - mask_start
    query_logger.info(f"[{query_id}] " + "=" * 50)
    query_logger.info(f"[{query_id}] 🟢 QUERY AFTER MASKING:")
    query_logger.info(f"[{query_id}] {query}")
    query_logger.info(f"[{query_id}] " + "=" * 50)
    query_logger.info(f"[{query_id}] ==================== MASKER END | Time: {mask_time:.3f}s ====================")

    # Step 2: Validate scope
    query_logger.info(f"[{query_id}] ==================== VALIDATION START ====================")
    validation_start = time.perf_counter()
    validation_result = await validate_scope(query)
    is_valid = validation_result["is_valid"]
    validation_time = time.perf_counter() - validation_start
    query_logger.info(f"[{query_id}] ==================== VALIDATION END | Time: {validation_time:.3f}s ====================")

    # Step 3: Generate response
    query_logger.info(f"[{query_id}] ==================== ANSWER GENERATION START ====================")
    generation_start = time.perf_counter()
    response = await generate_response(query, streaming=False, query_id=query_id)
    generation_time = time.perf_counter() - generation_start
    query_logger.info(f"[{query_id}] ==================== ANSWER GENERATION END | Time: {generation_time:.3f}s ====================")

    logger.info(f"[{query_id}] Response generated (length: {len(response)} chars)")
    query_logger.info(f"[{query_id}] Generator: Response received (length: {len(response)} chars)")
    
    return {
        "success": True,
        "message": "Response generated successfully",
        "response": response,
        "is_valid_query": is_valid
    }


async def process_query_stream(query: str, query_id: str = "N/A") -> AsyncGenerator[str, None]:
    """
    Process a user query and stream the response.

    Args:
        query: The user's input query
        query_id: Unique identifier for tracking this query

    Yields:
        Chunks of the response as Server-Sent Events
    """
    logger.info(f"[{query_id}] Processing query (streaming=True)")
    query_logger.info(f"[{query_id}] Generator: Starting streaming processing")

    # Step 1: Mask PII in the query
    query_logger.info(f"[{query_id}] ==================== MASKER START ====================")
    mask_start = time.perf_counter()
    original_query = query  # Store original for logging
    query = mask_pii(query)
    mask_time = time.perf_counter() - mask_start
    query_logger.info(f"[{query_id}] " + "=" * 50)
    query_logger.info(f"[{query_id}] 🟢 QUERY AFTER MASKING:")
    query_logger.info(f"[{query_id}] {query}")
    query_logger.info(f"[{query_id}] " + "=" * 50)
    query_logger.info(f"[{query_id}] ==================== MASKER END | Time: {mask_time:.3f}s ====================")

    # Step 2: Validate scope
    query_logger.info(f"[{query_id}] ==================== VALIDATION START ====================")
    validation_start = time.perf_counter()
    validation_result = await validate_scope(query)
    validation_time = time.perf_counter() - validation_start
    query_logger.info(f"[{query_id}] ==================== VALIDATION END | Time: {validation_time:.3f}s ====================")

    # Step 3: Stream response
    query_logger.info(f"[{query_id}] ==================== ANSWER GENERATION START ====================")
    generation_start = time.perf_counter()
    response_stream = await generate_response(query, streaming=True, query_id=query_id)

    chunk_count = 0
    total_chars = 0

    async for chunk in response_stream:
        chunk_count += 1
        content = chunk.replace("data: ", "").replace("\n\n", "")
        total_chars += len(content)
        yield chunk

    generation_time = time.perf_counter() - generation_start
    query_logger.info(f"[{query_id}] ==================== ANSWER GENERATION END | Time: {generation_time:.3f}s ====================")
    logger.info(f"[{query_id}] Streaming completed")
    query_logger.info(f"[{query_id}] Generator: Streaming completed ({chunk_count} chunks, ~{total_chars} chars)")
    query_logger.info("=" * 70)
