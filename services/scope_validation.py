"""
Scope Validation Module
Validates whether a query is within the mental health domain using OpenAI LLM
"""

import os
import logging
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables before configuring
load_dotenv()

logger = logging.getLogger("services.scope_validation")
query_logger = logging.getLogger("query")

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Out of scope decline message
OUT_OF_SCOPE_MESSAGE = "I'm a Mental Health support chatbot. I can help you with topics related to emotional well-being, stress management, coping strategies, and mental health awareness. Please ask me something related to these areas."


async def validate_scope(query: str) -> dict:
    """
    Validate if the query is within the mental health domain 
    using a structured message passing style.
    """
    logger.info("Starting scope validation")
    query_logger.info("-" * 50)
    query_logger.info("SCOPE VALIDATION")
    query_logger.info(f"Query: {query}")
    query_logger.info("-" * 50)
    
    try:
        # Structured message passing style
        messages = [
            {
                "role": "system",
                "content": """You are a scope validation assistant for a Mental Health Chatbot.
Your task is to determine if the user's query is within the scope of mental health support.

VALID topics: Emotional support, stress/anxiety/depression, coping strategies, mindfulness, sleep/relationship/work-life balance issues.
INVALID topics: Medical diagnosis, physical health, financial/legal/technical advice, harmful content, general knowledge, coding, politics, queries about self harm.

Analyze the query and return ONLY one of these two words: "VALID" or "INVALID"."""
            },
            {
                "role": "user",
                "content": f"Query: ```{query}```\n\nClassify this query."
            }
        ]
        
        query_logger.info("Sending validation request to LLM...")
        
        response = client.chat.completions.create(
            model="gpt-5-nano",
            temperature=1.00,
            reasoning_effort="low",
            messages=messages,
        )
        
        result = response.choices[0].message.content.strip().upper()
        query_logger.info(f"LLM Response: '{result}'")
        
        # Validation Logic
        is_valid = "VALID" in result and "INVALID" not in result
        
        # Log validation result clearly
        query_logger.info("=" * 50)
        if is_valid:
            query_logger.info("✅ QUERY STATUS: VALID (In Scope)")
            query_logger.info("=" * 50)
            logger.info("✅ Query is VALID - within mental health scope")
            return {"is_valid": True, "message": "Query is within scope"}
        else:
            query_logger.info("❌ QUERY STATUS: INVALID (Out of Scope)")
            query_logger.info("=" * 50)
            logger.info("❌ Query is INVALID - outside mental health scope")
            return {"is_valid": False, "message": OUT_OF_SCOPE_MESSAGE}
            
    except Exception as e:
        logger.error(f"Error during scope validation: {str(e)}", exc_info=True)
        query_logger.error(f"Scope Validation ERROR: {str(e)}")
        query_logger.info("⚠️ QUERY STATUS: VALID (Fail-Open Policy)")
        query_logger.info("=" * 50)
        return {"is_valid": True, "message": "Validation passed (fail-open policy)"}
