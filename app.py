@'
import streamlit as st
from database import init_db, login_user, create_user

init_db()

st.set_page_config(page_title="Inkwell AI", page_icon="🖋️", layout="centered", initial_sidebar_state="collapsed")

if st.session_state.get("user"):
    st.switch_page("pages/2_Generate.py")

if "auth_tab" not in st.session_state:
    st.session_state.auth_tab = "login"

st.markdown("# 🖋️ Inkwell AI")
st.markdown("### Intelligent Blog Generation")
st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    if st.button("Sign In", use_container_width=True):
        st.session_state.auth_tab = "login"
        st.rerun()
with col2:
    if st.button("Create Account", use_container_width=True):
        st.session_state.auth_tab = "signup"
        st.rerun()

st.markdown("---")

if st.session_state.auth_tab == "login":
    st.markdown("## Welcome back 👋")
    username = st.text_input("Username", placeholder="Enter your username", key="li_user")
    password = st.text_input("Password", placeholder="Enter your password", type="password", key="li_pass")
    if st.button("Sign In →", use_container_width=True):
        if not username.strip() or not password.strip():
            st.warning("⚠️ Please fill in both fields.")
        else:
            user = login_user(username, password)
            if user:
                st.session_state.user = dict(user)
                st.success(f"Welcome back, {user['username']}!")
                st.switch_page("pages/2_Generate.py")
            else:
                st.error("❌ Invalid username or password.")
    st.markdown("No account? Click **Create Account** above.")

else:
    st.markdown("## Create your account ✨")
    new_username = st.text_input("Username", placeholder="Choose a username", key="su_user")
    new_email    = st.text_input("Email", placeholder="your@email.com", key="su_email")
    new_password = st.text_input("Password", placeholder="Min. 6 characters", type="password", key="su_pass")
    confirm_pass = st.text_input("Confirm Password", placeholder="Repeat your password", type="password", key="su_conf")
    if st.button("Create Account →", use_container_width=True):
        if not all([new_username.strip(), new_email.strip(), new_password.strip(), confirm_pass.strip()]):
            st.warning("⚠️ Please fill in all fields.")
        elif len(new_password) < 6:
            st.warning("⚠️ Password must be at least 6 characters.")
        elif new_password != confirm_pass:
            st.error("❌ Passwords do not match.")
        else:
            ok, msg = create_user(new_username, new_email, new_password)
            if ok:
                st.success("✅ " + msg + " Please sign in.")
                st.session_state.auth_tab = "login"
                st.rerun()
            else:
                st.error("❌ " + msg)
    st.markdown("Already have an account? Click **Sign In** above.")

st.markdown("---")
st.markdown("<center>Built with Streamlit · LangChain · Groq · SQLite</center>", unsafe_allow_html=True)
'@ | Set-Content C:\blog\app.py