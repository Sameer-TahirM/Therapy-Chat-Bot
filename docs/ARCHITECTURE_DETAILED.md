# Mental Health Chatbot - Detailed Architecture

An in-depth technical documentation of the Mental Health Support Chatbot, including code snippets, implementation details, and comprehensive diagrams.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Frontend Layer](#2-frontend-layer)
3. [Backend Layer](#3-backend-layer)
4. [AI Services Layer](#4-ai-services-layer)
5. [Request Processing Pipeline](#5-request-processing-pipeline)
6. [Authentication Flow](#6-authentication-flow)
7. [Streaming Implementation](#7-streaming-implementation)
8. [Logging System](#8-logging-system)

---

## 1. System Overview

### Complete Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                    USER BROWSER                                          │
│                                                                                          │
│  ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                              FRONTEND (Static Files)                                │ │
│  │                                                                                     │ │
│  │  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │ │
│  │  │ index.html  │    │ styles.css  │    │  script.js  │    │  config.js  │         │ │
│  │  │             │    │             │    │             │    │             │         │ │
│  │  │ • Chat UI   │    │ • Calming   │    │ • API calls │    │ • JWT Token │         │ │
│  │  │ • Crisis    │    │   palette   │    │ • SSE stream│    │ • API URL   │         │ │
│  │  │   banner    │    │ • Responsive│    │ • DOM manip │    │ • Timeout   │         │ │
│  │  │ • Input     │    │ • Accessible│    │ • Error     │    │ • Debug     │         │ │
│  │  │   form      │    │             │    │   handling  │    │   flags     │         │ │
│  │  └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘         │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                           │
                                           │ POST /api/query
                                           │ Authorization: Bearer <JWT>
                                           │ Content-Type: application/json
                                           │ Response: text/event-stream (SSE)
                                           ▼
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                 FASTAPI SERVER (main.py)                                 │
│                                    Port: 8000                                            │
│                                                                                          │
│  ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                               MIDDLEWARE LAYER                                      │ │
│  │  ┌─────────────────────────────────────────────────────────────────────────────┐  │ │
│  │  │  CORS Middleware                    │  Logging Middleware                    │  │ │
│  │  │  • allow_origins: ["*"]             │  • RotatingFileHandler                 │  │ │
│  │  │  • allow_methods: ["*"]             │  • Console + File output               │  │ │
│  │  │  • allow_headers: ["*"]             │  • app.log + queries.log               │  │ │
│  │  └─────────────────────────────────────────────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
│                                           │                                              │
│  ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                              ROUTER LAYER (router.py)                               │ │
│  │                                                                                     │ │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐                 │ │
│  │  │ POST /api/query  │  │ GET /api/history │  │DELETE /api/history│                 │ │
│  │  │                  │  │                  │  │                   │                 │ │
│  │  │ • Validate JWT   │  │ • Get user hist  │  │ • Clear user hist │                 │ │
│  │  │ • Get history    │  │ • Return entries │  │ • Return success  │                 │ │
│  │  │ • Enhance query  │  │                  │  │                   │                 │ │
│  │  │ • Mask PII       │  └──────────────────┘  └──────────────────┘                 │ │
│  │  │ • Call services  │                                                              │ │
│  │  │ • Store history  │                                                              │ │
│  │  │ • Stream response│                                                              │ │
│  │  └──────────────────┘                                                              │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
│                                           │                                              │
│  ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                          BACKEND LAYER (backend/)                                   │ │
│  │                                                                                     │ │
│  │  ┌─────────────────────────────────────────────────────────────────────────────┐  │ │
│  │  │                      SessionManager (session_manager.py)                     │  │ │
│  │  │                                                                              │  │ │
│  │  │   _sessions: Dict[user_id, List[{query, answer}]]                           │  │ │
│  │  │                                                                              │  │ │
│  │  │   ┌────────────────┐  ┌────────────────┐  ┌────────────────┐               │  │ │
│  │  │   │  get_history() │  │  add_entry()   │  │ clear_history()│               │  │ │
│  │  │   │                │  │                │  │                │               │  │ │
│  │  │   │ Returns copy   │  │ Thread-safe    │  │ Delete user    │               │  │ │
│  │  │   │ of user hist   │  │ with Lock      │  │ session        │               │  │ │
│  │  │   └────────────────┘  └────────────────┘  └────────────────┘               │  │ │
│  │  └─────────────────────────────────────────────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
│                                           │                                              │
│  ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                          AI SERVICES LAYER (services/)                              │ │
│  │                                                                                     │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │ │
│  │  │enhance_query │  │   masker     │  │scope_validat │  │final_response│           │ │
│  │  │    .py       │  │    .py       │  │   ion.py     │  │    .py       │           │ │
│  │  │              │  │              │  │              │  │              │           │ │
│  │  │ Resolve      │  │ Presidio     │  │ Domain       │  │ GPT-5-nano   │           │ │
│  │  │ vague refs   │  │ PII masking  │  │ validation   │  │ streaming    │           │ │
│  │  │ (LLM)        │  │              │  │ (LLM)        │  │ response     │           │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘           │ │
│  │                                                                                     │ │
│  │  ┌──────────────────────────────────────────────────────────────────────────────┐ │ │
│  │  │                         generator.py (Orchestrator)                           │ │ │
│  │  │                                                                               │ │ │
│  │  │   process_query()        →  Non-streaming pipeline                           │ │ │
│  │  │   process_query_stream() →  Streaming pipeline (SSE)                         │ │ │
│  │  └──────────────────────────────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                           │
                                           │ OpenAI API Calls
                                           ▼
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                    OPENAI API                                            │
│                                                                                          │
│   Model: gpt-5-nano                                                                      │
│   Features: Chat completions, Streaming, Reasoning effort control                        │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Frontend Layer

### 2.1 File Structure

```
frontend/
├── index.html      # Main HTML structure with accessibility features
├── styles.css      # CSS with calming color palette
├── script.js       # Core application logic
└── config.js       # Configuration (JWT, API URL)
```

### 2.2 Configuration (config.js)

The configuration file stores API settings and the JWT token for authentication:

```javascript
const CONFIG = {
    // API endpoint base URL
    API_BASE_URL: 'http://localhost:8000',

    // JWT Authentication token (generated from backend)
    JWT_TOKEN: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',

    // Request timeout in milliseconds (30 seconds)
    API_TIMEOUT: 30000,

    // Debug mode - enables console logging
    DEBUG: true
};

// Freeze config to prevent accidental modifications
Object.freeze(CONFIG);
```

### 2.3 Streaming Handler (script.js)

The frontend uses the Fetch API with ReadableStream to handle Server-Sent Events (SSE):

```javascript
async function sendQueryStreaming(userQuery, textElement) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), CONFIG.API_TIMEOUT);

    const response = await fetch(`${CONFIG.API_BASE_URL}/api/query`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${CONFIG.JWT_TOKEN}`
        },
        body: JSON.stringify({
            query: userQuery,
            streaming: true
        }),
        signal: controller.signal
    });

    // Read the stream
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let fullText = '';

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });

        // Parse SSE format: "data: content\n\n"
        const lines = chunk.split('\n');
        for (const line of lines) {
            if (line.startsWith('data: ')) {
                const content = line.slice(6); // Remove "data: " prefix

                if (content === '[DONE]') continue;

                fullText += content;
                updateStreamingMessage(textElement, fullText);
            }
        }
    }

    return fullText;
}
```

### 2.4 UI Components Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│                        CRISIS BANNER                                │
│  ⚠ If you're experiencing a mental health emergency...             │
│  • Call 911  • Lifeline: 988  • Visit ER                           │
└────────────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────┐
│ ┌────────────────────────────────────────────────────────────────┐ │
│ │  CHAT HEADER                                                    │ │
│ │  🤖 Mental Health Support        🔒 Conversations are private   │ │
│ │     Ready to help                                               │ │
│ └────────────────────────────────────────────────────────────────┘ │
│                                                                     │
│ ┌────────────────────────────────────────────────────────────────┐ │
│ │  CHAT MESSAGES AREA                               (scrollable)  │ │
│ │                                                                 │ │
│ │  ┌─────────────────────────────────────────────────────────┐   │ │
│ │  │ 🤖 BOT: Welcome! I'm here to provide mental health...   │   │ │
│ │  └─────────────────────────────────────────────────────────┘   │ │
│ │                                                                 │ │
│ │  ┌─────────────────────────────────────────────────────────┐   │ │
│ │  │                         USER: Help me with anxiety      │   │ │
│ │  └─────────────────────────────────────────────────────────┘   │ │
│ │                                                                 │ │
│ │  ┌─────────────────────────────────────────────────────────┐   │ │
│ │  │ 🤖 BOT: I understand you're dealing with anxiety...     │   │ │
│ │  │         [streaming tokens appear here]                   │   │ │
│ │  └─────────────────────────────────────────────────────────┘   │ │
│ └────────────────────────────────────────────────────────────────┘ │
│                                                                     │
│ ┌────────────────────────────────────────────────────────────────┐ │
│ │  INPUT AREA                                                     │ │
│ │  ┌──────────────────────────────────────────────────┐ ┌──────┐ │ │
│ │  │ Type your message here...                        │ │ Send │ │ │
│ │  └──────────────────────────────────────────────────┘ └──────┘ │ │
│ │  Press Enter to send, Shift+Enter for new line                  │ │
│ └────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────┐
│  🔒 Your conversations are private. PII is automatically protected.│
└────────────────────────────────────────────────────────────────────┘
```

