# utils/skills_recommender.py (enhanced version)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from config import Config


class SkillsRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.skill_patterns = Config.SKILL_CATEGORIES

    def get_recommendations(self, current_skills, num_recommendations=5):
        """Generate skill recommendations based on current skills"""
        # Flatten skill categories
        all_skills = []
        for category in self.skill_patterns.values():
            all_skills.extend(category)
        all_skills = list(set(all_skills))

        # Remove current skills from recommendations
        potential_skills = [s for s in all_skills if s not in current_skills]

        if not potential_skills:
            return {}

        # Create skill vectors
        current_skills_text = " ".join(current_skills)
        skill_texts = [" ".join(s.split()) for s in potential_skills]

        # Calculate TF-IDF vectors
        tfidf_matrix = self.vectorizer.fit_transform(
            [current_skills_text] + skill_texts
        )

        # Calculate similarity scores
        similarity_scores = cosine_similarity(
            tfidf_matrix[0:1], tfidf_matrix[1:]
        ).flatten()

        # Create recommendations dictionary
        recommendations = {
            skill: score for skill, score in zip(potential_skills, similarity_scores)
        }

        # Sort by similarity score and return top recommendations
        return dict(
            sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[
                :num_recommendations
            ]
        )
