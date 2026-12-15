# Vanshika Choudhary - Project Progress as of 3 December 2026

This status summarizes the implementation present in the repository and maps
it to the Form 1 functional requirements and Form 2 work plan. It distinguishes
working code from items that remain planned or need broader validation.

## Work completed or implemented to date

| Form 2 work item | Repository implementation | Current status |
| --- | --- | --- |
| Job-role and skill dataset preparation (10-31 August) | `data/raw/job_role_skills.csv` and `features/skill_gap/job_roles.py` load and prepare required and preferred skills by role. The source file is tab-separated despite its `.csv` suffix. | Implemented; used by the skill-gap CLI. |
| Resume processing (1-20 September) | `features/resume_analysis/resume_parser.py` extracts text from text-based PDFs through PyMuPDF, with a pypdf fallback, then cleans the text and builds a profile. | Implemented; scanned-image PDFs need OCR, which is not included. |
| Skill extraction (21 September-15 October) | `features/resume_analysis/skill_extractor.py` uses a curated skill alias list and boundary-aware text matching; spaCy tokenization is optional. Education, experience, contact, project, and certification helpers supplement the profile. | Implemented as an explainable baseline; extraction depends on the vocabulary and resume formatting. |
| Career-role matching (16 October-10 November) | `features/resume_analysis/job_matcher.py` vectorizes resume and posting text using TF-IDF, predicts a broad posting category with LinearSVC, and ranks postings by cosine similarity. `recommend-resume` accepts a PDF and runs extraction plus ranking. | Baseline implemented. The Form 2 plan mentioned Sentence-BERT/Transformers; this implementation does not use those models. Validate rankings against human-reviewed resume/job pairs before presenting them as suitability judgments. |
| Skill-gap analysis (1 November-5 December) | `features/skill_gap/main.py` compares extracted skills and exact normalized skill phrases in resume text to required and preferred skills for the selected role. It returns matched/missing lists and required-skill coverage. | CLI implemented and covered by automated tests. Sprint is still in progress as of 3 December; representative resume review and later interface integration remain. |
| Career-readiness analysis (6-20 December) | No dedicated readiness scoring module is present in the current scope. | Scheduled to start after this status date; not marked complete. |
| System integration support (21 December-31 March 2027) | The current resume and skill-gap workflows are command-line tools; the full React/FastAPI/database integration is not established by these modules. | Future scheduled work; not marked complete. |

## Functional requirements alignment

| Form 1 requirement | Status for Vanshika's modules |
| --- | --- |
| FR-001: user login, profile, and preferences | Not implemented in the resume/skill-gap modules; this requires application authentication and profile work. |
| FR-002: upload a resume and extract skills/profile information | Resume parsing and extraction work from a local text-based PDF path. A web upload flow is not part of these CLI modules. |
| FR-003: match extracted skills to job-role requirements and identify gaps | Implemented as a role-specific skill-gap CLI using normalized exact phrase matching. Paraphrase/semantic matching remains limited. |
| FR-004: analyze company ratings, culture, and work-life reviews | Assigned to the company-intelligence area; outside Vanshika's resume/skill-gap module. |
| FR-005: recommend suitable companies and job roles | Job postings can be ranked by text similarity. User preferences, company intelligence, and role recommendations are not yet integrated into one personalized workflow. |

## Non-functional requirements alignment

| Form 1 requirement | Status for Vanshika's modules |
| --- | --- |
| NFR-001: user-friendly React interface | Not verified or delivered by these Python command-line modules. |
| NFR-002: secure authentication and controlled access to profile/resume data | Not implemented in these modules; there is no authentication or web-upload endpoint here. |
| NFR-003: 3-second response-time target for analysis/search/recommendations | Not benchmarked. Current tests establish functional behavior on small local inputs, not response-time targets. |
| NFR-004: scalable structured storage for users, companies, jobs, and results | These modules read local datasets and a local model artifact; MongoDB integration and scaling are not established here. |
| NFR-005: consistent results for identical input and model version | The matching operations are deterministic for a fixed input/model, and training uses a fixed split seed. A full cross-machine reproducibility audit has not been completed. |

## Verification on 3 December 2026

Command run from the repository root:

```bash
python3 -m unittest discover -s features/resume_analysis/tests -v
```

Result: **7 tests passed**. Coverage includes resume profile extraction, the
role-skill dataset loader, skill-gap comparison and PDF CLI, temporary model
training, loading the checked-in matcher artifact, and PDF-to-job
recommendations. This test result does not establish full frontend/API
integration or validate recommendations on a representative user dataset.

## Model and data notes

- The checked-in matcher is a TF-IDF/LinearSVC and cosine-similarity baseline;
  it is not a transformer model.
- Its saved metrics report 1,167 training rows and 234 validation rows, with
  0.9368 macro F1 for broad category prediction. This is not a ranking metric
  and does not mean a recommendation has a 93.68% chance of being suitable.
- The job-postings CSV used to train the saved artifact is not present in the
  repository. Retraining and fully reproducing its saved metrics require the
  same permitted source data and recorded dependency versions.
- Skill-gap output is decision support for review. A missing skill may be
  expressed using different wording in the resume.