---

## 3. Backend Layer

### 3.1 Session Manager (session_manager.py)

The session manager maintains chat history in-memory, keyed by JWT user ID:

```python
class SessionManager:
    """
    Manages chat history for each user session in-memory.
    Uses JWT user ID as the session key.
    Thread-safe for concurrent access.
    """

    def __init__(self):
        self._sessions: Dict[str, List[Dict[str, str]]] = {}
        self._lock = Lock()

    def get_history(self, user_id: str) -> List[Dict[str, str]]:
        """Get chat history for a user."""
        with self._lock:
            history = self._sessions.get(user_id, [])
            return history.copy()  # Return copy to prevent modification

    def add_entry(self, user_id: str, query: str, answer: str) -> None:
        """Add a query-answer pair to user's chat history."""
        with self._lock:
            if user_id not in self._sessions:
                self._sessions[user_id] = []

            self._sessions[user_id].append({
                "query": query,    # Masked query (PII removed)
                "answer": answer   # LLM response
            })

    def clear_history(self, user_id: str) -> bool:
        """Clear chat history for a user."""
        with self._lock:
            if user_id in self._sessions:
                del self._sessions[user_id]
                return True
            return False

# Global singleton instance
session_manager = SessionManager()
```

### 3.2 Session Storage Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                      SESSION MANAGER                                 │
│                    (In-Memory Dictionary)                            │
│                                                                      │
│  _sessions = {                                                       │
│                                                                      │
│    "frontend-app": [  ◄─── JWT user ID (sub claim)                  │
│      {                                                               │
│        "query": "Help me with anger issues",      ◄─── Masked query │
│        "answer": "I understand you're dealing..." ◄─── LLM response │
│      },                                                              │
│      {                                                               │
│        "query": "Anger takes a toll on my life",  ◄─── Enhanced +   │
│        "answer": "It's completely valid to..."        Masked        │
│      },                                                              │
│      ...                                                             │
│    ],                                                                │
│                                                                      │
│    "user-abc123": [                                                  │
│      { "query": "...", "answer": "..." },                           │
│      ...                                                             │
│    ]                                                                 │
│  }                                                                   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    Thread Safety                             │   │
│  │  • All operations protected by threading.Lock()              │   │
│  │  • get_history() returns copy to prevent external mutation   │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 4. AI Services Layer

