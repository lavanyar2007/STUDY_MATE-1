# StudyMate Installation Guide

This guide will help you set up StudyMate on your local machine.

## Prerequisites

- **Python 3.8 or higher** - [Download Python](https://www.python.org/downloads/)
- **IBM Cloud Account** - [Sign up for IBM Cloud](https://cloud.ibm.com/registration)
- **IBM Watsonx AI Access** - [Get Watsonx access](https://www.ibm.com/products/watsonx-ai)
- **4GB+ RAM** (recommended for optimal performance)

## Step 1: Get IBM Watsonx Credentials

1. **Log in to IBM Cloud Console**
   - Go to [IBM Cloud](https://cloud.ibm.com/)
   - Sign in with your IBM Cloud account

2. **Create a Watsonx AI Service Instance**
   - Navigate to the [Watsonx AI service](https://cloud.ibm.com/catalog/services/watsonx-ai)
   - Click "Create" to create a new instance
   - Choose your region and pricing plan

3. **Get Your API Key**
   - Go to [IBM Cloud API Keys](https://cloud.ibm.com/iam/apikeys)
   - Click "Create an IBM Cloud API key"
   - Give it a name (e.g., "StudyMate API Key")
   - Copy and save the API key securely

4. **Get Your Project ID**
   - Go to your Watsonx AI instance
   - Navigate to "Projects" or create a new project
   - Copy the Project ID from the project details

## Step 2: Download and Setup StudyMate

1. **Clone or Download the Repository**
   ```bash
   # If using git
   git clone <repository-url>
   cd Study_mate
   
   # Or download and extract the ZIP file
   ```

2. **Create a Virtual Environment (Recommended)**
   ```bash
   python -m venv studymate_env
   
   # On Windows
   studymate_env\Scripts\activate
   
   # On macOS/Linux
   source studymate_env/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Step 3: Configure Environment

1. **Copy the Environment Template**
   ```bash
   cp .env.example .env
   ```

2. **Edit the .env File**
   Open `.env` in a text editor and add your credentials:
   ```env
   IBM_WATSONX_API_KEY=your_api_key_here
   IBM_WATSONX_PROJECT_ID=your_project_id_here
   IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
   ```

   Replace:
   - `your_api_key_here` with your IBM Cloud API key
   - `your_project_id_here` with your Watsonx project ID

## Step 4: Launch StudyMate

### Option 1: Using the Launcher Script (Recommended)
```bash
python run_studymate.py
```

### Option 2: Direct Streamlit Launch
```bash
streamlit run app.py
```

## Step 5: Access the Application

1. **Open Your Browser**
   - The application will automatically open at `http://localhost:8501`
   - If it doesn't open automatically, navigate to this URL manually

2. **Verify Setup**
   - Check the sidebar for "Application Status"
   - All components should show green checkmarks
   - If there are issues, check the terminal for error messages

## Troubleshooting

### Common Issues

#### 1. "IBM Watsonx credentials not provided"
- **Solution**: Make sure your `.env` file contains valid `IBM_WATSONX_API_KEY` and `IBM_WATSONX_PROJECT_ID`
- **Check**: Verify the API key is correct and has proper permissions

#### 2. "Failed to load model"
- **Solution**: Check your internet connection - models are downloaded on first use
- **Alternative**: Try a different embedding model in the configuration

#### 3. "Module not found" errors
- **Solution**: Make sure you've installed all dependencies with `pip install -r requirements.txt`
- **Check**: Verify you're using the correct Python environment

#### 4. "Permission denied" errors
- **Solution**: Make sure the `data/` and `uploads/` directories are writable
- **Fix**: Run `chmod 755 data uploads` on Unix systems

#### 5. Slow performance
- **Solution**: Ensure you have at least 4GB RAM available
- **Optimization**: Reduce `CHUNK_SIZE` and `TOP_K_CHUNKS` in `.env` file

### Getting Help

1. **Check the Logs**
   - Look at the terminal output for detailed error messages
   - Enable debug logging by setting `STUDYMATE_LOG_LEVEL=DEBUG` in `.env`

2. **Verify Dependencies**
   ```bash
   pip list | grep -E "(streamlit|sentence-transformers|faiss|PyMuPDF|ibm-watsonx-ai)"
   ```

3. **Test Individual Components**
   ```bash
   python -c "import streamlit; print('Streamlit OK')"
   python -c "import sentence_transformers; print('SentenceTransformers OK')"
   python -c "import faiss; print('FAISS OK')"
   python -c "import fitz; print('PyMuPDF OK')"
   ```

## Next Steps

Once StudyMate is running:

1. **Upload Your First PDF**
   - Click "Choose PDF files" in the upload section
   - Select an academic PDF (textbook, notes, research paper)
   - Wait for processing to complete

2. **Ask Your First Question**
   - Type a question about the content in your PDF
   - Click "Get Answer"
   - Review the answer and source references

3. **Explore Features**
   - Try uploading multiple PDFs
   - Ask different types of questions
   - Check the confidence scores and source references

## Performance Tips

- **For better performance**: Use PDFs with clear, well-formatted text
- **For faster processing**: Keep PDFs under 50 pages each
- **For better answers**: Ask specific, focused questions
- **For memory efficiency**: Clear documents when switching to new topics

## Security Notes

- Your API keys are stored locally in the `.env` file
- PDF content is processed locally and never sent to external servers (except for LLM API calls)
- Vector indices are stored locally in the `data/` directory
- Uploaded files are temporarily stored in the `uploads/` directory

Enjoy using StudyMate for your academic studies! 📚✨
