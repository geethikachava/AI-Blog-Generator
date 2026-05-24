import os
import streamlit as st
import wikipedia
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from database import save_blog, init_db, get_user_stats

load_dotenv()
init_db()

if not st.session_state.get("user"):
    st.switch_page("app.py")

user = st.session_state.user

st.set_page_config(
    page_title="Generate — Inkwell AI",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --ink:    #0d0d0d;
    --cream:  #faf7f2;
    --gold:   #c9a84c;
    --muted:  #7a7570;
    --card:   #ffffff;
    --border: #e8e2d9;
    --green:  #2d6a4f;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    background: var(--cream) !important;
    color: var(--ink);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

.page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 1.2rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.8rem;
}
.page-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.9rem;
    color: var(--ink);
}
.user-chip {
    background: var(--ink);
    color: #fff;
    border-radius: 20px;
    padding: 5px 16px;
    font-size: 0.82rem;
    font-weight: 500;
    letter-spacing: 0.02em;
}

.stats-row { display: flex; gap: 1rem; margin-bottom: 2rem; }
.stat-box {
    flex: 1;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.1rem 1rem;
    text-align: center;
}
.stat-num {
    font-family: 'DM Serif Display', serif;
    font-size: 2.1rem;
    color: var(--gold);
    line-height: 1;
}
.stat-label {
    font-size: 0.75rem;
    color: var(--muted);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 0.3rem;
}

.generate-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.8rem;
}
.card-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.25rem;
    margin-bottom: 1rem;
    color: var(--ink);
}

.badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.8rem;
    font-weight: 600;
    margin-bottom: 1rem;
}
.badge-green { background: #e8f5e9; color: #2d6a4f; }
.badge-amber { background: #fff8e1; color: #856404; }

.blog-result {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--gold);
    border-radius: 0 16px 16px 0;
    padding: 2rem 2.5rem;
    font-size: 1rem;
    line-height: 1.9;
    color: #2c2828;
    white-space: pre-wrap;
    margin-top: 1rem;
}

.result-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.3rem;
    margin-bottom: 0.8rem;
    color: var(--ink);
}

/* Inputs */
.stTextArea label { display: none !important; }
.stTextArea textarea {
    font-family: 'DM Sans', sans-serif !important;
    background: #f5f2ec !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    font-size: 0.97rem !important;
    color: var(--ink) !important;
}
.stTextArea textarea:focus {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 3px rgba(201,168,76,0.15) !important;
}
.stTextInput label { display: none !important; }
.stTextInput > div > div > input {
    background: #f5f2ec !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
}

.stButton > button {
    background: var(--ink) !important;
    color: #fff !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.5rem !important;
    transition: all 0.2s !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    background: var(--gold) !important;
    color: var(--ink) !important;
    transform: translateY(-1px);
}

/* Dark sidebar */
section[data-testid="stSidebar"] { background: #0d0d0d !important; }
section[data-testid="stSidebar"] * { color: #e8e2d9 !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.1) !important; }
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.07) !important;
    color: #e8e2d9 !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    width: 100%;
    text-align: left;
    margin-top: 0.2rem !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #c9a84c !important;
    color: #0d0d0d !important;
    border-color: #c9a84c !important;
}
section[data-testid="stSidebar"] .stTextInput > div > div > input {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    color: #e8e2d9 !important;
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🖋️ Inkwell AI")
    st.markdown(f"**{user['username']}**")
    st.markdown(f"<small style='color:#9a9490'>{user['email']}</small>", unsafe_allow_html=True)
    st.markdown("---")
    api_key_input = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        value=os.getenv("GROQ_API_KEY", ""),
    )
    st.markdown("---")
    st.markdown("<small>**Model:** llama-3.3-70b-versatile</small>", unsafe_allow_html=True)
    st.markdown("<small>**Source:** Wikipedia + Groq</small>", unsafe_allow_html=True)
    st.markdown("---")
    if st.button("📚  My Blog History"):
        st.switch_page("pages/3_History.py")
    if st.button("🚪  Sign Out"):
        st.session_state.clear()
        st.switch_page("app.py")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="page-header">
    <div class="page-title">✍️ Generate Blog Post</div>
    <div class="user-chip">👤 {user['username']}</div>
