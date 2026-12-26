"""MongoDB connection and WorkSphere collection handles.
The module can be imported without a configured URI so CLI/test discovery does
not fail at import time. Database operations raise a clear error until .env is
configured.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")
MONGO_URI = os.getenv("MONGO_URI")

client = (
    MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
    if MONGO_URI
    else None
)
db = client["worksphere"] if client is not None else None

companies = db["companies"] if db is not None else None
reviews = db["reviews"] if db is not None else None
job_postings = db["job_postings"] if db is not None else None
role_skill_profiles = db["role_skill_profiles"] if db is not None else None

# Backward-compatible name for older scripts. It refers only to job postings;
# curated role skill profiles are stored separately.
job_roles = job_postings


def require_database():
    if db is None:
        raise RuntimeError(
            "MongoDB is not configured. Add MONGO_URI to the project-root .env file."
        )
    return db


def test_connection():
    require_database()
    client.admin.command("ping")
    print("MongoDB connection successful!")
