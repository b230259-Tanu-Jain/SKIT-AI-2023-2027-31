"""Score resume evidence against a target role's skill requirements.

The score is a transparent heuristic for the Form 2 career-readiness sprint. It
is not a trained predictor, hiring recommendation, or probability of success.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from features.resume_analysis.resume_parser import parse_resume
from features.skill_gap.job_roles import find_job_role, load_job_role_skills
from features.skill_gap.main import analyze_skill_gap


def score_career_readiness(
    profile: dict[str, Any],
    required_skills: list[str],
    preferred_skills: list[str] | None = None,
) -> dict[str, Any]:
    """Return a weighted role-skill coverage score and explainable next steps.

    Formula: 80% required-skill coverage + 20% preferred-skill coverage. If a
    role has no preferred skills, required-skill coverage supplies the full
    skills score. Evidence is based on extracted skills and exact phrases in
    cleaned resume text, using the skill-gap module's documented matching rule.
    """
    preferred_skills = preferred_skills or []
    gap = analyze_skill_gap(
        profile.get("skills", []),
        required_skills,
        preferred_skills,
        resume_text=profile.get("clean_text", ""),
    )
    required_result = gap["required_skills"]
    preferred_result = gap["preferred_skills"]
    required_coverage = required_result["coverage_percent"]
    preferred_matches = len(preferred_result["matched"])
    preferred_total = len(preferred_result["matched"]) + len(preferred_result["missing"])
    required_total = len(required_result["matched"]) + len(required_result["missing"])
    preferred_coverage = round(100 * preferred_matches / preferred_total, 1) if preferred_total else required_coverage
    if required_total and preferred_total:
        score = round(0.8 * required_coverage + 0.2 * preferred_coverage, 1)
        formula = "80% required-skill coverage + 20% preferred-skill coverage"
    elif required_total:
        score = required_coverage
        formula = "Required-skill coverage supplies the complete score because no preferred skills are listed."
    elif preferred_total:
        score = preferred_coverage
        formula = "Preferred-skill coverage supplies the complete score because no required skills are listed."
    else:
        score = 0.0
        formula = "No role skills are listed, so a readiness score cannot be assessed."

    next_steps = [f"Add clear evidence for required skill: {skill}." for skill in required_result["missing"][:5]]
    next_steps.extend(
        f"Consider highlighting preferred skill: {skill}."
        for skill in preferred_result["missing"][:3]
    )
    if not required_total and not preferred_total:
        next_steps = ["No required or preferred skills are listed for this role; choose a role with skill requirements to calculate readiness."]
    elif not next_steps:
        next_steps.append("Your resume text contains all listed skills for this role; review the evidence for accuracy and clarity.")

    return {
        "readiness_score": score,
        "score_scale": "0-100 heuristic points",
        "formula": formula,
        "components": {
            "required_skill_coverage_percent": required_coverage,
            "preferred_skill_coverage_percent": preferred_coverage,
        },
        "matched_required_skills": required_result["matched"],
        "missing_required_skills": required_result["missing"],
        "matched_preferred_skills": preferred_result["matched"],
        "missing_preferred_skills": preferred_result["missing"],
        "next_steps": next_steps,
        "matching_method": gap["matching_method"],
        "limitation": "This score measures detected keyword coverage only; it is not a probability, hiring decision, or assessment of skill proficiency.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate an explainable resume skill-coverage score for a selected role."
    )
    parser.add_argument("resume", help="Path to a text-based PDF resume")
    parser.add_argument("--role", required=True, help="Role name from the job-role skills dataset")
    parser.add_argument("--data", default="data/raw/job_role_skills.csv", help="Role-skill dataset path")
    args = parser.parse_args()

    try:
        roles = load_job_role_skills(args.data)
        role = find_job_role(roles, args.role)
        profile = parse_resume(args.resume)
        result = {
            "job_role": role["job_role"],
            "career_readiness": score_career_readiness(
                profile,
                role["required_skill_list"],
                role["preferred_skill_list"],
            ),
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (FileNotFoundError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(2) from error


if __name__ == "__main__":
    main()
