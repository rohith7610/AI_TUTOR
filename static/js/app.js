/**
 * Personalized AI Tutor - Frontend JavaScript
 * 
 * Handles all frontend interactions including file uploads, chat functionality,
 * model selection, and UI updates.
 */

class AITutorApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.loadModels();
        this.updateStats();
        this.setupAutoResize();
    }

    initializeElements() {
        // File upload elements
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.uploadStatus = document.getElementById('uploadStatus');

        // Chat elements
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.chatMessages = document.getElementById('chatMessages');
        this.chatStatus = document.getElementById('chatStatus');

        // Model selection
        this.modelSelect = document.getElementById('modelSelect');
        this.modelInfo = document.getElementById('modelInfo');

        // Stats elements
        this.docCount = document.getElementById('docCount');
        this.msgCount = document.getElementById('msgCount');
        this.currentModel = document.getElementById('currentModel');

        // Control buttons
        this.clearMemoryBtn = document.getElementById('clearMemory');
        this.clearDocumentsBtn = document.getElementById('clearDocuments');

        // Overlay and notifications
        this.loadingOverlay = document.getElementById('loadingOverlay');
        this.toast = document.getElementById('toast');
    }

    bindEvents() {
        // File upload events - direct approach
        this.fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        this.setupDragAndDrop();

        // Chat events
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => this.handleKeyPress(e));

        // Model selection
        this.modelSelect.addEventListener('change', (e) => this.changeModel(e.target.value));

        // Control buttons
        this.clearMemoryBtn.addEventListener('click', () => this.clearMemory());
        this.clearDocumentsBtn.addEventListener('click', () => this.clearDocuments());
    }

    setupDragAndDrop() {
        this.uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.add('dragover');
        });

        this.uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.remove('dragover');
        });

        this.uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.processFiles(files);
            }
        });
    }

    async handleFileUpload(event) {
        console.log('File upload event triggered');
        const files = event.target.files;
        console.log('Files selected:', files.length);
        if (files.length > 0) {
            await this.processFiles(files);
        }
    }

    async processFiles(files) {
        for (let file of files) {
            await this.uploadFile(file);
        }
        this.fileInput.value = ''; // Reset input
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        this.showLoading('Uploading file...');
        this.updateUploadStatus('Uploading...', 'info');

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.updateUploadStatus(result.message, 'success');
                this.showToast(result.message, 'success');
                this.updateStats();
            } else {
                this.updateUploadStatus(result.error, 'error');
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            const errorMsg = 'Upload failed. Please try again.';
            this.updateUploadStatus(errorMsg, 'error');
            this.showToast(errorMsg, 'error');
        } finally {
            this.hideLoading();
        }
    }

    updateUploadStatus(message, type) {
        this.uploadStatus.textContent = message;
        this.uploadStatus.className = `upload-status ${type}`;
        
        // Clear status after 5 seconds
        setTimeout(() => {
            this.uploadStatus.textContent = '';
            this.uploadStatus.className = 'upload-status';
        }, 5000);
    }

    async loadModels() {
        try {
            const response = await fetch('/api/models');
            const data = await response.json();
            
            this.modelSelect.innerHTML = '';
            data.models.forEach(model => {
                const option = document.createElement('option');
                option.value = model;
                option.textContent = this.formatModelName(model);
                if (model === data.current_model) {
                    option.selected = true;
                }
                this.modelSelect.appendChild(option);
            });
            
            this.currentModel.textContent = this.formatModelName(data.current_model);
        } catch (error) {
            console.error('Failed to load models:', error);
        }
    }

    formatModelName(modelName) {
        return modelName
            .replace('gemma2-9b-it', 'Gemma 2 9B')
            .replace('meta-llama/llama-4-scout-17b-16e-instruct', 'LLaMA 4 Scout 17B')
            .replace('moonshotai/kimi-k2-instruct', 'Kimi K2');
    }

    async changeModel(modelName) {
        if (!modelName) return;

        try {
            this.currentModel.textContent = this.formatModelName(modelName);
            this.showToast(`Switched to ${this.formatModelName(modelName)}`, 'info');
        } catch (error) {
            this.showToast('Failed to change model', 'error');
        }
    }

    handleKeyPress(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.autoResize();

        // Update chat status
        this.updateChatStatus('processing');

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    model: this.modelSelect.value
                })
            });

            const result = await response.json();

            if (result.error) {
                this.addMessage(`Error: ${result.answer}`, 'ai', true);
            } else {
                this.addMessage(result.answer, 'ai');
            }

            this.updateStats();
        } catch (error) {
            this.addMessage('Sorry, I encountered an error. Please try again.', 'ai', true);
        } finally {
            this.updateChatStatus('online');
        }
    }

    addMessage(text, sender, isError = false, isSource = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = sender === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        // Convert markdown to HTML for AI messages
        const formattedText = sender === 'ai' ? this.convertMarkdownToHtml(text) : text;
        textDiv.innerHTML = formattedText;
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = this.getCurrentTime();
        
        content.appendChild(textDiv);
        content.appendChild(timeDiv);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        if (isError) {
            content.style.borderColor = '#e53e3e';
            content.style.backgroundColor = '#fed7d7';
        }
        
        if (isSource) {
            content.style.fontSize = '0.8rem';
            content.style.opacity = '0.7';
        }
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    getCurrentTime() {
        return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    updateChatStatus(status) {
        const indicator = this.chatStatus.querySelector('.status-indicator');
        const text = this.chatStatus.querySelector('.status-text');
        
        indicator.className = `status-indicator ${status}`;
        
        switch (status) {
            case 'online':
                text.textContent = 'Ready';
                break;
            case 'processing':
                text.textContent = 'Processing...';
                break;
            case 'offline':
                text.textContent = 'Offline';
                break;
        }
    }

    async updateStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();
            
            this.docCount.textContent = stats.vector_store.total_documents;
            this.msgCount.textContent = stats.memory.total_messages;
            this.currentModel.textContent = this.formatModelName(stats.model_name);
        } catch (error) {
            console.error('Failed to update stats:', error);
        }
    }

    async clearMemory() {
        if (!confirm('Are you sure you want to clear the conversation memory?')) return;
        
        try {
            const response = await fetch('/api/clear-memory', { method: 'POST' });
            const result = await response.json();
            
            if (result.success) {
                this.showToast('Memory cleared', 'success');
                this.updateStats();
            } else {
                this.showToast('Failed to clear memory', 'error');
            }
        } catch (error) {
            this.showToast('Failed to clear memory', 'error');
        }
    }

    async clearDocuments() {
        if (!confirm('Are you sure you want to clear all documents? This cannot be undone.')) return;
        
        try {
            const response = await fetch('/api/clear-documents', { method: 'POST' });
            const result = await response.json();
            
            if (result.success) {
                this.showToast('All documents cleared', 'success');
                this.updateStats();
            } else {
                this.showToast('Failed to clear documents', 'error');
            }
        } catch (error) {
            this.showToast('Failed to clear documents', 'error');
        }
    }

    showLoading(message = 'Processing...') {
        this.loadingOverlay.querySelector('p').textContent = message;
        this.loadingOverlay.classList.add('show');
    }

    hideLoading() {
        this.loadingOverlay.classList.remove('show');
    }

    showToast(message, type = 'info') {
        this.toast.textContent = message;
        this.toast.className = `toast ${type}`;
        this.toast.classList.add('show');
        
        setTimeout(() => {
            this.toast.classList.remove('show');
        }, 3000);
    }

    setupAutoResize() {
        this.messageInput.addEventListener('input', () => this.autoResize());
    }

    autoResize() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
    }

    convertMarkdownToHtml(text) {
        return text
            // Convert **bold** to <strong>
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            // Convert *italic* to <em>
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            // Convert bullet points
            .replace(/^\* (.*$)/gm, '<li>$1</li>')
            // Wrap lists in <ul> tags
            .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
            // Convert line breaks
            .replace(/\n/g, '<br>');
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new AITutorApp();
}); 