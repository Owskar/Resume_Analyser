# pages/user_dashboard.py
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.database import get_db


def show_user_dashboard():
    st.title(f"Welcome, {st.session_state.username}!")

    # Create columns for layout
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Your Resume Analytics")

        with get_db() as conn:
            # Get user's resumes
            resumes_df = pd.read_sql_query(
                """SELECT filename, upload_date, skills
                   FROM resumes WHERE user_id = ?""",
                conn,
                params=(st.session_state.user_id,),
            )

            if not resumes_df.empty:
                # Show resume history
                st.write("Your Resume History:")
                st.dataframe(resumes_df)

                # Create skills analysis chart
                all_skills = []
                for skills in resumes_df["skills"].dropna():
                    all_skills.extend(eval(skills))

                if all_skills:
                    skill_counts = pd.Series(all_skills).value_counts()
                    fig = px.bar(
                        skill_counts,
                        title="Your Top Skills",
                        labels={"value": "Count", "index": "Skill"},
                    )
                    st.plotly_chart(fig)
            else:
                st.info("Upload your resume to see analytics!")

    with col2:
        st.subheader("Quick Actions")
        if st.button("📄 Upload New Resume"):
            st.session_state.page = "upload"
            st.rerun()

        if st.button("👤 View Profile"):
            st.session_state.page = "profile"
            st.rerun()
