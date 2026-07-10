# Personalized AI Tutor

A complete full-stack AI tutoring application that leverages LangChain, Groq AI, and vector embeddings to provide personalized learning experiences.

## 🎯 Project Overview

This application creates an intelligent tutoring system that:
- Processes and stores uploaded documents using Sentence-BERT embeddings
- Retrieves relevant context using FAISS vector similarity search
- Generates responses using Groq AI's powerful language models
- Maintains conversational memory for contextual learning
- Supports multiple document formats (PDF, CSV, TXT, DOC/DOCX)

## 🚀 Features

- **Document Upload**: Support for PDF, CSV, TXT, and DOC/DOCX files
- **Vector Storage**: FAISS-based document indexing and retrieval
- **Model Selection**: Choose from various Groq AI models (Mixtral, Gemma, LLaMA 3, etc.)
- **Chat Memory**: Maintains conversation context across sessions
- **Responsive UI**: Clean, modern single-page interface
- **Secure**: Environment-based API key management

## 📋 Prerequisites

- Python 3.8+
- Groq AI API key
- Internet connection for model inference

## 🛠️ Setup Instructions

### 1. Clone and Navigate
```bash
cd AI_tutor
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Setup
Create a `.env` file in the project root:
```bash
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📚 Usage Guide

### Uploading Documents
1. Click "Choose File" to select your document
2. Supported formats: PDF, CSV, TXT, DOC/DOCX
3. The system will automatically extract text and add to the knowledge base

### Choosing Models
- Use the dropdown to select from available Groq models
- Different models may have varying response quality and speed
- Popular options: Mixtral-8x7b, Gemma-7b, LLaMA-3-8b

### Starting Conversations
1. Type your question in the chat input
2. The system will:
   - Search uploaded documents for relevant context
   - Combine your question with retrieved information
   - Generate a response using the selected model
   - Maintain conversation history

## 🏗️ Project Structure

```
AI_tutor/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── .env                  # Environment variables (create this)
├── app/
│   ├── __init__.py       # Flask app initialization
│   ├── routes.py         # API endpoints
│   ├── rag_chain.py      # LangChain RAG implementation
│   ├── document_processor.py  # File processing utilities
│   └── vector_store.py   # FAISS vector store management
├── templates/
│   └── index.html        # Main application interface
├── static/
│   ├── css/
│   │   └── style.css     # Application styling
│   └── js/
│       └── app.js        # Frontend JavaScript
├── data/
│   └── sample_lesson.txt # Sample document for testing
└── uploads/              # User uploaded files (auto-created)
```

## 🔧 Configuration

### Environment Variables
- `GROQ_API_KEY`: Your Groq AI API key (required)
- `FLASK_ENV`: Set to 'development' for debug mode

### Model Selection
Available Groq models include:
- `mixtral-8x7b-32768`
- `llama3-8b-8192`
- `llama3-70b-8192`
- `gemma-7b-it`

## 🚨 Troubleshooting

### Common Issues
1. **API Key Error**: Ensure your `.env` file contains the correct Groq API key
2. **Import Errors**: Make sure all dependencies are installed via `pip install -r requirements.txt`
3. **File Upload Issues**: Check file format compatibility and size limits
4. **Memory Issues**: Large documents may require more RAM

### Performance Tips
- Use smaller models for faster responses
- Limit document size for better processing speed
- Clear chat history periodically to manage memory usage

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues and enhancement requests! 