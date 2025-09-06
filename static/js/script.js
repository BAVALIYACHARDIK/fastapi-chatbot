// This file contains the JavaScript code for the web interface, handling user interactions, sending queries to the FastAPI backend, and displaying responses from the chatbot.

document.addEventListener('DOMContentLoaded', function() {
    const input = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');
    const messagesDiv = document.getElementById('messages');

    function sendMessage() {
        const userQuery = input.value;
        if (userQuery.trim() === '') return;

        // Display user query in chat box
        appendMessage('You: ' + userQuery, 'user-message');
        input.value = '';

        // Send query to FastAPI backend
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: userQuery }),
        })
        .then(response => response.json())
        .then(data => {
            appendMessage('Bot: ' + data.answer, 'bot-message');
        })
        .catch(error => {
            console.error('Error:', error);
            appendMessage('Bot: Sorry, there was an error processing your request.', 'bot-message');
        });
    }

    sendButton.addEventListener('click', sendMessage);
    
    input.addEventListener('keypress', function(event) {
        if (event.key === 'Enter') {
            sendMessage();
        }
    });

    function appendMessage(message, className) {
        const messageElement = document.createElement('div');
        messageElement.className = className;
        messageElement.textContent = message;
        messagesDiv.appendChild(messageElement);
        messagesDiv.scrollTop = messagesDiv.scrollHeight; // Scroll to the bottom
    }
});