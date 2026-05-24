import streamlit as st
from database import get_user_blogs, delete_blog, init_db
from datetime import datetime

init_db()

if not st.session_state.get("user"):
    st.switch_page("app.py")

user = st.session_state.user

st.set_page_config(
    page_title="History — Inkwell AI",
    page_icon="📚",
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
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    background: var(--cream) !important;
    color: var(--ink);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

.page-header {
    border-bottom: 1px solid var(--border);
    padding-bottom: 1.2rem;
    margin-bottom: 1.8rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.page-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.9rem;
    color: var(--ink);
}
.blog-count {
    color: var(--muted);
    font-size: 0.88rem;
    font-weight: 500;
}

.blog-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 0.5rem;
    transition: box-shadow 0.2s, transform 0.2s;
}
.blog-card:hover {
    box-shadow: 0 6px 24px rgba(0,0,0,0.07);
    transform: translateY(-2px);
}
.blog-topic {
    font-family: 'DM Serif Display', serif;
    font-size: 1.2rem;
    color: var(--ink);
    line-height: 1.3;
    margin-bottom: 0.4rem;
}
.blog-meta {
    font-size: 0.8rem;
    color: var(--muted);
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 0.6rem;
}
.wiki-pill {
    background: #e8f5e9;
    color: #2d6a4f;
    border-radius: 20px;
    padding: 1px 10px;
    font-size: 0.74rem;
    font-weight: 600;
}
.blog-preview {
    color: #9a9490;
    font-size: 0.87rem;
    line-height: 1.6;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.full-blog {
    background: #f9f7f3;
    border-left: 3px solid var(--gold);
    border-radius: 0 10px 10px 0;
    padding: 1.5rem 2rem;
    font-size: 0.95rem;
    line-height: 1.85;
    white-space: pre-wrap;
    margin-top: 1rem;
    color: #2c2828;
}

.empty-state {
    text-align: center;
    padding: 5rem 2rem;
    color: var(--muted);
}
.empty-icon { font-size: 3.5rem; margin-bottom: 1rem; }
.empty-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.6rem;
    color: var(--ink);
    margin-bottom: 0.5rem;
}

/* Inputs */
.stTextInput label { display: none !important; }
.stTextInput > div > div > input {
    background: #fff !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
}

/* Buttons */
.stButton > button {
    background: var(--ink) !important;
    color: #fff !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.45rem 1rem !important;
    transition: all 0.2s !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    background: var(--gold) !important;
    color: var(--ink) !important;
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
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🖋️ Inkwell AI")
    st.markdown(f"**{user['username']}**")
    st.markdown(f"<small style='color:#9a9490'>{user['email']}</small>", unsafe_allow_html=True)
    st.markdown("---")
    if st.button("✍️  Generate New Blog"):
        st.switch_page("pages/2_Generate.py")
    if st.button("🚪  Sign Out"):
        st.session_state.clear()
        st.switch_page("app.py")

# ── Load & filter ─────────────────────────────────────────────────────────────
blogs = get_user_blogs(user["id"])

col_title, col_search = st.columns([2, 2])
with col_title:
    st.markdown(f"""
    <div class="page-header">
        <div class="page-title">📚 Blog History</div>
        <div class="blog-count">{len(blogs)} blog{'s' if len(blogs) != 1 else ''}</div>
    </div>
    """, unsafe_allow_html=True)

search = st.text_input("search", placeholder="🔍 Search by topic or content…")
if search:
    blogs = [b for b in blogs if search.lower() in b["topic"].lower() or search.lower() in b["content"].lower()]

st.markdown("---")

# ── Empty state ───────────────────────────────────────────────────────────────
if not blogs:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">📝</div>
        <div class="empty-title">No blogs yet</div>
        <p>Generate your first blog post to see it here.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("✦ Generate Your First Blog"):
        st.switch_page("pages/2_Generate.py")
    st.stop()

# ── Blog cards ────────────────────────────────────────────────────────────────
for blog in blogs:
    bid     = blog["id"]
    topic   = blog["topic"]
    content = blog["content"]
    wiki    = blog["wiki_used"]
    created = blog["created_at"]

    try:
        dt = datetime.fromisoformat(created)
        date_str = dt.strftime("%b %d, %Y · %I:%M %p")
    except Exception:
        date_str = created[:16]

    word_count = len(content.split())
    preview    = content[:200].replace("\n", " ") + "…"
    wiki_pill  = '<span class="wiki-pill">📖 Wikipedia</span>' if wiki else ""

    st.markdown(f"""
    <div class="blog-card">
        <div class="blog-topic">{topic}</div>
        <div class="blog-meta">
            🕐 {date_str} &nbsp;·&nbsp; {word_count} words {wiki_pill}
        </div>
        <div class="blog-preview">{preview}</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c_space = st.columns([1, 1, 1, 5])

    with c1:
        read_label = "🔼 Hide" if st.session_state.get(f"expand_{bid}") else "📖 Read"
        if st.button(read_label, key=f"read_{bid}"):
            st.session_state[f"expand_{bid}"] = not st.session_state.get(f"expand_{bid}", False)
            st.rerun()

    with c2:
        st.download_button(
            "⬇️ Save",
            data=content,
            file_name=f"{topic[:35].replace(' ', '_')}_blog.txt",
            mime="text/plain",
            key=f"dl_{bid}",
        )

    with c3:
        if st.button("🗑️ Delete", key=f"del_{bid}"):
            st.session_state[f"confirm_{bid}"] = True

    if st.session_state.get(f"confirm_{bid}"):
        st.warning(f"Delete **\"{topic}\"**? This cannot be undone.")
        yes_col, no_col, _ = st.columns([1, 1, 6])
        with yes_col:
            if st.button("✅ Yes", key=f"yes_{bid}"):
                delete_blog(bid, user["id"])
                st.session_state.pop(f"confirm_{bid}", None)
                st.session_state.pop(f"expand_{bid}", None)
                st.rerun()
        with no_col:
            if st.button("❌ No", key=f"no_{bid}"):
                st.session_state.pop(f"confirm_{bid}", None)
                st.rerun()

    if st.session_state.get(f"expand_{bid}"):
        st.markdown(f'<div class="full-blog">{content}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)