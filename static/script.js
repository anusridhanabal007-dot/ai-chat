// ============================================================
// static/script.js — AIBot Frontend Logic
// Handles: sending messages, calling Flask API, rendering bubbles
// ============================================================

// ── Grab DOM elements we'll work with ──
const chatWindow      = document.getElementById('chatWindow');
const userInput       = document.getElementById('userInput');
const sendBtn         = document.getElementById('sendBtn');
const typingIndicator = document.getElementById('typingIndicator');


// ============================================================
// addMessage(text, sender)
// Creates a chat bubble and appends it to the chat window.
// sender: 'user' | 'bot'
// ============================================================
function addMessage(text, sender) {
  // Create the outer row div
  const msgDiv = document.createElement('div');
  msgDiv.classList.add('message', sender === 'user' ? 'user-message' : 'bot-message');

  // Create the avatar
  const avatar = document.createElement('div');
  avatar.classList.add('avatar');
  avatar.textContent = sender === 'user' ? '🧑' : '🤖';

  // Create the bubble
  const bubble = document.createElement('div');
  bubble.classList.add('bubble');

  // Allow newlines and emojis — replace \n with <br> for multi-line bot replies
  bubble.innerHTML = text.replace(/\n/g, '<br/>');

  // Assemble the row
  msgDiv.appendChild(avatar);
  msgDiv.appendChild(bubble);

  // Add to the chat window
  chatWindow.appendChild(msgDiv);

  // Auto-scroll to the latest message
  scrollToBottom();
}


// ============================================================
// scrollToBottom()
// Smoothly scrolls the chat window to the newest message.
// ============================================================
function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}


// ============================================================
// showTyping() / hideTyping()
// Shows/hides the animated "bot is typing" indicator.
// ============================================================
function showTyping() {
  typingIndicator.classList.add('visible');
  scrollToBottom();
}

function hideTyping() {
  typingIndicator.classList.remove('visible');
}


// ============================================================
// sendMessage()
// Main function: reads input → sends to /chat API → shows reply
// ============================================================
async function sendMessage() {
  // Read and clean the user's input
  const message = userInput.value.trim();

  // Do nothing if the input is empty
  if (!message) return;

  // 1. Show the user's bubble
  addMessage(message, 'user');

  // 2. Clear the input field and disable the button while waiting
  userInput.value = '';
  sendBtn.disabled = true;
  userInput.disabled = true;

  // 3. Show typing indicator (bot is "thinking")
  showTyping();

  try {
    // 4. POST the message to our Flask /chat endpoint
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: message })  // Send as JSON
    });

    // 5. Parse the JSON response from Flask
    const data = await response.json();

    // Small delay (400ms) so the typing indicator feels natural
    await sleep(400);

    // 6. Hide typing and show the bot's reply bubble
    hideTyping();
    addMessage(data.reply, 'bot');

  } catch (error) {
    // Handle network or server errors gracefully
    hideTyping();
    addMessage('⚠️ Oops! Could not reach the server. Is Flask running?', 'bot');
    console.error('Fetch error:', error);
  }

  // 7. Re-enable the input so the user can type again
  sendBtn.disabled = false;
  userInput.disabled = false;
  userInput.focus();   // Put cursor back in the input box
}


// ============================================================
// sleep(ms) — tiny utility to create an artificial delay
// ============================================================
function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}


// ============================================================
// Event Listeners
// ============================================================

// Click the send button → send message
sendBtn.addEventListener('click', sendMessage);

// Press Enter in the input → send message
userInput.addEventListener('keydown', function (event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();  // Prevent accidental form submission
    sendMessage();
  }
});

// Auto-focus the input on page load so the user can type right away
window.addEventListener('load', () => {
  userInput.focus();
});
