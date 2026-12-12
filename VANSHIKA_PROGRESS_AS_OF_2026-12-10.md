# Vanshika Choudhary - Project Progress as of 10 December 2026

This note maps the implementation in the repository to the Form 1 functional
requirements and Form 2 work plan. It separates working code from planned work
and unverified system-level requirements.

## Form 2 work plan

| Work item and scheduled dates | Implementation in the repository | Status on 10 December |
| --- | --- | --- |
| Job-role and skill dataset preparation (10-31 August) | `data/raw/job_role_skills.csv` plus `features/skill_gap/job_roles.py` load role names, required skills, and preferred skills. The source is tab-separated despite the `.csv` extension. | Implemented and used by the skill-gap and career-readiness CLIs. |
| Resume processing (1-20 September) | `features/resume_analysis/resume_parser.py` extracts text from text-based PDF files via PyMuPDF, with a pypdf fallback, then cleans text and builds a profile. | Implemented for text PDFs. OCR for scanned-image PDFs is not included. |
| Skill extraction (21 September-15 October) | `features/resume_analysis/skill_extractor.py` uses a curated technical-skill alias list and boundary-aware matching; spaCy tokenization is optional. Education, experience, contact, project, and certification extraction supplement the profile. | Implemented as an explainable baseline; coverage depends on vocabulary and resume formatting. |
| Career-role matching (16 October-10 November) | `features/resume_analysis/job_matcher.py` uses TF-IDF, LinearSVC broad category prediction, cosine-similarity posting retrieval, and a `recommend-resume` PDF command. | Baseline implemented. Although Sentence-BERT/Transformers were in the plan, this code does not use them. Ranking quality needs human-reviewed resume/job pairs for evaluation. |
| Skill-gap analysis (1 November-5 December) | `features/skill_gap/main.py` compares extracted skills and exact normalized role phrases with required and preferred skills; it reports matched/missing items and required-skill coverage. | CLI implemented and tested. The scheduled window has elapsed; representative resume review and application integration are still open. |
| Career-readiness analysis (6-20 December) | `features/career_readiness/main.py` scores required and preferred skill coverage and returns missing skills and suggested next steps. | Initial transparent baseline implemented and tested; review/calibration on representative resumes remains in progress. |
| System integration support (21 December-31 March 2027) | Current resume, skill-gap, and readiness flows are Python command-line modules. | Future scheduled work; full React/FastAPI/database integration is not complete. |

## Career-readiness score

The initial score is a heuristic with two components: 80% required-skill
coverage and 20% preferred-skill coverage. If a role has no preferred skills,
required-skill coverage supplies the full score. The CLI also reports matched
and missing skills and practical next steps. It measures detected keyword
coverage only; it is not a probability, skill-proficiency measure, or hiring
decision. Paraphrases may be missed.

Run it from the repository root:

```bash
python -m features.career_readiness.main path/to/resume.pdf \
  --role "Sr Human Resource Generalist" \
  --data data/raw/job_role_skills.csv
```

## Form 1 functional-requirements mapping

| Requirement | Status for Vanshika's modules |
| --- | --- |
| FR-001: login, user profile, and preferences | Not implemented in these modules; needs application authentication/profile integration. |
| FR-002: upload resume and extract skills/profile information | Parsing and extraction work from a local text-based PDF path. A browser upload flow is not provided here. |
| FR-003: match extracted skills to job-role requirements and identify gaps | Implemented in the skill-gap CLI using normalized exact names/phrases. Semantic paraphrase matching remains limited. |
| FR-004: analyze company reviews, ratings, culture, and work-life attributes | Assigned to the company-intelligence area; outside Vanshika's resume and readiness modules. |
| FR-005: rank/recommend suitable companies and job roles | Job postings can be ranked by text similarity. User preferences, company intelligence, and all career factors are not combined into an integrated personalization flow. |

## Form 1 non-functional-requirements mapping

| Requirement | Status for Vanshika's modules |
| --- | --- |
| NFR-001: user-friendly React interface | Not provided or verified by these Python CLI modules. |
| NFR-002: secure authentication and controlled access | Not implemented here; these local CLIs do not provide authentication or a web upload endpoint. |
| NFR-003: 3-second response-time target | Not benchmarked. The automated tests check functionality on small local inputs only. |
| NFR-004: scalable structured storage | These modules read local files and a local model artifact; database integration and scale are not established. |
| NFR-005: consistent results for identical inputs/model version | Scoring and retrieval are deterministic for a fixed model/input; broader cross-machine reproducibility has not been audited. |

## Verification on 10 December 2026

From the repository root:

```bash
python3 -m unittest discover -s features/resume_analysis/tests -v
```

Result: **9 tests passed**. Coverage includes resume extraction, role-skill
loading, skill-gap and career-readiness scoring, both PDF command flows,
temporary model training, and loading the checked-in matcher artifact. This
does not validate full application integration or recommendation quality on a
representative set of real resumes.

## Model and data notes

- Career matching uses TF-IDF/LinearSVC and cosine similarity, not a transformer.
- The saved model report records 1,167 training rows and 234 validation rows,
  with 0.9368 macro F1 for broad category prediction. This is not a ranking
  metric or a probability that a job is suitable.
- The source job-postings CSV used to build the saved model is not in the
  repository. Retraining and full reproduction require the permitted source
  dataset and matching dependency versions.