### 4.1 Service Pipeline Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    AI SERVICES PIPELINE                              │
│                                                                      │
│  Input: User Query                                                   │
│    │                                                                 │
│    ▼                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 1. QUERY ENHANCER (enhance_query.py)                         │   │
│  │                                                               │   │
│  │    Purpose: Resolve vague references using chat history       │   │
│  │    Model: GPT-5-nano                                          │   │
│  │                                                               │   │
│  │    Input:  "It takes a toll on my life"                      │   │
│  │    History: ["Help me with anger issues"]                     │   │
│  │    Output: "Anger takes a toll on my life"                   │   │
│  │    Reason: Resolved "It" to "Anger"                          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│    │                                                                 │
│    ▼                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 2. PII MASKER (masker.py)                                    │   │
│  │                                                               │   │
│  │    Purpose: Remove personally identifiable information        │   │
│  │    Engine: Microsoft Presidio                                 │   │
│  │                                                               │   │
│  │    Input:  "My email is john@example.com, help with anger"   │   │
│  │    Output: "My email is <EMAIL>, help with anger"            │   │
│  │                                                               │   │
│  │    Supported PII:                                             │   │
│  │    • PERSON      → <PERSON>                                  │   │
│  │    • EMAIL       → <EMAIL>                                   │   │
│  │    • Canadian SIN → <SIN>                                    │   │
│  │    • Pakistan CNIC → <CNIC>                                  │   │
│  │    • Credit Card → <CREDIT_CARD>                             │   │
│  └─────────────────────────────────────────────────────────────┘   │
│    │                                                                 │
│    ▼                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 3. SCOPE VALIDATOR (scope_validation.py)                     │   │
│  │                                                               │   │
│  │    Purpose: Ensure query is about mental health               │   │
│  │    Model: GPT-5-nano                                          │   │
│  │                                                               │   │
│  │    VALID: Emotional support, stress, anxiety, coping         │   │
│  │    INVALID: Medical diagnosis, coding, politics, finance      │   │
│  │                                                               │   │
│  │    Output: "VALID" or "INVALID"                              │   │
│  └─────────────────────────────────────────────────────────────┘   │
│    │                                                                 │
│    ▼                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 4. RESPONSE GENERATOR (final_response.py)                    │   │
│  │                                                               │   │
│  │    Purpose: Generate supportive mental health response        │   │
│  │    Model: GPT-5-nano (streaming enabled)                      │   │
│  │                                                               │   │
│  │    System Prompt includes:                                    │   │
│  │    • Empathetic, warm, non-judgmental tone                   │   │
│  │    • Practical coping strategies                              │   │
│  │    • Crisis hotline info for severe distress                  │   │
│  │    • Appropriate boundaries                                   │   │
│  └─────────────────────────────────────────────────────────────┘   │
│    │                                                                 │
│    ▼                                                                 │
│  Output: Streaming response (SSE format)                            │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.2 Query Enhancement (enhance_query.py)

