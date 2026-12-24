# AI Resume Analyzer

A Streamlit app that reads a resume, detects the skills in it, scores it and recommends what to learn next.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

## Features

- Register and log in, with passwords hashed using bcrypt
- Upload a resume as **PDF or DOCX** and extract its text
- Detect skills and group them into categories such as programming languages, data science and web development
- Recommend related skills using TF-IDF and cosine similarity
- Resume score, course suggestions and job market insights
- User dashboard and profile page
- Admin page

## Run locally

```bash
git clone https://github.com/Owskar/Resume_Analyser.git
cd Resume_Analyser
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

If pip can't find `en_core_web_sm`, remove that line from `requirements.txt`, install the rest, then run `python -m spacy download en_core_web_sm`.

The SQLite database is created on first start, along with a default admin account. Change that account's password in `utils/database.py` before you deploy the app.

## Project structure

```
app.py          Entry point and page routing
page/           Login, dashboard, upload, profile and admin pages
model/          Resume parser
utils/          Authentication, database and skill recommender
components/     Navigation and charts
data/           SQLite schema
```
