// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const queryForm = document.getElementById('query-form');
const questionInput = document.getElementById('question');
const submitBtn = document.getElementById('submit-btn');
const loadingSection = document.getElementById('loading');
const resultsSection = document.getElementById('results');
const errorSection = document.getElementById('error');
const answerContent = document.getElementById('answer-content');
const sourcesContent = document.getElementById('sources-content');
const errorContent = document.getElementById('error-content');

// State management
let isLoading = false;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    checkAPIHealth();
});

// Event listeners
function setupEventListeners() {
    queryForm.addEventListener('submit', handleFormSubmit);
    
    // Auto-resize textarea
    questionInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = this.scrollHeight + 'px';
    });
}

// Form submission handler
async function handleFormSubmit(event) {
    event.preventDefault();
    
    const question = questionInput.value.trim();
    
    if (!question) {
        showError('Please enter a question before submitting.');
        return;
    }
    
    if (isLoading) {
        return;
    }
    
    await submitQuery(question);
}

// Submit query to API
async function submitQuery(question) {
    try {
        setLoadingState(true);
        hideAllSections();
        showSection(loadingSection);
        
        // Add timeout handling for the request
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
        
        const response = await fetch(`${API_BASE_URL}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                top_k: 5
            }),
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        displayResults(data);
        
    } catch (error) {
        console.error('Query error:', error);
        if (error.name === 'AbortError') {
            showError('Request timed out. Please try again with a shorter question or check your connection.');
        } else {
            showError(getErrorMessage(error));
        }
    } finally {
        setLoadingState(false);
    }
}

// Display query results
function displayResults(data) {
    hideAllSections();
    
    // Display answer
    answerContent.innerHTML = formatAnswer(data.answer);
    
    // Display sources
    if (data.sources && data.sources.length > 0) {
        sourcesContent.innerHTML = formatSources(data.sources);
    } else {
        sourcesContent.innerHTML = '<p>No sources available.</p>';
    }
    
    // Add metadata information if available
    if (data.metadata && Object.keys(data.metadata).length > 0) {
        const metadataHtml = `
            <div class="metadata-section">
                <small><strong>Query Metadata:</strong> ${escapeHtml(JSON.stringify(data.metadata, null, 2))}</small>
            </div>
        `;
        sourcesContent.innerHTML += metadataHtml;
    }
    
    showSection(resultsSection);
}

// Format answer text
function formatAnswer(answer) {
    if (!answer) return '<p>No answer provided.</p>';
    
    // Enhanced formatting - handle both double and single line breaks
    const paragraphs = answer.split('\n\n');
    if (paragraphs.length === 1) {
        // If no double line breaks, split on single line breaks for better formatting
        return answer
            .split('\n')
            .filter(line => line.trim())
            .map(line => `<p>${escapeHtml(line.trim())}</p>`)
            .join('');
    }
    
    // Handle double line breaks as paragraph separators
    return paragraphs
        .filter(paragraph => paragraph.trim())
        .map(paragraph => `<p>${escapeHtml(paragraph.trim())}</p>`)
        .join('');
}

// Format sources
function formatSources(sources) {
    return sources
        .map((source, index) => {
            const content = source.content || 'No content available';
            const metadata = source.metadata || {};
            
            return `
                <div class="source-item">
                    <h4>Source ${index + 1}</h4>
                    <p>${escapeHtml(content)}</p>
                    ${Object.keys(metadata).length > 0 ? 
                        `<small>Metadata: ${escapeHtml(JSON.stringify(metadata))}</small>` : 
                        ''
                    }
                </div>
            `;
        })
        .join('');
}

// Show error message
function showError(message) {
    hideAllSections();
    errorContent.innerHTML = `<p>${escapeHtml(message)}</p>`;
    showSection(errorSection);
}

// Get user-friendly error message
function getErrorMessage(error) {
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
        return 'Unable to connect to the API. Please make sure the server is running on http://localhost:8000';
    }
    
    if (error.message.includes('HTTP 404')) {
        return 'API endpoint not found. Please check if the server is running correctly.';
    }
    
    if (error.message.includes('HTTP 500')) {
        return 'Server error occurred. Please try again later.';
    }
    
    return error.message || 'An unexpected error occurred. Please try again.';
}

// Check API health
async function checkAPIHealth() {
    try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 5000);
        
        const response = await fetch(`${API_BASE_URL}/health`, {
            method: 'GET',
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (response.ok) {
            console.log('API is healthy');
        }
    } catch (error) {
        if (error.name === 'AbortError') {
            console.warn('API health check timed out');
        } else {
            console.warn('API health check failed:', error.message);
        }
    }
}

// Utility functions
function setLoadingState(loading) {
    isLoading = loading;
    submitBtn.disabled = loading;
    submitBtn.textContent = loading ? 'Processing...' : 'Submit Query';
}

function hideAllSections() {
    [loadingSection, resultsSection, errorSection].forEach(section => {
        section.style.display = 'none';
    });
}

function showSection(section) {
    section.style.display = 'block';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Handle network errors and timeouts
window.addEventListener('online', function() {
    console.log('Network connection restored');
});

window.addEventListener('offline', function() {
    console.log('Network connection lost');
    if (isLoading) {
        showError('Network connection lost. Please check your internet connection and try again.');
        setLoadingState(false);
    }
});