```python
ENHANCE_SYSTEM_PROMPT = """You are a query enhancement assistant for a mental health chatbot.
Your job is to resolve vague references in the user's current query using context from their previous queries.

TASK:
Analyze the current query for vague references (pronouns like "it", "this", "that", "they",
or incomplete phrases). If found, replace them with the specific topic/concept from previous queries.

RULES:
1. ONLY resolve vague references - do not add unnecessary context
2. If the current query is already clear and specific, return it UNCHANGED
3. Do NOT answer the query - only enhance it
4. Keep the enhanced query natural and concise

OUTPUT FORMAT:
ENHANCED: <the enhanced query>
REASON: <brief explanation of what was resolved>
"""

async def enhance_query_with_history(
    current_query: str,
    chat_history: list[dict],
    query_id: str = "N/A"
) -> str:
    # Get only the last 3 user queries (not answers)
    recent_queries = [entry['query'] for entry in chat_history[-3:]]

    # Format previous queries as a numbered list
    previous_queries_text = "\n".join([
        f"{i}. {q}" for i, q in enumerate(recent_queries, 1)
    ])

    user_prompt = f"""PREVIOUS USER QUERIES:
{previous_queries_text}

CURRENT QUERY: {current_query}

ENHANCED QUERY:"""

    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": ENHANCE_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        reasoning_effort="minimal"
    )

    # Parse ENHANCED and REASON from response
    llm_response = response.choices[0].message.content.strip()
    # ... parsing logic ...

    return enhanced_query
```

### 4.3 PII Masker (masker.py)

