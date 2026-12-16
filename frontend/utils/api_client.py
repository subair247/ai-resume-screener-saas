import requests
import streamlit as st

API_URL = "https://ai-resume-screener-saas.onrender.com"

def login_user(email: str, password: str):
    response = requests.post(
        f"{API_URL}/auth/login",
        json={"email": email, "password": password},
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