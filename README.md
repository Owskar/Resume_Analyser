# AI Resume Analyzer

A Streamlit application for resume analysis with login, user dashboard, resume upload, profile, and admin pages. The app initializes its database when it starts.

## Requirements

- Python
- Dependencies listed in `requirements.txt`

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`. Review the configuration and database utilities before deploying, and do not commit user resumes or credentials.