"""
Enhance Query Module
Enhances the current query using chat history context via LLM
"""

import os
import logging
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger("services.enhance_query")
query_logger = logging.getLogger("query")

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

ENHANCE_SYSTEM_PROMPT = """You are a query enhancement assistant for a mental health chatbot. Your job is to resolve vague references in the user's current query using context from their previous queries.

TASK:
Analyze the current query for vague references (pronouns like "it", "this", "that", "they", or incomplete phrases). If found, replace them with the specific topic/concept from previous queries.

RULES:
1. ONLY resolve vague references - do not add unnecessary context
2. If the current query is already clear and specific, return it UNCHANGED
3. Do NOT answer the query - only enhance it
4. Keep the enhanced query natural and concise

OUTPUT FORMAT (always use this exact format):
ENHANCED: <the enhanced query>
REASON: <brief explanation of what was resolved, or "No enhancement needed - query is already clear">

EXAMPLES:

Previous queries: ["Help me with my anger issues"]
Current: "It takes a toll on my life"
ENHANCED: Anger takes a toll on my life
REASON: Resolved "It" to "Anger" from previous query about anger issues

Previous queries: ["I have been feeling anxious lately", "What causes anxiety?"]
Current: "How do I manage this?"
ENHANCED: How do I manage anxiety?
REASON: Resolved "this" to "anxiety" based on conversation context

Previous queries: ["My relationship with my partner is strained"]
Current: "It's affecting my sleep"
ENHANCED: My strained relationship with my partner is affecting my sleep
REASON: Resolved "It" to "strained relationship with partner" from previous query

Previous queries: ["I feel overwhelmed at work"]
Current: "What are some coping strategies?"
ENHANCED: What are some coping strategies for feeling overwhelmed at work?
REASON: Added context "for feeling overwhelmed at work" as the query was asking about strategies without specifying the topic

Previous queries: ["I struggle with depression"]
Current: "Does exercise help?"
ENHANCED: Does exercise help with depression?
REASON: Added "with depression" to clarify what exercise should help with

Previous queries: ["I have social anxiety"]
Current: "I want to overcome it"
ENHANCED: I want to overcome social anxiety
REASON: Resolved "it" to "social anxiety" from previous query

Previous queries: ["How do I handle stress?"]
Current: "What about meditation techniques?"
ENHANCED: What about meditation techniques for handling stress?
REASON: Added stress context as meditation was being asked in relation to stress management

Previous queries: ["I feel sad sometimes"]
Current: "Is this normal?"
ENHANCED: Is feeling sad sometimes normal?
REASON: Resolved "this" to "feeling sad sometimes" from previous query
"""


async def enhance_query_with_history(
    current_query: str,
    chat_history: list[dict],
    query_id: str = "N/A"
) -> str:
    """
    Enhance the current query by resolving vague references using previous queries.

    Args:
        current_query: The user's current query
        chat_history: List of previous Q&A pairs [{"query": "...", "answer": "..."}]
        query_id: Unique identifier for tracking

    Returns:
        Enhanced query string with resolved references
    """
    logger.info(f"[{query_id}] Starting query enhancement")
    query_logger.info(f"[{query_id}] ==================== QUERY ENHANCEMENT START ====================")
    query_logger.info(f"[{query_id}] Enhance Query: Original query: {current_query}")
    query_logger.info(f"[{query_id}] Enhance Query: Total history entries: {len(chat_history)}")

    # Get only the last 3 user queries (not answers)
    recent_queries = [entry['query'] for entry in chat_history[-3:]]

    query_logger.info(f"[{query_id}] Enhance Query: Using {len(recent_queries)} previous queries for context")
    for i, q in enumerate(recent_queries, 1):
        query_logger.info(f"[{query_id}] Enhance Query: Previous query {i}: {q[:100]}...")

    # Format previous queries as a numbered list
    previous_queries_text = "\n".join([
        f"{i}. {q}" for i, q in enumerate(recent_queries, 1)
    ])

    user_prompt = f"""PREVIOUS USER QUERIES:
{previous_queries_text}

CURRENT QUERY: {current_query}

ENHANCED QUERY:"""

    try:
        query_logger.info(f"[{query_id}] Enhance Query: Sending request to OpenAI...")

        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[
                {"role": "system", "content": ENHANCE_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            # temperature=0.3,
            reasoning_effort="minimal"
           
        )

        llm_response = response.choices[0].message.content.strip()

        # Parse the ENHANCED and REASON from the response
        enhanced_query = current_query  # Default to original
        reason = "No enhancement needed"

        lines = llm_response.split('\n')
        for line in lines:
            line = line.strip()
            if line.upper().startswith('ENHANCED:'):
                enhanced_query = line[9:].strip()
            elif line.upper().startswith('REASON:'):
                reason = line[7:].strip()

        # Log the enhancement details
        query_logger.info(f"[{query_id}] " + "-" * 50)
        query_logger.info(f"[{query_id}] 🔄 QUERY ENHANCEMENT RESULT:")
        query_logger.info(f"[{query_id}]    Original:  {current_query}")
        query_logger.info(f"[{query_id}]    Enhanced:  {enhanced_query}")
        query_logger.info(f"[{query_id}]    Reason:    {reason}")
        query_logger.info(f"[{query_id}] " + "-" * 50)
        query_logger.info(f"[{query_id}] ==================== QUERY ENHANCEMENT END ====================")

        return enhanced_query

    except Exception as e:
        query_logger.error(f"[{query_id}] Enhance Query: ERROR - {str(e)}")
        logger.error(f"[{query_id}] Error enhancing query: {str(e)}", exc_info=True)
        # Return original query if enhancement fails
        query_logger.info(f"[{query_id}] Enhance Query: Falling back to original query")
        return current_query
