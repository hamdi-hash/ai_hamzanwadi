import streamlit as st
import google.generativeai as genai
import os
import time
from dotenv import load_dotenv
from auth import login, register
from database import init_db

# --- 1. CONFIGURATION MUST BE FIRST ---
st.set_page_config(
    page_title="Gemini AI Pro",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- 2. INIT & SETUP ---
init_db()
load_dotenv()

# Secure API Handling
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("API Key not found inside .env")
    st.stop()

genai.configure(api_key=api_key)
MODEL_NAME = "gemini-2.0-flash" # Menggunakan model terbaru jika tersedia, atau 1.5-flash

# --- 3. STATE MANAGEMENT ---
if "user" not in st.session_state:
    st.session_state.user = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "theme" not in st.session_state:
    st.session_state.theme = "dark" # Default Dark Mode

def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"

# --- 4. THE ULTIMATE CSS ENGINE ---
def inject_custom_css():
    theme = st.session_state.theme
    
    # --- COLOR PALETTES ---
    if theme == "dark":
        # Dark: Deep Midnight Blue -> Rich Purple
        bg_grad = "linear-gradient(145deg, #0f172a 0%, #1e1b4b 100%)" 
        card_bg = "rgba(30, 41, 59, 0.7)"
        text_primary = "#f8fafc"
        text_secondary = "#94a3b8"
        accent_color = "linear-gradient(90deg, #6366f1, #8b5cf6)" # Indigo to Violet
        user_msg_bg = "linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)"
        ai_msg_bg = "rgba(51, 65, 85, 0.5)"
        border_col = "rgba(255, 255, 255, 0.1)"
        input_bg = "rgba(15, 23, 42, 0.8)"
    else:
        # Light: Soft Cloud White -> Pale Blue
        bg_grad = "linear-gradient(145deg, #f8fafc 0%, #e2e8f0 100%)"
        card_bg = "rgba(255, 255, 255, 0.85)"
        text_primary = "#1e293b"
        text_secondary = "#64748b"
        accent_color = "linear-gradient(90deg, #3b82f6, #2563eb)" # Blue
        user_msg_bg = "linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)"
        ai_msg_bg = "#ffffff"
        border_col = "rgba(0, 0, 0, 0.05)"
        input_bg = "#ffffff"

    st.markdown(f"""
    <style>
        /* Import Font Modern */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

        /* RESET & BASE */
        .stApp {{
            background: {bg_grad};
            background-attachment: fixed;
            font-family: 'Inter', sans-serif;
        }}
        
        /* HEADER REMOVAL FOR MOBILE FEEL */
        header {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        .block-container {{
            padding-top: 1.5rem !important;
            padding-bottom: 6rem !important; /* Space for chat input */
            max-width: 800px; /* Center layout like an app */
            margin: auto;
        }}

        /* TEXT COLORS */
        h1, h2, h3, h4, p, div, span {{
            color: {text_primary} !important;
        }}
        .small-text {{
            color: {text_secondary} !important;
            font-size: 0.85rem;
        }}

        /* INPUT FIELDS */
        .stTextInput input, .stTextInput > div {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
            border: 1px solid {border_col};
            border-radius: 12px;
            padding: 10px;
        }}
        .stTextInput input:focus {{
            border-color: #6366f1 !important;
            box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
        }}

        /* BUTTONS */
        .stButton button {{
            background: {accent_color} !important;
            color: white !important;
            border: none;
            border-radius: 12px;
            font-weight: 600;
            padding: 0.6rem 1rem;
            transition: all 0.2s;
        }}
        .stButton button:hover {{
            opacity: 0.9;
            transform: scale(1.02);
        }}
        
        /* SECONDARY BUTTON (Theme Toggle / Logout) */
        div[data-testid="column"] button {{
            background: {card_bg} !important;
            color: {text_primary} !important;
            border: 1px solid {border_col};
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }}

        /* CARDS (Login Form) */
        div[data-testid="stForm"] {{
            background: {card_bg};
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid {border_col};
            border-radius: 24px;
            padding: 30px;
            box-shadow: 0 10px 40px -10px rgba(0,0,0,0.2);
        }}

        /* TABS */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background-color: transparent;
        }}
        .stTabs [data-baseweb="tab"] {{
            background-color: transparent;
            border-radius: 8px;
            color: {text_secondary};
            border: none;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {card_bg} !important;
            color: {text_primary} !important;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
            font-weight: 700;
        }}

        /* CHAT BUBBLES */
        div[data-testid="stChatMessage"] {{
            background-color: transparent;
            border: none;
            padding: 1rem 0;
        }}
        
        /* User Bubble */
        div[data-testid="stChatMessage"][data-test-role="user"] div[data-testid="stChatMessageContent"] {{
            background: {user_msg_bg};
            color: white !important;
            border-radius: 20px 20px 4px 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        div[data-testid="stChatMessage"][data-test-role="user"] p {{
            color: white !important;
        }}

        /* Assistant Bubble */
        div[data-testid="stChatMessage"][data-test-role="assistant"] div[data-testid="stChatMessageContent"] {{
            background: {ai_msg_bg};
            border: 1px solid {border_col};
            border-radius: 20px 20px 20px 4px;
            color: {text_primary} !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }}

        /* Chat Input Sticky Bottom */
        .stChatInput {{
            position: fixed;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            max-width: 800px;
            width: 100%;
            padding: 1rem;
            z-index: 99;
            background: transparent;
        }}
        
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# --- 5. PAGE LOGIC ---

def login_page():
    # Vertical spacer untuk centering
    st.write("")
    st.write("")
    
    col1, col2, col3 = st.columns([1, 6, 1])
    with col2:
        # Header Area
        h_col1, h_col2 = st.columns([5, 1])
        with h_col1:
            st.markdown("<h1>✨ Gemini AI</h1>", unsafe_allow_html=True)
            st.markdown("<p class='small-text'>Secure • Fast • Intelligent</p>", unsafe_allow_html=True)
        with h_col2:
             icon = "☀️" if st.session_state.theme == "dark" else "🌙"
             if st.button(icon, key="theme_login"):
                 toggle_theme()
                 st.rerun()

        st.write("") # Gap

        # Tabs
        tab1, tab2 = st.tabs(["Sign In", "Create Account"])

        with tab1:
            with st.form("login_form"):
                u = st.text_input("Username", placeholder="e.g. johndoe")
                p = st.text_input("Password", type="password", placeholder="••••••••")
                st.write("")
                submit = st.form_submit_button("Sign In", use_container_width=True)

            if submit:
                if login(u, p):
                    st.session_state.user = u
                    st.session_state.messages = []
                    st.success(f"Welcome back, {u}!")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Invalid credentials")

        with tab2:
            with st.form("register_form"):
                u2 = st.text_input("New Username", placeholder="Choose a username")
                p2 = st.text_input("New Password", type="password", placeholder="Minimum 6 characters")
                st.write("")
                submit2 = st.form_submit_button("Register", use_container_width=True)

            if submit2:
                if register(u2, p2):
                    st.success("Account created! Please login.")
                else:
                    st.error("Username already exists.")

def chat_page():
    # Navbar Sederhana tapi Elegan
    col_nav1, col_nav2, col_nav3 = st.columns([6, 1, 1])
    
    with col_nav1:
        st.markdown(f"<h3>👋 Hi, {st.session_state.user}</h3>", unsafe_allow_html=True)
        st.markdown(f"<p class='small-text'>Model: {MODEL_NAME}</p>", unsafe_allow_html=True)
    
    with col_nav2:
        icon = "☀️" if st.session_state.theme == "dark" else "🌙"
        if st.button(icon, key="theme_chat", use_container_width=True):
            toggle_theme()
            st.rerun()
            
    with col_nav3:
        if st.button("🚪", key="logout", help="Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.markdown("---")

    # Chat Logic
    if "chat" not in st.session_state:
        try:
            model = genai.GenerativeModel(MODEL_NAME)
            st.session_state.chat = model.start_chat(history=[])
        except Exception as e:
            st.error(f"API Error: {e}")

    # Display Chat History
    # Container khusus agar tidak bertumpuk dengan input
    chat_container = st.container()
    
    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            <div style="text-align: center; padding: 40px; opacity: 0.5;">
                <h1>🤖</h1>
                <p>Mulai percakapan cerdas dengan Gemini.</p>
            </div>
            """, unsafe_allow_html=True)
            
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        # Spacer invisible di bawah agar chat terakhir tidak tertutup input box
        st.write("", unsafe_allow_html=True)
        st.write("", unsafe_allow_html=True)

    # Input Area
    prompt = st.chat_input("Message Gemini...")

    if prompt:
        # User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # AI Response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            try:
                response = st.session_state.chat.send_message(prompt, stream=True)
                for chunk in response:
                    if chunk.text:
                        full_response += chunk.text
                        message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Network error: {e}")

# --- 6. ROUTER ---
if st.session_state.user:
    chat_page()
else:
    login_page()