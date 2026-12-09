import streamlit as st
from frontend.utils.api_client import login_user, register_user


def render():
    st.markdown(
        """
        <div style="text-align: center; padding: 1.5rem 0 0.75rem 0;">
            <span style="
                background: rgba(56, 189, 248, 0.14);
                color: #38BDF8;
                border: 1px solid rgba(56, 189, 248, 0.35);
                padding: 4px 14px;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 600;
                letter-spacing: 0.06em;
            ">
                AI-POWERED TALENT INTELLIGENCE
            </span>
            <h1 style="
                margin: 0.65rem 0 0.25rem 0;
                font-size: 2.35rem;
                font-weight: 800;
                background: linear-gradient(90deg, #F8FAFC 0%, #7DD3FC 50%, #A5B4FC 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            ">
                AI Resume Screener SaaS
            </h1>
            <p style="color: #94A3B8; font-size: 0.98rem; margin-bottom: 1.5rem;">
                Hybrid Vector + Gemini 2.5 Flash Candidate Ranking &amp; Gap Analytics
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([1, 1.35, 1])

    with center_col:
        st.subheader("Authentication Portal")
        choice = st.selectbox("Choose Action", ["Login", "Register"], key="auth_action_select")

        with st.form("auth_portal_form", clear_on_submit=False):
            email = st.text_input("Email", placeholder="recruiter@company.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submit_label = "Sign In to Workspace" if choice == "Login" else "Create Recruiter Account"
            submitted = st.form_submit_button(submit_label, use_container_width=True)

        if submitted:
            clean_email = email.strip().lower()
            if not clean_email or not password:
                st.warning("Please enter both your email and password.")
            elif choice == "Login":
                with st.spinner("Authenticating..."):
                    res = login_user(clean_email, password)
                if res.status_code == 200:
                    st.session_state["token"] = res.json()["access_token"]
                    st.session_state["user_email"] = clean_email
                    st.session_state["logged_in"] = True
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Check your email/password or register first.")
            else:
                with st.spinner("Creating account..."):
                    res = register_user(clean_email, password)
                if res.status_code == 200:
                    st.success("Account created successfully! Switch to Login above to sign in.")
                else:
                    detail = res.json().get("detail", "Registration failed")
                    st.error(f"Registration failed: {detail}")