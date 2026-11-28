# Mental Health Support Chatbot - Frontend

A calming, professional web interface for a mental health support chatbot. This frontend connects to a FastAPI backend to provide mental wellness guidance and support.

## Features

- Clean, calming design appropriate for sensitive mental health conversations
- Real-time chat interface with typing indicators
- Robust error handling with user-friendly messages
- Crisis information and safety disclaimers prominently displayed
- Fully responsive design (desktop and mobile)
- Accessible UI with ARIA labels and keyboard navigation

## File Structure

```
frontend/
├── index.html    # Main HTML structure
├── styles.css    # All styling (calming color palette)
├── script.js     # API integration & interaction logic
├── config.js     # Configuration (JWT token & API URL)
└── README.md     # This file
```

## Setup Instructions

### 1. Configure JWT Token

Open `config.js` and replace the placeholder token with your actual JWT token:

```javascript
const CONFIG = {
    API_BASE_URL: 'http://localhost:8000',
    JWT_TOKEN: 'your-actual-jwt-token-here',  // Replace this
    API_TIMEOUT: 30000,
    DEBUG: false
};
```

### 2. Generate JWT Token

To generate a JWT token from your backend:

**Option A: Using the Backend API**
```bash
# If your backend has a login/token endpoint:
curl -X POST http://localhost:8000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

**Option B: Using Python Script**
```python
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-backend-secret-key"  # Must match backend

payload = {
    "sub": "user_id",
    "exp": datetime.utcnow() + timedelta(days=7)
}

token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
print(token)
```

**Option C: Check Backend Documentation**
Refer to your FastAPI backend documentation for the specific token generation method.

### 3. Start the Backend

Ensure your FastAPI backend is running on port 8000:

```bash
# Navigate to backend directory
cd ../backend

# Start the server (example commands)
uvicorn main:app --reload --port 8000
# or
python main.py
```

### 4. Open the Frontend

**Option A: Direct File Access**
Simply open `index.html` in your web browser:
- Double-click the file, or
- Right-click → Open with → Browser

**Option B: Using a Local Server (Recommended)**

Using Python:
```bash
cd frontend
python -m http.server 3000
# Open http://localhost:3000
```

Using Node.js:
```bash
npx serve frontend -p 3000
# Open http://localhost:3000
```

Using VS Code:
- Install "Live Server" extension
- Right-click `index.html` → "Open with Live Server"

## Testing Checklist

### Basic Flow
- [ ] Send a valid mental health query
- [ ] Verify response displays correctly
- [ ] Confirm typing indicator appears during wait
- [ ] Check auto-scroll to new messages

### Error Handling
- [ ] Stop backend → send message (should show connection error)
- [ ] Use invalid JWT token (should show auth error)
- [ ] Send message while processing (should be blocked)

### Edge Cases
- [ ] Empty message submission (should be blocked)
- [ ] Very long message (should handle gracefully)
- [ ] Multiple rapid Enter presses (should be prevented)
- [ ] Shift+Enter for new line (should work)

### Responsive Design
- [ ] Test on desktop (1200px+)
- [ ] Test on tablet (768px)
- [ ] Test on mobile (375px)

## Troubleshooting

### "Unable to connect to the chatbot service"
- **Cause**: Backend is not running or unreachable
- **Solution**:
  1. Verify backend is running: `curl http://localhost:8000/health`
  2. Check the port matches `CONFIG.API_BASE_URL`
  3. Ensure no firewall is blocking the connection

### "Authentication failed"
- **Cause**: JWT token is invalid or expired
- **Solution**:
  1. Generate a new JWT token
  2. Verify the token hasn't expired
  3. Check the secret key matches between frontend config and backend
  4. Ensure the token is copied correctly (no extra spaces)

### "Request timed out"
- **Cause**: Backend is taking too long to respond
- **Solution**:
  1. Check backend logs for errors
  2. The LLM may be slow; wait and retry
  3. Increase `API_TIMEOUT` in config.js if needed

### "CORS Error" (in browser console)
- **Cause**: Backend CORS is not configured properly
- **Solution**: Add CORS middleware to your FastAPI backend:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Messages Not Displaying
- **Cause**: JavaScript error or DOM issue
- **Solution**:
  1. Open browser DevTools (F12) → Console
  2. Set `CONFIG.DEBUG = true` for detailed logs
  3. Check for JavaScript errors

### Styling Issues
- **Cause**: CSS not loading or cached
- **Solution**:
  1. Hard refresh: Ctrl+Shift+R (Cmd+Shift+R on Mac)
  2. Clear browser cache
  3. Check file paths are correct

## API Reference

### Endpoint
```
POST http://localhost:8000/api/query
```

### Headers
```
Content-Type: application/json
Authorization: Bearer {jwt_token}
```

### Request Body
```json
{
    "query": "How can I manage stress?",
    "streaming": false
}
```

### Success Response
```json
{
    "success": true,
    "message": "Query processed successfully",
    "response": "Here are some strategies for managing stress...",
    "is_valid_query": true
}
```

### Error Response
```json
{
    "success": false,
    "message": "Error description",
    "detail": "Detailed error information"
}
```

## Customization

### Colors
Edit CSS custom properties in `styles.css`:
```css
:root {
    --color-primary: #4a90e2;      /* Main accent color */
    --color-secondary: #26a69a;    /* Secondary accent */
    --color-background: #f5f7fa;   /* Page background */
    /* ... more variables */
}
```

### Typography
Change the font family in `index.html`:
```html
<link href="https://fonts.googleapis.com/css2?family=YourFont:wght@400;500;600&display=swap" rel="stylesheet">
```

And update `styles.css`:
```css
:root {
    --font-family: 'YourFont', sans-serif;
}
```

### Timeout
Adjust API timeout in `config.js`:
```javascript
API_TIMEOUT: 60000  // 60 seconds
```

## Future Enhancements (Not Implemented)

- Conversation history persistence
- Multi-user support with authentication UI
- Theme customization (dark mode)
- Voice input integration
- Session management
- Export conversation feature
- Offline support with service workers

## Browser Support

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## License

This project is part of the Mental Health Chatbot POC.

---

**Important**: This chatbot provides information and support but is not a substitute for professional mental health care. If you're experiencing a crisis, please contact emergency services or a mental health professional immediately.
