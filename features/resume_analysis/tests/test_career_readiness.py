from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf

from features.career_readiness.main import score_career_readiness
from features.skill_gap.job_roles import load_job_role_skills


REPO_ROOT = Path(__file__).resolve().parents[3]


class CareerReadinessTests(unittest.TestCase):
    def test_score_and_explanations_use_role_skill_coverage(self) -> None:
        profile = {"skills": ["Python"], "clean_text": "Python used in projects"}
        result = score_career_readiness(
            profile,
            ["python", "SQL"],
            ["Docker"],
        )

        self.assertEqual(result["readiness_score"], 40.0)
        self.assertEqual(result["components"]["required_skill_coverage_percent"], 50.0)
        self.assertEqual(result["components"]["preferred_skill_coverage_percent"], 0.0)
        self.assertEqual(result["missing_required_skills"], ["SQL"])
        self.assertIn("SQL", result["next_steps"][0])
        self.assertIn("not a probability", result["limitation"])

    def test_score_handles_roles_with_missing_skill_lists(self) -> None:
        profile = {"skills": ["Python"], "clean_text": "Python"}

        required_only = score_career_readiness(profile, ["Python", "SQL"])
        preferred_only = score_career_readiness(profile, [], ["Python", "Docker"])
        no_skills = score_career_readiness(profile, [], [])

        self.assertEqual(required_only["readiness_score"], 50.0)
        self.assertIn("Required-skill coverage supplies", required_only["formula"])
        self.assertEqual(preferred_only["readiness_score"], 50.0)
        self.assertIn("Preferred-skill coverage supplies", preferred_only["formula"])
        self.assertEqual(no_skills["readiness_score"], 0.0)
        self.assertIn("No required or preferred skills", no_skills["next_steps"][0])

    def test_pdf_career_readiness_cli_outputs_role_score(self) -> None:
        roles = load_job_role_skills(REPO_ROOT / "data/raw/job_role_skills.csv")
        role = roles.iloc[0]
        skill = role["required_skill_list"][0]

        with tempfile.TemporaryDirectory() as directory:
            resume_path = Path(directory) / "resume.pdf"
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 72), f"Sample Candidate\nSKILLS\n{skill}")
            document.save(resume_path)
            document.close()
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "features.career_readiness.main",
                    str(resume_path),
                    "--role",
                    str(role["job_role"]),
                    "--data",
                    "data/raw/job_role_skills.csv",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        result = json.loads(completed.stdout)
        self.assertEqual(result["job_role"], role["job_role"])
        self.assertGreater(result["career_readiness"]["readiness_score"], 0)
        self.assertIn(skill, result["career_readiness"]["matched_required_skills"])


if __name__ == "__main__":
    unittest.main()
