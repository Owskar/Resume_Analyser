import streamlit as st
import os
from model.resume_parser import ResumeParser
from utils.skill_recommender import SkillsRecommender
from utils.database import get_db
import json
from datetime import datetime
import time


# def calculate_resume_score(skills, recommendations):
#     """
#     Calculate a resume score based on extracted skills and recommended skills.
#     Higher overlap between skills and recommendations results in a higher score.
#     """
#     match_count = len(set(skills) & set(recommendations.keys()))
#     print("Match count ", match_count)
#     total_recommendations = len(recommendations)
#     print("total_recommendations", total_recommendations)
#     score = (
#         (match_count / total_recommendations) * 100 if total_recommendations > 0 else 0
#     )
#     print("score isss", score)
#     return round(score, 2)
def get_course_recommendations(skills: list[str]) -> dict[str, list[dict]]:
    """
    Get course recommendations based on skills.
    Returns a dictionary of platform -> list of courses
    """
    courses = {
        "Coursera": [
            {
                "title": f"Advanced {skill} Specialization",
                "url": f"https://www.coursera.org/search?query={skill}",
                "platform": "Coursera",
                "rating": 4.5,
            }
            for skill in skills[:3]
        ],
        "Udemy": [
            {
                "title": f"Complete {skill} Bootcamp",
                "url": f"https://www.udemy.com/courses/search/?q={skill}",
                "platform": "Udemy",
                "rating": 4.3,
            }
            for skill in skills[:3]
        ],
        "LinkedIn Learning": [
            {
                "title": f"Master {skill} for Professionals",
                "url": f"https://www.linkedin.com/learning/search?keywords={skill}",
                "platform": "LinkedIn Learning",
                "rating": 4.4,
            }
            for skill in skills[:3]
        ],
    }
    return courses


def get_job_market_insights(skills: list[str]) -> dict:
    """
    Get job market insights for the given skills
    """
    return {
        "top_companies": ["Google", "Microsoft", "Amazon", "Meta", "Apple"],
        "average_salary": "$85,000 - $120,000",
        "job_growth": "15% expected growth in next 5 years",
        "hot_skills": [
            skill
            for skill in skills
            if skill.lower()
            in ["python", "machine learning", "data science", "cloud", "ai"]
        ],
    }


