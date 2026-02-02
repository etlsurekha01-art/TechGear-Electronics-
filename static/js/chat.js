// API Configuration
const API_BASE_URL = window.location.origin;
const CHAT_ENDPOINT = `${API_BASE_URL}/chat`;
const HEALTH_ENDPOINT = `${API_BASE_URL}/health`;

// DOM Elements
const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const charCount = document.getElementById('char-count');
const connectionStatus = document.getElementById('connection-status');
const loadingIndicator = document.getElementById('loading-indicator');

// State
let isLoading = false;
let sessionId = null;  // Store session ID for conversation continuity

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
    setupEventListeners();
    adjustTextareaHeight();
});

// Event Listeners
function setupEventListeners() {
    // Character counter
    userInput.addEventListener('input', () => {
        const length = userInput.value.length;
        charCount.textContent = `${length}/1000`;
        adjustTextareaHeight();
    });

    // Auto-resize textarea
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(e);
        }
    });
}

// Adjust textarea height
function adjustTextareaHeight() {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + 'px';
}

// Check server health
async function checkHealth() {
    try {
        const response = await fetch(HEALTH_ENDPOINT);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            connectionStatus.textContent = 'Connected';
            connectionStatus.parentElement.querySelector('.status-dot').style.background = '#10B981';
        } else {
            connectionStatus.textContent = 'Issues Detected';
            connectionStatus.parentElement.querySelector('.status-dot').style.background = '#F59E0B';
        }
    } catch (error) {
        connectionStatus.textContent = 'Offline';
        connectionStatus.parentElement.querySelector('.status-dot').style.background = '#EF4444';
        console.error('Health check failed:', error);
    }
}

// Send message
async function sendMessage(event) {
    event.preventDefault();
    
    const query = userInput.value.trim();
    
    if (!query || isLoading) {
        return;
    }

    // Disable input
    isLoading = true;
    sendBtn.disabled = true;
    userInput.disabled = true;

    // Add user message
    addMessage(query, 'user');

    // Clear input
    userInput.value = '';
    charCount.textContent = '0/1000';
    adjustTextareaHeight();

    // Show typing indicator
    const typingId = addTypingIndicator();

    try {
        // Include session ID in request if available
        const requestBody = { query };
        if (sessionId) {
            requestBody.session_id = sessionId;
        }
        
        const response = await fetch(CHAT_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // Store session ID for follow-up questions
        if (data.session_id) {
            sessionId = data.session_id;
            console.log('Session ID:', sessionId);
        }

        // Remove typing indicator
        removeTypingIndicator(typingId);

        // Add bot response
        addMessage(
            data.response,
            'bot',
            {
                category: data.category,
                confidence: data.confidence,
                timestamp: data.timestamp
            }
        );

    } catch (error) {
        console.error('Error:', error);
        removeTypingIndicator(typingId);
        addMessage(
            '❌ Sorry, I encountered an error. Please try again or contact support@techgear.com.',
            'bot',
            { category: 'error', confidence: 0 }
        );
    } finally {
        // Re-enable input
        isLoading = false;
        sendBtn.disabled = false;
        userInput.disabled = false;
        userInput.focus();
    }
}

// Quick query
function sendQuickQuery(query) {
    userInput.value = query;
    const event = new Event('submit');
    chatForm.dispatchEvent(event);
}

// Add message to chat
function addMessage(text, sender, metadata = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;

    const avatarDiv = document.createElement('div');
    avatarDiv.className = `message-avatar ${sender}-avatar`;
    avatarDiv.textContent = sender === 'bot' ? '🤖' : '👤';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';

    // Format message text
    const formattedText = formatMessage(text);
    bubbleDiv.innerHTML = formattedText;

    // Add metadata for bot messages
    if (sender === 'bot' && metadata.category) {
        const metaDiv = document.createElement('div');
        metaDiv.style.marginTop = '8px';
        metaDiv.style.fontSize = '12px';
        metaDiv.style.opacity = '0.8';

        const categoryBadge = getCategoryBadge(metadata.category);
        metaDiv.innerHTML = categoryBadge;

        if (metadata.confidence) {
            const confidenceBar = getConfidenceIndicator(metadata.confidence);
            metaDiv.innerHTML += confidenceBar;
        }

        bubbleDiv.appendChild(metaDiv);
    }

    const timeSpan = document.createElement('span');
    timeSpan.className = 'message-time';
    timeSpan.textContent = formatTime(metadata.timestamp);

    contentDiv.appendChild(bubbleDiv);
    contentDiv.appendChild(timeSpan);

    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(contentDiv);

    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

// Format message text
function formatMessage(text) {
    // Convert line breaks
    text = text.replace(/\n/g, '<br>');
    
    // Convert bullet points
    text = text.replace(/• /g, '<br>• ');
    
    // Convert numbered lists
    text = text.replace(/(\d+)\. /g, '<br>$1. ');
    
    // Bold text between **
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Italic text between *
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    // Links
    text = text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank">$1</a>');
    
    // Email addresses
    text = text.replace(/([a-zA-Z0-9._-]+@[a-zA-Z0-9._-]+\.[a-zA-Z0-9_-]+)/gi, '<a href="mailto:$1">$1</a>');
    
    return text;
}

// Get category badge
function getCategoryBadge(category) {
    const badges = {
        'products': '<span class="message-badge badge-products">📱 Products</span>',
        'returns': '<span class="message-badge badge-returns">🔄 Returns</span>',
        'general': '<span class="message-badge badge-general">💡 General</span>',
        'greeting': '<span class="message-badge badge-greeting">👋 Greeting</span>',
        'unhandled': '<span class="message-badge badge-unhandled">⚠️ Escalated</span>',
        'error': '<span class="message-badge badge-unhandled">❌ Error</span>'
    };
    return badges[category] || '';
}

// Get confidence indicator
function getConfidenceIndicator(confidence) {
    const percentage = Math.round(confidence * 100);
    const color = confidence >= 0.7 ? '#10B981' : confidence >= 0.4 ? '#F59E0B' : '#EF4444';
    
    return `
        <div class="confidence-indicator">
            Confidence: ${percentage}%
            <div style="width: 100%; height: 4px; background: #E5E7EB; border-radius: 2px; margin-top: 4px;">
                <div style="width: ${percentage}%; height: 100%; background: ${color}; border-radius: 2px; transition: width 0.3s;"></div>
            </div>
        </div>
    `;
}

// Format timestamp
function formatTime(timestamp) {
    if (!timestamp) {
        return 'Just now';
    }
    
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) {
        return 'Just now';
    } else if (diff < 3600000) {
        const minutes = Math.floor(diff / 60000);
        return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    } else {
        return date.toLocaleTimeString('en-US', { 
            hour: 'numeric', 
            minute: '2-digit',
            hour12: true 
        });
    }
}

// Add typing indicator
function addTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.id = 'typing-indicator';

    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'message-avatar bot-avatar';
    avatarDiv.textContent = '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';

    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    bubbleDiv.appendChild(typingDiv);
    contentDiv.appendChild(bubbleDiv);
    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(contentDiv);

    chatMessages.appendChild(messageDiv);
    scrollToBottom();

    return 'typing-indicator';
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const element = document.getElementById(id);
    if (element) {
        element.remove();
    }
}

// Scroll to bottom
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Periodic health check
setInterval(checkHealth, 30000); // Every 30 seconds
