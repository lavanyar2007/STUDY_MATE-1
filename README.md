# 📚 StudyMate - AI-Powered Academic PDF Q&A Assistant

**Powered by IBM Granite AI Models**

StudyMate is a complete, production-ready AI academic assistant that enables students to interact with their study materials through natural language conversations. Upload your textbooks, lecture notes, and research papers, then ask questions and get accurate, source-grounded answers powered by IBM's advanced Granite language models.

## 🎯 **Complete IBM Granite Integration**

StudyMate is fully integrated with **IBM Watsonx AI** and uses **IBM Granite models** for:
- **Advanced language understanding** for academic content
- **Source-grounded answer generation** with no hallucinations
- **Academic-focused responses** tailored for student learning
- **Multi-document reasoning** across your entire study library

## 🌟 Key Features

### 1. **Conversational Q&A from Academic PDFs**
- Ask natural-language questions and receive contextual answers grounded in your uploaded study materials
- Supports multiple PDF documents simultaneously
- Academic-focused responses tailored for student learning

### 2. **Accurate Text Extraction and Preprocessing**
- High-quality text extraction using PyMuPDF
- Intelligent chunking with 500-word segments and 100-word overlap for better context retention
- Preserves academic formatting, equations, and references

### 3. **Semantic Search Using FAISS and Embeddings**
- Advanced semantic search using SentenceTransformers embeddings
- Fast similarity search with FAISS indexing
- Retrieves the most relevant text chunks for precise question matching

### 4. **LLM-Based Answer Generation**
- Powered by IBM Watsonx's Granite model for informative, grounded answers
- Strict source grounding - answers only from uploaded documents
- No AI "hallucinations" - every response is linked to source material

### 5. **User-Friendly Local Interface**
- Clean, intuitive Streamlit-based frontend
- Real-time document processing and question answering
- Source verification with expandable reference sections
- Privacy-first local execution

## 🚀 **One-Click Setup & Launch**

### **Automated Setup (Recommended)**

Run the automated setup script that handles everything:

```bash
python setup_studymate.py
```

This will:
- ✅ Install all dependencies automatically
- ✅ Create configuration files
- ✅ Verify IBM Granite connection
- ✅ Launch StudyMate in your browser

### **Manual Setup**

If you prefer manual setup:

1. **Install dependencies:**
```bash
pip install streamlit PyMuPDF sentence-transformers faiss-cpu ibm-watsonx-ai python-dotenv numpy
```

2. **Configure IBM Watsonx:**
Create `.env` file:
```env
IBM_WATSONX_API_KEY=your_ibm_cloud_api_key_here
IBM_WATSONX_PROJECT_ID=your_watsonx_project_id_here
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

3. **Launch StudyMate:**
```bash
streamlit run studymate_complete.py
```

### **Prerequisites**
- Python 3.8+
- IBM Cloud account with Watsonx AI access
- 4GB+ RAM (recommended)

## 📖 How to Use

### Step 1: Upload Documents
- Click "Choose PDF files" in the upload section
- Select one or more academic PDF files (textbooks, notes, papers)
- Wait for processing to complete

### Step 2: Ask Questions
- Type your question in the text area
- Click "Get Answer" to receive a response
- View the answer along with source references

### Step 3: Verify Sources
- Expand the "Referenced Sources" section
- Review the exact text passages used to generate the answer
- Check page numbers and similarity scores for verification

## 🏗️ Architecture

### Architectural Flow

1. **PDF Upload & Processing**
   - User uploads academic PDFs via Streamlit interface
   - PyMuPDF extracts text from each page
   - Text is cleaned and split into 500-word chunks with 100-word overlap

2. **Embedding & Indexing**
   - SentenceTransformers generates semantic embeddings for each chunk
   - Embeddings stored in FAISS index for fast similarity search

3. **Question Processing & Retrieval**
   - User question is embedded using the same model
   - FAISS retrieves top-k most relevant chunks based on semantic similarity

4. **Answer Generation**
   - Retrieved chunks + user query formatted into structured prompt
   - IBM Watsonx Granite model generates contextual, grounded answer

5. **Answer Display & Verification**
   - Answer displayed with confidence score
   - Source references shown with page numbers and similarity scores

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `IBM_WATSONX_API_KEY` | IBM Cloud API key | Required |
| `IBM_WATSONX_PROJECT_ID` | Watsonx project ID | Required |
| `IBM_WATSONX_URL` | Watsonx service URL | `https://us-south.ml.cloud.ibm.com` |
| `EMBEDDING_MODEL` | SentenceTransformers model | `all-MiniLM-L6-v2` |
| `LLM_MODEL` | Watsonx model ID | `ibm/granite-13b-chat-v2` |
| `CHUNK_SIZE` | Words per chunk | `500` |
| `OVERLAP_SIZE` | Overlap between chunks | `100` |
| `TOP_K_CHUNKS` | Chunks retrieved per query | `5` |
| `MAX_TOKENS` | Max response tokens | `500` |
| `TEMPERATURE` | Generation temperature | `0.3` |

### Advanced Configuration

For advanced users, modify `src/studymate/core/studymate_app.py` to customize:
- Chunking strategies
- Embedding models
- Search parameters
- Response formatting

## 🎯 Unique Value Proposition

### **Strict Source Grounding**
Every answer is generated only from uploaded PDFs, ensuring accuracy and eliminating AI "hallucinations." Each answer links to exact paragraphs for verification.

### **Student-Centric Design**
Tailored for academic needs such as concept clarification, exam preparation, and syllabus-based learning, rather than generic document Q&A.

### **Privacy-First Local Execution**
Runs locally using Streamlit, so academic materials never leave your system, protecting sensitive notes or research.

### **Lightweight & Fast**
Optimized for quick setup and real-time response on standard laptops without heavy infrastructure requirements.

## 🌍 Social Impact & Business Implications

StudyMate makes academic learning more efficient, inclusive, and accessible by allowing students to instantly query study materials instead of manually searching through lengthy PDFs. This especially benefits students in rural or under-resourced areas where access to human tutors is limited.

The lightweight architecture enables rapid deployment - a functional MVP can be deployed within days with minimal infrastructure since it runs locally on laptops. Budget requirements are low, covering only basic development tools and limited API usage for LLM calls.

## 🛠️ Development

### Project Structure
```
Study_mate/
├── src/studymate/
│   ├── core/
│   │   ├── pdf_processor.py      # PDF text extraction
│   │   ├── vector_store.py       # Embeddings & search
│   │   ├── llm_client.py         # IBM Watsonx integration
│   │   └── studymate_app.py      # Main application
│   └── utils/
│       └── config.py             # Configuration management
├── tests/                        # Unit tests
├── data/                         # Vector indices (auto-created)
├── uploads/                      # Temporary uploads (auto-created)
├── app.py                        # Streamlit frontend
├── requirements.txt              # Dependencies
└── README.md                     # This file
```

### Running Tests
```bash
pytest tests/ -v
```

### Code Formatting
```bash
black src/ tests/
flake8 src/ tests/
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For support, please open an issue on GitHub or contact the development team.

## 🙏 Acknowledgments

- IBM Watsonx AI for powerful language models
- Hugging Face for SentenceTransformers
- Facebook AI for FAISS vector search
- PyMuPDF team for excellent PDF processing
- Streamlit for the amazing web framework
