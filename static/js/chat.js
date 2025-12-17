/**
 * Agent-AI Chat Interface
 * Handles Git repository analysis and streaming test generation responses.
 */

// =============================================================================
// DOM Elements
// =============================================================================

const form = document.getElementById('urlForm');
const input = document.getElementById('urlInput');
const messages = document.getElementById('messages');
const chatContainer = document.getElementById('chat');
const status = document.getElementById('status');
const submitBtn = document.getElementById('submitBtn');
const emptyState = document.getElementById('emptyState');

// =============================================================================
// Utility Functions
// =============================================================================

/**
 * Escape HTML special characters to prevent XSS.
 * @param {string} str - The string to escape
 * @returns {string} Escaped string
 */
function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

/**
 * Validate if a URL looks like a Git repository URL.
 * @param {string} url - The URL to validate
 * @returns {boolean} True if valid Git URL
 */
function isGitUrl(url) {
  if (!url || typeof url !== 'string') return false;
  
  const trimmed = url.trim().toLowerCase();
  if (!trimmed) return false;
  
  // Check for common Git hosting platforms
  const gitPatterns = [
    /github\.com/i,
    /gitlab\.com/i,
    /bitbucket\.org/i,
    /\.git(\/)?$/i,
    /^https?:\/\/.+\/.+$/i,
  ];
  
  return gitPatterns.some(pattern => pattern.test(trimmed));
}

/**
 * Format the streaming buffer into HTML, handling code blocks and markdown.
 * @param {string} buffer - Raw text buffer
 * @returns {string} Formatted HTML
 */
function formatBuffer(buffer) {
  let html = '';
  let i = 0;
  
  while (i < buffer.length) {
    const codeStart = buffer.indexOf('```', i);
    
    if (codeStart === -1) {
      // No more code blocks, format remaining text
      html += formatText(buffer.slice(i));
      break;
    }
    
    // Add text before code block
    if (codeStart > i) {
      html += formatText(buffer.slice(i, codeStart));
    }
    
    // Find code block end
    const afterOpening = buffer.slice(codeStart + 3);
    const codeEnd = afterOpening.indexOf('```');
    
    let codeContent = '';
    if (codeEnd === -1) {
      // Unclosed code block (streaming)
      codeContent = afterOpening;
      i = buffer.length;
    } else {
      codeContent = afterOpening.slice(0, codeEnd);
      i = codeStart + 3 + codeEnd + 3;
    }
    
    // Remove language identifier from first line
    const firstNewline = codeContent.indexOf('\n');
    if (firstNewline !== -1) {
      const firstLine = codeContent.slice(0, firstNewline).trim();
      if (/^[a-zA-Z0-9_-]+$/.test(firstLine)) {
        codeContent = codeContent.slice(firstNewline + 1);
      }
    }
    
    html += `
      <div class="code-block">
        <pre class="code">${escapeHtml(codeContent.trim())}</pre>
      </div>
    `;
  }
  
  return html;
}

/**
 * Format plain text with basic markdown support.
 * @param {string} text - Text to format
 * @returns {string} Formatted HTML
 */
