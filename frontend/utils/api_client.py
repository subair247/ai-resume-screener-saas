import requests
import streamlit as st

API_URL = "https://ai-resume-screener-saas.onrender.com"
BASE_URL = "https://ai-resume-screener-saas.onrender.com"


def login_user(email: str, password: str):
    response = requests.post(
        f"{API_URL}/auth/login",
        data={"username": email, "password": password},
        timeout=90,
    )
    return response


def register_user(email: str, password: str):
    response = requests.post(
        f"{API_URL}/auth/register",
        json={"email": email, "password": password},
        timeout=90,
    )
    return response


def upload_resume(file):
    try:
        files = {"file": (file.name, file.getvalue(), file.type)}
        token = st.session_state.get("token")
        headers = {"Authorization": f"Bearer {token}"} if token else {}

        response = requests.post(
            f"{BASE_URL}/upload/resume",
            files=files,
            headers=headers,
            timeout=90,
        )
        return response
    except Exception as e:
        class DummyResponse:
            status_code = 500
            text = str(e)

            def json(self):
                return {"detail": str(e)}

        return DummyResponse()


def match_candidates(title, description, candidate_ids=None):
    try:
        token = st.session_state.get("token")
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        payload = {"title": title, "description": description}
        if candidate_ids is not None:
            payload["candidate_ids"] = candidate_ids

        response = requests.post(
            f"{BASE_URL}/screening/match",
            json=payload,
            headers=headers,
            timeout=90,
        )
        return response
    except Exception as e:
        class DummyResponse:
            status_code = 500
            text = str(e)

            def json(self):
                return {"detail": str(e)}

        return DummyResponse()
