"""Request-level tests for the local FastAPI integration."""

from __future__ import annotations

import unittest

import pymupdf
from fastapi.testclient import TestClient

from backend.main import app
from features.skill_gap.job_roles import load_job_role_skills


class ResumeApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        document = pymupdf.open()
        page = document.new_page()
        page.insert_text(
            (72, 72),
            "Vanshika Choudhary\n"
            "vanshika@example.com\n"
            "Python SQL pandas scikit-learn\n"
            "Education\nB.Tech Computer Science\n"
            "Experience\nData Analyst Intern\n"
            "Projects\nResume matching application",
        )
        cls.pdf_bytes = document.tobytes()
        document.close()
        roles = load_job_role_skills("data/raw/job_role_skills.csv")
        cls.role_name = str(roles.iloc[0]["job_role"])

    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_check(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_resume_analysis_extracts_profile_without_full_text(self) -> None:
        response = self.client.post(
            "/api/resume/analyze",
            files={"resume": ("resume.pdf", self.pdf_bytes, "application/pdf")},
        )
        self.assertEqual(response.status_code, 200, response.text)
        profile = response.json()["profile"]
        self.assertEqual(profile["name"], "Vanshika Choudhary")
        self.assertIn("email", profile)
        self.assertNotIn("clean_text", profile)

    def test_non_pdf_is_rejected(self) -> None:
        response = self.client.post(
            "/api/resume/analyze",
            files={"resume": ("resume.txt", b"resume text", "text/plain")},
        )
        self.assertEqual(response.status_code, 415)

    def test_empty_and_malformed_pdfs_are_rejected(self) -> None:
        empty = self.client.post(
            "/api/resume/analyze",
            files={"resume": ("empty.pdf", b"", "application/pdf")},
        )
        malformed = self.client.post(
            "/api/resume/analyze",
            files={"resume": ("malformed.pdf", b"not a PDF", "application/pdf")},
        )
        self.assertEqual(empty.status_code, 400)
        self.assertEqual(malformed.status_code, 400)

    def test_oversized_pdf_is_rejected(self) -> None:
        oversized_pdf = b"%PDF-" + b"x" * (10 * 1024 * 1024)
        response = self.client.post(
            "/api/resume/analyze",
            files={"resume": ("large.pdf", oversized_pdf, "application/pdf")},
        )
        self.assertEqual(response.status_code, 413)

    def test_unknown_role_returns_validation_error(self) -> None:
        response = self.client.post(
            "/api/skill-gap",
            data={"role_name": "role that does not exist"},
            files={"resume": ("resume.pdf", self.pdf_bytes, "application/pdf")},
        )
        self.assertEqual(response.status_code, 422)

    def test_skill_gap_and_readiness_endpoints(self) -> None:
        files = {"resume": ("resume.pdf", self.pdf_bytes, "application/pdf")}
        gap = self.client.post("/api/skill-gap", data={"role_name": self.role_name}, files=files)
        readiness = self.client.post(
            "/api/career-readiness", data={"role_name": self.role_name}, files=files
        )
        self.assertEqual(gap.status_code, 200, gap.text)
        self.assertEqual(readiness.status_code, 200, readiness.text)
        self.assertIn("analysis", gap.json())
        self.assertIn("readiness_score", readiness.json()["career_readiness"])

    def test_recommendations_return_ranked_matches(self) -> None:
        response = self.client.post(
            "/api/resume/recommend",
            data={"limit": 3},
            files={"resume": ("resume.pdf", self.pdf_bytes, "application/pdf")},
        )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertIn("category_classifier_prediction", payload)
        self.assertGreaterEqual(len(payload["matches"]), 1)
        self.assertLessEqual(len(payload["matches"]), 3)


if __name__ == "__main__":
    unittest.main()