```python
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Supported entity types
SUPPORTED_ENTITIES = ["PERSON", "EMAIL_ADDRESS", "CA_SIN", "PK_CNIC", "CREDIT_CARD"]

# Operator configurations for masking
OPERATORS = {
    "PERSON": OperatorConfig("replace", {"new_value": "<PERSON>"}),
    "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL>"}),
    "CA_SIN": OperatorConfig("replace", {"new_value": "<SIN>"}),
    "PK_CNIC": OperatorConfig("replace", {"new_value": "<CNIC>"}),
    "CREDIT_CARD": OperatorConfig("replace", {"new_value": "<CREDIT_CARD>"}),
}

def mask_pii(text: str) -> str:
    """
    Mask PII in text by replacing it with placeholder tokens.

    Example:
        >>> mask_pii("Contact John at john@email.com")
        'Contact <PERSON> at <EMAIL>'
    """
    analyzer = _get_analyzer()
    anonymizer = _get_anonymizer()

    # Detect PII entities
    results = analyzer.analyze(
        text=text.title(),  # Better NER detection
        language="en",
        entities=SUPPORTED_ENTITIES
    )

    if not results:
        return text

    # Mask detected PII
    anonymized = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=OPERATORS
    )

    return anonymized.text
```

### 4.4 Streaming Response Generator (final_response.py)

```python
async def _generate_streaming(query: str, query_id: str = "N/A") -> AsyncGenerator[str, None]:
    """Generate a streaming response."""
    import asyncio

    stream = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query}
        ],
        stream=True,
        reasoning_effort="low"
    )

    for chunk in stream:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            yield f"data: {content}\n\n"  # SSE format
            await asyncio.sleep(0)  # Prevent buffering

    yield "data: [DONE]\n\n"
```

---

## 5. Request Processing Pipeline

### 5.1 Complete Flow Diagram

```
┌─────────┐                                                              ┌─────────┐
│ Browser │                                                              │ OpenAI  │
└────┬────┘                                                              └────┬────┘
     │                                                                        │
     │  POST /api/query                                                       │
     │  { "query": "It affects my sleep", "streaming": true }                │
     │  Authorization: Bearer <JWT>                                           │
     │─────────────────────────────────────────────────────────────────────────────>
     │                                                                        │
     │                        ┌──────────────────────────────────────────────────┐
     │                        │              ROUTER (router.py)                   │
     │                        │                                                   │
     │                        │  1. Validate JWT token                           │
     │                        │     current_user = "frontend-app"                │
     │                        │                                                   │
     │                        │  2. Get chat history from SessionManager          │
     │                        │     history = [{"query": "Help with anger",...}] │
     │                        │                                                   │
     │                        │  3. Enhance query (if history exists)            │
     │                        │     ┌───────────────────────────────────────┐    │
     │                        │     │ enhance_query_with_history()          │    │
     │                        │     │                                       │────────>
     │                        │     │ Input: "It affects my sleep"          │    │ LLM
     │                        │     │ History: ["Help with anger"]          │<────────
     │                        │     │ Output: "Anger affects my sleep"      │    │
     │                        │     │ Reason: Resolved "It" to "Anger"      │    │
     │                        │     └───────────────────────────────────────┘    │
     │                        │                                                   │
     │                        │  4. Mask PII for storage                         │
     │                        │     masked = mask_pii(enhanced_query)            │
     │                        │     "Anger affects my sleep" (no PII)            │
     │                        │                                                   │
     │                        └──────────────────────────────────────────────────┘
     │                                              │
     │                                              ▼
     │                        ┌──────────────────────────────────────────────────┐
     │                        │           GENERATOR (generator.py)                │
     │                        │                                                   │
     │                        │  5. Mask PII in query for processing             │
     │                        │     ┌───────────────────────────────────────┐    │
     │                        │     │ mask_pii()                            │    │
     │                        │     │ Uses Microsoft Presidio               │    │
     │                        │     └───────────────────────────────────────┘    │
     │                        │                                                   │
     │                        │  6. Validate scope                                │
     │                        │     ┌───────────────────────────────────────┐    │
     │                        │     │ validate_scope()                      │────────>
     │                        │     │ Query: "Anger affects my sleep"       │    │ LLM
     │                        │     │ Result: VALID (mental health topic)   │<────────
     │                        │     └───────────────────────────────────────┘    │
     │                        │                                                   │
     │                        │  7. Generate streaming response                   │
     │                        │     ┌───────────────────────────────────────┐    │
     │                        │     │ generate_response(streaming=True)     │────────>
     │                        │     │                                       │    │ LLM
     │                        │     │ Yields: "data: I\n\n"                │<────────
     │                        │     │ Yields: "data:  understand\n\n"      │<────────
     │                        │     │ Yields: "data:  your\n\n"            │<────────
     │                        │     │ ...                                   │    │
     │                        │     │ Yields: "data: [DONE]\n\n"           │<────────
     │                        │     └───────────────────────────────────────┘    │
     │                        └──────────────────────────────────────────────────┘
     │                                              │
     │  SSE: data: I                               │
     │<─────────────────────────────────────────────
     │  SSE: data:  understand                     │
     │<─────────────────────────────────────────────
     │  SSE: data:  your                           │
     │<─────────────────────────────────────────────
     │  ...                                        │
     │  SSE: data: [DONE]                          │
     │<─────────────────────────────────────────────
     │                                              │
     │                        ┌──────────────────────────────────────────────────┐
     │                        │  8. Store in history (after stream completes)    │
     │                        │                                                   │
     │                        │  session_manager.add_entry(                       │
     │                        │      user_id="frontend-app",                      │
     │                        │      query="Anger affects my sleep",  # MASKED   │
     │                        │      answer="I understand your concern..."        │
     │                        │  )                                                │
     │                        └──────────────────────────────────────────────────┘
     │                                                                        │
```

