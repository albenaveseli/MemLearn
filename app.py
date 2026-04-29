import streamlit as st
import ollama
import os
from memory import init_db, save_profile, get_profile, save_message, get_history, get_all_profile
from rag import search, add_document, get_loaded_documents

# ── Setup ──────────────────────────────────────
init_db()

st.set_page_config(
    page_title="MemLearn",
    page_icon="🎓",
    layout="wide"
)

# ── CSS ───────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .stChatMessage { border-radius: 12px; margin: 6px 0; }
    .rag-badge {
        background: #1a4731;
        color: #68d391;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }
    .profile-card {
        background: #1e2530;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 10px;
        border-left: 3px solid #4299e1;
    }
    .stat-box {
        background: #1e2530;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
        margin: 4px 0;
    }
</style>
""", unsafe_allow_html=True)

# ── Session State ──────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "docs_loaded" not in st.session_state:
    st.session_state.docs_loaded = False

# ── Ngarko dokumentet automatikisht ────────────
if not st.session_state.docs_loaded:
    if os.path.exists("docs"):
        for f in os.listdir("docs"):
            if f.endswith(".pdf"):
                add_document(f"docs/{f}")
    st.session_state.docs_loaded = True

# ── Funksionet ─────────────────────────────────
def get_system_prompt():
    profile = get_all_profile()
    name    = profile.get("name", "Student")
    style   = profile.get("style", "practical examples")
    level   = profile.get("level", "intermediate")
    subject = profile.get("subject", "general")
    return f"""You are MemLearn, a friendly personal learning assistant.
Student: {name} | Style: {style} | Level: {level} | Subject: {subject}
Rules:
1. ALWAYS respond in English only
2. Always call student by name
3. Be concise, clear and encouraging
4. When you receive CONTEXT, use it and say 'According to your notes...'"""

def chat(user_message):
    save_message("user", user_message)
    rag_results = search(user_message, n_results=2)
    rag_context = ""
    if rag_results:
        rag_context = "\n\nCONTEXT FROM STUDY MATERIALS:\n"
        for i, r in enumerate(rag_results):
            rag_context += f"[Section {i+1}]: {r[:400]}\n"
    history = get_history(limit=6)
    messages = [{"role": "system", "content": get_system_prompt()}]
    for role, msg in history[:-1]:
        messages.append({"role": role, "content": msg})
    augmented = user_message + rag_context if rag_context else user_message
    messages.append({"role": "user", "content": augmented})
    response = ollama.chat(model="mistral", messages=messages)
    assistant_message = response['message']['content']
    save_message("assistant", assistant_message)
    return assistant_message, bool(rag_results)

# ── SIDEBAR ────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 MemLearn")
    st.markdown("---")

    # Profili
    name    = get_profile("name") or ""
    subject = get_profile("subject") or ""
    level   = get_profile("level") or "intermediate"
    style   = get_profile("style") or "practical examples"

    if name:
        st.markdown(f"""
        <div class='profile-card'>
            <b>👤 {name}</b><br>
            📚 {subject or 'No subject set'}<br>
            📊 Level: {level}<br>
            🎯 Style: {style}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("### ⚙️ Profile Settings")
    new_name = st.text_input("Your name", value=name)
    new_subject = st.text_input("Subject", value=subject)
    new_level = st.selectbox("Level", ["beginner", "intermediate", "advanced"],
                              index=["beginner","intermediate","advanced"].index(level) if level in ["beginner","intermediate","advanced"] else 1)
    new_style = st.selectbox("Learning style", ["practical examples", "theory first", "step by step"],
                              index=["practical examples","theory first","step by step"].index(style) if style in ["practical examples","theory first","step by step"] else 0)

    if st.button("💾 Save Profile", use_container_width=True):
        if new_name: save_profile("name", new_name)
        if new_subject: save_profile("subject", new_subject)
        save_profile("level", new_level)
        save_profile("style", new_style)
        st.success("Profile saved!")
        st.rerun()

    st.markdown("---")
    st.markdown("### 📄 Study Materials")

    uploaded = st.file_uploader("Upload PDF", type="pdf")
    if uploaded:
        os.makedirs("docs", exist_ok=True)
        path = f"docs/{uploaded.name}"
        with open(path, "wb") as f:
            f.write(uploaded.getbuffer())
        add_document(path)
        st.success(f"Loaded: {uploaded.name}")
        st.session_state.docs_loaded = False
        st.rerun()

    st.markdown(f"📊 **{get_loaded_documents()}**")

    st.markdown("---")
    st.markdown("### 💬 Chat History")
    history = get_history(limit=20)
    if history:
        with st.expander(f"Last {len(history)} messages"):
            for role, msg in history[-6:]:
                icon = "👤" if role == "user" else "🤖"
                st.markdown(f"{icon} {msg[:80]}...")
    
    if st.button("🗑️ Clear History", use_container_width=True):
        import sqlite3
        conn = sqlite3.connect("memlearn.db")
        conn.execute("DELETE FROM history")
        conn.commit()
        conn.close()
        st.session_state.messages = []
        st.rerun()

# ── MAIN CHAT ──────────────────────────────────
name = get_profile("name") or "Student"
st.markdown(f"# 🎓 Welcome, {name}!")
st.markdown("*Your personal AI learning assistant with persistent memory*")
st.markdown("---")

# Shfaq historikun e mesazheve
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("used_rag"):
            st.markdown('<span class="rag-badge">📄 From your notes</span>', unsafe_allow_html=True)
        st.markdown(msg["content"])

# Input
if prompt := st.chat_input(f"Ask me anything, {name}..."):
    # Shfaq mesazhin e perdoruesit
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Merr pergjigjen
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response, used_rag = chat(prompt)
        if used_rag:
            st.markdown('<span class="rag-badge">📄 From your notes</span>', unsafe_allow_html=True)
        st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "used_rag": used_rag
    })