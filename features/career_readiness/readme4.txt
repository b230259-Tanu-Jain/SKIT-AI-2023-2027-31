# Career Readiness Analysis - Vanshika Choudhary

## Status as of 17 December 2026

An initial command-line scoring module is implemented for the Form 2
career-readiness sprint (scheduled 6-20 December 2026). It reads a text-based
resume PDF, selects a role from `data/raw/job_role_skills.csv`, and scores
detected skill coverage:

- When both lists exist: 80% required-skill coverage and 20% preferred-skill
  coverage.
- When only one list exists, its coverage supplies the complete score.
- When neither list exists, the score is 0 and the output explains that it
  cannot be assessed for that role.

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
in progress for the scheduled 6-20 December sprint.
