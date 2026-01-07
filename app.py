"""
Judicial Court Process & Case Flow Explainer Bot
A RAG-powered Streamlit chatbot that explains court procedures.

This bot ONLY explains court procedures and does NOT provide legal advice.
"""

import streamlit as st
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import APP_TITLE, APP_SUBTITLE, DATA_PATH, INDEX_PATH, THEME
from src.rag_engine import RAGEngine
from src.utils import get_sample_questions


# ==================== Page Configuration ====================

st.set_page_config(
    page_title="Judicial Process Explainer",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================== Custom CSS ====================

def get_base64_of_bin_file(bin_file):
    """Read binary file and return base64 string"""
    import base64
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

try:
    img_base64 = get_base64_of_bin_file("assets/lady_justice.png")
    background_image_style = f"""
    /* Lady Justice background watermark */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 80%;
        height: 80%;
        background-image: url('data:image/png;base64,{img_base64}');
        background-size: contain;
        background-repeat: no-repeat;
        background-position: center;
        pointer-events: none;
        z-index: 0;
        opacity: 0.15;  /* Subtle opacity as requested */
    }}
    """
except:
    background_image_style = ""

st.markdown(f"""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600&display=swap');
    
    /* Main theme colors */
    :root {{
        --primary-color: #1a365d;
        --primary-dark: #0f2442;
        --secondary-color: #c9a227;
        --gold-light: #f4e4a6;
        --background-color: #f8fafc;
        --text-color: #1e293b;
        --success-color: #059669;
        --warning-color: #d97706;
        --error-color: #dc2626;
    }}
    
    /* Global styles with Lady Justice background */
    .stApp {{
        background: linear-gradient(180deg, rgba(248,250,252,0.95) 0%, rgba(226,232,240,0.95) 100%);
    }}
    
    {background_image_style}
    
    /* Ensure content is above background */
    .main .block-container {{
        position: relative;
        z-index: 1;
    }}
""", unsafe_allow_html=True)

st.markdown("""
<style>
    /* Header styling with justice theme */
    .main-header {
        background: linear-gradient(135deg, #1a365d 0%, #2c5282 50%, #1a365d 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 40px rgba(26, 54, 93, 0.4);
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(201, 162, 39, 0.3);
    }
    
    .main-header::before {
        content: "⚖️";
        position: absolute;
        right: 30px;
        top: 50%;
        transform: translateY(-50%);
        font-size: 4rem;
        opacity: 0.15;
    }
    
    .main-header::after {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #c9a227, #f4e4a6, #c9a227);
    }
    
    .main-header h1 {
        color: white;
        margin: 0;
        font-family: 'Playfair Display', serif;
        font-size: 2rem;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .main-header p {
        color: #c9a227;
        margin: 0.5rem 0 0 0;
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        font-weight: 500;
    }
    
    /* Justice emblem decoration */
    .justice-emblem {
        text-align: center;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    .justice-emblem .scales {
        font-size: 3rem;
        display: block;
        margin-bottom: 0.5rem;
        filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a365d 0%, #0f2442 100%);
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0;
    }
    
    .sidebar-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        padding: 1.25rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        border: 1px solid rgba(201, 162, 39, 0.2);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    .sidebar-card h3 {
        color: #c9a227;
        margin: 0 0 0.75rem 0;
        font-family: 'Playfair Display', serif;
        font-size: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .sidebar-card p, .sidebar-card li {
        color: #cbd5e1;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    .sidebar-card.warning {
        border-left: 3px solid #dc2626;
        background: rgba(220, 38, 38, 0.1);
    }
    
    .sidebar-card.success {
        border-left: 3px solid #059669;
        background: rgba(5, 150, 105, 0.1);
    }
    
    /* Chat message styling */
    .stChatMessage {
        background: white;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        padding: 1.25rem;
        margin: 0.75rem 0;
        border: 1px solid #e2e8f0;
    }
    
    [data-testid="stChatMessageContent"] {
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        line-height: 1.7;
        color: #1e293b;
    }
    
    /* User message styling */
    [data-testid="stChatMessage"][data-testid*="user"] {
        background: linear-gradient(135deg, #1a365d 0%, #2c5282 100%);
        border: none;
    }
    
    [data-testid="stChatMessage"][data-testid*="user"] [data-testid="stChatMessageContent"] {
        color: white;
    }
    
    /* Chat input styling */
    .stChatInput {
        border-radius: 12px;
        border: 2px solid #c9a227;
        box-shadow: 0 4px 15px rgba(201, 162, 39, 0.2);
    }
    
    .stChatInput:focus-within {
        border-color: #1a365d;
        box-shadow: 0 4px 20px rgba(26, 54, 93, 0.3);
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        text-align: left;
        padding: 0.85rem 1rem;
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(201, 162, 39, 0.3);
        border-radius: 10px;
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: rgba(201, 162, 39, 0.2);
        border-color: #c9a227;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(201, 162, 39, 0.3);
    }
    
    /* Source citation styling */
    .source-box {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #059669;
        margin-top: 0.75rem;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #1a365d;
        background: #f8fafc;
        border-radius: 8px;
    }
    
    /* Info/Warning boxes */
    .stAlert {
        border-radius: 12px;
        border: none;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #64748b;
        font-size: 0.85rem;
        padding: 1.5rem;
        margin-top: 2rem;
        border-top: 2px solid #e2e8f0;
        background: linear-gradient(180deg, transparent, rgba(26, 54, 93, 0.03));
    }
    
    .footer-scales {
        font-size: 1.5rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Divider styling */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #c9a227, transparent);
        margin: 1.5rem 0;
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f5f9;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #c9a227;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #1a365d;
    }
</style>
""", unsafe_allow_html=True)


# ==================== Initialize Session State ====================

if 'messages' not in st.session_state:
    st.session_state.messages = []

# Load API key from secrets (hidden from users)
def get_api_key():
    """Get API key from Streamlit secrets or environment."""
    try:
        return st.secrets["gemini"]["api_key"]
    except:
        import os
        return os.getenv("GOOGLE_API_KEY", "")

if 'rag_engine' not in st.session_state:
    # Initialize RAG engine with API key from secrets
    st.session_state.rag_engine = RAGEngine(
        data_path=DATA_PATH,
        index_path=INDEX_PATH,
        use_faiss=False,
        gemini_api_key=get_api_key()
    )


# ==================== Sidebar ====================

with st.sidebar:
    # Justice emblem at top
    st.markdown("""
    <div class="justice-emblem">
        <span class="scales">⚖️</span>
        <span style="color: #c9a227; font-family: 'Playfair Display', serif; font-size: 0.9rem;">Nyaya Sahayak</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Powered by Gemini badge
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <span style="background: linear-gradient(90deg, #4285f4, #ea4335, #fbbc04, #34a853); 
                     -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                     font-weight: 600; font-size: 0.8rem;">
            ✨ Powered by Gemini Flash
        </span>
    </div>
    """, unsafe_allow_html=True)
    
    # About section
    st.markdown("""
    <div class="sidebar-card">
        <h3>📜 About This Bot</h3>
        <p>I explain <strong>court procedures</strong> in simple language:</p>
        <ul style="margin: 0.5rem 0; padding-left: 1.2rem;">
            <li>⚖️ Filing steps & requirements</li>
            <li>🔨 Hearing stages</li>
            <li>📋 Case flow & timelines</li>
            <li>📄 Document requirements</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # What I cannot do
    st.markdown("""
    <div class="sidebar-card warning">
        <h3>🚫 What I Cannot Do</h3>
        <ul style="margin: 0.5rem 0; padding-left: 1.2rem;">
            <li>Provide legal advice</li>
            <li>Predict case outcomes</li>
            <li>Analyze your case</li>
            <li>Recommend actions</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Sample questions
    st.markdown('<p style="color: #c9a227; font-weight: 600; margin-bottom: 0.75rem;">💡 Try These Questions</p>', unsafe_allow_html=True)
    
    sample_questions = get_sample_questions()
    
    for question in sample_questions[:6]:  # Show first 6
        if st.button(question, key=f"sample_{question[:20]}"):
            st.session_state.pending_question = question
            st.rerun()
    
    st.markdown("---")
    
    # Legal aid info
    st.markdown("""
    <div class="sidebar-card success">
        <h3>📞 Need Legal Help?</h3>
        <p><strong>NALSA Helpline:</strong> 15100</p>
        <p><strong>Website:</strong> <a href="https://nalsa.gov.in" target="_blank" style="color: #c9a227;">nalsa.gov.in</a></p>
        <p style="font-size: 0.8rem; opacity: 0.8;">Free legal aid for eligible persons</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Attractive New Chat button with custom styling
    st.markdown("""
    <style>
    .new-chat-btn {
        background: linear-gradient(135deg, #c9a227 0%, #d4af37 50%, #c9a227 100%);
        color: #1a365d !important;
        font-weight: 700;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(201, 162, 39, 0.4);
        margin-bottom: 1rem;
    }
    .new-chat-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(201, 162, 39, 0.6);
    }
    </style>
    """, unsafe_allow_html=True)
    
    if st.button("✨ Start New Chat", key="new_chat_btn", use_container_width=True):
        # Save current chat to history if it has messages
        if st.session_state.messages:
            first_msg = st.session_state.messages[0]['content'][:30] + "..." if len(st.session_state.messages[0]['content']) > 30 else st.session_state.messages[0]['content']
            st.session_state.chat_history.insert(0, {
                'preview': first_msg,
                'messages': st.session_state.messages.copy()
            })
            # Keep only last 5 chats
            st.session_state.chat_history = st.session_state.chat_history[:5]
        st.session_state.messages = []
        st.rerun()
    
    # Clear Current Chat button (below New Chat)
    if st.button("🗑️ Clear Current Chat", key="clear_chat_btn", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    # Show chat history
    st.markdown("---")
    st.markdown('<p style="color: #94a3b8; font-size: 0.8rem; margin-top: 0.5rem; margin-bottom: 0.5rem;">📜 Recent Chats</p>', unsafe_allow_html=True)
    
    if st.session_state.chat_history:
        for i, chat in enumerate(st.session_state.chat_history[:5]):
            if st.button(f"💬 {chat['preview']}", key=f"history_{i}", use_container_width=True):
                st.session_state.messages = chat['messages']
                st.rerun()
        
        # Clear All History button - stylish and distinct
        st.markdown("""
        <style>
        div.stButton > button[kind="secondary"] {
            background-color: transparent;
            color: #ef4444;
            border: 1px solid #ef4444;
            border-radius: 8px;
            font-size: 0.8rem;
            transition: all 0.3s;
        }
        div.stButton > button[kind="secondary"]:hover {
            background-color: #ef4444;
            color: white;
            border-color: #ef4444;
        }
        </style>
        """, unsafe_allow_html=True)
        
        if st.button("🗑️ Clear All History", key="clear_history_btn", type="secondary", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
            
    else:
        st.markdown('<p style="color: #cbd5e1; font-size: 0.8rem; font-style: italic;">No recent chats</p>', unsafe_allow_html=True)



# ==================== Main Content ====================

# Header
st.markdown(f"""
<div class="main-header">
    <h1>{APP_TITLE}</h1>
    <p>{APP_SUBTITLE}</p>
</div>
""", unsafe_allow_html=True)

# Disclaimer
with st.expander("📜 Important Disclaimer", expanded=False):
    st.warning("""
    **This bot provides general information about court procedures only.**
    
    - ✅ It explains how court processes work
    - ❌ It does NOT provide legal advice
    - ❌ It does NOT predict case outcomes
    - ❌ It does NOT recommend specific actions
    
    For legal advice, please consult a qualified advocate or visit your nearest Legal Aid Center.
    
    **Data Sources:** Information is based on publicly available judicial process documents, 
    Citizen Charters, and official court guidelines.
    """)

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display sources if available
        if message["role"] == "assistant" and "sources" in message and message["sources"]:
            with st.expander("📚 View Sources", expanded=False):
                for source in message["sources"]:
                    st.markdown(f"""
                    **📄 {source['title']}**  
                    📖 {source['source']}  
                    📅 Last Updated: {source['last_updated']}
                    """)
                    st.divider()

# Handle pending question from sidebar
if 'pending_question' in st.session_state:
    user_input = st.session_state.pending_question
    del st.session_state.pending_question
else:
    user_input = None

# Chat input
if prompt := (user_input or st.chat_input("Ask about court procedures...")):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            result = st.session_state.rag_engine.generate_response(prompt)
        
        # Display response
        st.markdown(result['response'])
        
        # Display sources if available and not rejected
        sources = result.get('sources', [])
        if sources and not result.get('is_rejected', False):
            with st.expander("📚 View Sources", expanded=True):
                for source in sources:
                    st.markdown(f"""
                    **📄 {source['title']}**  
                    📖 {source['source']}  
                    📅 Last Updated: {source['last_updated']}
                    """)
                    if source != sources[-1]:
                        st.divider()
        
        # Show confidence indicator for non-rejected responses
        if not result.get('is_rejected', False) and result.get('confidence', 0) > 0:
            confidence = result['confidence']
            if confidence >= 0.8:
                st.caption("✅ High confidence match")
            elif confidence >= 0.5:
                st.caption("🔶 Moderate confidence match")
            else:
                st.caption("⚠️ Low confidence - please verify with official sources")
    
    # Save to history
    st.session_state.messages.append({
        "role": "assistant", 
        "content": result['response'],
        "sources": sources
    })


# ==================== Footer ====================

st.markdown("""
<div class="footer">
    <span class="footer-scales">⚖️</span>
    <p><strong>Judicial Court Process Explainer Bot</strong></p>
    <p style="font-size: 0.8rem; opacity: 0.7;">"Justice delayed is justice denied" | Hackathon 2026</p>
    <p style="font-size: 0.75rem; margin-top: 0.5rem;">Information is for educational purposes only. Not legal advice.</p>
</div>
""", unsafe_allow_html=True)


# ==================== Welcome Message ====================

# Show welcome message if no messages yet
if not st.session_state.messages:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1a365d 0%, #2c5282 100%); padding: 2rem; border-radius: 16px; text-align: center; color: white; margin: 1rem 0;">
        <span style="font-size: 3rem; display: block; margin-bottom: 1rem;">⚖️</span>
        <h2 style="color: #c9a227; margin: 0 0 1rem 0; font-family: 'Playfair Display', serif;">Welcome to Nyaya Sahayak</h2>
        <p style="margin: 0 0 1.5rem 0; opacity: 0.9;">Your guide to understanding court procedures</p>
        <div style="text-align: left; background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px; display: inline-block;">
            <p style="margin: 0 0 0.5rem 0; color: #c9a227; font-weight: 600;">Try asking:</p>
            <p style="margin: 0.25rem 0;">📋 "How do I file a civil suit?"</p>
            <p style="margin: 0.25rem 0;">⚖️ "What are the stages of a court hearing?"</p>
            <p style="margin: 0.25rem 0;">🔍 "How can I track my case status?"</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
