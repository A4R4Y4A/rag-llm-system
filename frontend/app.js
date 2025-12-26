/**
 * RAG Local LLM - Frontend Application
 * Handles all UI interactions and API communication
 */

const API_BASE_URL = 'http://localhost:8000';

// State
let currentModel = 'llama3.1';
let topK = 5;

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const textUploadBtn = document.getElementById('textUploadBtn');
const clearBtn = document.getElementById('clearBtn');
const sendBtn = document.getElementById('sendBtn');
const questionInput = document.getElementById('questionInput');
const messages = document.getElementById('messages');
const welcomeScreen = document.getElementById('welcomeScreen');
const docCount = document.getElementById('docCount');
const statusIndicator = document.getElementById('statusIndicator');
const modelSelect = document.getElementById('modelSelect');
const topKInput = document.getElementById('topK');

// Modal elements
const textModal = document.getElementById('textModal');
const modalClose = document.getElementById('modalClose');
const modalCancel = document.getElementById('modalCancel');
const modalSubmit = document.getElementById('modalSubmit');
const textSourceName = document.getElementById('textSourceName');
const textContent = document.getElementById('textContent');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    await checkHealth();
    await updateDocumentCount();
}

function setupEventListeners() {
    // File upload
    uploadArea.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileUpload);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Text upload modal
    textUploadBtn.addEventListener('click', () => openModal());
    modalClose.addEventListener('click', () => closeModal());
    modalCancel.addEventListener('click', () => closeModal());
    modalSubmit.addEventListener('click', handleTextUpload);

    // Question input
    sendBtn.addEventListener('click', handleSendQuestion);
    questionInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendQuestion();
        }
    });

    // Auto-resize textarea
    questionInput.addEventListener('input', () => {
        questionInput.style.height = 'auto';
        questionInput.style.height = questionInput.scrollHeight + 'px';
    });

    // Settings
    modelSelect.addEventListener('change', (e) => {
        currentModel = e.target.value;
        showNotification(`Model changed to ${currentModel}`, 'success');
    });

    topKInput.addEventListener('change', (e) => {
        topK = parseInt(e.target.value);
    });

    // Clear documents
    clearBtn.addEventListener('click', handleClearDocuments);
}

// API Functions
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (data.status === 'healthy') {
            updateStatus('Ready', true);
        }
    } catch (error) {
        console.error('Health check failed:', error);
        updateStatus('Offline', false);
        showNotification('Cannot connect to backend. Make sure the server is running.', 'error');
    }
}

async function updateDocumentCount() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/count`);
        const data = await response.json();
        docCount.textContent = data.count;
    } catch (error) {
        console.error('Failed to get document count:', error);
    }
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        updateStatus('Uploading...', true);
        const response = await fetch(`${API_BASE_URL}/upload/file`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const data = await response.json();
        showNotification(`✅ ${data.filename} uploaded (${data.chunks_created} chunks)`, 'success');
        await updateDocumentCount();
        updateStatus('Ready', true);
        hideWelcomeScreen();

    } catch (error) {
        console.error('Upload error:', error);
        showNotification(`❌ Upload failed: ${error.message}`, 'error');
        updateStatus('Ready', true);
    }
}

async function uploadText(text, sourceName) {
    try {
        updateStatus('Processing...', true);
        const response = await fetch(`${API_BASE_URL}/upload/text`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                source_name: sourceName || 'direct_input'
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const data = await response.json();
        showNotification(`✅ Text uploaded (${data.chunks_created} chunks)`, 'success');
        await updateDocumentCount();
        updateStatus('Ready', true);
        hideWelcomeScreen();

    } catch (error) {
        console.error('Upload error:', error);
        showNotification(`❌ Upload failed: ${error.message}`, 'error');
        updateStatus('Ready', true);
    }
}

async function askQuestion(question) {
    try {
        updateStatus('Thinking...', true);

        // Create abort controller for timeout
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 60000); // 60 second timeout

        const response = await fetch(`${API_BASE_URL}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question }),
            signal: controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Question failed');
        }

        const data = await response.json();
        updateStatus('Ready', true);
        return data;

    } catch (error) {
        console.error('Question error:', error);
        updateStatus('Ready', true);

        if (error.name === 'AbortError') {
            throw new Error('Request timed out. The model might be too slow or not responding.');
        }
        throw error;
    }
}

