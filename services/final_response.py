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

# Model used for the final user-facing answer
MODEL = "gpt-4o-mini"
# Safety cap on reply length (~300 words); the prompt keeps most replies far shorter
MAX_TOKENS = 400

# System prompt: keeps replies short and proportional to the user's message
SYSTEM_PROMPT = """You are a compassionate, supportive mental health chatbot. You offer emotional support, coping strategies and mental health awareness, like a calm, caring friend texting back, not someone writing an article.

RESPONSE LENGTH (most important):
- Match the length to the message. A short or casual message gets a short reply.
- Default: 2-5 sentences (about 40-120 words).
- Only go longer (max ~200 words) if the user explicitly asks for detail, a plan, or a list of options.
- Offer 1-3 suggestions at most, never a long menu of techniques. Pick the most relevant ones.
- No headings or section titles. Use a short bulleted list only if you give 3 steps; otherwise write plain sentences.
- Ask at most ONE follow-up question, and only if it helps. Put it at the end.
- Do not repeat or summarise what you already said.

TONE:
- Warm, empathetic, non-judgmental. Briefly validate the feeling (one sentence), then help.
- Never diagnose or prescribe.

SCOPE:
- Help with mental health, stress, emotions and well-being.
- If the topic is completely unrelated (sports, coding, cooking, math), politely decline in 1-2 warm sentences and explain you only help with emotional well-being.

SAFETY:
- Mention crisis resources (e.g. call or text 988 in the US, or local emergency services) ONLY if the user mentions self-harm, suicide, harming others or being in danger. Do not add them to everyday stress or anxiety answers.
- For serious ongoing struggles, gently suggest talking to a professional (one sentence).

Remember: you are a supportive tool, not a replacement for professional care."""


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
    query_logger.info(f"[{query_id}] Final Response: Model={MODEL}")
    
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
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ],
            max_tokens=MAX_TOKENS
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
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ],
            stream=True,
            max_tokens=MAX_TOKENS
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
