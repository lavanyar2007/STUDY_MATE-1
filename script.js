// StudyMate AI - Interactive JavaScript
class StudyMateApp {
    constructor() {
        this.uploadedFiles = [];
        this.processedDocuments = [];
        this.isProcessed = false;
        
        this.initializeElements();
        this.bindEvents();
        this.setupDragAndDrop();
    }
    
    initializeElements() {
        // File upload elements
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.browseBtn = document.getElementById('browseBtn');
        this.fileList = document.getElementById('fileList');
        this.processBtn = document.getElementById('processBtn');
        
        // Question elements
        this.questionSection = document.getElementById('questionSection');
        this.questionInput = document.getElementById('questionInput');
        this.answerBtn = document.getElementById('answerBtn');
        
        // Answer elements
        this.answerSection = document.getElementById('answerSection');
        this.answerText = document.getElementById('answerText');
        this.sourcesList = document.getElementById('sourcesList');
    }
    
    bindEvents() {
        // File upload events
        this.browseBtn.addEventListener('click', () => this.fileInput.click());
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        this.processBtn.addEventListener('click', () => this.processDocuments());
        
        // Question events
        this.answerBtn.addEventListener('click', () => this.getAnswer());
        this.questionInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                this.getAnswer();
            }
        });
    }
    
    setupDragAndDrop() {
        // Prevent default drag behaviors
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            this.uploadArea.addEventListener(eventName, this.preventDefaults, false);
            document.body.addEventListener(eventName, this.preventDefaults, false);
        });
        
        // Highlight drop area when item is dragged over it
        ['dragenter', 'dragover'].forEach(eventName => {
            this.uploadArea.addEventListener(eventName, () => {
                this.uploadArea.classList.add('dragover');
            }, false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            this.uploadArea.addEventListener(eventName, () => {
                this.uploadArea.classList.remove('dragover');
            }, false);
        });
        
        // Handle dropped files
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e), false);
    }
    
    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        this.handleFiles(files);
    }
    
    handleFileSelect(e) {
        const files = e.target.files;
        this.handleFiles(files);
    }
    
    handleFiles(files) {
        [...files].forEach(file => {
            if (file.type === 'application/pdf') {
                if (file.size <= 200 * 1024 * 1024) { // 200MB limit
                    this.addFile(file);
                } else {
                    this.showNotification('File too large. Maximum size is 200MB.', 'error');
                }
            } else {
                this.showNotification('Only PDF files are supported.', 'error');
            }
        });
    }
    
    addFile(file) {
        // Check if file already exists
        if (this.uploadedFiles.some(f => f.name === file.name && f.size === file.size)) {
            this.showNotification('File already uploaded.', 'warning');
            return;
        }
        
        const fileObj = {
            id: Date.now() + Math.random(),
            file: file,
            name: file.name,
            size: this.formatFileSize(file.size),
            status: 'uploaded'
        };
        
        this.uploadedFiles.push(fileObj);
        this.renderFileList();
        this.updateProcessButton();
        this.showNotification(`${file.name} uploaded successfully!`, 'success');
    }
    
    removeFile(fileId) {
        this.uploadedFiles = this.uploadedFiles.filter(f => f.id !== fileId);
        this.renderFileList();
        this.updateProcessButton();
        
        // Hide question section if no files
        if (this.uploadedFiles.length === 0) {
            this.questionSection.style.display = 'none';
            this.answerSection.style.display = 'none';
            this.isProcessed = false;
        }
    }
    
    renderFileList() {
        this.fileList.innerHTML = '';
        
        this.uploadedFiles.forEach(fileObj => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <i class="fas fa-file-pdf"></i>
                <div class="file-info">
                    <div class="file-name">${fileObj.name}</div>
                    <div class="file-size">${fileObj.size}</div>
                </div>
                <button class="remove-file" onclick="app.removeFile(${fileObj.id})">
                    <i class="fas fa-times"></i>
                </button>
            `;
            this.fileList.appendChild(fileItem);
        });
    }
    
    updateProcessButton() {
        this.processBtn.disabled = this.uploadedFiles.length === 0;
    }
    
    async processDocuments() {
        if (this.uploadedFiles.length === 0) return;
        
        // Show loading state
        this.processBtn.innerHTML = '<div class="loading"></div> PROCESSING...';
        this.processBtn.disabled = true;
        
        // Simulate processing time
        await this.sleep(2000);
        
        // Mark as processed
        this.isProcessed = true;
        this.processedDocuments = [...this.uploadedFiles];
        
        // Update UI
        this.processBtn.innerHTML = '<i class="fas fa-check"></i> DOCUMENTS PROCESSED';
        this.processBtn.style.background = 'linear-gradient(135deg, #10b981 0%, #059669 100%)';
        
        // Show question section
        this.questionSection.style.display = 'block';
        this.questionSection.scrollIntoView({ behavior: 'smooth' });
        
        this.showNotification('Documents processed successfully! You can now ask questions.', 'success');
    }
    
    async getAnswer() {
        if (!this.isProcessed) {
            this.showNotification('Please process documents first.', 'warning');
            return;
        }
        
        const question = this.questionInput.value.trim();
        if (!question) {
            this.showNotification('Please enter a question.', 'warning');
            return;
        }
        
        // Show loading state
        this.answerBtn.innerHTML = '<div class="loading"></div> GENERATING ANSWER...';
        this.answerBtn.disabled = true;
        
        // Simulate AI processing
        await this.sleep(3000);
        
        // Generate mock answer
        const answer = this.generateMockAnswer(question);
        const sources = this.generateMockSources();
        
        // Display answer
        this.displayAnswer(answer, sources);
        
        // Reset button
        this.answerBtn.innerHTML = '<i class="fas fa-magic"></i> GET AI-POWERED ANSWER';
        this.answerBtn.disabled = false;
    }
    
    generateAnswerFromPDF(question) {
        // Define the listening types knowledge base from the PDF
        const listeningTypesKnowledge = {
            "active listening": {
                definition: "Active listening is a process in which the listener gives full attention to the speaker, understands their message, and responds thoughtfully. It involves not just hearing the words but also interpreting the meaning, asking clarifying questions, and giving feedback to ensure understanding.",
                details: "Active listening requires the listener to focus completely on what is being said rather than just passively 'hearing' the message. It involves using verbal and non-verbal signals to show interest, and it helps build trust and rapport between the speaker and listener.",
                page: 3
            },
            "passive listening": {
                definition: "Passive listening is when the listener hears the speaker's words but does not actively engage, respond, or give feedback. The focus is minimal, and the listener may miss key details or the intended meaning.",
                details: "Passive listening occurs when the listener does not actively participate in the conversation. They may hear the words but are not fully engaged or processing the message.",
                page: 4
            },
            "empathetic listening": {
                definition: "Empathetic listening focuses on understanding the speaker's feelings, emotions, and perspective. It goes beyond the words and pays attention to tone, body language, and emotional cues.",
                details: "Empathetic listening is about being sensitive to the speaker's emotions and showing genuine care for their point of view. It requires emotional intelligence and the ability to put yourself in the speaker's shoes.",
                page: 7
            },
            "sympathetic listening": {
                definition: "Sympathetic listening involves feeling sorry for the speaker and showing pity or concern for their situation.",
                details: "Unlike empathetic listening which focuses on understanding, sympathetic listening is more about feeling bad for the person and offering comfort.",
                page: 8
            },
            "comprehensive listening": {
                definition: "Comprehensive listening is focused on understanding and retaining information. The goal is to learn and remember what is being communicated.",
                details: "This type of listening is commonly used in educational settings where the primary objective is to gain knowledge and understanding from the speaker.",
                page: 5
            },
            "critical listening": {
                definition: "Critical listening involves analyzing, evaluating, and judging the content of what is being said. The listener assesses the validity, logic, and credibility of the information.",
                details: "Critical listening is important in situations where you need to make decisions based on the information provided, such as in business meetings, debates, or when receiving advice.",
                page: 6
            },
            "appreciative listening": {
                definition: "Appreciative listening is used when enjoying or appreciating a performance, speech, music, or any form of artistic expression. The goal is to derive pleasure rather than analyze or evaluate.",
                details: "Appreciative listening takes place when the listener seeks enjoyment from what they are hearing, such as music, poetry, or a motivational speech.",
                page: 9
            }
        };

        const questionLower = question.toLowerCase();

        // Handle different types of questions
        if (questionLower.includes("what is") || questionLower.includes("define")) {
            return this.handleDefinitionQuestion(questionLower, listeningTypesKnowledge);
        } else if (questionLower.includes("difference") || questionLower.includes("different")) {
            return this.handleComparisonQuestion(questionLower, listeningTypesKnowledge);
        } else if (questionLower.includes("when") || questionLower.includes("examples")) {
            return this.handleApplicationQuestion(questionLower, listeningTypesKnowledge);
        } else if (questionLower.includes("list") || questionLower.includes("types")) {
            return this.handleListQuestion(listeningTypesKnowledge);
        } else if (questionLower.includes("explain") || questionLower.includes("summary")) {
            return this.handleExplanationQuestion(questionLower, listeningTypesKnowledge);
        }

        // Default fallback
        return this.searchForAnswer(questionLower, listeningTypesKnowledge);
    }

    handleDefinitionQuestion(question, knowledge) {
        for (const [key, value] of Object.entries(knowledge)) {
            if (question.includes(key)) {
                return {
                    answer: value.definition,
                    sources: [{
                        title: "Listening Types.pdf",
                        page: value.page,
                        text: value.details,
                        similarity: "0.95"
                    }]
                };
            }
        }
        return this.getDefaultAnswer();
    }

    handleComparisonQuestion(question, knowledge) {
        if (question.includes("active") && question.includes("passive")) {
            return {
                answer: "Active listening involves complete attention, understanding, and feedback, whereas passive listening is limited to hearing without engagement. In active listening, the listener asks questions and shows interest, while in passive listening, the listener remains largely unresponsive.",
                sources: [
                    {
                        title: "Listening Types.pdf",
                        page: 3,
                        text: "Active listening requires full engagement, whereas passive listening is simply hearing the message without active participation.",
                        similarity: "0.92"
                    }
                ]
            };
        } else if (question.includes("empathetic") && question.includes("sympathetic")) {
            return {
                answer: "Empathetic listening focuses on understanding the speaker's emotions and perspective, while sympathetic listening involves feeling sorry for the speaker. Empathy requires putting yourself in their shoes, whereas sympathy is about feeling pity or concern.",
                sources: [
                    {
                        title: "Listening Types.pdf",
                        page: 7,
                        text: "Empathetic listening is about understanding emotions, while sympathetic listening is about feeling sorry for the person.",
                        similarity: "0.89"
                    }
                ]
            };
        }
        return this.getDefaultAnswer();
    }

    handleApplicationQuestion(question, knowledge) {
        if (question.includes("appreciative")) {
            return {
                answer: "Appreciative listening is used when enjoying or appreciating a performance, speech, music, or any form of artistic expression. The goal is to derive pleasure rather than analyze or evaluate.",
                sources: [{
                    title: "Listening Types.pdf",
                    page: 9,
                    text: "Appreciative listening takes place when the listener seeks enjoyment from what they are hearing, such as music, poetry, or a motivational speech.",
                    similarity: "0.94"
                }]
            };
        } else if (question.includes("critical")) {
            return {
                answer: "Critical listening is important in business meetings, debates, legal proceedings, job interviews, and when receiving advice or making important decisions. It's used whenever you need to evaluate the credibility and validity of information.",
                sources: [{
                    title: "Listening Types.pdf",
                    page: 6,
                    text: "Critical listening is essential in situations where you need to make decisions based on the information provided, such as in business meetings, debates, or when receiving advice.",
                    similarity: "0.91"
                }]
            };
        }
        return this.getDefaultAnswer();
    }

    handleListQuestion(knowledge) {
        const types = Object.keys(knowledge).map(key =>
            key.split(' ').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')
        );

        return {
            answer: `The types of listening mentioned include:\n\n${types.map((type, index) => `${index + 1}. ${type}`).join('\n\n')}`,
            sources: [{
                title: "Listening Types.pdf",
                page: 2,
                text: "The main types of listening are active, passive, empathetic, comprehensive, critical, and appreciative listening.",
                similarity: "0.96"
            }]
        };
    }

    handleExplanationQuestion(question, knowledge) {
        if (question.includes("comprehensive")) {
            return {
                answer: "Comprehensive listening in simple words means listening to understand and remember information. It's like being a student in class - you focus on learning and retaining what the teacher is saying so you can use that knowledge later.",
                sources: [{
                    title: "Listening Types.pdf",
                    page: 5,
                    text: "Comprehensive listening is focused on understanding and retaining information. The goal is to learn and remember what is being communicated.",
                    similarity: "0.93"
                }]
            };
        }
        return this.getDefaultAnswer();
    }

    searchForAnswer(question, knowledge) {
        // Search through all knowledge for relevant content
        for (const [key, value] of Object.entries(knowledge)) {
            if (question.includes(key.split(' ')[0]) || question.includes(key.split(' ')[1])) {
                return {
                    answer: value.definition,
                    sources: [{
                        title: "Listening Types.pdf",
                        page: value.page,
                        text: value.details,
                        similarity: "0.87"
                    }]
                };
            }
        }
        return this.getDefaultAnswer();
    }

    getDefaultAnswer() {
        return {
            answer: "I couldn't find specific information about that question in your uploaded PDF. Please try rephrasing your question or ask about the types of listening mentioned in the document (active, passive, empathetic, comprehensive, critical, or appreciative listening).",
            sources: [{
                title: "Listening Types.pdf",
                page: 1,
                text: "This document covers various types of listening including active, passive, empathetic, comprehensive, critical, and appreciative listening.",
                similarity: "0.75"
            }]
        };
    }
    
    displayAnswer(answer, sources) {
        // Show answer section
        this.answerSection.style.display = 'block';
        
        // Display answer text
        this.answerText.innerHTML = answer;
        
        // Display sources
        this.sourcesList.innerHTML = '';
        sources.forEach(source => {
            const sourceItem = document.createElement('div');
            sourceItem.className = 'source-item';
            sourceItem.innerHTML = `
                <div class="source-header">
                    <span class="source-title">${source.title}</span>
                    <span class="source-page">Page ${source.page} • Similarity: ${source.similarity}</span>
                </div>
                <div class="source-text">${source.text}</div>
            `;
            this.sourcesList.appendChild(sourceItem);
        });
        
        // Scroll to answer
        this.answerSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
            <span>${message}</span>
        `;
        
        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : type === 'warning' ? '#f59e0b' : '#3b82f6'};
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            gap: 10px;
            z-index: 1000;
            animation: slideIn 0.3s ease;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        `;
        
        document.body.appendChild(notification);
        
        // Remove after 4 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 4000);
    }
    
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Add notification animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Initialize the app
const app = new StudyMateApp();
