"""Shared API and UI helpers."""
import os
import requests
import streamlit as st

# Try backend:8000 first (Docker), then localhost (when running streamlit on host).
_API_CANDIDATES = [
    "http://backend:8000",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]
_env_url = (os.getenv("API_URL") or "").strip().rstrip("/")
if _env_url:
    _API_CANDIDATES.insert(0, _env_url)


def get_api_url():
    """Return the backend base URL, auto-detected by trying /health on candidates. Cached in session."""
    key = "_api_url"
    if key not in st.session_state:
        for base in _API_CANDIDATES:
            try:
                r = requests.get(f"{base.rstrip('/')}/health", timeout=5)
                if r.status_code == 200:
                    st.session_state[key] = base.rstrip("/")
                    break
            except requests.RequestException:
                continue
        if key not in st.session_state:
            st.session_state[key] = (_API_CANDIDATES[0] or "http://localhost:8080").rstrip("/")
    return st.session_state[key]


def get_secure_headers():
    """Bearer token headers from session (call only when logged in)."""
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


@st.cache_data(ttl=60)
def load_products():
    """Fetch product catalog (cached). Used by CPQ page."""
    try:
        headers = get_secure_headers()
        response = requests.get(f"{get_api_url()}/products", headers=headers, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return []
