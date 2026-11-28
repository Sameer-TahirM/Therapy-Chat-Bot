# Mental Health Chatbot - Architecture Overview

A comprehensive mental health support chatbot built with a modern three-tier architecture: Frontend, Backend, and AI Services.

---

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER BROWSER                                    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         FRONTEND                                     │    │
│  │              (HTML + CSS + Vanilla JavaScript)                       │    │
│  │                                                                      │    │
│  │   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐        │    │
│  │   │  Chat UI │   │ Streaming│   │   JWT    │   │  Config  │        │    │
│  │   │          │   │  Handler │   │   Auth   │   │          │        │    │
│  │   └──────────┘   └──────────┘   └──────────┘   └──────────┘        │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ HTTP/SSE (Streaming)
                                      │ Authorization: Bearer JWT
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              FASTAPI SERVER                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                          BACKEND                                     │    │
│  │                   (Session & History Management)                     │    │
│  │                                                                      │    │
│  │   ┌──────────────────────┐   ┌──────────────────────┐              │    │
│  │   │   Session Manager    │   │     JWT Validator    │              │    │
│  │   │  (In-Memory Store)   │   │                      │              │    │
│  │   └──────────────────────┘   └──────────────────────┘              │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                      │                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        AI SERVICES                                   │    │
│  │                                                                      │    │
│  │   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐        │    │
│  │   │  Query   │   │   PII    │   │  Scope   │   │ Response │        │    │
│  │   │ Enhancer │   │  Masker  │   │ Validator│   │Generator │        │    │
│  │   │  (LLM)   │   │(Presidio)│   │  (LLM)   │   │  (LLM)   │        │    │
│  │   └──────────┘   └──────────┘   └──────────┘   └──────────┘        │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ API Calls
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           EXTERNAL SERVICES                                  │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                         OpenAI API                                   │   │
│   │                     (GPT-5-nano Model)                               │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | HTML5, CSS3, Vanilla JS | User interface |
| **Backend** | Python, FastAPI | API server, session management |
| **AI Services** | OpenAI GPT-5-nano | Query enhancement, validation, response generation |
| **PII Protection** | Microsoft Presidio | Mask sensitive information |
| **Authentication** | JWT (JSON Web Tokens) | Secure API access |

---

## Component Overview

### 1. Frontend Layer

The frontend provides a calming, accessible chat interface designed for sensitive mental health conversations.

```
frontend/
├── index.html      # Main HTML structure
├── styles.css      # Calming color palette & responsive design
├── script.js       # API integration & streaming handler
└── config.js       # JWT token & API configuration
```

**Key Features:**
- Real-time streaming responses (Server-Sent Events)
- Automatic textarea resizing
- Crisis information banner
- Accessible UI with ARIA labels
- Error handling with toast notifications

---

### 2. Backend Layer

The backend manages user sessions and chat history, acting as the orchestration layer between frontend and AI services.

```
backend/
├── __init__.py
└── session_manager.py    # In-memory chat history per user
```

**Key Features:**
- Session management using JWT user ID
- In-memory chat history storage (unlimited entries)
- Thread-safe concurrent access
- History retrieval and clearing APIs

---

### 3. AI Services Layer

The AI services process user queries through a sophisticated pipeline to ensure safe, relevant, and helpful responses.

```
services/
├── enhance_query.py      # Resolve vague references using history
├── masker.py             # PII detection and masking
├── scope_validation.py   # Mental health domain validation
├── final_response.py     # LLM response generation
└── generator.py          # Pipeline orchestrator
```

**Key Features:**
- Query enhancement with conversation context
- PII masking (names, emails, SSN, etc.)
- Scope validation (mental health domain only)
- Streaming response generation

---

## Request Flow Diagram

```
┌──────────┐          ┌──────────┐          ┌──────────┐          ┌──────────┐
│  User    │          │ Frontend │          │ Backend  │          │    AI    │
│          │          │          │          │          │          │ Services │
└────┬─────┘          └────┬─────┘          └────┬─────┘          └────┬─────┘
     │                     │                     │                     │
     │  Types message      │                     │                     │
     │────────────────────>│                     │                     │
     │                     │                     │                     │
     │                     │  POST /api/query    │                     │
     │                     │  {query, streaming} │                     │
     │                     │────────────────────>│                     │
     │                     │                     │                     │
     │                     │                     │  Get chat history   │
     │                     │                     │  (by user ID)       │
     │                     │                     │─────────┐           │
     │                     │                     │         │           │
     │                     │                     │<────────┘           │
     │                     │                     │                     │
     │                     │                     │  1. Enhance Query   │
     │                     │                     │────────────────────>│
     │                     │                     │                     │
     │                     │                     │  2. Mask PII        │
     │                     │                     │────────────────────>│
     │                     │                     │                     │
     │                     │                     │  3. Validate Scope  │
     │                     │                     │────────────────────>│
     │                     │                     │                     │
     │                     │                     │  4. Generate Response
     │                     │                     │────────────────────>│
     │                     │                     │                     │
     │                     │  SSE: data: token   │<────────────────────│
     │                     │<────────────────────│  (streaming)        │
     │                     │                     │                     │
     │  Display tokens     │                     │  5. Store in history│
     │<────────────────────│                     │─────────┐           │
     │  (real-time)        │                     │         │           │
     │                     │                     │<────────┘           │
     │                     │                     │                     │
```

---

## Data Flow Summary

1. **User Input** → Frontend sends query to Backend
2. **Authentication** → JWT token validated
3. **History Retrieval** → Backend fetches user's chat history
4. **Query Enhancement** → Vague references resolved using context
5. **PII Masking** → Sensitive data replaced with tokens
6. **Scope Validation** → Query checked for mental health relevance
7. **Response Generation** → LLM generates supportive response
8. **Streaming** → Response streamed token-by-token to frontend
9. **History Storage** → Masked query + response saved

---

## Security Features

| Feature | Implementation |
|---------|----------------|
| **Authentication** | JWT Bearer tokens with expiration |
| **PII Protection** | Microsoft Presidio masks names, emails, SSN, etc. |
| **Domain Restriction** | Scope validator ensures mental health topics only |
| **CORS** | Configured for cross-origin requests |
| **Input Validation** | Pydantic models validate all requests |

---

## File Structure

```
CadProj/
├── main.py                 # FastAPI application entry point
├── router.py               # API route handlers
├── auth.py                 # JWT authentication
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
│
├── backend/                # Session management layer
│   ├── __init__.py
│   └── session_manager.py
│
├── services/               # AI processing pipeline
│   ├── __init__.py
│   ├── enhance_query.py
│   ├── masker.py
│   ├── scope_validation.py
│   ├── final_response.py
│   └── generator.py
│
├── frontend/               # Web interface
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   └── config.js
│
└── logs/                   # Application logs
    ├── app.log
    └── queries.log
```

---

## Quick Start

```bash
# Start the backend
python main.py

# Serve the frontend (separate terminal)
cd frontend && python -m http.server 3000

# Open http://localhost:3000 in browser
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/query` | Send a chat message |
| `GET` | `/api/history` | Retrieve chat history |
| `DELETE` | `/api/history` | Clear chat history |
| `GET` | `/` | Health check |

---

*For detailed implementation with code snippets, see [ARCHITECTURE_DETAILED.md](./ARCHITECTURE_DETAILED.md)*
