import base64
import json
import os
import re
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import requests
import streamlit as st
from frontend.views import analytics, login, upload_hub

st.set_page_config(
    page_title="AI Resume Screener SaaS",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "https://ai-resume-screener-saas.onrender.com"


@st.cache_data
def get_ai_background_svg_b64() -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs>
        <radialGradient id="glow1" cx="18%" cy="18%" r="55%">
          <stop offset="0%" stop-color="#1E3A8A" stop-opacity="0.55"/>
          <stop offset="100%" stop-color="#060B19" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glow2" cx="85%" cy="78%" r="50%">
          <stop offset="0%" stop-color="#0E7490" stop-opacity="0.42"/>
          <stop offset="100%" stop-color="#060B19" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glow3" cx="55%" cy="10%" r="45%">
          <stop offset="0%" stop-color="#4338CA" stop-opacity="0.32"/>
          <stop offset="100%" stop-color="#060B19" stop-opacity="0"/>
        </radialGradient>
        <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
          <path d="M 64 0 L 0 0 0 64" fill="none" stroke="#38BDF8" stroke-opacity="0.06" stroke-width="1"/>
        </pattern>
      </defs>

      <rect width="1920" height="1080" fill="#060B19"/>
      <rect width="1920" height="1080" fill="url(#grid)"/>
      <rect width="1920" height="1080" fill="url(#glow1)"/>
      <rect width="1920" height="1080" fill="url(#glow2)"/>
      <rect width="1920" height="1080" fill="url(#glow3)"/>

      <g stroke="#38BDF8" stroke-opacity="0.16" stroke-width="1.4" fill="none">
        <line x1="180" y1="210" x2="460" y2="140"/>
        <line x1="460" y1="140" x2="780" y2="260"/>
        <line x1="780" y1="260" x2="1150" y2="160"/>
        <line x1="1150" y1="160" x2="1540" y2="240"/>
        <line x1="1540" y1="240" x2="1760" y2="130"/>
        <line x1="180" y1="210" x2="340" y2="490"/>
        <line x1="460" y1="140" x2="620" y2="450"/>
        <line x1="780" y1="260" x2="620" y2="450"/>
        <line x1="780" y1="260" x2="1040" y2="510"/>
        <line x1="1150" y1="160" x2="1040" y2="510"/>
        <line x1="1150" y1="160" x2="1420" y2="470"/>
        <line x1="1540" y1="240" x2="1420" y2="470"/>
        <line x1="340" y1="490" x2="620" y2="450"/>
        <line x1="620" y1="450" x2="1040" y2="510"/>
        <line x1="1040" y1="510" x2="1420" y2="470"/>
        <line x1="340" y1="490" x2="240" y2="830"/>
        <line x1="620" y1="450" x2="540" y2="870"/>
        <line x1="1040" y1="510" x2="920" y2="840"/>
        <line x1="1420" y1="470" x2="1340" y2="860"/>
        <line x1="1420" y1="470" x2="1710" y2="790"/>
        <line x1="240" y1="830" x2="540" y2="870"/>
        <line x1="540" y1="870" x2="920" y2="840"/>
        <line x1="920" y1="840" x2="1340" y2="860"/>
        <line x1="1340" y1="860" x2="1710" y2="790"/>
      </g>

      <g fill="#38BDF8" fill-opacity="0.35">
        <circle cx="180" cy="210" r="4"/>
        <circle cx="460" cy="140" r="5"/>
        <circle cx="780" cy="260" r="4.5"/>
        <circle cx="1150" cy="160" r="5"/>
        <circle cx="1540" cy="240" r="4"/>
        <circle cx="1760" cy="130" r="3.5"/>
        <circle cx="340" cy="490" r="4.5"/>
        <circle cx="620" cy="450" r="5.5"/>
        <circle cx="1040" cy="510" r="5"/>
        <circle cx="1420" cy="470" r="4.5"/>
        <circle cx="240" cy="830" r="4"/>
        <circle cx="540" cy="870" r="4.5"/>
        <circle cx="920" cy="840" r="5"/>
        <circle cx="1340" cy="860" r="4"/>
        <circle cx="1710" cy="790" r="4.5"/>
      </g>

      <g stroke="#6366F1" stroke-opacity="0.14" fill="none">
        <circle cx="1640" cy="220" r="140" stroke-width="1.2"/>
        <circle cx="1640" cy="220" r="220" stroke-width="1" stroke-dasharray="8 8"/>
        <circle cx="1640" cy="220" r="310" stroke-width="0.9"/>
      </g>
    </svg>
    """
    return base64.b64encode(svg.encode("utf-8")).decode("utf-8")


def inject_custom_ui():
    bg_b64 = get_ai_background_svg_b64()
    st.markdown(
        f"""
        <style>
        /* Full-Screen AI Neural Background & High-Contrast Base */
        .stApp, [data-testid="stAppViewContainer"] {{
            background-image: url("data:image/svg+xml;base64,{bg_b64}");
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            color: #F8FAFC !important;
        }}

        /* High-Contrast Headings, Labels, Markdown & Radio Text */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
        [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
        .stMarkdown p, .stMarkdown li, .stMarkdown span,
        [data-testid="stRadio"] label p, [data-testid="stMetricLabel"] p,
        [data-testid="stMetricValue"] div, [data-testid="stExpander"] summary p {{
            color: #F8FAFC !important;
        }}

        [data-testid="stHeader"] {{
            background: rgba(6, 11, 25, 0.65) !important;
            backdrop-filter: blur(12px);
        }}

        /* Frosted Glass Left Sidebar */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(11, 18, 38, 0.92) 0%, rgba(8, 13, 28, 0.95) 100%) !important;
            backdrop-filter: blur(18px);
            border-right: 1px solid rgba(56, 189, 248, 0.25);
        }}

        /* Glassmorphic Cards, Expanders, Metrics & Dropzone */
        [data-testid="stFileUploaderDropzone"],
        [data-testid="stExpander"],
        [data-testid="stMetric"],
        [data-testid="stForm"] {{
            background: rgba(15, 23, 42, 0.78) !important;
            backdrop-filter: blur(14px);
            border: 1px solid rgba(99, 102, 241, 0.35) !important;
            border-radius: 14px !important;
            box-shadow: 0 8px 28px rgba(2, 6, 23, 0.5);
        }}

        [data-testid="stFileUploaderDropzone"] section,
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] span {{
            color: #E2E8F0 !important;
        }}

        [data-testid="stMetric"] {{
            padding: 14px 18px !important;
        }}

        /* High-Contrast Alerts (Info, Success, Warning, Error) */
        [data-testid="stAlert"] {{
            background-color: rgba(15, 23, 42, 0.88) !important;
            border-radius: 12px !important;
            color: #F8FAFC !important;
        }}
        [data-testid="stAlert"] p, [data-testid="stAlert"] span {{
            color: #F8FAFC !important;
        }}

        /* Inputs, Textareas & Selectboxes */
        [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"] {{
            background-color: rgba(15, 23, 42, 0.92) !important;
            border: 1px solid rgba(148, 163, 184, 0.38) !important;
            border-radius: 10px !important;
        }}

        .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {{
            background-color: rgba(15, 23, 42, 0.92) !important;
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
        }}

        [data-baseweb="select"] > div {{
            border: 1px solid rgba(148, 163, 184, 0.38) !important;
            border-radius: 10px !important;
        }}

        .stTextInput input::placeholder, .stTextArea textarea::placeholder {{
            color: #94A3B8 !important;
            -webkit-text-fill-color: #94A3B8 !important;
            opacity: 1 !important;
        }}

        .stTextInput input:focus, .stTextArea textarea:focus {{
            border-color: #38BDF8 !important;
            box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25) !important;
        }}

        /* Dark Styling for Password Show/Hide Eye Button (Removes White Box) */
        [data-baseweb="input"] button,
        [data-testid="stTextInput"] button {{
            background-color: rgba(30, 41, 59, 0.92) !important;
            color: #E2E8F0 !important;
            border: none !important;
            border-left: 1px solid rgba(148, 163, 184, 0.25) !important;
            border-radius: 0 9px 9px 0 !important;
            box-shadow: none !important;
        }}

        [data-baseweb="input"] button svg,
        [data-testid="stTextInput"] button svg {{
            fill: #E2E8F0 !important;
            color: #E2E8F0 !important;
        }}

        /* Hide Overlapping "Press Enter to submit form" Hint */
        [data-testid="InputInstructions"] {{
            display: none !important;
        }}

        /* Gradient Action Buttons */
        .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{
            background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(125, 211, 252, 0.4) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.15rem !important;
            transition: all 0.2s ease-in-out !important;
            box-shadow: 0 4px 16px rgba(14, 165, 233, 0.28);
        }}

        .stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 6px 22px rgba(56, 189, 248, 0.45);
            border-color: #7DD3FC !important;
        }}

        .stButton > button:disabled, .stFormSubmitButton > button:disabled {{
            opacity: 0.6 !important;
            cursor: wait !important;
        }}

        hr {{
            border-color: rgba(148, 163, 184, 0.22) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

def extract_email_from_jwt(token: str) -> str:
    try:
        payload_part = token.split(".")[1]
        padding = "=" * (-len(payload_part) % 4)
        payload = json.loads(base64.urlsafe_b64decode(payload_part + padding).decode("utf-8"))
        return payload.get("sub", "recruiter@ai-screener.com")
    except Exception:
        return "recruiter@ai-screener.com"

def render_sidebar_profile(email: str):
    local_part = email.split("@")[0] if "@" in email else email
    cleaned_parts = [p for p in re.split(r"[._\-0-9]+", local_part) if p]
    if len(cleaned_parts) >= 2:
        display_name = f"{cleaned_parts[0].capitalize()} {cleaned_parts[1].capitalize()}"
        initials = f"{cleaned_parts[0][0]}{cleaned_parts[1][0]}".upper()
    elif cleaned_parts:
        display_name = cleaned_parts[0].capitalize()
        initials = cleaned_parts[0][:2].upper()
    else:
        display_name = "Recruiter"
        initials = "RC"

    st.sidebar.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, rgba(30, 58, 138, 0.55) 0%, rgba(15, 23, 42, 0.9) 100%);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 14px;
            padding: 14px;
            margin-bottom: 14px;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 6px 20px rgba(2, 6, 23, 0.45);
        ">
            <div style="
                width: 44px;
                height: 44px;
                min-width: 44px;
                border-radius: 50%;
                background: linear-gradient(135deg, #38BDF8 0%, #6366F1 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                color: #FFFFFF;
                font-weight: 800;
                font-size: 1rem;
                letter-spacing: 0.04em;
                box-shadow: 0 0 14px rgba(56, 189, 248, 0.45);
            ">
                {initials}
            </div>
            <div style="overflow: hidden;">
                <div style="
                    color: #F8FAFC;
                    font-weight: 700;
                    font-size: 0.95rem;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                ">
                    {display_name}
                </div>
                <div style="
                    color: #CBD5E1;
                    font-size: 0.78rem;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                " title="{email}">
                    {email}
                </div>
                <div style="
                    margin-top: 4px;
                    display: inline-flex;
                    align-items: center;
                    gap: 5px;
                    font-size: 0.72rem;
                    color: #34D399;
                    font-weight: 600;
                ">
                    <span style="width: 7px; height: 7px; border-radius: 50%; background: #34D399; display: inline-block;"></span>
                    Active Recruiter
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

inject_custom_ui()

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "token" not in st.session_state:
    st.session_state["token"] = None
if "user_email" not in st.session_state:
    st.session_state["user_email"] = None
if "current_job_id" not in st.session_state:
    st.session_state["current_job_id"] = None
if "last_synced_job_id" not in st.session_state:
    st.session_state["last_synced_job_id"] = None

if not st.session_state["logged_in"]:
    login.render()
else:
    active_email = st.session_state.get("user_email") or extract_email_from_jwt(
        st.session_state.get("token", "")
    )
    render_sidebar_profile(active_email)

    st.sidebar.title("Navigation")
    choice = st.sidebar.radio(
        "Go to", ["Upload Hub", "Analytics Dashboard"], key="sidebar_nav_radio"
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Job Management")

    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
    try:
        jobs_res = requests.get(f"{API_URL}/jobs/", headers=headers, timeout=30)
        raw_jobs = jobs_res.json() if jobs_res.status_code == 200 else []
    except Exception:
        raw_jobs = []

    # Filter out any previously saved empty jobs
    valid_jobs = [
        job for job in raw_jobs if isinstance(job, dict) and str(job.get("title", "")).strip()
    ]
    job_map = {str(job["title"]).strip(): job for job in valid_jobs}

    if st.session_state.get("pending_select_job_title") in job_map:
        st.session_state["sidebar_select_active_job"] = st.session_state.pop(
            "pending_select_job_title"
        )

    selected_job_title = st.sidebar.selectbox(
        "Select Active Job",
        options=list(job_map.keys()) if job_map else ["No Jobs Found"],
        key="sidebar_select_active_job",
    )

    # Auto-populate Upload Hub Title & JD whenever Select Active Job changes
    if job_map and selected_job_title in job_map:
        selected_job = job_map[selected_job_title]
        st.session_state["current_job_id"] = selected_job["id"]

        if st.session_state["last_synced_job_id"] != selected_job["id"]:
            clean_title = str(selected_job["title"]).strip()
            clean_desc = str(selected_job.get("description") or "").strip()
            st.session_state["persisted_job_title"] = clean_title
            st.session_state["persisted_job_desc"] = clean_desc
            st.session_state["upload_job_title_input"] = clean_title
            st.session_state["upload_job_desc_input"] = clean_desc
            st.session_state["last_synced_job_id"] = selected_job["id"]

    # Clear Create New Job inputs cleanly prior to widget instantiation
    if st.session_state.get("reset_new_job_form"):
        st.session_state["sidebar_new_job_title"] = ""
        st.session_state["sidebar_new_job_desc"] = ""
        st.session_state["reset_new_job_form"] = False

    if st.session_state.get("job_created_notice"):
        st.sidebar.success(st.session_state.pop("job_created_notice"))

    with st.sidebar.expander("Create New Job"):
        new_title = st.text_input(
            "Job Title",
            placeholder="e.g., AI / ML Engineer",
            key="sidebar_new_job_title",
        )
        new_desc = st.text_area(
            "Job Description",
            placeholder="Paste required skills, responsibilities, and experience...",
            key="sidebar_new_job_desc",
        )
        if st.button("Save Job", key="sidebar_save_job_btn", use_container_width=True):
            clean_new_title = new_title.strip()
            clean_new_desc = new_desc.strip()

            if not clean_new_title or not clean_new_desc:
                st.warning("Please enter both a Job Title and Job Description before saving.")
            else:
                try:
                    create_res = requests.post(
                        f"{API_URL}/jobs/",
                        json={"title": clean_new_title, "description": clean_new_desc},
                        headers=headers,
                        timeout=30,
                    )
                    if create_res.status_code == 200:
                        st.session_state["reset_new_job_form"] = True
                        st.session_state["pending_select_job_title"] = clean_new_title
                        st.session_state["job_created_notice"] = (
                            f"Saved job '{clean_new_title}'!"
                        )
                        st.rerun()
                    else:
                        st.error("Failed to create job.")
                except Exception as e:
                    st.error(f"Connection error while saving job: {e}")

    st.sidebar.markdown("---")
    if st.sidebar.button("Logout", key="sidebar_logout_btn", use_container_width=True):
        st.session_state["logged_in"] = False
        st.session_state["token"] = None
        st.session_state["user_email"] = None
        st.session_state["current_job_id"] = None
        st.session_state["last_synced_job_id"] = None
        st.session_state["current_batch_ids"] = []
        st.session_state["uploaded_batch_names"] = []
        st.session_state["matched_results"] = []
        st.session_state["persisted_job_title"] = ""
        st.session_state["persisted_job_desc"] = ""
        st.rerun()

    if choice == "Upload Hub":
        upload_hub.render()
    elif choice == "Analytics Dashboard":
        analytics.render()