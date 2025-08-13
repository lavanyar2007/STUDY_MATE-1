"""
StudyMate - AI-Powered Academic PDF Q&A Assistant

Streamlit frontend for the StudyMate application providing an intuitive
interface for document upload, question input, and answer visualization.
"""

import streamlit as st
import os
import tempfile
import logging
from typing import List
import sys

# Add src to path for imports
sys.path.append('src')

# Try to import StudyMate components, fallback to demo mode if not available
try:
    from studymate.core.studymate_app import StudyMateApp, StudyMateConfig
    DEMO_MODE = False
except ImportError as e:
    st.error(f"StudyMate components not available: {e}")
    st.info("Running in demo mode - please install dependencies with: pip install -r requirements.txt")
    DEMO_MODE = True

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="StudyMate - AI Academic Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS for interactive styling
st.markdown("""
<style>
    /* Main styling */
    .main-header {
        font-size: 3rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        animation: fadeInDown 1s ease-out;
    }

    /* Animations */
    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-30px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-50px); }
        to { opacity: 1; transform: translateX(0); }
    }

    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(50px); }
        to { opacity: 1; transform: translateX(0); }
    }

    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }

    /* Interactive sections */
    .upload-section {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        animation: slideInLeft 0.8s ease-out;
        color: white;
    }

    .upload-section:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.2);
    }

    .question-section {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        animation: slideInRight 0.8s ease-out;
    }

    .question-section:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.2);
    }

    .answer-section {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        padding: 2rem;
        border-radius: 20px;
        border-left: 6px solid #ff6b6b;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        animation: fadeInDown 0.6s ease-out;
    }

    .source-section {
        background: linear-gradient(135deg, #e3ffe7 0%, #d9e7ff 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-top: 1rem;
        border: 2px solid #4ecdc4;
        transition: all 0.3s ease;
    }

    .source-section:hover {
        transform: scale(1.02);
        box-shadow: 0 5px 20px rgba(78, 205, 196, 0.3);
    }

    /* Status indicators */
    .confidence-high {
        color: #28a745;
        font-weight: bold;
        animation: pulse 2s infinite;
    }
    .confidence-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .confidence-low {
        color: #dc3545;
        font-weight: bold;
    }

    /* Interactive buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.75rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        animation: pulse 0.6s ease-in-out;
    }

    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }

    /* Progress indicators */
    .progress-bar {
        width: 100%;
        height: 6px;
        background: #e0e0e0;
        border-radius: 3px;
        overflow: hidden;
        margin: 1rem 0;
    }

    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea, #764ba2);
        border-radius: 3px;
        animation: progress 2s ease-in-out;
    }

    @keyframes progress {
        from { width: 0%; }
        to { width: 100%; }
    }

    /* Chat bubbles */
    .chat-bubble {
        background: white;
        padding: 1rem;
        border-radius: 20px;
        margin: 0.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }

    .chat-bubble:hover {
        transform: translateX(5px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.15);
    }

    /* Floating elements */
    .floating {
        animation: floating 3s ease-in-out infinite;
    }

    @keyframes floating {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }

    /* Glowing effect */
    .glow {
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
        animation: glow 2s ease-in-out infinite alternate;
    }

    @keyframes glow {
        from { box-shadow: 0 0 20px rgba(102, 126, 234, 0.5); }
        to { box-shadow: 0 0 30px rgba(102, 126, 234, 0.8); }
    }
</style>
""", unsafe_allow_html=True)


def initialize_app():
    """Initialize StudyMate application with enhanced session state."""
    if 'studymate_app' not in st.session_state:
        if not DEMO_MODE:
            config = StudyMateConfig()
            st.session_state.studymate_app = StudyMateApp(config)
        else:
            st.session_state.studymate_app = None
        st.session_state.uploaded_files = []
        st.session_state.chat_history = []
        st.session_state.show_examples = False
        st.session_state.processing_status = ""
        st.session_state.total_questions = 0

    # Initialize session start time if not set
    if 'session_start_time' not in st.session_state:
        import datetime
        st.session_state.session_start_time = datetime.datetime.now()


