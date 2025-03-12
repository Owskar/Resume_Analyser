import spacy
import PyPDF2
import docx
import re
from pathlib import Path
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from config import Config
import json


class ResumeParser:
    def __init__(self):
        # Download required NLTK data

        nltk.download("punkt_tab")
        for package in [
            "punkt",  # For tokenization
            "stopwords",  # For stopwords
            "averaged_perceptron_tagger",  # For POS tagging (if needed)
            "maxent_ne_chunker",  # For named entity recognition
            "words",  # For words corpus
        ]:
            nltk.download(package, quiet=True)

        # Load spaCy model
        self.nlp = spacy.load("en_core_web_sm")

        # Initialize stopwords
        self.stop_words = set(stopwords.words("english"))

        # Load skill patterns
        self.skill_patterns = Config.SKILL_CATEGORIES

        # Initialize parsed data storage
        self.parsed_data = {
            "contact_info": {},
            "education": [],
            "experience": [],
            "skills": [],
            "certifications": [],
        }

    def extract_text(self, file_path):
        """Extract text from PDF or DOCX files"""
        text = ""
        file_extension = Path(file_path).suffix.lower()

        try:
            if file_extension == ".pdf":
                with open(file_path, "rb") as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text()

            elif file_extension in [".docx", ".doc"]:
                doc = docx.Document(file_path)
                for para in doc.paragraphs:
                    text += para.text + "\n"

            # Clean extracted text
            text = self._clean_text(text)
            return text

        except Exception as e:
            raise Exception(f"Error extracting text: {str(e)}")

    def _clean_text(self, text):
        """Clean and normalize extracted text"""
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove special characters
        text = re.sub(r"[^\w\s@.-]", " ", text)
        # Normalize newlines
        text = re.sub(r"\n+", "\n", text)
        return text.strip()

    def extract_skills(self, text):
        """Extract skills from text using NLP"""
        skills = set()

        # Tokenize text
        tokens = word_tokenize(text.lower())

        # Process with spaCy
        doc = self.nlp(text)

        # Extract skills using patterns
        for category, skill_list in self.skill_patterns.items():
            for skill in skill_list:
                if skill.lower() in text.lower():
                    skills.add(skill.lower())

        # Extract potential skills from named entities
        for ent in doc.ents:
            if ent.label_ in ["ORG", "PRODUCT"]:
                skills.add(ent.text.lower())

        # Store in parsed data
        self.parsed_data["skills"] = list(skills)

        return list(skills)

    def get_skill_category(self, skill):
        """Determine the category of a skill"""
        for category, skills in self.skill_patterns.items():
            if skill.lower() in [s.lower() for s in skills]:
                return category
        return "OTHER"

    def categorize_skills(self, skills):
        """Organize skills by category"""
        categorized = {}
        for skill in skills:
            category = self.get_skill_category(skill)
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(skill)
        return categorized

    def get_parsed_data(self):
        """Return all parsed data"""
        return self.parsed_data