def calculate_resume_score(skills, recommendations):
    """
    Calculate a resume score based on extracted skills and recommended skills.
    Uses partial string matching and considers all recommendations as the total possible score.

    Args:
        skills (list): List of skills extracted from resume
        recommendations (dict): Dictionary of recommended skills with their weights

    Returns:
        float: Resume score rounded to 2 decimal places (0-100)
    """
    # Preprocess skills and recommendations for better matching
    processed_skills = [str(skill).lower().strip() for skill in skills]

    # Convert recommendations to list of tuples for easier processing
    # Also convert numpy float64 to regular float
    rec_items = [
        (str(skill).lower().strip(), float(weight))
        for skill, weight in recommendations.items()
    ]

    # Calculate maximum possible score (sum of all positive weights)
    max_possible_score = sum(weight for _, weight in rec_items if weight > 0)

    if max_possible_score == 0:
        return 0.0

    # Initialize score counter
    matched_score = 0

    # Track matched skills to avoid double counting
    matched_skills = set()

    # For each recommendation, check for matches
    for rec_skill, weight in rec_items:
        if weight <= 0:  # Skip zero-weighted skills
            continue

        rec_words = set(rec_skill.split())

        # Check each skill for matches
        for skill in processed_skills:
            skill_words = set(skill.split())

            # Calculate word overlap ratio
            overlap = len(rec_words & skill_words)
            if overlap > 0 and skill not in matched_skills:
                # Calculate partial match score based on overlap
                match_ratio = overlap / len(rec_words)
                matched_score += weight * match_ratio
                matched_skills.add(skill)
                break

    # Calculate final percentage score
    final_score = (matched_score / max_possible_score) * 100

    # Debug information
    print(f"Matched score: {matched_score}")
    print(f"Maximum possible score: {max_possible_score}")
    print(f"Number of matched skills: {len(matched_skills)}")
    print(f"Final score: {final_score}")

    return round(final_score, 2)

    # def show_upload_page():
    # st.title("\U0001F4C3 Resume Upload & Analysis")
    # st.markdown("### Analyze your resume and get recommendations for improvement!")

    # # Add a decorative animation
    # st.markdown(
    #     """
    #     <style>
    #     @keyframes gradient {
    #         0% { background-position: 0% 50%; }
    #         50% { background-position: 100% 50%; }
    #         100% { background-position: 0% 50%; }
    #     }
    #     .header {
    #         background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #fad0c4, #fbc2eb);
    #         background-size: 400% 400%;
    #         animation: gradient 15s ease infinite;
    #         color: white;
    #         padding: 20px;
    #         text-align: center;
    #         border-radius: 10px;
    #     }
    #     </style>
    #     <div class="header">✨ Smart Resume Analysis Tool ✨</div>
    #     """,
    #     unsafe_allow_html=True,
    # )

    # # Initialize parser and recommender
    # parser = ResumeParser()
    # recommender = SkillsRecommender()

    # uploaded_file = st.file_uploader(
    #     "Upload your resume", type=["pdf", "docx"], help="Supported formats: PDF, DOCX"
    # )

    # if uploaded_file:
    #     # Create progress bar
    #     progress_bar = st.progress(0)
    #     status_text = st.empty()

    #     try:
    #         # Create folder to store uploaded resumes if it doesn't exist
    #         upload_folder = "uploaded_resumes"
    #         if not os.path.exists(upload_folder):
    #             os.makedirs(upload_folder)

    #         # Save file temporarily in the uploaded_resumes folder
    #         temp_path = os.path.join(upload_folder, f"temp_{uploaded_file.name}")
    #         with open(temp_path, "wb") as f:
    #             f.write(uploaded_file.getbuffer())

    #         # Simulate progress updates with animations
    #         for i in range(5):
    #             status_text.text(f"Processing resume... ({i * 20}% complete)")
    #             progress_bar.progress(i * 20)
    #             time.sleep(0.5)

    #         # Parse resume
    #         status_text.text("Extracting text from resume...")
    #         text = parser.extract_text(temp_path)
    #         progress_bar.progress(40)

    #         status_text.text("Analyzing skills...")
    #         skills = parser.extract_skills(text)
    #         progress_bar.progress(60)

    #         status_text.text("Generating recommendations...")
    #         recommendations = recommender.get_recommendations(skills)
    #         progress_bar.progress(80)

    #         res = " ".join(skills)
    #         # Calculate resume score
    #         resume_score = calculate_resume_score(skills, recommendations)
    #         # print("Skills isss.." + res)
    #         # print(" and recommanendations iss", recommendations)
    #         # Save to database
    #         with get_db() as conn:
    #             cursor = conn.cursor()
    #             cursor.execute(
    #                 """INSERT INTO resumes (user_id, filename, original_text,
    #                                           parsed_data, skills, recommendations, resume_score)
    #                        VALUES (?, ?, ?, ?, ?, ?, ?)""",
    #                 (
    #                     st.session_state.user_id,
    #                     uploaded_file.name,
    #                     text,
    #                     json.dumps(parser.get_parsed_data()),
    #                     json.dumps(skills),
    #                     json.dumps(recommendations),
    #                     resume_score,
    #                 ),
    #             )

    #             # Update skill analytics
    #             for skill in skills:
    #                 cursor.execute(
    #                     """INSERT INTO skill_analytics (skill_name, category)
    #                            VALUES (?, ?)
    #                            ON CONFLICT(skill_name) DO UPDATE
    #                            SET frequency = frequency + 1,
    #                                last_updated = CURRENT_TIMESTAMP""",
    #                     (skill, parser.get_skill_category(skill)),
    #                 )

    #             conn.commit()

    #         progress_bar.progress(100)
    #         status_text.text("Analysis complete!")

    #         # Display results with interactive widgets
    #         st.balloons()
    #         st.success("Resume analysis successfully completed!")

    #         col1, col2, col3 = st.columns(3)

    #         with col1:
    #             st.subheader("Extracted Skills")
    #             for category, category_skills in parser.categorize_skills(
    #                 skills
    #             ).items():
    #                 if category_skills:
    #                     st.markdown(f"**{category}:**")
    #                     st.write(", ".join(category_skills))

    #         with col2:
    #             st.subheader("Recommended Skills")
    #             for skill, relevance in recommendations.items():
    #                 st.markdown(f"• {skill} (Relevance: {relevance:.0%})")

    #         with col3:
    #             st.subheader("Resume Score")
    #             st.metric("Score", f"{resume_score}%")

    #         st.markdown(
    #             """---
    #             ### What's next?
    #             • Improve your resume by adding the recommended skills.
    #             • Explore more tools to enhance your career.
    #             """
    #         )

    #         # Cleanup
    #         os.remove(temp_path)

    #     except Exception as e:
    #         st.error(f"Error processing file: {str(e)}")
    #         # Ensure the temp file is removed even if there's an error
    #         if os.path.exists(temp_path):
    #             os.remove(temp_path)


