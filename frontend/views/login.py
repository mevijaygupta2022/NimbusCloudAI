"""Login and signup view."""
import requests
import streamlit as st

from utils import get_api_url


def render():
    """Show login or signup. On login success, sets token and user_profile, then reruns."""
    st.markdown(
        "<h1 style='text-align: center; color: #0052cc;'>☁️ NimbusCloud</h1>",
        unsafe_allow_html=True,
    )

    if st.session_state.get("show_signup"):
        _render_signup()
        return

    st.markdown(
        "<h3 style='text-align: center;'>Enterprise Login</h3>",
        unsafe_allow_html=True,
    )

    if st.session_state.pop("signup_success", False):
        st.success("Account created. Sign in with your email and password.")

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        with st.form("login_form"):
            email = st.text_input("Work Email")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Sign In", use_container_width=True)

            if submit:
                email_clean = (email or "").strip()
                password_clean = (password or "").strip()
                api = get_api_url()
                try:
                    res = requests.post(
                        f"{api}/login",
                        data={"username": email_clean, "password": password_clean},
                        headers={"Accept": "application/json"},
                        timeout=10,
                    )
                except requests.RequestException:
                    st.session_state.pop("_api_url", None)  # force rediscovery on next try
                    st.error(
                        f"Cannot reach the API at **{api}**. "
                        "Ensure the backend is running (e.g. `docker compose up -d backend`) and reachable."
                    )
                    return
                if res.status_code == 200:
                    st.session_state.token = res.json().get("access_token")
                    headers = {"Authorization": f"Bearer {st.session_state.token}"}
                    profile_res = requests.get(
                        f"{api}/users/me", headers=headers, timeout=10
                    )
                    st.session_state.user_profile = profile_res.json()
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

        st.caption("New user?")
        if st.button("Sign up", key="goto_signup", use_container_width=True):
            st.session_state.show_signup = True
            st.rerun()


def _render_signup():
    st.markdown(
        "<h3 style='text-align: center;'>Create account</h3>",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        with st.form("signup_form"):
            name = st.text_input("Full name")
            email = st.text_input("Work Email")
            company_name = st.text_input("Company name")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Create account", use_container_width=True)

            if submit:
                name_clean = (name or "").strip()
                email_clean = (email or "").strip().lower()
                company_clean = (company_name or "").strip()
                password_clean = (password or "").strip()
                if not all([name_clean, email_clean, company_clean, password_clean]):
                    st.error("Please fill in all fields.")
                else:
                    api = get_api_url()
                    try:
                        res = requests.post(
                            f"{api}/signup",
                            json={
                                "name": name_clean,
                                "email": email_clean,
                                "company_name": company_clean,
                                "password": password_clean,
                            },
                            headers={"Content-Type": "application/json", "Accept": "application/json"},
                            timeout=10,
                        )
                        if res.status_code == 200:
                            st.session_state.signup_success = True
                            st.session_state.show_signup = False
                            st.rerun()
                        else:
                            err = res.json().get("detail", "Signup failed")
                            st.error(err if isinstance(err, str) else err)
                    except requests.RequestException:
                        st.session_state.pop("_api_url", None)  # force rediscovery on next try
                        st.error(
                            f"Cannot reach the API at **{api}**. "
                            "Ensure the backend is running (e.g. `docker compose up -d backend`) and reachable."
                        )

        if st.button("Back to login", key="back_to_login", use_container_width=True):
            st.session_state.show_signup = False
            st.rerun()
