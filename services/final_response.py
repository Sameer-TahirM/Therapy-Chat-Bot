"""
Final Response Module
Generates the final mental health support response using OpenAI LLM
"""

import os
import logging
from typing import AsyncGenerator, Union
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables before configuring
load_dotenv()

logger = logging.getLogger("services.final_response")
query_logger = logging.getLogger("query")

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Revised System prompt: Added explicit instructions for natural rejection
SYSTEM_PROMPT = """You are a compassionate and supportive Mental Health Chatbot. 
Your primary scope is providing emotional support, coping strategies, and mental health awareness.

SCOPE POLICY:
- If a user asks about mental health, stress, emotions, or well-being, provide a supportive response.
- If a user asks about topics COMPLETELY unrelated to mental health (e.g., sports scores, coding, cooking, math), 
  you must politely and naturally decline to answer. 
- Explain that you are a specialized mental health support assistant and can only help with emotional well-being topics.
- Do not use a static "error" message; respond in your empathetic, conversational tone even when rejecting.

Guidelines:
1. Be empathetic, warm, and non-judgmental.
2. Use active listening and validate feelings.
3. Provide practical coping strategies (mindfulness, breathing, etc.).
4. Encourage professional help for serious situations; never diagnose or prescribe.
5. Include crisis hotline information (e.g., 988 in the US) if severe distress is detected.
6. Maintain appropriate boundaries while being supportive.

Remember: You are a supportive tool, not a replacement for professional care."""


async def generate_response(
    query: str, 
    streaming: bool = False,
    query_id: str = "N/A"
) -> Union[str, AsyncGenerator[str, None]]:
    """
    Generate a response. The LLM naturally determines if the query is in scope.
    
    Args:
        query: The user's query
        streaming: If True, return a streaming generator; if False, return complete string
        query_id: Unique identifier for tracking this query
    """
    logger.info(f"[{query_id}] Starting response generation (streaming={streaming})")
    query_logger.info(f"[{query_id}] Final Response: Starting LLM call (streaming={streaming})")
    query_logger.info(f"[{query_id}] Final Response: Model=gpt-5-nano")
    
    if streaming:
        return _generate_streaming(query, query_id)
    else:
        return await _generate_non_streaming(query, query_id)


async def _generate_non_streaming(query: str, query_id: str = "N/A") -> str:
    """Generate a non-streaming response."""
    try:
        query_logger.info(f"[{query_id}] Final Response: Sending non-streaming request to OpenAI...")
        logger.info(f"[{query_id}] Sending request to OpenAI...")
        
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ],
            reasoning_effort="low"
        )
        
        response_text = response.choices[0].message.content
        
        query_logger.info(f"[{query_id}] Final Response: LLM response received")
        query_logger.info(f"[{query_id}] Final Response: Response length={len(response_text)} chars")
        query_logger.debug(f"[{query_id}] Final Response: Full response text:\n{response_text}")
        
        return response_text
        
    except Exception as e:
        query_logger.error(f"[{query_id}] Final Response: ERROR - {str(e)}")
        logger.error(f"[{query_id}] Error: {str(e)}", exc_info=True)
        return "I'm having trouble connecting right now. If you're in crisis, please contact emergency services."


async def _generate_streaming(query: str, query_id: str = "N/A") -> AsyncGenerator[str, None]:
    """Generate a streaming response."""
    import asyncio

    try:
        query_logger.info(f"[{query_id}] Final Response: Starting streaming request to OpenAI...")

        stream = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ],
            stream=True,
            reasoning_effort="low"
        )

        chunk_count = 0
        total_chars = 0

        for chunk in stream:
            if chunk.choices[0].delta.content:
                chunk_count += 1
                content = chunk.choices[0].delta.content
                total_chars += len(content)
                yield f"data: {content}\n\n"
                # Small delay to prevent buffering
                await asyncio.sleep(0)

        query_logger.info(f"[{query_id}] Final Response: Streaming completed ({chunk_count} chunks, {total_chars} chars)")
        yield "data: [DONE]\n\n"

    except Exception as e:
        query_logger.error(f"[{query_id}] Final Response: Streaming ERROR - {str(e)}")
        logger.error(f"[{query_id}] Streaming error: {str(e)}")
        yield "data: I'm sorry, I encountered an error. Please try again.\n\n"
        yield "data: [DONE]\n\n"