### 5.2 Router Streaming Wrapper (router.py)

```python
async def streaming_with_history_storage(
    stream: AsyncGenerator[str, None],
    user_id: str,
    masked_query: str,
    query_id: str
) -> AsyncGenerator[str, None]:
    """
    Wrapper that streams response while accumulating it for history storage.
    """
    full_response = ""

    async for chunk in stream:
        # Extract content from SSE format for accumulation
        if chunk.startswith("data: ") and not chunk.startswith("data: [DONE]"):
            content = chunk[6:].rstrip("\n")
            full_response += content

        yield chunk  # Forward to client

    # After streaming completes, store masked query in history
    if full_response:
        session_manager.add_entry(user_id, masked_query, full_response)
```

---

## 6. Authentication Flow

### 6.1 JWT Token Structure

```
┌─────────────────────────────────────────────────────────────────────┐
│                         JWT TOKEN                                    │
│                                                                      │
│  Header (Base64):                                                    │
│  {                                                                   │
│    "alg": "HS256",                                                  │
│    "typ": "JWT"                                                     │
│  }                                                                   │
│                                                                      │
│  Payload (Base64):                                                   │
│  {                                                                   │
│    "sub": "frontend-app",    ◄─── User identifier (session key)     │
│    "exp": 1800354188         ◄─── Expiration timestamp              │
│  }                                                                   │
│                                                                      │
│  Signature:                                                          │
│  HMACSHA256(                                                         │
│    base64UrlEncode(header) + "." + base64UrlEncode(payload),        │
│    SECRET_KEY                                                        │
│  )                                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.2 Authentication Code (auth.py)

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    FastAPI dependency that validates the JWT token.
    Returns the subject (user identifier) from the token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject: str = payload.get("sub")
        if subject is None:
            raise credentials_exception
        return subject  # Returns "frontend-app" or other user ID
    except JWTError:
        raise credentials_exception
```

### 6.3 Authentication Flow Diagram

```
┌──────────┐          ┌──────────┐          ┌──────────┐
│ Frontend │          │  Router  │          │   Auth   │
└────┬─────┘          └────┬─────┘          └────┬─────┘
     │                     │                     │
     │  Request with       │                     │
     │  Authorization:     │                     │
     │  Bearer <token>     │                     │
     │────────────────────>│                     │
     │                     │                     │
     │                     │  Depends(security)  │
     │                     │────────────────────>│
     │                     │                     │
     │                     │                     │ Decode JWT
     │                     │                     │ Verify signature
     │                     │                     │ Check expiration
     │                     │                     │
     │                     │  current_user =     │
     │                     │  "frontend-app"     │
     │                     │<────────────────────│
     │                     │                     │
     │                     │  (or 401 if invalid)│
     │                     │                     │
```

---

## 7. Streaming Implementation