def save_uploaded_files(uploaded_files) -> List[str]:
    """Save uploaded files to temporary directory and return paths."""
    temp_dir = tempfile.mkdtemp()
    file_paths = []
    
    for uploaded_file in uploaded_files:
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        file_paths.append(file_path)
    
    return file_paths


def display_confidence(confidence: float):
    """Display confidence score with appropriate styling."""
    if confidence >= 0.7:
        st.markdown(f'<span class="confidence-high">Confidence: {confidence:.1%}</span>', 
                   unsafe_allow_html=True)
    elif confidence >= 0.4:
        st.markdown(f'<span class="confidence-medium">Confidence: {confidence:.1%}</span>', 
                   unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="confidence-low">Confidence: {confidence:.1%}</span>', 
                   unsafe_allow_html=True)


def main():
    """Enhanced interactive Streamlit application."""
    initialize_app()

    # Session statistics are handled in initialize_app()

    # Floating help widget
    st.markdown('''
    <div style="position: fixed; bottom: 20px; right: 20px; z-index: 999;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; padding: 1rem; border-radius: 50px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.3); cursor: pointer;
                animation: floating 3s ease-in-out infinite;">
        <span style="font-size: 1.2rem;">💡</span>
        <span style="margin-left: 0.5rem; font-weight: bold;">Need Help?</span>
    </div>
    ''', unsafe_allow_html=True)
    
    # Interactive Header with animations
    st.markdown('''
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 class="main-header floating">📚 StudyMate</h1>
        <p style="font-size: 1.3rem; color: #666; animation: fadeInDown 1.2s ease-out;">
            🤖 AI-Powered Academic PDF Q&A Assistant
        </p>
        <div style="display: flex; justify-content: center; gap: 20px; margin-top: 1rem;">
            <span style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem;">
                🎯 Source Grounded
            </span>
            <span style="background: linear-gradient(135deg, #f093fb, #f5576c); color: white; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem;">
                🔒 Privacy First
            </span>
            <span style="background: linear-gradient(135deg, #a8edea, #fed6e3); color: #333; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem;">
                ⚡ IBM Granite
            </span>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Enhanced Interactive Sidebar
    with st.sidebar:
        st.markdown('''
        <div style="text-align: center; margin-bottom: 2rem;">
            <h2 style="color: white; margin-bottom: 1rem;">📊 StudyMate Control</h2>
            <div class="progress-bar">
                <div class="progress-fill" style="width: 85%;"></div>
            </div>
        </div>
        ''', unsafe_allow_html=True)

        if not DEMO_MODE and st.session_state.studymate_app is not None:
            try:
                # Health check
                health = st.session_state.studymate_app.health_check()
                if health['status']['overall']:
                    st.success("✅ All systems operational")
                else:
                    st.warning("⚠️ Some components need attention")
                    for component, status in health['status'].items():
                        if component != 'overall':
                            icon = "✅" if status else "❌"
                            st.write(f"{icon} {component.replace('_', ' ').title()}")

                # Document stats
                stats = st.session_state.studymate_app.get_document_stats()
                st.metric("Documents Loaded", stats['loaded_documents'])
                st.metric("Text Chunks", stats['vector_store_stats'].get('total_chunks', 0))

                if stats['document_names']:
                    st.subheader("📄 Loaded Documents")
                    for doc_name in stats['document_names']:
                        st.write(f"• {doc_name}")

                # Clear documents button
                if st.button("🗑️ Clear All Documents", type="secondary"):
                    st.session_state.studymate_app.clear_documents()
                    st.session_state.uploaded_files = []
                    st.session_state.chat_history = []
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Running in demo mode due to missing dependencies")
        else:
            # Enhanced demo mode status
            st.markdown('''
            <div style="background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%);
                        padding: 1rem; border-radius: 15px; margin-bottom: 1rem;">
                <h4 style="color: #2d3436; text-align: center; margin-bottom: 0.5rem;">🔧 Demo Mode</h4>
                <p style="color: #2d3436; text-align: center; margin: 0; font-size: 0.9rem;">
                    Install dependencies for full AI power!
                </p>
            </div>
            ''', unsafe_allow_html=True)

            st.code("pip install -r requirements.txt", language="bash")

            # Interactive metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("📄 Documents", 0, help="Upload PDFs to get started")
            with col2:
                st.metric("🧩 Chunks", 0, help="Text segments for AI processing")

        # Session statistics
        st.markdown("---")
        st.markdown("📊 **Session Stats**")

        import datetime
        session_time = datetime.datetime.now() - st.session_state.session_start_time
        minutes = int(session_time.total_seconds() // 60)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("⏱️ Time", f"{minutes}m", help="Time spent in this session")
        with col2:
            st.metric("❓ Questions", len(st.session_state.chat_history), help="Questions asked this session")

        # Quick tips
        st.markdown("---")
        st.markdown("💡 **Quick Tips**")
        tips = [
            "📚 Upload multiple PDFs for comprehensive answers",
            "🎯 Ask specific questions for better results",
            "📖 Check source references to verify answers",
            "🔍 Use keywords from your documents"
        ]

        for tip in tips:
            st.markdown(f"• {tip}", help="Click for more info")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Enhanced Document Upload Section
        st.markdown('''
        <div class="upload-section glow">
            <h3 style="color: white; text-align: center; margin-bottom: 1rem;">
                📁 Upload Your Study Materials
            </h3>
            <p style="color: white; text-align: center; opacity: 0.9;">
                🎓 Textbooks • 📝 Lecture Notes • 📄 Research Papers
            </p>
        </div>
        ''', unsafe_allow_html=True)

        # Interactive file upload with progress
        uploaded_files = st.file_uploader(
            "📎 Drag & Drop or Browse Files",
            type=['pdf'],
            accept_multiple_files=True,
            help="💡 Tip: Upload multiple PDFs for comprehensive Q&A across all your materials"
        )

        # Show upload progress
        if uploaded_files:
            st.markdown('''
            <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                        padding: 1rem; border-radius: 15px; margin: 1rem 0;">
                <p style="color: white; text-align: center; margin: 0;">
                    📊 Processing {} file(s)...
                </p>
            </div>
            '''.format(len(uploaded_files)), unsafe_allow_html=True)
        
        if uploaded_files and uploaded_files != st.session_state.uploaded_files:
            with st.spinner("Processing uploaded documents..."):
                try:
                    # Save files temporarily
                    file_paths = save_uploaded_files(uploaded_files)
                    
                    # Process documents
                    result = st.session_state.studymate_app.upload_documents(file_paths)
                    
                    if result['success']:
                        st.success(f"✅ {result['message']}")
                        st.session_state.uploaded_files = uploaded_files
                        
                        # Display processing stats
                        stats = result['stats']
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.metric("Documents", stats['total_documents'])
                        with col_b:
                            st.metric("Text Chunks", stats['total_chunks'])
                        with col_c:
                            st.metric("Embeddings", stats['vector_store_stats']['total_chunks'])
                    else:
                        st.error(f"❌ {result['message']}")
                        
                except Exception as e:
                    st.error(f"Error processing files: {str(e)}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Enhanced Question Input Section
        st.markdown('''
        <div class="question-section">
            <h3 style="text-align: center; margin-bottom: 1rem; color: #333;">
                🤔 What Would You Like to Know?
            </h3>
            <div style="display: flex; justify-content: center; gap: 10px; margin-bottom: 1rem;">
                <span style="background: #667eea; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; font-size: 0.8rem;">
                    💡 Concepts
                </span>
                <span style="background: #f093fb; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; font-size: 0.8rem;">
                    📖 Definitions
                </span>
                <span style="background: #4ecdc4; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; font-size: 0.8rem;">
                    🔍 Examples
                </span>
            </div>
        </div>
        ''', unsafe_allow_html=True)

        # Interactive question input
        question = st.text_area(
            "💭 Type your question here:",
            placeholder="🎯 Try: 'What are the main concepts in Chapter 3?' or 'How does photosynthesis work?'",
            height=120,
            help="🚀 Pro tip: Be specific for better answers! Ask about concepts, definitions, or page references."
        )

        # Enhanced action buttons
        col_ask, col_clear, col_examples = st.columns([2, 1, 1])
        with col_ask:
            ask_button = st.button("🔍 Get Smart Answer", type="primary", use_container_width=True)
        with col_clear:
            if st.button("🧹 Clear", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
        with col_examples:
            if st.button("💡 Examples", use_container_width=True):
                st.session_state.show_examples = not st.session_state.get('show_examples', False)

        # Show example questions
        if st.session_state.get('show_examples', False):
            st.markdown('''
            <div style="background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%);
                        padding: 1rem; border-radius: 15px; margin-top: 1rem;">
                <h4 style="color: #2d3436; margin-bottom: 0.5rem;">🎯 Example Questions:</h4>
                <ul style="color: #2d3436; margin: 0;">
                    <li>"What are the key points in Chapter 5?"</li>
                    <li>"Explain the theory mentioned on page 42"</li>
                    <li>"How does [concept] relate to [other concept]?"</li>
                    <li>"What examples are given for [topic]?"</li>
                </ul>
            </div>
            ''', unsafe_allow_html=True)
    
    # Process question
    if ask_button and question.strip():
        if DEMO_MODE or st.session_state.studymate_app is None:
            st.warning("⚠️ Demo Mode: Please install dependencies and configure credentials to ask questions.")
            st.info("1. Run: `pip install -r requirements.txt`\n2. Configure IBM Watsonx credentials in .env file")

            # Add demo response to show functionality
            demo_result = {
                'success': True,
                'answer': f"This is a demo response to your question: '{question}'. To get real AI-powered answers from your PDFs using IBM Granite models, please install the dependencies and configure your IBM Watsonx credentials.",
                'sources': [],
                'confidence': 0.8
            }
            st.session_state.chat_history.append({
                'question': question,
                'result': demo_result
            })
            st.rerun()

        else:
            try:
                if not hasattr(st.session_state.studymate_app, 'loaded_documents') or not st.session_state.studymate_app.loaded_documents:
                    st.warning("⚠️ Please upload PDF documents first before asking questions.")
                else:
                    with st.spinner("Searching documents and generating answer..."):
                        result = st.session_state.studymate_app.ask_question(question)

                        # Add to chat history
                        st.session_state.chat_history.append({
                            'question': question,
                            'result': result
                        })
                        st.rerun()

            except Exception as e:
                st.error(f"Error processing question: {str(e)}")
                # Add error to chat history
                error_result = {
                    'success': False,
                    'answer': f"Error: {str(e)}",
                    'sources': [],
                    'confidence': 0.0
                }
                st.session_state.chat_history.append({
                    'question': question,
                    'result': error_result
                })
    
    # Enhanced Interactive Chat History
    if st.session_state.chat_history:
        st.markdown('''
        <div style="text-align: center; margin: 2rem 0;">
            <h2 style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                       -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                💬 Your Learning Journey
            </h2>
        </div>
        ''', unsafe_allow_html=True)

        # Display most recent first with enhanced styling
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            # Question bubble
            st.markdown(f'''
            <div class="chat-bubble" style="background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
                                           border-left: 4px solid #2196f3; margin-bottom: 1rem;">
                <h4 style="color: #1976d2; margin-bottom: 0.5rem;">🙋‍♀️ Your Question:</h4>
                <p style="color: #333; margin: 0; font-size: 1.1rem;">{chat['question']}</p>
            </div>
            ''', unsafe_allow_html=True)

            result = chat['result']

            if result['success']:
                # Answer bubble
                st.markdown(f'''
                <div class="chat-bubble answer-section" style="margin-bottom: 1rem;">
                    <h4 style="color: #ff6b6b; margin-bottom: 1rem;">🤖 StudyMate's Answer:</h4>
                    <div style="background: white; padding: 1rem; border-radius: 10px;
                                box-shadow: inset 0 2px 5px rgba(0,0,0,0.1);">
                        <p style="color: #333; margin: 0; line-height: 1.6;">{result['answer']}</p>
                    </div>
                </div>
                ''', unsafe_allow_html=True)

                # Confidence indicator
                if 'confidence' in result:
                    confidence = result['confidence']
                    conf_color = "#28a745" if confidence >= 0.7 else "#ffc107" if confidence >= 0.4 else "#dc3545"
                    conf_text = "High" if confidence >= 0.7 else "Medium" if confidence >= 0.4 else "Low"

                    st.markdown(f'''
                    <div style="text-align: center; margin: 1rem 0;">
                        <span style="background: {conf_color}; color: white; padding: 0.5rem 1rem;
                                     border-radius: 20px; font-weight: bold;">
                            🎯 Confidence: {conf_text} ({confidence:.1%})
                        </span>
                    </div>
                    ''', unsafe_allow_html=True)

                # Interactive sources
                if result['sources']:
                    st.markdown('''
                    <h4 style="color: #4ecdc4; margin: 1.5rem 0 1rem 0;">
                        📚 Source References (Click to expand):
                    </h4>
                    ''', unsafe_allow_html=True)

                    for j, source in enumerate(result['sources'], 1):
                        with st.expander(f"📄 Source {j}: Page {source['page_number']} from {source['source_file']}",
                                       expanded=False):
                            st.markdown(f'''
                            <div class="source-section">
                                <div style="background: white; padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
                                    <p style="color: #333; line-height: 1.6; margin: 0;">{source['text']}</p>
                                </div>
                                <div style="display: flex; justify-content: space-between; font-size: 0.9rem; color: #666;">
                                    <span>🎯 Relevance: {source['similarity_score']:.1%}</span>
                                    <span>📝 Words: {source['word_count']}</span>
                                </div>
                            </div>
                            ''', unsafe_allow_html=True)
            else:
                # Error bubble
                st.markdown(f'''
                <div class="chat-bubble" style="background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
                                               border-left: 4px solid #f44336;">
                    <h4 style="color: #d32f2f; margin-bottom: 0.5rem;">⚠️ Error:</h4>
                    <p style="color: #333; margin: 0;">{result['answer']}</p>
                </div>
                ''', unsafe_allow_html=True)

            # Separator
            if i < len(st.session_state.chat_history) - 1:
                st.markdown('<hr style="margin: 2rem 0; border: 1px solid #e0e0e0;">', unsafe_allow_html=True)

    # Interactive Footer
    st.markdown("---")
    st.markdown('''
    <div style="text-align: center; padding: 2rem;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 20px; margin-top: 3rem; color: white;">
        <h3 style="margin-bottom: 1rem;">🚀 Ready to Supercharge Your Learning?</h3>
        <p style="margin-bottom: 1.5rem; opacity: 0.9;">
            StudyMate uses IBM Granite AI to provide accurate, source-grounded answers from your academic materials.
        </p>
        <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
            <div style="background: rgba(255,255,255,0.2); padding: 1rem; border-radius: 15px; min-width: 150px;">
                <h4 style="margin: 0; font-size: 1.2rem;">🎯</h4>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Source Grounded</p>
            </div>
            <div style="background: rgba(255,255,255,0.2); padding: 1rem; border-radius: 15px; min-width: 150px;">
                <h4 style="margin: 0; font-size: 1.2rem;">🔒</h4>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Privacy First</p>
            </div>
            <div style="background: rgba(255,255,255,0.2); padding: 1rem; border-radius: 15px; min-width: 150px;">
                <h4 style="margin: 0; font-size: 1.2rem;">⚡</h4>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">IBM Granite AI</p>
            </div>
        </div>
        <p style="margin-top: 1.5rem; font-size: 0.9rem; opacity: 0.8;">
            Made with ❤️ for students worldwide • Powered by IBM Watsonx
        </p>
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