</div>
""", unsafe_allow_html=True)

# ── Stats ─────────────────────────────────────────────────────────────────────
stats = get_user_stats(user["id"])
c1, c2, c3 = st.columns(3)
c1.markdown(f'<div class="stat-box"><div class="stat-num">{stats["total"]}</div><div class="stat-label">Blogs Created</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="stat-box"><div class="stat-num">{stats["wiki"]}</div><div class="stat-label">Wiki‑Enhanced</div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="stat-box"><div class="stat-num">∞</div><div class="stat-label">Topics Available</div></div>', unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def fetch_wikipedia_summary(topic):
    try:
        page = wikipedia.page(topic, auto_suggest=True)
        return wikipedia.summary(page.title, sentences=5)
    except wikipedia.exceptions.DisambiguationError as e:
        try:
            return wikipedia.summary(e.options[0], sentences=5)
        except Exception:
            return None
    except Exception:
        return None


def build_chain(api_key):
    llm = ChatGroq(
        groq_api_key=api_key,
        model_name="llama-3.3-70b-versatile",
        temperature=0.7,
        max_tokens=1500,
    )
    template = """You are an expert blog writer. Write a detailed, engaging, well-structured blog post.

Topic: {topic}

{wiki_context}

Instructions:
- Start with a compelling introduction that hooks the reader.
- Use clear ## headings to organise sections.
- Include practical insights, facts, and real-world examples.
- Write in a friendly, authoritative tone for a general audience.
- End with a strong conclusion.
- Target length: 500-700 words.

Blog Post:"""
    prompt = PromptTemplate(input_variables=["topic", "wiki_context"], template=template)
    return prompt | llm | StrOutputParser()


# ── Input card ────────────────────────────────────────────────────────────────
st.markdown('<div class="generate-card">', unsafe_allow_html=True)
st.markdown('<div class="card-title">📝 What should we write about?</div>', unsafe_allow_html=True)

topic = st.text_area(
    "topic",
    placeholder="e.g. The Future of Quantum Computing, Benefits of Urban Farming, History of Jazz Music…",
    height=110,
)

btn_col, _ = st.columns([1, 3])
with btn_col:
    generate_btn = st.button("✦ Generate Blog", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)


# ── Generation ────────────────────────────────────────────────────────────────
if generate_btn:
    api_key = api_key_input.strip() or os.getenv("GROQ_API_KEY", "")

    if not topic.strip():
        st.warning("⚠️ Please enter a topic first.")
        st.stop()
    if not api_key:
        st.error("🔑 Enter your Groq API key in the sidebar.")
        st.stop()

    with st.spinner("🔍 Searching Wikipedia for context…"):
        wiki_summary = fetch_wikipedia_summary(topic)

    wiki_used = False
    if wiki_summary:
        st.markdown('<span class="badge badge-green">✅ Wikipedia context found</span>', unsafe_allow_html=True)
        wiki_context = f"Background from Wikipedia:\n{wiki_summary}\n"
        wiki_used = True
        with st.expander("View Wikipedia summary"):
            st.write(wiki_summary)
    else:
        st.markdown('<span class="badge badge-amber">ℹ️ No Wikipedia article — using model knowledge</span>', unsafe_allow_html=True)
        wiki_context = ""

    with st.spinner("✍️ Writing your blog post…"):
        try:
            chain = build_chain(api_key)
            blog_post = chain.invoke({"topic": topic, "wiki_context": wiki_context}).strip()
        except Exception as e:
            st.error(f"❌ Generation failed: {e}")
            st.stop()

    save_blog(user["id"], topic, blog_post, wiki_used)
    st.success("✅ Blog post generated and saved to your history!")

    st.markdown('<div class="result-title">📄 Your Generated Blog Post</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="blog-result">{blog_post}</div>', unsafe_allow_html=True)

    st.download_button(
        "⬇️ Download as .txt",
        data=blog_post,
        file_name=f"{topic[:40].replace(' ', '_')}_blog.txt",
        mime="text/plain",
    )