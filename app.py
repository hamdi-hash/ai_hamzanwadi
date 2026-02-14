import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

# =========================
# CONFIG
# =========================
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "gemini-2.5-flash"

# =========================
# INIT SESSION
# =========================
if "chat" not in st.session_state:
    model = genai.GenerativeModel(MODEL_NAME)
    st.session_state.chat = model.start_chat(history=[])

if "messages" not in st.session_state:
    st.session_state.messages = []

# =========================
# UI HEADER
# =========================
st.set_page_config(page_title="Gemini AI Chat", page_icon="🤖", layout="wide")

st.title("🤖 Gemini 2.5 Flash AI Chat")
st.caption("AI Assistant — Fast Realtime Model")

col1, col2 = st.columns([8,1])
with col2:
    if st.button("🗑 Reset"):
        st.session_state.messages = []
        model = genai.GenerativeModel(MODEL_NAME)
        st.session_state.chat = model.start_chat(history=[])
        st.rerun()

# =========================
# DISPLAY CHAT HISTORY
# =========================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# =========================
# INPUT USER
# =========================
prompt = st.chat_input("Tulis pesan...")

if prompt:

    # tampilkan user message
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # streaming response
    with st.chat_message("assistant"):
        response_container = st.empty()
        full_text = ""

        response = st.session_state.chat.send_message(prompt, stream=True)

        for chunk in response:
            if chunk.text:
                full_text += chunk.text
                response_container.markdown(full_text + "▌")

        response_container.markdown(full_text)

    st.session_state.messages.append({"role":"assistant","content":full_text})
