# pages/profile.py
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.database import get_db
from utils.auth import Auth


def show_profile():
    st.title("User Profile")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Profile Information")
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT email, created_at FROM users WHERE id = ?",
                (st.session_state.user_id,),
            )
            user_info = cursor.fetchone()

        st.write(f"**Username:** {st.session_state.username}")
        st.write(f"**Email:** {user_info['email']}")
        st.write(f"**Member since:** {user_info['created_at']}")

        # Change password section
        st.subheader("Change Password")
        with st.form("change_password"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            submit = st.form_submit_button("Update Password")

            if submit:
                if new_password != confirm_password:
                    st.error("New passwords do not match")
                else:
                    # Verify current password
                    success, _, _ = Auth.verify_user(
                        st.session_state.username, current_password
                    )
                    if success:
                        with get_db() as conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                """UPDATE users 
                                   SET password = ?
                                   WHERE id = ?""",
                                (
                                    Auth.hash_password(new_password),
                                    st.session_state.user_id,
                                ),
                            )
                            conn.commit()
                        st.success("Password updated successfully!")
                    else:
                        st.error("Current password is incorrect")

    with col2:
        st.subheader("Your Resume History")
        with get_db() as conn:
            resumes_df = pd.read_sql_query(
                """SELECT filename, upload_date, 
                          (SELECT COUNT(*) FROM json_each(skills)) as skill_count
                   FROM resumes
                   WHERE user_id = ?
                   ORDER BY upload_date DESC""",
                conn,
                params=(st.session_state.user_id,),
            )

        if not resumes_df.empty:
            st.dataframe(resumes_df)

            # Skill progress over time
            fig = px.line(
                resumes_df,
                x="upload_date",
                y="skill_count",
                title="Skill Growth Over Time",
            )
            st.plotly_chart(fig)
        else:
            st.info("No resumes uploaded yet.")
