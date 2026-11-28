/**
 * Mental Health Chatbot - Main Script
 *
 * Handles all user interactions, API communication, and UI updates.
 * Designed for sensitive mental health conversations with robust error handling.
 */

(function () {
    'use strict';

    // ============================================
    // DOM Element References
    // ============================================
    const elements = {
        chatForm: document.getElementById('chatForm'),
        userInput: document.getElementById('userInput'),
        sendButton: document.getElementById('sendButton'),
        chatMessages: document.getElementById('chatMessages'),
        botStatus: document.getElementById('botStatus'),
        errorToast: document.getElementById('errorToast'),
        errorMessage: document.getElementById('errorMessage'),
        closeToast: document.getElementById('closeToast')
    };

    // ============================================
    // Application State
    // ============================================
    const state = {
        isProcessing: false,
        toastTimeout: null
    };

    // ============================================
    // Utility Functions
    // ============================================

    /**
     * Log debug messages when DEBUG mode is enabled
     */
    function debug(...args) {
        if (CONFIG.DEBUG) {
            console.log('[MentalHealthChat]', ...args);
        }
    }

    /**
     * Escape HTML to prevent XSS attacks
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Format bot response text with proper HTML formatting
     * Preserves line breaks and creates paragraphs
     */
    function formatBotResponse(text) {
        if (!text) return '';

        // Split by double newlines for paragraphs
        const paragraphs = text.split(/\n\n+/);

        return paragraphs
            .map(para => {
                // Handle single line breaks within paragraphs
                const lines = para.split('\n');
                const formattedPara = lines
                    .map(line => escapeHtml(line.trim()))
                    .filter(line => line.length > 0)
                    .join('<br>');
                return formattedPara ? `<p>${formattedPara}</p>` : '';
            })
            .filter(p => p.length > 0)
            .join('');
    }

    /**
     * Scroll chat messages to the bottom smoothly
     */
    function scrollToBottom() {
        requestAnimationFrame(() => {
            elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
        });
    }

    /**
     * Auto-resize textarea based on content
     */
    function autoResizeTextarea() {
        const textarea = elements.userInput;
        textarea.style.height = 'auto';
        const newHeight = Math.min(textarea.scrollHeight, 150);
        textarea.style.height = `${newHeight}px`;
    }

    // ============================================
    // UI State Management
    // ============================================

    /**
     * Set the processing state - disables/enables input
     */
    function setProcessingState(isProcessing) {
        state.isProcessing = isProcessing;
        elements.userInput.disabled = isProcessing;
        elements.sendButton.disabled = isProcessing;

        if (isProcessing) {
            elements.botStatus.textContent = 'Thinking...';
            elements.botStatus.classList.add('typing');
        } else {
            elements.botStatus.textContent = 'Ready to help';
            elements.botStatus.classList.remove('typing');
        }
    }

    /**
     * Show error toast notification
     */
    function showError(message) {
        // Clear any existing timeout
        if (state.toastTimeout) {
            clearTimeout(state.toastTimeout);
        }

        elements.errorMessage.textContent = message;
        elements.errorToast.hidden = false;

        // Force reflow for animation
        elements.errorToast.offsetHeight;
        elements.errorToast.classList.add('show');

        // Auto-hide after 8 seconds
        state.toastTimeout = setTimeout(hideError, 8000);
    }

    /**
     * Hide error toast notification
     */
    function hideError() {
        elements.errorToast.classList.remove('show');

        // Wait for animation to complete before hiding
        setTimeout(() => {
            elements.errorToast.hidden = true;
        }, 300);

        if (state.toastTimeout) {
            clearTimeout(state.toastTimeout);
            state.toastTimeout = null;
        }
    }

    // ============================================
    // Message Rendering
    // ============================================

    /**
     * Create and append a user message to the chat
     */
    function addUserMessage(text) {
        const messageHtml = `
            <article class="message user-message" aria-label="Your message">
                <div class="message-content">
                    <div class="message-text">
                        <p>${escapeHtml(text)}</p>
                    </div>
                </div>
            </article>
        `;

        elements.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        scrollToBottom();
    }

    /**
     * Create and append a bot message to the chat
     */
    function addBotMessage(text) {
        const formattedText = formatBotResponse(text);

        const messageHtml = `
            <article class="message bot-message" aria-label="Bot response">
                <div class="message-avatar" aria-hidden="true">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" fill="currentColor"/>
                    </svg>
                </div>
                <div class="message-content">
                    <div class="message-text">
                        ${formattedText}
                    </div>
                </div>
            </article>
        `;

        elements.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        scrollToBottom();
    }

    /**
     * Create an empty bot message for streaming and return the text container
     */
    function createStreamingBotMessage() {
        const messageId = 'streaming-message-' + Date.now();

        const messageHtml = `
            <article class="message bot-message" id="${messageId}" aria-label="Bot response">
                <div class="message-avatar" aria-hidden="true">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" fill="currentColor"/>
                    </svg>
                </div>
                <div class="message-content">
                    <div class="message-text" id="${messageId}-text"></div>
                </div>
            </article>
        `;

        elements.chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        scrollToBottom();

        return document.getElementById(`${messageId}-text`);
    }

    /**
     * Append text chunk to streaming message and format it
     */
    function updateStreamingMessage(textElement, fullText) {
        textElement.innerHTML = formatBotResponse(fullText);
        scrollToBottom();
    }

    /**
     * Show typing indicator while waiting for response
     */
    function showTypingIndicator() {
        const indicatorHtml = `
            <div class="typing-indicator" id="typingIndicator" aria-label="Bot is typing">
                <div class="message-avatar" aria-hidden="true">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" fill="currentColor"/>
                    </svg>
                </div>
                <div class="typing-bubble">
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
            </div>
        `;

        elements.chatMessages.insertAdjacentHTML('beforeend', indicatorHtml);
        scrollToBottom();
    }

    /**
     * Remove typing indicator from chat
     */
    function removeTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.remove();
        }
    }

    // ============================================
    // API Communication
    // ============================================

    /**
     * Get user-friendly error message based on error type
     */
    function getErrorMessage(error, status) {
        // Network/connection errors
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            return 'Unable to connect to the chatbot service. Please ensure the backend is running.';
        }

        // Timeout errors
        if (error.name === 'AbortError') {
            return 'Request timed out. Please check your connection and try again.';
        }

        // HTTP status-based errors
        switch (status) {
            case 401:
                return 'Authentication failed. Please check your JWT token configuration.';
            case 403:
                return 'Access denied. Your token may not have the required permissions.';
            case 429:
                return 'Too many requests. Please wait a moment before trying again.';
            case 500:
            case 502:
            case 503:
            case 504:
                return 'The service is currently unavailable. Please try again in a moment.';
            default:
                // If we have a specific error message from the backend
                if (error.message && !error.message.includes('HTTP')) {
                    return error.message;
                }
                return 'An unexpected error occurred. Please try again.';
        }
    }

    /**
     * Send query to the backend API with streaming support
     */
    async function sendQueryStreaming(userQuery, textElement) {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), CONFIG.API_TIMEOUT);

        try {
            debug('Sending streaming query:', userQuery);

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

            clearTimeout(timeoutId);

            // Handle non-OK responses
            if (!response.ok) {
                let errorMessage = '';
                try {
                    const errorData = await response.json();
                    errorMessage = errorData.message || errorData.detail || '';
                } catch {
                    // Response body might not be JSON
                }

                const error = new Error(errorMessage || `HTTP ${response.status}`);
                error.status = response.status;
                throw error;
            }

            // Read the stream
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let fullText = '';

            while (true) {
                const { done, value } = await reader.read();

                if (done) {
                    debug('Stream complete');
                    break;
                }

                // Decode the chunk
                const chunk = decoder.decode(value, { stream: true });
                debug('Received chunk:', chunk);

                // Parse SSE format: "data: content\n\n"
                const lines = chunk.split('\n');
                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const content = line.slice(6); // Remove "data: " prefix

                        // Check for end signal
                        if (content === '[DONE]') {
                            debug('Received [DONE] signal');
                            continue;
                        }

                        // Append content to full text
                        fullText += content;

                        // Update the streaming message
                        updateStreamingMessage(textElement, fullText);
                    }
                }
            }

            return fullText;

        } catch (error) {
            clearTimeout(timeoutId);
            debug('Streaming error:', error);

            // Re-throw with enhanced error information
            const enhancedError = new Error(getErrorMessage(error, error.status));
            enhancedError.originalError = error;
            throw enhancedError;
        }
    }

    // ============================================
    // Message Handling
    // ============================================

    /**
     * Handle form submission - send user message with streaming
     */
    async function handleSubmit(event) {
        event.preventDefault();

        // Get and validate user input
        const userMessage = elements.userInput.value.trim();

        if (!userMessage) {
            return; // Silently ignore empty messages
        }

        if (state.isProcessing) {
            return; // Prevent multiple submissions
        }

        // Clear input and reset textarea height
        elements.userInput.value = '';
        elements.userInput.style.height = 'auto';

        // Display user message
        addUserMessage(userMessage);

        // Set processing state and show typing indicator
        setProcessingState(true);
        showTypingIndicator();

        try {
            // Remove typing indicator before starting stream
            removeTypingIndicator();

            // Create streaming message container
            const textElement = createStreamingBotMessage();

            // Update status to show streaming
            elements.botStatus.textContent = 'Responding...';

            // Send query and stream response
            const fullResponse = await sendQueryStreaming(userMessage, textElement);

            if (!fullResponse) {
                updateStreamingMessage(textElement, 'I received your message but couldn\'t generate a response. Please try again.');
            }

            debug('Full response received:', fullResponse);

        } catch (error) {
            // Remove typing indicator if still present
            removeTypingIndicator();

            // Show error toast
            showError(error.message);

            // Add error message to chat for context
            addBotMessage('I apologize, but I encountered an issue processing your request. Please try again.');

        } finally {
            // Reset processing state
            setProcessingState(false);

            // Focus back on input
            elements.userInput.focus();
        }
    }

    /**
     * Handle keyboard shortcuts in textarea
     */
    function handleKeydown(event) {
        // Submit on Enter (without Shift)
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            elements.chatForm.dispatchEvent(new Event('submit'));
        }
    }

    // ============================================
    // Initialization
    // ============================================

    /**
     * Validate configuration
     */
    function validateConfig() {
        if (!CONFIG.JWT_TOKEN || CONFIG.JWT_TOKEN === 'YOUR_JWT_TOKEN_HERE') {
            showError('Please configure your JWT token in config.js before using the chatbot.');
            return false;
        }

        if (!CONFIG.API_BASE_URL) {
            showError('API base URL is not configured. Please check config.js.');
            return false;
        }

        return true;
    }

    /**
     * Initialize the application
     */
    function init() {
        debug('Initializing Mental Health Chatbot...');

        // Validate configuration
        validateConfig();

        // Set up event listeners
        elements.chatForm.addEventListener('submit', handleSubmit);
        elements.userInput.addEventListener('keydown', handleKeydown);
        elements.userInput.addEventListener('input', autoResizeTextarea);
        elements.closeToast.addEventListener('click', hideError);

        // Focus on input field
        elements.userInput.focus();

        debug('Initialization complete');
    }

    // Start the application when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
