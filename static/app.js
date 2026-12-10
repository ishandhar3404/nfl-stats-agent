document.addEventListener('DOMContentLoaded', () => {
    const chatContainer = document.getElementById('chat-container');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');

    // Conversation history for stateless API
    let conversationHistory = [];

    function appendMessage(role, text, toolCalls = []) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        
        if (role === 'user') {
            messageDiv.classList.add('user-message');
            messageDiv.textContent = text;
        } else {
            messageDiv.classList.add('assistant-message');
            // Render markdown safely with DOMPurify
            messageDiv.innerHTML = DOMPurify.sanitize(marked.parse(text));

            // Render tool badges if any tool calls were made
            if (toolCalls && toolCalls.length > 0) {
                const badgeContainer = document.createElement('div');
                badgeContainer.classList.add('tool-badge-container');
                
                toolCalls.forEach(tc => {
                    const badge = document.createElement('div');
                    badge.classList.add('tool-badge');
                    
                    const header = document.createElement('div');
                    header.classList.add('tool-header');
                    header.textContent = '⚙️ Tool Executed: ';
                    const code = document.createElement('code');
                    code.textContent = tc.tool;
                    header.appendChild(code);
                    badge.appendChild(header);

                    const details = document.createElement('div');
                    details.classList.add('tool-details');
                    details.textContent = `Args: ${JSON.stringify(tc.parameters)} | Status: ${tc.result.status || 'success'}`;
                    badge.appendChild(details);

                    badgeContainer.appendChild(badge);
                });
                
                messageDiv.appendChild(badgeContainer);
            }
        }

        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    async function handleSendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        userInput.value = '';
        userInput.disabled = true;
        sendBtn.disabled = true;

        // Append user message to UI and history
        appendMessage('user', text);
        conversationHistory.push({ role: 'user', content: text });

        // Add loading indicator or typing state if desired
        const loadingDiv = document.createElement('div');
        loadingDiv.classList.add('message', 'assistant-message');
        loadingDiv.id = 'loading-indicator';
        loadingDiv.textContent = 'Analyzing stats...';
        chatContainer.appendChild(loadingDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ messages: conversationHistory })
            });

            const data = await response.json();
            
            // Remove loading indicator
            document.getElementById('loading-indicator').remove();

            if (response.ok && data.status === 'success') {
                appendMessage('model', data.reply, data.tool_calls);
                conversationHistory.push({ role: 'model', content: data.reply });
            } else {
                appendMessage('model', `⚠️ Error: ${data.error || 'Failed to fetch response.'}`);
            }

        } catch (error) {
            document.getElementById('loading-indicator').remove();
            appendMessage('model', '⚠️ Network error. Please check your connection.');
            console.error('Error:', error);
        } finally {
            userInput.disabled = false;
            sendBtn.disabled = false;
            userInput.focus();
        }
    }

    sendBtn.addEventListener('click', handleSendMessage);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleSendMessage();
        }
    });

    // Helper for quick prompt chips via event listeners
    function sendQuickPrompt(promptText) {
        userInput.value = promptText;
        handleSendMessage();
    }

    document.querySelectorAll('.chip[data-prompt]').forEach(button => {
        button.addEventListener('click', () => {
            const promptText = button.getAttribute('data-prompt');
            sendQuickPrompt(promptText);
        });
    });
});
