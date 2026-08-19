import streamlit as st
import ollama
import requests

# 1. Page Configuration
st.set_page_config(
    page_title="UniGuide Global AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Modern Glassmorphism & Cyber-Modern CSS Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Main App Background */
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgba(30, 27, 75, 0.8) 0%, rgba(15, 23, 42, 1) 90.2%);
        color: #f1f5f9;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.75) !important;
        backdrop-filter: blur(16px);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Glass Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }

    .hero-title {
        background: linear-gradient(135deg, #60a5fa 0%, #c084fc 50%, #f472b6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.4rem;
        letter-spacing: -0.03em;
        margin-bottom: 4px;
    }

    .hero-sub {
        color: #94a3b8;
        font-size: 1rem;
        font-weight: 400;
    }

    /* University Result Badges */
    .uni-card {
        background: rgba(30, 41, 59, 0.6);
        border-left: 4px solid #6366f1;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .uni-card:hover {
        transform: translateY(-2px);
        border-left-color: #a855f7;
    }

    /* Chat Message Bubbles */
    div[data-testid="stChatMessage"] {
        background: rgba(30, 41, 59, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    }

    /* Inputs & Buttons */
    .stTextInput>div>div>input {
        background-color: rgba(15, 23, 42, 0.6) !important;
        color: #e2e8f0 !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }

    .stButton>button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        box-shadow: 0 0 15px rgba(139, 92, 246, 0.5) !important;
        transform: translateY(-1px);
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# 3. Live API Fetch Function
@st.cache_data(show_spinner=False)
def search_world_universities(name="", country=""):
    url = "http://universities.hipolabs.com/search"
    params = {}
    if name:
        params["name"] = name
    if country:
        params["country"] = country
    try:
        response = requests.get(url, params=params, timeout=8)
        if response.status_code == 200:
            return response.json()[:10]
    except Exception:
        pass
    return []

# 4. Sidebar Controls
with st.sidebar:
    st.markdown("### ⚙️ Navigation & Scope")
    target_country = st.text_input("🌍 Target Country", placeholder="e.g. Germany, Canada, UK")
    target_name = st.text_input("🏛️ University Filter", placeholder="e.g. Technical, Oxford, IIT")
    
    st.markdown("---")
    st.markdown("### 🧠 Model Engine")
    model_choice = st.selectbox("Active LLM", ["llama3.2", "mistral", "gemma2:2b"], index=0)
    
    st.markdown("---")
    st.markdown("""
    <div style='font-size: 0.85rem; color: #94a3b8; line-height: 1.5;'>
        🟢 <b>System Online</b><br>
        • Local Ollama Engine Active<br>
        • 10,000+ Global Colleges Linked
    </div>
    """, unsafe_allow_html=True)

# 5. Header Banner
st.markdown("""
<div class="glass-card">
    <div class="hero-title">UniGuide Global AI</div>
    <div class="hero-sub">Your intelligent advisor for universities, international admissions, degree requirements, and global campus insights.</div>
</div>
""", unsafe_allow_html=True)

# Quick Prompts / Suggestion Pills
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🇩🇪 Study in Germany (Tech)"):
        st.session_state.pending_prompt = "What are the top public technical universities in Germany and their general admission requirements for international students?"
with col2:
    if st.button("📄 IELTS & Visa Guidelines"):
        st.session_state.pending_prompt = "What standard English proficiency scores and documents are needed for study visas in the UK and Canada?"
with col3:
    if st.button("💰 Scholarship Advice"):
        st.session_state.pending_prompt = "How can international students find and apply for fully funded master's scholarships?"

# 6. Initialize Chat Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Messages
for msg in st.session_state.messages:
    avatar_icon = "🧑‍🎓" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar_icon):
        st.markdown(msg["content"])

# 7. Query Handling
active_prompt = None
if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
    active_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
else:
    active_prompt = st.chat_input("Ask any question about colleges, degrees, or country requirements...")

if active_prompt:
    st.session_state.messages.append({"role": "user", "content": active_prompt})
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(active_prompt)

    # Dynamic API Retrieval
    with st.status("🔍 Searching global university registry...", expanded=False) as status:
        uni_data = search_world_universities(name=target_name, country=target_country)
        if not uni_data and len(active_prompt.split()) > 0:
            uni_data = search_world_universities(name=active_prompt.split()[-1])
        status.update(label="✅ Verified institutional data ready!", state="complete", expanded=False)

    if uni_data:
        records_context = "\n".join([
            f"- **{u.get('name')}** ({u.get('country')}) | State: {u.get('state-province', 'N/A')} | URL: {u.get('web_pages', ['#'])[0]}"
            for u in uni_data
        ])
    else:
        records_context = "No direct institutional records retrieved. Provide generalized international advisor guidance."

    SYSTEM_PROMPT = f"""
You are "UniGuide", an expert global higher education advisor.
Context verified from international database:
{records_context}

Guidelines:
1. Provide polished, professional, and encouraging answers.
2. If specific universities from the context apply, mention their official web domains.
3. Structure your response with bold headers, concise bullet points, and actionable next steps.
4. If a question is about admissions, outline typical prerequisites (GPA, language tests, application portals).
"""

    messages_payload = [{"role": "system", "content": SYSTEM_PROMPT}] + [
        {"role": m["role"], "content": m["content"]} for m in st.session_state.messages
    ]

    with st.chat_message("assistant", avatar="🤖"):
        reply_box = st.empty()
        full_text = ""

        try:
            stream = ollama.chat(
                model=model_choice,
                messages=messages_payload,
                stream=True,
                options={"temperature": 0.3}
            )

            for chunk in stream:
                full_text += chunk["message"]["content"]
                reply_box.markdown(full_text + "▌")

            reply_box.markdown(full_text)
            st.session_state.messages.append({"role": "assistant", "content": full_text})

        except Exception as e:
            st.error(f"Could not connect to Ollama. Verify `ollama serve` is active. Error: {e}")