import streamlit as st
import requests
import time
import os
import json

st.set_page_config(page_title="Sovereign RAG Chat", layout="wide")

# Modern, clean theme and hiding Streamlit elements
st.markdown("""
    <style>
    /* Global Styles */
    @import url('https://rsms.me/inter/inter.css');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Force Sidebar content to be visible */
    [data-testid="stSidebar"] {
        min-width: 350px;
        max-width: 350px;
    }

    /* Card-like components */
    div[data-testid="stExpander"] {
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        background-color: white;
    }
    
    /* Button Styles */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        border: none;
        transition: all 0.2s;
    }
    
    /* Input Fields */
    .stTextInput > div > div > input {
        border-radius: 10px;
    }
    
    /* Success/Error Alerts */
    .stAlert {
        border-radius: 12px;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if "is_uploading" not in st.session_state:
    st.session_state.is_uploading = False
if "messages" not in st.session_state:
    st.session_state.messages = []

# Get backend URL
DEFAULT_BACKEND = os.getenv("BACKEND_URL", "http://localhost:8000")

# Layout with columns instead of sidebar to ensure visibility
main_col, side_col = st.columns([0.7, 0.3])

with side_col:
    backend_url = DEFAULT_BACKEND
    
    st.subheader("🛡️ System Status")
    
    # 1. AI Engine Status
    try:
        res = requests.get(f"{backend_url}/llm-status", timeout=5)
        if res.status_code == 200:
            st.success(f"**AI Engine:** {res.json().get('status')}", icon="🟢")
        else: st.error("**AI Engine:** Error", icon="🔴")
    except: st.error("**AI Engine:** Disconnected", icon="🔴")

    # 2. Database Status
    try:
        res = requests.get(f"{backend_url}/db-status", timeout=5)
        if res.status_code == 200:
            db_info = res.json()
            st.success(f"**DB:** {db_info.get('points_count')} chunks", icon="🟢")
            if db_info.get("files"):
                with st.expander("📚 Stored Files"):
                    for f in db_info["files"]: st.text(f"📄 {f}")
        else: st.error("**DB:** Error", icon="🔴")
    except: st.error("**DB:** Disconnected", icon="🔴")

    st.divider()
    st.subheader("📁 Upload Documents")
    uploaded_file = st.file_uploader("Choose a text file", type=['txt'])
    if uploaded_file is not None:
        if st.button("Process File", use_container_width=True):
            st.session_state.is_uploading = True
            progress_bar = st.progress(0, text="Starting...")
            status_text = st.empty()
            
            try:
                # Use stream=True to handle the progress updates from the backend
                with requests.post(
                    f"{backend_url}/upload", 
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), "text/plain")},
                    stream=True
                ) as response:
                    if response.status_code == 200:
                        for line in response.iter_lines():
                            if line:
                                data = json.loads(line.decode('utf-8'))
                                progress = data.get("progress", 0.0)
                                status = data.get("status", "")
                                
                                progress_bar.progress(progress)
                                status_text.text(status)
                                
                                if status == "Complete":
                                    st.success("File processed!")
                                    st.session_state.messages.append({
                                        "role": "assistant", 
                                        "content": f"### ✅ Data Ingested!\n\n**Filename:** {uploaded_file.name}\n\n**Summary:**\n{data.get('summary')}"
                                    })
                    else:
                        st.error(f"Upload failed: {response.status_code}")
            except Exception as e:
                st.error(f"Error: {e}")
            finally:
                st.session_state.is_uploading = False
                time.sleep(1)
                st.rerun()

    st.divider()
    if st.button("🗑️ Empty Database", type="secondary", use_container_width=True):
        try:
            res = requests.post(f"{backend_url}/empty-db")
            if res.status_code == 200:
                st.success("Database cleared!")
                time.sleep(1)
                st.rerun()
            else: st.error("Failed to clear database")
        except: st.error("Error connecting to backend")

with main_col:
    st.title("🛡️ Sovereign RAG Chat")
    st.caption("Using local embeddings, Qdrant, and a sovereign LLM")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("ℹ️ How it works", use_container_width=True):
            st.info("Process: Ingestion → Embedding → Vector Storage → Retrieval → Generation")

    with col2:
        if st.button("🔍 Preview Database", use_container_width=True):
            try:
                preview_res = requests.get(f"{backend_url}/db-preview", timeout=2)
                if preview_res.status_code == 200:
                    st.json(preview_res.json())
            except: st.error("Error")

    # Chat loop
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask something..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = requests.post(f"{backend_url}/chat", json={"message": prompt})
                    if response.status_code == 200:
                        data = response.json()
                        st.markdown(data["response"])
                        st.session_state.messages.append({"role": "assistant", "content": data["response"]})
                        with st.expander("Source Context"):
                            for item in data["context"]:
                                st.write(f"**Chunk ID {item.get('id')}** ({item.get('filename')}):")
                                st.info(f"{item.get('text')}")
                except: st.error("Error")
