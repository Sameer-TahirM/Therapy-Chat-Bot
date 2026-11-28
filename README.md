# Therapy Chat Bot

An AI-powered mental health support chatbot. Users chat with it in the browser and get supportive, real-time (streamed) responses. Behind the scenes, every message passes through a safety pipeline that **removes personal information** and **keeps the conversation focused on mental health** before an answer is generated.

> ⚠️ **Disclaimer:** This chatbot is a support tool, not a replacement for a licensed mental health professional. If you or someone you know is in crisis, contact local emergency services or a crisis helpline immediately.

---

## Features

- 💬 **Real-time streaming chat**: responses appear word by word (Server-Sent Events)
- 🔒 **PII masking**: names, emails, phone numbers, credit cards, SSNs, Canadian SINs and Pakistani CNICs are masked with [Microsoft Presidio](https://microsoft.github.io/presidio/) before anything is stored
- 🎯 **Scope validation**: an LLM check makes sure questions are about mental health; off-topic questions are politely declined
- 🧠 **Conversation memory**: follow-up questions like *"what about that?"* are rewritten using the chat history so the bot understands context
- 🔑 **JWT authentication**: every API request requires a valid Bearer token
- 📝 **Detailed logging**: every step of the pipeline is logged to the console, `logs/app.log` and `logs/queries.log`
- 🎨 **Calm, accessible UI**: crisis info banner, ARIA labels, responsive design

---

## Screenshots

### Chat window
The welcome screen, with a crisis-support banner at the top and a privacy notice.

<p align="center">
  <img src="screenshots/basic-layout-chat-window.png" alt="Chat window with crisis banner and welcome message" width="600">
</p>

### Asking for support
A user asks for help calming their nerves before a meeting, and the bot streams back practical, supportive techniques.

<p align="center">
  <img src="screenshots/simple-query-1.png" alt="Bot responding to a request for help with pre-meeting nerves" width="600">
</p>

---

## Repository Layout

This repo uses **separate branches** for each part of the project:

| Branch | Contents |
|--------|----------|
| [`main`](../../tree/main) | This README (project overview) |
| [`backend`](../../tree/backend) | FastAPI server, AI pipeline, auth, session management |
| [`frontend`](../../tree/frontend) | HTML / CSS / vanilla JavaScript chat interface |

---

## How It Works

```
┌──────────────┐   POST /api/query    ┌──────────────────────────────────────────────┐
│   Frontend   │  Bearer <JWT token>  │                FastAPI Backend               │
│  (Browser)   │ ───────────────────► │                                              │
│              │                      │  1. Validate JWT token                       │
│              │                      │  2. Load the user's chat history             │
│              │                      │  3. Enhance query using history   (OpenAI)   │
│              │                      │  4. Mask personal info (PII)      (Presidio) │
│              │                      │  5. Validate mental-health scope  (OpenAI)   │
│              │  ◄── streamed tokens │  6. Generate supportive response  (OpenAI)   │
│              │       (SSE)          │  7. Save masked query + answer to history    │
└──────────────┘                      └──────────────────────────────────────────────┘
```

| Step | File (backend branch) | What it does |
|------|----------------------|--------------|
| Auth | `auth.py` | Verifies the JWT and extracts the user ID |
| Routing | `router.py` | API endpoints; wires the pipeline together |
| Query enhancement | `services/enhance_query.py` | Resolves vague follow-ups using previous messages |
| PII masking | `services/masker.py` | Detects and replaces personal data with placeholders |
| Scope validation | `services/scope_validation.py` | Classifies the query as in-scope or out-of-scope |
| Response generation | `services/final_response.py` | Calls the LLM and streams the answer |
| Orchestration | `services/generator.py` | Runs validation → generation in order |
| Sessions | `backend/session_manager.py` | Thread-safe, in-memory chat history per user |
| Logging | `logging_config.py` | UTF-8 safe console + rotating file logs |

### Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Backend | Python 3.11, FastAPI, Uvicorn |
| AI | OpenAI API |
| PII protection | Microsoft Presidio + spaCy (`en_core_web_lg`) |
| Auth | JWT (`python-jose`) |

---

## Getting Started

### Prerequisites

- **Python 3.11+**
- **Git**
- An **OpenAI API key**: https://platform.openai.com/api-keys

### 1. Clone both branches

```bash
# Backend
git clone -b backend https://github.com/Sameer-TahirM/Therapy-Chat-Bot.git TherapyChatBot
cd TherapyChatBot

# Frontend (cloned into a "frontend" folder inside the backend folder)
git clone -b frontend https://github.com/Sameer-TahirM/Therapy-Chat-Bot.git frontend
```

### 2. Set up the backend

```bash
# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download the spaCy language model used for PII detection
python -m spacy download en_core_web_lg
```

### 3. Configure environment variables

Copy the template and fill in your values:

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

The two **required** values are:

```env
OPENAI_API_KEY=sk-...your-key...
SECRET_KEY=any-long-random-string-at-least-32-characters
```

> Tip: generate a strong secret with `python -c "import secrets; print(secrets.token_hex(32))"`

### 4. Generate a JWT token for the frontend

```bash
python generate_token.py
```

Copy the token it prints (valid for 1 year).

### 5. Configure the frontend

```bash
# Windows
copy frontend\config.example.js frontend\config.js
# macOS / Linux
cp frontend/config.example.js frontend/config.js
```

Open `frontend/config.js` and paste your token:

```js
JWT_TOKEN: 'paste-your-token-here',
```

> `.env` and `frontend/config.js` are git-ignored, so your secrets are never committed.

### 6. Run it

**Terminal 1: backend**
```bash
python main.py
```
The API runs at http://localhost:8000 (interactive docs at http://localhost:8000/docs).

**Terminal 2: frontend**
```bash
cd frontend
python -m http.server 3000
```

Open **http://localhost:3000** in your browser and start chatting. 🎉

---

## API Endpoints

All `/api/*` endpoints require the header `Authorization: Bearer <token>`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/query` | Send a message: `{ "query": "...", "streaming": true }` |
| `GET` | `/api/history` | Get the current user's chat history |
| `DELETE` | `/api/history` | Clear the current user's chat history |

Example:

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"query": "How can I manage anxiety before exams?", "streaming": false}'
```

---

## Logs

When the backend is running, every query is traced through the pipeline:

```
2026-11-28 19:20:59 | INFO     | services.scope_validation | ❌ Query is INVALID - outside mental health scope
2026-11-28 19:20:59 | INFO     | query                     | [f0f7466c] ==================== ANSWER GENERATION START ====================
2026-11-28 19:21:02 | INFO     | query                     | [f0f7466c] Final Response: Streaming completed (215 chunks, 867 chars)
```

| File | Contents |
|------|----------|
| Console | INFO-level logs from every module |
| `logs/app.log` | All logs (DEBUG and above), rotated at 10 MB |
| `logs/queries.log` | Step-by-step trace of each query through the pipeline |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `401 Unauthorized` / "Authentication failed" | Regenerate the token with `python generate_token.py`; make sure `SECRET_KEY` in `.env` hasn't changed since the token was made |
| "Please configure your JWT token" banner | You haven't replaced `YOUR_JWT_TOKEN_HERE` in `frontend/config.js` |
| Frontend can't reach the backend | Check the backend is running on port 8000 and `API_BASE_URL` in `config.js` matches |
| Error about `en_core_web_lg` | Run `python -m spacy download en_core_web_lg` |
| OpenAI errors | Check `OPENAI_API_KEY` in `.env` and that your account has credit |

---

## Notes & Limitations

- Chat history is stored **in memory**, so it is cleared when the server restarts.
- The frontend uses a single static token, so all browser users share one history. Fine for local/demo use; a production deployment should add a real login flow.

---

## Author

**Sameer Tahir**: [@Sameer-TahirM](https://github.com/Sameer-TahirM)
