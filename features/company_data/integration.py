from pathlib import Path
import pandas as pd
from .mongodb import (
    companies,
    reviews,
    job_postings,
    role_skill_profiles,
    require_database,
)
BASE_DIR = Path(__file__).resolve().parents[2]
def _replace_collection(collection, records, label):
    if collection is None:
        require_database()
    collection.delete_many({})
    if records:
        collection.insert_many(records)
    print(f"{len(records)} {label} records stored.")

def _read_role_skill_file(path):
    with path.open(encoding="utf-8-sig") as source:
        header = source.readline()
    delimiter = "\t" if "\t" in header else ","
    frame = pd.read_csv(path, sep=delimiter, encoding="utf-8-sig")
    frame.columns = frame.columns.str.strip().str.lower()
    expected = {"job_role", "required_skills", "preferred_skills"}
    missing = expected - set(frame.columns)
    if missing:
        raise ValueError(
            f"job_role_skills.csv is missing columns: {sorted(missing)}"
        )
    frame = frame.fillna("")
    return frame

def store_companies():
    path = BASE_DIR / "data" / "processed" / "company_insights.csv"
    if not path.exists():
        print("company_insights.csv not found; company collection was not changed.")
        return
    frame = pd.read_csv(path).fillna("")
    _replace_collection(companies, frame.to_dict("records"), "company")


def store_reviews():
    path = BASE_DIR / "data" / "processed" / "review_sentiment.csv"
    if not path.exists():
        print("review_sentiment.csv not found; review collection was not changed.")
        return
    frame = pd.read_csv(path).fillna("")
    _replace_collection(reviews, frame.to_dict("records"), "review")

def store_job_postings():
    """Store individual postings from all_job_post.csv for recommendations."""
    path = BASE_DIR / "data" / "raw" / "all_job_post.csv"
    if not path.exists():
        print("all_job_post.csv not found; job_postings collection was not changed.")
        return
    frame = pd.read_csv(path, encoding="utf-8-sig").fillna("")
    frame.columns = frame.columns.str.strip().str.lower()
    expected = {"job_id", "category", "job_title", "job_description", "job_skill_set"}
    missing = expected - set(frame.columns)
    if missing:
        raise ValueError(f"all_job_post.csv is missing columns: {sorted(missing)}")
    _replace_collection(job_postings, frame.to_dict("records"), "job posting")


def store_role_skill_profiles():
    """Store role-level required/preferred skills for skill-gap analysis."""
    path = BASE_DIR / "data" / "raw" / "job_role_skills.csv"
    if not path.exists():
        print("job_role_skills.csv not found; role_skill_profiles collection was not changed.")
        return
    frame = _read_role_skill_file(path)
    _replace_collection(
        role_skill_profiles,
        frame.to_dict("records"),
        "role skill profile",
    )

def integrate_data():
    require_database()
    print("\nStoring company data...")
    store_companies()
    print("\nStoring review data...")
    store_reviews()
    print("\nStoring individual job postings...")
    store_job_postings()
    print("\nStoring role-level required/preferred skills...")
    store_role_skill_profiles()


if __name__ == "__main__":
    integrate_data()