### 7.1 SSE (Server-Sent Events) Format

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SSE MESSAGE FORMAT                                │
│                                                                      │
│  Each message follows the format:                                    │
│                                                                      │
│    data: <content>\n\n                                              │
│                                                                      │
│  Example stream:                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ data: I                                                      │   │
│  │                                                              │   │
│  │ data:  understand                                            │   │
│  │                                                              │   │
│  │ data:  that                                                  │   │
│  │                                                              │   │
│  │ data:  you're                                                │   │
│  │                                                              │   │
│  │ data:  dealing                                               │   │
│  │                                                              │   │
│  │ data:  with                                                  │   │
│  │                                                              │   │
│  │ data:  anger                                                 │   │
│  │                                                              │   │
│  │ data: ...                                                    │   │
│  │                                                              │   │
│  │ data: [DONE]                                                 │   │
│  │                                                              │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  Frontend accumulates: "I understand that you're dealing with anger" │
└─────────────────────────────────────────────────────────────────────┘
```

### 7.2 Backend Streaming (final_response.py)

```python
async def _generate_streaming(query: str, query_id: str) -> AsyncGenerator[str, None]:
    stream = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[...],
        stream=True,
        reasoning_effort="low"
    )

    for chunk in stream:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            yield f"data: {content}\n\n"  # SSE format
            await asyncio.sleep(0)  # Yield control, prevent buffering

    yield "data: [DONE]\n\n"  # Signal completion
```

### 7.3 Frontend Streaming Consumer (script.js)

```javascript
const reader = response.body.getReader();
const decoder = new TextDecoder();
let fullText = '';

while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value, { stream: true });

    // Parse SSE format
    const lines = chunk.split('\n');
    for (const line of lines) {
        if (line.startsWith('data: ')) {
            const content = line.slice(6);  // Remove "data: "

            if (content === '[DONE]') continue;

            fullText += content;
            updateStreamingMessage(textElement, fullText);  // Update UI
        }
    }
}
```

---

## 8. Logging System

### 8.1 Log Configuration (main.py)

```python
# Log files
MAIN_LOG_FILE = "logs/app.log"
QUERY_LOG_FILE = "logs/queries.log"

# Format
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"

# Rotating file handler (10 MB max, 5 backups)
app_file_handler = RotatingFileHandler(
    MAIN_LOG_FILE,
    maxBytes=10*1024*1024,
    backupCount=5
)
```

### 8.2 Log Output Example

```
======================================================================
[05eb59e2] NEW QUERY RECEIVED
[05eb59e2] Timestamp: 2026-01-31 14:07:06
[05eb59e2] Authenticated User: frontend-app
[05eb59e2] Streaming: True
[05eb59e2] Query Length: 38 chars
[05eb59e2] ==================================================
[05eb59e2] 🔵 QUERY BEFORE MASKING:
[05eb59e2] hey can you help me with anger issues
[05eb59e2] ==================================================
[05eb59e2] 📜 CHAT HISTORY: Empty (new session)
[05eb59e2] ==================== MASKER START ====================
[05eb59e2] 🟢 QUERY AFTER MASKING:
[05eb59e2] hey can you help me with anger issues
[05eb59e2] ==================== MASKER END | Time: 2.003s ====================
[05eb59e2] ==================== VALIDATION START ====================
[05eb59e2] ✅ QUERY STATUS: VALID (In Scope)
[05eb59e2] ==================== VALIDATION END | Time: 2.628s ====================
[05eb59e2] ==================== ANSWER GENERATION START ====================
[05eb59e2] Final Response: Starting streaming request to OpenAI...
[05eb59e2] Final Response: Streaming completed (569 chunks, 2487 chars)
[05eb59e2] ==================== ANSWER GENERATION END | Time: 7.726s ====================
[05eb59e2] 💾 Stored MASKED query in chat history for user 'frontend-app'
[05eb59e2] 📊 User now has 1 history entries
======================================================================
```

---

## Summary

This Mental Health Chatbot implements a robust three-tier architecture:

1. **Frontend**: Accessible, calming UI with real-time streaming
2. **Backend**: Session management with JWT authentication
3. **AI Services**: Multi-stage pipeline (enhance → mask → validate → generate)

Key design decisions:
- **PII Protection**: All queries masked before storage
- **Context Awareness**: Query enhancement resolves vague references
- **Domain Focus**: Scope validation ensures mental health topics only
- **Real-time UX**: SSE streaming for token-by-token responses
- **Security**: JWT authentication, CORS, input validation
