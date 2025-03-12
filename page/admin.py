# pages/admin.py
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.database import get_db


def show_admin():
    if st.session_state.get("user_role") != "admin":
        st.error("Unauthorized access")
        return

    st.title("Admin Dashboard")

    # Create tabs for different admin views
    tab1, tab2, tab3 = st.tabs(["Users", "Resumes", "Analytics"])

    with tab1:
        st.subheader("User Management")
        with get_db() as conn:
            users_df = pd.read_sql_query(
                """SELECT id, username, email, role, created_at
                   FROM users ORDER BY created_at DESC""",
                conn,
            )
            st.dataframe(users_df)

    with tab2:
        st.subheader("Resume Database")
        with get_db() as conn:
            resumes_df = pd.read_sql_query(
                """SELECT r.id, u.username, r.filename, r.upload_date,
                          r.skills, r.recommendations
                   FROM resumes r
                   JOIN users u ON r.user_id = u.id
                   ORDER BY r.upload_date DESC""",
                conn,
            )
            st.dataframe(resumes_df)

    with tab3:
        st.subheader("System Analytics")
        with get_db() as conn:
            # User registration trends
            users_over_time = pd.read_sql_query(
                """SELECT DATE(created_at) as date,
                          COUNT(*) as new_users
                   FROM users
                   GROUP BY DATE(created_at)
                   ORDER BY date""",
                conn,
            )

            if not users_over_time.empty:
                fig1 = px.line(
                    users_over_time,
                    x="date",
                    y="new_users",
                    title="User Registration Trends",
                )
                st.plotly_chart(fig1)

            # Most common skills
            skill_analytics = pd.read_sql_query(
                """SELECT skill_name, frequency, category
                   FROM skill_analytics
                   ORDER BY frequency DESC
                   LIMIT 10""",
                conn,
            )

            if not skill_analytics.empty:
                fig2 = px.bar(
                    skill_analytics,
                    x="skill_name",
                    y="frequency",
                    color="category",
                    title="Most Popular Skills",
                )
                st.plotly_chart(fig2)
