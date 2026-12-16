import time
import requests
import streamlit as st
from frontend.utils.api_client import login_user, register_user


def render():
    st.markdown("<div style='padding-top: 2.5rem;'></div>", unsafe_allow_html=True)

    hydrated = st.session_state.get("portal_hydrated", False)
    _, center_col, _ = st.columns([1, 1.35, 1])

    with center_col:
        st.subheader("Authentication Portal")
        choice = st.selectbox("Choose Action", ["Login", "Register"], key="auth_action_select")

        with st.form("auth_portal_form", clear_on_submit=False):
            email = st.text_input("Email", placeholder="recruiter@company.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")

            if not hydrated:
                submit_label = "Initializing Workspace..."
            elif choice == "Login":
                submit_label = "Sign In to Workspace"
            else:
                submit_label = "Create Recruiter Account"

            submitted = st.form_submit_button(
                submit_label,
                use_container_width=True,
                disabled=not hydrated,
            )

        if submitted and hydrated:
            clean_email = email.strip().lower()
            if not clean_email or not password:
                st.warning("Please enter both your email and password.")
            elif choice == "Login":
                try:
                    with st.spinner("Authenticating (waking backend server if asleep, ~30–50s)..."):
                        res = login_user(clean_email, password)
                    if res.status_code == 200:
                        st.session_state["token"] = res.json()["access_token"]
                        st.session_state["user_email"] = clean_email
                        st.session_state["logged_in"] = True
                        st.success("Logged in successfully!")
                        st.rerun()
                    else:
                        try:
                            detail = res.json().get("detail", "Invalid email or password.")
                        except Exception:
                            detail = res.text or f"Login failed (HTTP {res.status_code})"
                        st.error(f"Login failed ({res.status_code}): {detail}")
                except requests.exceptions.Timeout:
                    st.warning("Backend server is still waking up from sleep. Wait 15 seconds and click Sign In again.")
                except requests.exceptions.RequestException as e:
                    st.error(f"Unable to connect to backend server: {e}")
            else:
                try:
                    with st.spinner("Creating account and signing in..."):
                        res = register_user(clean_email, password)
                    if res.status_code in (200, 201):
                        login_res = login_user(clean_email, password)
                        if login_res.status_code == 200:
                            st.session_state["token"] = login_res.json()["access_token"]
                            st.session_state["user_email"] = clean_email
                            st.session_state["logged_in"] = True
                            st.success(f"Account created and signed in as {clean_email}!")
                            st.rerun()
                        else:
                            st.success(f"Account created for {clean_email}! Switch to Login above to sign in.")
                    else:
                        try:
                            detail = res.json().get("detail", "Registration failed")
                        except Exception:
                            detail = res.text or f"Registration failed (HTTP {res.status_code})"
                        st.error(f"Registration failed ({res.status_code}): {detail}")
                except requests.exceptions.Timeout:
                    st.warning("Backend server is still waking up from sleep. Wait 15 seconds and try registering again.")
                except requests.exceptions.RequestException as e:
                    st.error(f"Unable to connect to backend server: {e}")

    if not hydrated:
        time.sleep(0.35)
        st.session_state["portal_hydrated"] = True
        st.rerun()
