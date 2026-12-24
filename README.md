# WorkSphere

## AI-Powered Career Intelligence Platform

WorkSphere is an AI-driven platform that analyzes user resumes,
job-role requirements, company reviews and workplace attributes
to provide personalized career insights.

## Key Features

- Resume Analysis
- Skill Extraction
- Role Matching
- Skill Gap Analysis
- Company Intelligence
- Personalized Company Recommendations
- Company Comparison

## Technology Stack

### Frontend
- React.js
- Figma

### Backend
- Python
- FastAPI

### AI/ML
- NLP
- Scikit-learn
- Sentence-BERT / Transformers

### Database
- MongoDB

## Team

- Tanu Jain — Company Intelligence Module
- Vanshika Choudhary — Resume Intelligence & Skill Gap
- Vaibhav Munot — UI/UX & Frontend

## Project Status

Under development. As of 24 December 2026, the repository contains a working
resume PDF parser with contact, skill, education, experience, project, and
certification extraction; a saved TF-IDF/LinearSVC job-category model and
posting similarity index; an interpretable skill-gap comparison; and an
initial career-readiness score against role skills. The saved model metrics
are documented, but
its original postings CSV is not checked in, so retraining requires supplying
that dataset separately. A first FastAPI integration layer now exposes resume
analysis, recommendations, skill-gap analysis, and readiness scoring. The
React interface is not yet connected to these endpoints.

Vanshika's Form 2 career-role matching milestone ended 10 November 2026. The
repository has a TF-IDF/LinearSVC category predictor and posting similarity
retriever; end-to-end validation against labelled resume/job matches and UI/API
integration remain open. Her skill-gap sprint was scheduled from 1 November
through 5 December 2026; its CLI checks
selected role skill phrases against cleaned resume text in addition to the
general extractor vocabulary. The career-readiness sprint is scheduled
6-20 December; its explainable scoring CLI handles roles with required skills,
preferred skills, both, or neither. Review/calibration on representative
resumes is still needed. API and final system integration are active work under
the scheduled 21 December 2026-31 March 2027 window. See
[Vanshika's progress and requirements status](VANSHIKA_PROGRESS_AS_OF_2026-12-17.md)
for the prior form-by-form mapping and
[the 24 December integration update](VANSHIKA_PROGRESS_AS_OF_2026-12-24.md).

### Run resume analysis

```bash
python -m pip install -r features/resume_analysis/requirements.txt
python -m features.resume_analysis.main path/to/resume.pdf
```

### Run skill-gap analysis

```bash
python -m features.skill_gap.main path/to/resume.pdf --role "Sr Human Resource Generalist"
```

### Get job recommendations from a PDF resume

```bash
python -m features.resume_analysis.job_matcher recommend-resume \
  --resume path/to/resume.pdf \
  --limit 5
```

### Calculate career readiness for a role

```bash
python -m features.career_readiness.main path/to/resume.pdf \
  --role "Sr Human Resource Generalist"
```

The score is a role-specific skill-coverage heuristic, not a hiring probability.

### Start the local API

Create and activate a virtual environment first, then install the API and
feature dependencies from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirement.txt
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API page. The health
check is `GET http://127.0.0.1:8000/api/health`. The resume routes accept a
text-based PDF as multipart form data; OCR for scanned image PDFs is not
implemented. Uploaded PDF bytes are held temporarily while a request is
processed and are not saved as user records.

Use a role name listed in `data/raw/job_role_skills.csv`. For model retraining
and evaluation instructions, see
[`features/resume_analysis/MODEL_TRAINING_GUIDE.md`](features/resume_analysis/MODEL_TRAINING_GUIDE.md).

### Verify Vanshika's current modules

From the project root, run:

```bash
python3 -m unittest discover -s features/resume_analysis/tests -v
```

This exercises resume extraction, skill-gap and career-readiness PDF-to-JSON
flows, temporary model training, and loading the checked-in matcher artifact.
The API route checks are run with:

```bash
python -m unittest backend.test_api -v
```

For the current integration status and next work, see the
[24 December update](VANSHIKA_PROGRESS_AS_OF_2026-12-24.md).
