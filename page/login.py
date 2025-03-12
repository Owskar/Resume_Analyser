import streamlit as st
from utils.auth import Auth
from utils.database import (
    get_db,
)  # Ensure you have the get_db function for DB interaction


def show_login():
    """
    Displays the login and registration forms using Streamlit.
    """
    st.title("AI Resume Analyzer - Login")

    # Tabs for Login and Registration
    tab1, tab2 = st.tabs(["Login", "Register"])

    # Login Tab
    with tab1:
        st.subheader("Login")
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input(
                "Password", placeholder="Enter your password", type="password"
            )
            submitted = st.form_submit_button("Login")

            if submitted:
                if not username or not password:
                    st.error("Both username and password are required")
                else:
                    success, role, token = Auth.verify_user(username, password)
                    if success:
                        # Store session data
                        st.session_state.logged_in = True
                        st.session_state.user_role = role
                        st.session_state.username = username
                        st.session_state.token = token

                        # Fetch and store the user_id in session state from the database
                        with get_db() as conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                "SELECT id FROM users WHERE username = ?", (username,)
                            )
                            user = cursor.fetchone()
                            if user:
                                st.session_state.user_id = user[0]  # Store user_id

                        st.session_state.page = (
                            "dashboard"  # Navigate to the dashboard page
                        )

                        st.success("Login successful!")
                        st.rerun()  # Re-run the script after successful login
                    else:
                        st.error("Invalid username or password")

    # Registration Tab
    with tab2:
        st.subheader("Register")
        with st.form("register_form"):
            new_username = st.text_input(
                "Username", placeholder="Choose a unique username"
            )
            new_email = st.text_input("Email", placeholder="Enter your email address")
            new_password = st.text_input(
                "Password", placeholder="Create a password", type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                placeholder="Re-enter your password",
                type="password",
            )
            submitted = st.form_submit_button("Register")

            if submitted:
                # Validation checks
                if not new_username or not new_email or not new_password:
                    st.error("All fields are required")
                elif new_password != confirm_password:
                    st.error("Passwords do not match")
                else:
                    # Attempt user registration
                    registration_successful = Auth.register_user(
                        new_username, new_email, new_password
                    )
                    if registration_successful:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error(
                            "Registration failed. Username or email may already exist."
                        )


# Run the `show_login` function when the script is executed
if __name__ == "__main__":
    show_login()
