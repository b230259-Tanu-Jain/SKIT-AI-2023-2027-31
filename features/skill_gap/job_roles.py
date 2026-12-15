"""Job-role skill dataset preparation completed in Sprint 1."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"job_role", "required_skills", "preferred_skills"}


def _split_skills(value: object) -> list[str]:
    return [skill.strip().lower() for skill in str(value).split("|") if skill.strip()]


def load_job_role_skills(file_path: str | Path) -> pd.DataFrame:
    """Load and validate the role-skill reference data for future comparisons."""
    path = Path(file_path)
    # The project data is tab-separated although its historical filename uses
    # a ``.csv`` extension. Detect the header delimiter so both this file and
    # regular comma-separated exports load correctly.
    with path.open(encoding="utf-8-sig") as source:
        header = source.readline()
    delimiter = "\t" if "\t" in header else ","
    dataset = pd.read_csv(path, sep=delimiter, encoding="utf-8-sig")
    dataset.columns = dataset.columns.str.strip().str.lower()
    missing = REQUIRED_COLUMNS - set(dataset.columns)
    if missing:
        raise ValueError(f"Missing required dataset columns: {sorted(missing)}")

    dataset["job_role"] = dataset["job_role"].fillna("").astype(str).str.strip()
    dataset = dataset[dataset["job_role"] != ""].copy()
    dataset["required_skill_list"] = dataset["required_skills"].apply(_split_skills)
    dataset["preferred_skill_list"] = dataset["preferred_skills"].apply(_split_skills)
    return dataset.reset_index(drop=True)


def find_job_role(dataset: pd.DataFrame, requested_role: str) -> pd.Series:
    """Return an exact case-insensitive role match or a useful error."""
    target = requested_role.casefold().strip()
    matches = dataset["job_role"].str.casefold() == target
    if matches.any():
        return dataset.loc[matches].iloc[0]

    choices = dataset["job_role"].tolist()
    suggestions = [role for role in choices if target and target in role.casefold()]
    if not suggestions:
        suggestions = choices[:10]
    raise ValueError(f"Role '{requested_role}' not found. Example available roles: {', '.join(suggestions)}")