function formatText(text) {
  if (!text.trim()) return '';
  
  let formatted = escapeHtml(text);
  
  // Convert headers
  formatted = formatted.replace(/^## (.+)$/gm, '<h2>$1</h2>');
  formatted = formatted.replace(/^### (.+)$/gm, '<h3>$1</h3>');
  
  // Convert bold and inline code
  formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
  
  // Wrap remaining lines
  const lines = formatted.split('\n');
  const wrappedLines = lines.map(line => {
    if (line.startsWith('<h2>') || line.startsWith('<h3>')) {
      return line;
    }
    return line ? `<div>${line}</div>` : '<br>';
  });
  
  return wrappedLines.join('');
}

/**
 * Scroll the chat container to the bottom.
 * @param {boolean} instant - Use instant scroll instead of smooth
 */
function scrollToBottom(instant = false) {
  requestAnimationFrame(() => {
    if (!chatContainer) return;
    chatContainer.scrollTo({
      top: chatContainer.scrollHeight,
      behavior: instant ? 'auto' : 'smooth'
    });
  });
}

/**
 * Set the loading state of the UI.
 * @param {boolean} loading - Whether we're in a loading state
 */
function setLoading(loading) {
  submitBtn.disabled = loading;
  input.disabled = loading;
  
  if (loading) {
    submitBtn.innerHTML = '<span class="loading-dots"><span></span><span></span><span></span></span>';
  } else {
    submitBtn.textContent = 'Analyser';
  }
}

/**
 * Update the status indicator.
 * @param {string} text - Status text to display
 * @param {string} type - Status type (info, success, error)
 */
function setStatus(text, type = 'info') {
  status.textContent = text;
  status.className = type;
}

/**
 * Add a message to the chat.
 * @param {string} role - Message role (user, bot, system)
 * @param {string} content - Message content
 * @param {string} [id] - Optional message ID
 * @returns {HTMLElement} The message element
 */
function addMessage(role, content = '', id = null) {
  // Hide empty state
  if (emptyState) {
    emptyState.style.display = 'none';
  }
  
  const wrapper = document.createElement('div');
  wrapper.className = `message ${role}`;
  if (id) wrapper.id = id;
  wrapper.dataset.buffer = content;
  
  if (role === 'bot') {
    wrapper.innerHTML = formatBuffer(content);
  } else {
    wrapper.textContent = content;
  }
  
  messages.appendChild(wrapper);
  scrollToBottom();
  
  return wrapper;
}

/**
 * Update a bot message with new content.
 * @param {HTMLElement} element - The message element to update
 */
function updateMessage(element) {
  element.innerHTML = formatBuffer(element.dataset.buffer || '');
  scrollToBottom(true);
}

// =============================================================================
// Event Handlers
// =============================================================================

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  
  // Clear previous messages
  messages.innerHTML = '';
  if (emptyState) {
    messages.appendChild(emptyState);
    emptyState.style.display = 'none';
  }
  
  const url = input.value.trim();
  
  // Validate URL
  if (!isGitUrl(url)) {
    setStatus('Veuillez entrer une URL Git valide', 'error');
    addMessage('system', '⚠️ L\'URL fournie ne semble pas être un dépôt Git valide. Veuillez vérifier et réessayer.');
    return;
  }
  
  // Add user message
  addMessage('user', url);
  input.value = '';
  
  // Start loading
  setLoading(true);
  setStatus('Connexion au serveur...', 'info');
  
  try {
    // Make API request
    const endpoint = `/generate-tests?url_repo=${encodeURIComponent(url)}`;
    const response = await fetch(endpoint);
    
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Erreur ${response.status}: ${errorText}`);
    }
    
    // Create bot message for streaming
    const botMessage = addMessage('bot', '', `bot-${Date.now()}`);
    setStatus('Génération en cours...', 'info');
    
    // Stream the response
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    let done = false;
    while (!done) {
      const { value, done: readerDone } = await reader.read();
      done = readerDone;
      
      if (value) {
        const chunk = decoder.decode(value, { stream: true });
        botMessage.dataset.buffer = (botMessage.dataset.buffer || '') + chunk;
        updateMessage(botMessage);
      }
    }
    
    setStatus('Génération terminée ✓', 'success');
    
  } catch (error) {
    console.error('Error:', error);
    setStatus(`Erreur: ${error.message}`, 'error');
    addMessage('system', `❌ ${error.message}`);
  } finally {
    setLoading(false);
  }
});

// Handle input focus
input.addEventListener('focus', () => {
  input.parentElement.classList.add('focused');
});

input.addEventListener('blur', () => {
  input.parentElement.classList.remove('focused');
});

// Keyboard shortcut: Enter to submit
input.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    form.dispatchEvent(new Event('submit'));
  }
});

// =============================================================================
// Initialization
// =============================================================================

// Focus input on page load
window.addEventListener('DOMContentLoaded', () => {
  input.focus();
});

// Handle visibility change (pause animations when tab is hidden)
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    document.body.classList.add('paused');
  } else {
    document.body.classList.remove('paused');
  }
});

console.log('🚀 Agent-AI initialized');
