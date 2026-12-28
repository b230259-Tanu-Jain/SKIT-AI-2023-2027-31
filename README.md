# WorkSphere

## AI-Powered Career Intelligence Platform

WorkSphere combines company review intelligence, personalized company and job-posting recommendations, resume analysis, skill-gap analysis, and career-readiness insights.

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


## Team responsibilities

- **Tanu Jain:** Company Intelligence, MongoDB data integration, company recommendations, skill-based job-posting recommendations, and backend integration.
- **Vanshika Choudhary:** Resume parsing, skill extraction, job matching, skill-gap analysis, and career-readiness scoring.
- **Vaibhav Munot:** React frontend, reusable company UI, API integration, and presentation of recommendation/resume results.

## Important dataset distinction

The project intentionally keeps these two datasets separate:

| File | Purpose | Used by |
|---|---|---|
| `data/raw/all_job_post.csv` | 1,167 individual postings with `job_id`, `category`, `job_title`, `job_description`, and `job_skill_set` | Tanu's skill-based posting recommendations; the saved resume-to-posting matcher was trained on this postings dataset |
| `data/raw/job_role_skills.csv` | 1,167 role profiles with `job_role`, `required_skills`, and `preferred_skills`; this file is tab-separated despite its `.csv` extension | Vanshika's role-specific skill-gap and career-readiness analysis |

Do not replace one file with the other. They answer different questions: one recommends actual job postings; the other describes the required/preferred skills for a named role.

## Setup

### 1. Configure MongoDB

Copy `.env.example` to `.env` in the project root and set your own MongoDB Atlas connection string:

```env
MONGO_URI=your_mongodb_connection_string
```

Do not commit `.env` or share your connection string. The ZIP does not contain a real credential.

### 2. Install Python dependencies

From the project root:

```bash
python -m pip install -r requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
```

Optionally copy `frontend/.env.example` to `frontend/.env`. The default API URL is `http://127.0.0.1:8000`.

## Load datasets into MongoDB

From the project root:

```bash
python -m features.company_data.integration
```

The integration stores data in four distinct collections:

- `companies` — prepared company intelligence scores
- `reviews` — prepared review sentiment records
- `job_postings` — individual postings from `all_job_post.csv`
- `role_skill_profiles` — required/preferred role skills from `job_role_skills.csv`

**Important:** the integration replaces the contents of each collection when its source file is present. Run it when you intentionally want to refresh the database. It does not train or retrain a model.

## Run WorkSphere

Start the backend from the project root:

```bash
uvicorn backend.main:app --reload
```

Open API documentation at `http://127.0.0.1:8000/docs`.

Start the frontend in a second terminal:

```bash
cd frontend
npm run dev
```

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health check |
| GET | `/companies/` | List companies |
| GET | `/companies/{company_name}` | Get one company |
| POST | `/recommendations/companies` | 70% company intelligence + 30% preference match |
| POST | `/recommendations/job-roles` | Rank individual job postings using 70% exact skill match + 30% similarity |
| GET | `/resume/roles` | List target roles from `job_role_skills.csv` |
| POST | `/resume/analyze` | Parse a PDF resume; return extracted profile, posting matches, and optional skill-gap/readiness results for a selected role |

The resume endpoint adapts Vanshika's existing Python modules. The PDF is processed in a temporary file and deleted after analysis; the API does not save the uploaded resume.

## Model and retraining note

The checked-in `features/resume_analysis/models/job_postings_matcher.joblib` is the saved TF-IDF/LinearSVC category model and job-post similarity index. It can make predictions without the original training CSV at runtime. The current `all_job_post.csv` is included for the separate skill-based recommendation module and for reproducibility. **No retraining is required for the current integration.** Retrain only if you deliberately change the postings dataset or model pipeline; see `features/resume_analysis/MODEL_TRAINING_GUIDE.md`.

The job-posting suitability score is a ranking heuristic, not a hiring probability. The career-readiness score is a role-specific skill-coverage heuristic, not a measure of proficiency or a hiring decision.

## Verification

Run Vanshika's existing resume/skill-gap/readiness tests:

```bash
python -m unittest discover -s features/resume_analysis/tests -v
```

Run the Tanu recommendation and dataset-compatibility tests:

```bash
python -m unittest discover -s tests -v
```

The tests validate the Python modules and dataset schemas. A live MongoDB connection and browser-based API workflow still require your own `.env` credentials and local runtime setup.

