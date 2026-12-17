# Vanshika Choudhary - Progress as of 17 December 2026

This update records the current state of Vanshika's Form 2 work and its
relationship to the project requirements. For the detailed FR/NFR mapping,
see the [10 December requirements review](VANSHIKA_PROGRESS_AS_OF_2026-12-10.md).

## Current work

| Form 2 item | Implementation and current status |
| --- | --- |
| Resume parsing and skill extraction | Text-based PDF extraction, profile fields, and curated skill detection are implemented. Scanned-image OCR and broad skill-vocabulary coverage remain outside this baseline. |
| Career-role matching (scheduled through 10 November) | TF-IDF/LinearSVC category prediction and cosine-similarity job-post retrieval are implemented. The planned Sentence-BERT/Transformers method is not implemented; recommendation quality still needs evaluation on human-reviewed resume/job pairs. |
| Skill-gap analysis (scheduled 1 November-5 December) | CLI compares extracted skills and exact normalized role phrases with role requirements. The scheduled window ended; representative resume review and interface integration remain open. |
| Career-readiness analysis (scheduled 6-20 December) | Initial CLI implemented. It reports a 0-100 heuristic score, coverage components, missing skills, and next steps. This sprint is active through 20 December; representative-resume review and calibration remain in progress. |
| System integration support (scheduled 21 December-31 March 2027) | React/API/database integration remains a future scheduled phase. Current resume, skill-gap, and readiness interfaces are command-line tools. |

## Readiness scoring details

- If required and preferred skills are both present: 80% required coverage and
  20% preferred coverage.
- If only one skill list is present, that list supplies the full score.
- If neither list is present, the output reports a zero score and explains
  that readiness cannot be assessed for that role.
- This is a keyword-coverage heuristic, not a probability, measure of skill
  proficiency, or hiring decision. Paraphrases may be missed.

Run from the repository root:

```bash
python -m features.career_readiness.main path/to/resume.pdf \
  --role "Sr Human Resource Generalist" \
  --data data/raw/job_role_skills.csv
```

## Verification on 17 December 2026

Command run from the project root:

```bash
python3 -m unittest discover -s features/resume_analysis/tests -v
```

Result: **10 tests passed**. The suite covers resume extraction, skill-gap and
career-readiness calculations and PDF commands, temporary model training, and
loading the saved matcher artifact. It does not validate the full web
application, response-time requirements, or recommendation quality on a
representative real-resume dataset.

The saved career-matcher metrics remain based on 1,167 job postings and 234
validation rows, with 0.9368 macro F1 for broad category classification. This
is not a ranking metric; the original postings CSV is not checked into the
repository, so retraining requires separately obtaining that permitted data.