def show_upload_page():
    st.title("\U0001F4C3 Resume Upload & Analysis")
    st.markdown("### Analyze your resume and get comprehensive career insights!")

    # Your existing CSS styles
    st.markdown(
        """
        <style>
        @keyframes gradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .header {
            background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #fad0c4, #fbc2eb);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 10px;
        }
        .course-card {
            border: 1px solid #ddd;
            padding: 10px;
            margin: 5px;
            border-radius: 5px;
        }
        .insight-card {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }
        </style>
        <div class="header">✨ Smart Resume Analysis & Career Development Tool ✨</div>
    """,
        unsafe_allow_html=True,
    )

    # Initialize components
    parser = ResumeParser()
    recommender = SkillsRecommender()

    uploaded_file = st.file_uploader(
        "Upload your resume", type=["pdf", "docx"], help="Supported formats: PDF, DOCX"
    )

    if uploaded_file:
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()

        try:
            # Create upload folder
            upload_folder = "uploaded_resumes"
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)

            # Save uploaded file
            temp_path = os.path.join(upload_folder, f"temp_{uploaded_file.name}")
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            # Process resume with progress updates
            for i in range(5):
                status_text.text(f"Processing resume... ({i * 20}% complete)")
                progress_bar.progress(i * 20)
                time.sleep(0.5)

            # Extract information
            status_text.text("Extracting text from resume...")
            text = parser.extract_text(temp_path)
            progress_bar.progress(40)

            status_text.text("Analyzing skills...")
            skills = parser.extract_skills(text)
            print("sklisss.....", skills)
            progress_bar.progress(60)

            status_text.text("Generating recommendations...")
            recommendations = recommender.get_recommendations(skills)
            progress_bar.progress(80)

            # Calculate score
            resume_score = calculate_resume_score(skills, recommendations)

            # Get additional insights
            courses = get_course_recommendations(skills)
            market_insights = get_job_market_insights(skills)

            # Save to database
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """INSERT INTO resumes (
                        user_id, filename, original_text, parsed_data, 
                        skills, recommendations, resume_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        st.session_state.user_id,
                        uploaded_file.name,
                        text,
                        json.dumps(parser.get_parsed_data()),
                        json.dumps(skills),
                        json.dumps(recommendations),
                        resume_score,
                    ),
                )

                # Update analytics
                for skill in skills:
                    cursor.execute(
                        """INSERT INTO skill_analytics (skill_name, category)
                        VALUES (?, ?)
                        ON CONFLICT(skill_name) DO UPDATE
                        SET frequency = frequency + 1,
                            last_updated = CURRENT_TIMESTAMP""",
                        (skill, parser.get_skill_category(skill)),
                    )

                conn.commit()

            progress_bar.progress(100)
            status_text.text("Analysis complete!")

            # Display results
            st.balloons()
            st.success("Resume analysis successfully completed!")

            # Create tabs for different sections
            tabs = st.tabs(
                [
                    "Skills Analysis",
                    "Learning Resources",
                    "Market Insights",
                    "Career Development",
                ]
            )

            # Tab 1: Skills Analysis
            with tabs[0]:
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.subheader("Your Skills")
                    for category, category_skills in parser.categorize_skills(
                        skills
                    ).items():
                        if category_skills:
                            st.markdown(f"**{category}:**")
                            st.write(", ".join(category_skills))

                with col2:
                    st.subheader("Recommended Skills")
                    for skill, relevance in recommendations.items():
                        st.markdown(f"• {skill} (Relevance: {relevance:.0%})")

                with col3:
                    st.subheader("Resume Score")
                    st.metric("Score", f"{resume_score}%")
                    if resume_score < 70:
                        st.warning("Add recommended skills to improve your score!")
                    else:
                        st.success("Great score! Keep updating your skills!")

            # Tab 2: Learning Resources
            with tabs[1]:
                st.subheader("Recommended Courses")
                for platform, platform_courses in courses.items():
                    st.markdown(f"#### {platform}")
                    cols = st.columns(3)
                    for i, course in enumerate(platform_courses):
                        with cols[i]:
                            st.markdown(
                                f"""
                            <div class="course-card">
                                <h4>{course['title']}</h4>
                                <p>Rating: {'⭐' * int(course['rating'])}</p>
                                <a href="{course['url']}" target="_blank">Learn More</a>
                            </div>
                            """,
                                unsafe_allow_html=True,
                            )

                st.subheader("YouTube Resources")
                for skill in skills[:3]:
                    st.markdown(f"##### Top videos for {skill}")
                    st.markdown(
                        f"""
                    * [Complete {skill} Tutorial for Beginners](https://youtube.com/results?search_query={skill}+tutorial)
                    * [Advanced {skill} Masterclass](https://youtube.com/results?search_query={skill}+masterclass)
                    * [{skill} for Career Growth](https://youtube.com/results?search_query={skill}+career)
                    """
                    )

            # Tab 3: Market Insights
            with tabs[2]:
                st.subheader("Job Market Insights")
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(
                        """
                    <div class="insight-card">
                        <h4>Salary Insights</h4>
                        <p>Expected Range: {}</p>
                        <p>Growth Trajectory: {}</p>
                    </div>
                    """.format(
                            market_insights["average_salary"],
                            market_insights["job_growth"],
                        ),
                        unsafe_allow_html=True,
                    )

                with col2:
                    st.markdown(
                        """
                    <div class="insight-card">
                        <h4>Top Hiring Companies</h4>
                        <ul>
                        {}
                        </ul>
                    </div>
                    """.format(
                            "".join(
                                [
                                    f"<li>{company}</li>"
                                    for company in market_insights["top_companies"]
                                ]
                            )
                        ),
                        unsafe_allow_html=True,
                    )

                if market_insights["hot_skills"]:
                    st.info(
                        f"🔥 Your Hot Skills: {', '.join(market_insights['hot_skills'])}"
                    )

            # Tab 4: Career Development
            with tabs[3]:
                st.subheader("Career Development Plan")

                # Short-term goals
                st.markdown("#### Short-term Goals (3-6 months)")
                st.markdown(
                    """
                1. Master the recommended skills
                2. Complete certification courses
                3. Build portfolio projects
                """
                )

                # Mid-term goals
                st.markdown("#### Mid-term Goals (6-12 months)")
                st.markdown(
                    """
                1. Gain practical experience
                2. Network with professionals
                3. Contribute to open-source projects
                """
                )

                # Professional development resources
                st.markdown("#### Professional Development")
                st.markdown(
                    """
                * Join professional associations
                * Attend industry conferences
                * Participate in hackathons
                * Follow industry leaders
                """
                )

            # Cleanup
            os.remove(temp_path)

        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            if os.path.exists(temp_path):
                os.remove(temp_path)

    # Add helpful tips at the bottom
    with st.expander("💡 Tips for Success"):
        st.markdown(
            """
        * Update your resume regularly with new skills and experiences
        * Follow the recommended learning paths
        * Connect with professionals in your field
        * Build a strong online presence
        * Practice for interviews using the recommended resources
        """
        )
