/**
 * Mental Health Chatbot - Configuration (TEMPLATE)
 *
 * Copy this file to config.js and put your real JWT token in it.
 * config.js is git-ignored so the token never gets committed.
 * Generate a token with: python generate_token.py
 */

const CONFIG = {
    // API endpoint base URL - update if backend runs on different port
    API_BASE_URL: 'http://localhost:8000',

    // JWT Authentication token
    JWT_TOKEN: 'YOUR_JWT_TOKEN_HERE',

    // Request timeout in milliseconds (30 seconds)
    // LLM responses may take 5-15 seconds, so we allow extra buffer
    API_TIMEOUT: 30000,

    // Debug mode - set to true to enable console logging
    DEBUG: true
};

// Freeze config to prevent accidental modifications
Object.freeze(CONFIG);
