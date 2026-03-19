document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chatForm');
    const messageInput = document.getElementById('messageInput');
    const chatWindow = document.getElementById('chatWindow');
    const typingTemplate = document.getElementById('typingTemplate');
    const clearChatBtn = document.getElementById('clearChatBtn');
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    
    // Theme Management
    const currentTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', currentTheme);
    
    themeToggleBtn.addEventListener('click', () => {
        let theme = document.documentElement.getAttribute('data-theme');
        let newTheme = theme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
    });

    // API endpoint (adjust if needed)
    const API_URL = 'http://127.0.0.1:5000/chat';

    // Auto-scroll to bottom of chat
    function scrollToBottom() {
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    // Format current time
    function getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // Add a message to the chat UI
    function addMessage(text, sender, intent = null, confidence = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        const avatar = document.createElement('div');
        avatar.className = `avatar ${sender}-avatar`;
        avatar.textContent = sender === 'bot' ? '🕉️' : 'U';

        const content = document.createElement('div');
        content.className = 'message-content';

        const bubble = document.createElement('div');
        bubble.className = 'bubble';
        
        // Handle multiline text
        const paragraphs = text.split('\n').filter(p => p.trim() !== '');
        paragraphs.forEach(p => {
            const pEl = document.createElement('p');
            pEl.textContent = p;
            bubble.appendChild(pEl);
        });

        // Add confidence tag if provided (only for bot)
        if (sender === 'bot' && intent) {
            const confTag = document.createElement('div');
            confTag.className = 'confidence-tag';
            const confPercent = confidence ? Math.round(confidence * 100) : 0;
            confTag.innerHTML = `Identified: <strong>${intent}</strong> (${confPercent}%)`;
            bubble.appendChild(confTag);
        }

        const timestamp = document.createElement('span');
        timestamp.className = 'timestamp';
        timestamp.textContent = getCurrentTime();

        content.appendChild(bubble);
        content.appendChild(timestamp);

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        chatWindow.appendChild(messageDiv);
        scrollToBottom();
    }

    // Show typing indicator
    function showTyping() {
        const typingNode = typingTemplate.content.cloneNode(true);
        chatWindow.appendChild(typingNode);
        scrollToBottom();
    }

    // Remove typing indicator
    function removeTyping() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.remove();
        }
    }

    // Handle form submission
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const text = messageInput.value.trim();
        if (!text) return;

        // Reset input
        messageInput.value = '';
        messageInput.focus();

        // 1. Add user message
        addMessage(text, 'user');

        // 2. Show typing indicator
        showTyping();

        try {
            // 3. Call API
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: text })
            });

            const data = await response.json();
            
            removeTyping();

            if (response.ok) {
                addMessage(data.response, 'bot', data.intent, data.confidence);
            } else {
                addMessage(`Sorry, I encountered an error: ${data.error || 'Server error'}`, 'bot');
            }
        } catch (error) {
            removeTyping();
            console.error('API Error:', error);
            addMessage('Sorry, I couldn\'t connect to the server. Please ensure the backend is running.', 'bot');
        }
    });

    // Clear chat handler
    clearChatBtn.addEventListener('click', () => {
        // Keep only the first welcome message
        const messages = chatWindow.querySelectorAll('.message');
        messages.forEach((msg, index) => {
            if (index !== 0) msg.remove();
        });
    });
});
