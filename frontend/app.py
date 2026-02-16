"""NimbusCloud Enterprise - main Streamlit app and routing."""
import requests
import streamlit as st

from utils import get_api_url, get_secure_headers
from views import login, dashboard, cpq, billing

st.set_page_config(
    page_title="NimbusCloud Enterprise",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Shared CSS ---
st.markdown(
    """
    <style>
    .reportview-container { background-color: #f8f9fa; }
    .pricing-card {
        background-color: #ffffff; padding: 30px 20px; border-radius: 12px;
        border: 1px solid #e0e0e0; text-align: center; height: 100%;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .pricing-card:hover { transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.08); }
    .pricing-card-highlight {
        background-color: #ffffff; padding: 30px 20px; border-radius: 12px;
        border: 2px solid #0052cc; text-align: center; height: 100%;
        box-shadow: 0 8px 16px rgba(0, 82, 204, 0.15); position: relative;
    }
    .badge {
        background-color: #0052cc; color: white; padding: 4px 12px;
        border-radius: 20px; font-size: 12px; font-weight: bold;
        position: absolute; top: -12px; left: 50%; transform: translateX(-50%);
    }
    .price-text { font-size: 32px; font-weight: 800; color: #172b4d; margin: 10px 0; }
    .price-subtext { font-size: 14px; color: #6b778c; margin-bottom: 20px; }
    .desc-text { font-size: 14px; color: #42526e; margin-bottom: 25px; height: 40px; }
    .quote-box {
        background-color: #f4f6f9; padding: 25px;
        border-radius: 12px; border-top: 5px solid #0052cc;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session state ---
if "token" not in st.session_state:
    st.session_state.token = None
if "user_profile" not in st.session_state:
    st.session_state.user_profile = None

# --- Login gate ---
if not st.session_state.token:
    login.render()
    st.stop()

# --- Sidebar ---
with st.sidebar:
    st.image(
        "https://ui-avatars.com/api/?name=Nimbus+Cloud&background=0052cc&color=fff&size=150&rounded=true",
        width=80,
    )
    st.title("NimbusCloud")
    page = st.radio(
        "Navigation",
        ["🏢 Executive Dashboard", "🛒 CPQ Storefront", "🧾 Billing & Invoices"],
    )
    st.divider()

    user = st.session_state.user_profile
    st.info(
        f"Logged in as: **{user['name']}**\n\nCompany: **{user['company']}**"
    )

    with st.expander("Change password"):
        with st.form("change_password_form"):
            old_pw = st.text_input("Current password", type="password", key="old_pw")
            new_pw = st.text_input("New password", type="password", key="new_pw")
            confirm_pw = st.text_input("Confirm new password", type="password", key="confirm_pw")
            if st.form_submit_button("Update password"):
                if not new_pw or new_pw != confirm_pw:
                    st.error("New passwords do not match or are empty.")
                else:
                    try:
                        r = requests.post(
                            f"{get_api_url()}/users/me/password",
                            json={"old_password": old_pw, "new_password": new_pw},
                            headers={**get_secure_headers(), "Content-Type": "application/json"},
                            timeout=10,
                        )
                        if r.status_code == 200:
                            st.success("Password updated.")
                        else:
                            err = r.json().get("detail", "Update failed")
                            st.error(err if isinstance(err, str) else err)
                    except requests.RequestException:
                        st.error("Could not reach the API.")

    if st.button("Logout", use_container_width=True):
        st.session_state.token = None
        st.session_state.user_profile = None
        st.rerun()

# --- Page routing ---
if page == "🏢 Executive Dashboard":
    dashboard.render()
elif page == "🛒 CPQ Storefront":
    cpq.render()
elif page == "🧾 Billing & Invoices":
    billing.render()
