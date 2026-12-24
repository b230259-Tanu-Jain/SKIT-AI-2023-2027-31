# Vanshika Choudhary - Progress as of 24 December 2026

This update follows the Form 2 schedule supplied for Vanshika. Her system
integration support window is 21 December 2026 through 31 March 2027. This is
an in-progress checkpoint, not a claim that the full product is complete.

## Work completed by this checkpoint

| Area | Current state |
| --- | --- |
| Resume processing | Existing PDF parser extracts contact details, skills, education, experience, projects, and certifications from selectable PDF text. Scanned PDF OCR is not available. |
| Career role matching | Existing saved TF-IDF/LinearSVC category model plus cosine similarity over job postings. It uses resume text, so projects and experience can contribute when they appear in extracted text. The original postings CSV is absent, and human-reviewed ranking evaluation is still needed. |
| Skill-gap analysis | Existing role-specific comparison checks extracted skills and normalized required/preferred skill phrases against resume text. |
| Career readiness | Existing explainable 0-100 skill coverage heuristic. It reports matched and missing role skills and next steps; it is not a probability or hiring decision. |
| Local API integration | Added `backend/main.py` to expose existing module functions through FastAPI. Endpoints are listed below. |
| Browser interface | The React interface is not connected to the API yet. No database persistence, login, OCR, or production deployment is included. |

## API routes added

Start the local server from the repository root after activating a Python
virtual environment and installing `backend/requirement.txt`:

```bash
uvicorn backend.main:app --reload
```

| Method and route | Input | Output purpose |
| --- | --- | --- |
| `GET /api/health` | None | Confirms the API process is responding. |
| `POST /api/resume/analyze` | Multipart PDF field `resume` | Returns extracted profile fields without returning the full resume text. |
| `POST /api/resume/recommend` | PDF field `resume`; optional form field `limit` (1-20, default 5) | Returns the broad predicted category and ranked job postings. |
| `POST /api/skill-gap` | PDF field `resume`; form field `role_name` | Returns required/preferred skill coverage and gaps for a dataset role. |
| `POST /api/career-readiness` | PDF field `resume`; form field `role_name` | Returns the existing heuristic readiness score and supporting details. |

Interactive API documentation is available at `http://127.0.0.1:8000/docs`
while the server is running. Uploads are restricted to PDFs no larger than 10
MB, and request files are processed through temporary storage. Role lookup
errors are returned as a client validation response.

## Verification status

The existing feature suite was last recorded as **10 tests passed on 17
December 2026** in the preceding progress note. This checkpoint did not
re-run that suite or exercise the new API routes.

I attempted to install the API dependencies in the current execution
environment, but its Python user install path (`~/Library/Python`) is outside
the writable sandbox. The install was blocked, and FastAPI is unavailable in
that environment. That is an environment permission limit, not a passed API
test. Install into a project virtual environment on the development Mac using
the commands in the README, then verify:

```bash
python -m pip install -r backend/requirement.txt
python3 -m unittest discover -s features/resume_analysis/tests -v
uvicorn backend.main:app --reload
```

With Uvicorn running, open `/docs`, call `GET /api/health`, and try each
multipart route with a text-based PDF and an exact role name from
`data/raw/job_role_skills.csv`. End-to-end UI testing remains pending until
the React app is connected.

## Next integration work

1. Install dependencies in the project virtual environment and exercise every
   API route using valid and invalid PDF inputs.
2. Connect the React screens to the API and handle loading, validation, and
   error responses.
3. Review recommendation and extraction quality with consented, representative
   resumes and role postings; keep evaluation results separate from classifier
   accuracy.
4. Decide whether the project needs persistent user profiles, authentication,
   and OCR before deployment, then implement and document those requirements.

For the earlier Form 2 requirement mapping, see
[the 17 December progress note](VANSHIKA_PROGRESS_AS_OF_2026-12-17.md).