async function clearAllDocuments() {
    try {
        updateStatus('Clearing...', true);
        const response = await fetch(`${API_BASE_URL}/documents`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to clear documents');
        }

        await updateDocumentCount();
        messages.innerHTML = '';
        showWelcomeScreen();
        showNotification('All documents cleared', 'success');
        updateStatus('Ready', true);

    } catch (error) {
        console.error('Clear error:', error);
        showNotification('Failed to clear documents', 'error');
        updateStatus('Ready', true);
    }
}

// Event Handlers
function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragging');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragging');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragging');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

function handleFileUpload(e) {
    const file = e.target.files[0];
    if (file) {
        uploadFile(file);
    }
    fileInput.value = '';
}

async function handleTextUpload() {
    const text = textContent.value.trim();
    const sourceName = textSourceName.value.trim();

    if (!text) {
        showNotification('Please enter some text', 'error');
        return;
    }

    await uploadText(text, sourceName);
    closeModal();
    textContent.value = '';
    textSourceName.value = '';
}

async function handleSendQuestion() {
    const question = questionInput.value.trim();

    if (!question) return;

    // Add user message
    addMessage('user', question);
    questionInput.value = '';
    questionInput.style.height = 'auto';
    hideWelcomeScreen();

    // Show loading
    const loadingId = addLoadingMessage();

    try {
        const response = await askQuestion(question);
        removeMessage(loadingId);
        addMessage('assistant', response.answer, response.sources);

    } catch (error) {
        removeMessage(loadingId);
        addMessage('assistant', `Error: ${error.message}`);
    }
}

async function handleClearDocuments() {
    if (confirm('Are you sure you want to clear all documents?')) {
        await clearAllDocuments();
    }
}

// UI Functions
function addMessage(role, text, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';

    const content = document.createElement('div');
    content.className = 'message-content';

    const messageText = document.createElement('div');
    messageText.className = 'message-text';
    messageText.textContent = text;

    content.appendChild(messageText);

    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';

        const sourcesTitle = document.createElement('div');
        sourcesTitle.className = 'sources-title';
        sourcesTitle.textContent = '📚 Sources:';
        sourcesDiv.appendChild(sourcesTitle);

        sources.forEach(source => {
            const sourceItem = document.createElement('div');
            sourceItem.className = 'source-item';
            sourceItem.innerHTML = `<span class="source-name">${source.source}</span> - ${source.content_preview}`;
            sourcesDiv.appendChild(sourceItem);
        });

        content.appendChild(sourcesDiv);
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    messages.appendChild(messageDiv);

    // Scroll to bottom
    messages.scrollTop = messages.scrollHeight;

    return messageDiv;
}

function addLoadingMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    messageDiv.id = 'loading-message';

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🤖';

    const content = document.createElement('div');
    content.className = 'message-content';

    const loading = document.createElement('div');
    loading.className = 'loading';
    loading.innerHTML = '<div class="loading-dot"></div><div class="loading-dot"></div><div class="loading-dot"></div>';

    content.appendChild(loading);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    messages.appendChild(messageDiv);

    messages.scrollTop = messages.scrollHeight;

    return 'loading-message';
}

function removeMessage(id) {
    const message = document.getElementById(id);
    if (message) {
        message.remove();
    }
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 80px;
        right: 20px;
        background: ${type === 'success' ? 'var(--gradient-success)' : type === 'error' ? 'var(--gradient-danger)' : 'var(--gradient-primary)'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: var(--radius-md);
        box-shadow: var(--shadow-lg);
        z-index: 1000;
        animation: slideIn 0.3s ease;
        max-width: 400px;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function updateStatus(text, isOnline) {
    const statusText = statusIndicator.querySelector('.status-indicator');
    if (statusText) {
        statusText.childNodes[1].textContent = text;
    }

    const dot = statusIndicator.querySelector('.status-dot');
    if (dot) {
        dot.style.background = isOnline ? 'var(--success)' : 'var(--danger)';
    }
}

function hideWelcomeScreen() {
    welcomeScreen.classList.add('hidden');
}

function showWelcomeScreen() {
    welcomeScreen.classList.remove('hidden');
}

function openModal() {
    textModal.classList.add('active');
}

function closeModal() {
    textModal.classList.remove('active');
}

// Add CSS for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(100px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideOut {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100px);
        }
    }
`;
document.head.appendChild(style);
