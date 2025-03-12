# app.py
import streamlit as st

from page import login, user_dashboard, admin, resume_upload, profile
from components.navigation import show_navigation
from utils.database import init_db


def main():
    # Set page config
    st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

    # Initialize session state
    if "page" not in st.session_state:
        st.session_state.page = "login"

    # Initialize database
    init_db()

    # Show navigation if logged in
    if st.session_state.get("logged_in"):
        show_navigation()

    # Route to appropriate page
    if not st.session_state.get("logged_in"):
        login.show_login()
    else:
        if st.session_state.page == "dashboard":
            user_dashboard.show_user_dashboard()
        elif st.session_state.page == "upload":
            resume_upload.show_upload_page()
        elif st.session_state.page == "profile":
            profile.show_profile()
        elif st.session_state.page == "admin" and st.session_state.user_role == "admin":
            admin.show_admin()
        else:
            user_dashboard.show_user_dashboard()


if __name__ == "__main__":
    main()
