# Career Readiness Analysis - Vanshika Choudhary

## Status as of 10 December 2026

An initial command-line scoring module is implemented for the Form 2
career-readiness sprint (scheduled 6-20 December 2026). It reads a text-based
resume PDF, selects a role from `data/raw/job_role_skills.csv`, and scores
detected skill coverage:

- 80% weight for required-skill coverage.
- 20% weight for preferred-skill coverage.
- If the selected role has no preferred skills, required coverage supplies
  the complete score.

Run from the repository root:

```bash
python -m features.career_readiness.main path/to/resume.pdf \
  --role "Sr Human Resource Generalist" \
  --data data/raw/job_role_skills.csv
```

The JSON includes the score, coverage components, missing skills, and suggested
next steps. It is a keyword-coverage heuristic, not a probability, skill
proficiency measure, or hiring decision. Phrase matching can miss paraphrases;
representative resume review and integration with the web application remain
to be completed during the planned sprint.
