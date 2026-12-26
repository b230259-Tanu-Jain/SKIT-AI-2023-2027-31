import ast
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PREFERENCE_WEIGHT = 0.30
INTELLIGENCE_WEIGHT = 0.70
SKILL_MATCH_WEIGHT = 0.70
SIMILARITY_WEIGHT = 0.30

PREFERENCE_FIELDS = {
    "work_life_balance": ["work_life_balance", "workLife"],
    "culture_values": ["culture_values", "culture"],
    "career_opp": ["career_opp", "career_opportunities", "career"],
    "comp_benefits": ["comp_benefits", "compBenefits", "compensation"],
}


def _number(value):
    try:
        number = float(value)
        return number if pd.notna(number) else None
    except (TypeError, ValueError):
        return None

def _rating_100(value):
    value = _number(value)
    if value is None or value < 0:
        return None
    return min(value * 20 if value <= 5 else value, 100)


def calculate_preference_score(row, preferences):
    scores = []
    for attribute, aliases in PREFERENCE_FIELDS.items():
        desired = _number(preferences.get(attribute))
        actual = None
        for column in aliases:
            if column in row.index:
                actual = _rating_100(row[column])
                if actual is not None:
                    break
        if desired is not None and actual is not None:
            desired = max(0, min(100, desired))
            scores.append(100 - abs(actual - desired))
    # Missing company dimensions are excluded rather than treated as zero.
    return round(sum(scores) / len(scores), 2) if scores else 50.0


def recommend_companies(company_df, user_profile, top_n=5):
    if top_n < 1:
        raise ValueError("top_n must be at least 1.")
    if "company_intelligence_score" not in company_df.columns:
        raise ValueError("Missing company_intelligence_score column.")
    if company_df.empty:
        return company_df.copy()

    result = company_df.copy()
    result["company_intelligence_score"] = pd.to_numeric(
        result["company_intelligence_score"], errors="coerce"
    )
    result = result.dropna(subset=["company_intelligence_score"]).copy()
    if result.empty:
        return result

    result["company_intelligence_score"] = result[
        "company_intelligence_score"
    ].clip(0, 100)
    result["preference_score"] = result.apply(
        lambda row: calculate_preference_score(
            row, user_profile.get_preferences()
        ),
        axis=1,
    )
    result["recommendation_score"] = (
        INTELLIGENCE_WEIGHT * result["company_intelligence_score"]
        + PREFERENCE_WEIGHT * result["preference_score"]
    ).round(2)

    sort_columns = ["recommendation_score"]
    if "review_count" in result.columns:
        result["review_count"] = pd.to_numeric(
            result["review_count"], errors="coerce"
        ).fillna(0)
        sort_columns.append("review_count")
    return result.sort_values(sort_columns, ascending=False).head(top_n).reset_index(drop=True)


def _parse_skills(value):
    if isinstance(value, (list, tuple, set)):
        values = value
    elif isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            values = (
                parsed
                if isinstance(parsed, (list, tuple, set))
                else value.replace(";", ",").replace("|", ",").split(",")
            )
        except (ValueError, SyntaxError):
            values = value.replace(";", ",").replace("|", ",").split(",")
    else:
        return set()
    return {
        str(skill).strip().casefold()
        for skill in values
        if skill is not None and str(skill).strip()
    }


def _similarity_scores(user_skills, posting_skills):
    """Use Sentence-BERT when installed; otherwise use a TF-IDF fallback."""
    if not user_skills:
        return [0.0] * len(posting_skills)
    try:
        from sentence_transformers import SentenceTransformer

        global _embedding_model
        if "_embedding_model" not in globals():
            _embedding_model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2"
            )
        user_vectors = _embedding_model.encode(
            sorted(user_skills), normalize_embeddings=True
        )
        scores = []
        for required in posting_skills:
            if not required:
                scores.append(0.0)
                continue
            role_vectors = _embedding_model.encode(
                sorted(required), normalize_embeddings=True
            )
            similarities = cosine_similarity(role_vectors, user_vectors)
            scores.append(round(float(similarities.max(axis=1).mean()) * 100, 2))
        return scores
    except Exception:
        user_text = " ".join(sorted(user_skills))
        role_texts = [" ".join(sorted(skills)) for skills in posting_skills]
        try:
            matrix = TfidfVectorizer(
                analyzer="char_wb", ngram_range=(2, 4)
            ).fit_transform([user_text] + role_texts)
            return (
                cosine_similarity(matrix[0:1], matrix[1:]).flatten() * 100
            ).round(2).tolist()
        except ValueError:
            return [0.0] * len(posting_skills)


def recommend_job_roles(job_df, user_profile, top_n=5):
    """Rank individual postings in all_job_post.csv against a user's skills."""
    if top_n < 1:
        raise ValueError("top_n must be at least 1.")
    if job_df.empty:
        return pd.DataFrame()
    if "job_skill_set" not in job_df.columns:
        raise ValueError("Missing job_skill_set column in all_job_post data.")

    user_skills = _parse_skills(user_profile.get_skills())
    posting_skills = [
        _parse_skills(value) for value in job_df["job_skill_set"]
    ]
    semantic_scores = _similarity_scores(user_skills, posting_skills)
    results = []

    for index, (_, posting) in enumerate(job_df.iterrows()):
        skills = posting_skills[index]
        matched = sorted(user_skills & skills)
        missing = sorted(skills - user_skills)
        exact_score = len(matched) / len(skills) * 100 if skills else 0.0
        semantic_score = semantic_scores[index]
        suitability = (
            SKILL_MATCH_WEIGHT * exact_score
            + SIMILARITY_WEIGHT * semantic_score
        )
        results.append(
            {
                "job_id": posting.get("job_id"),
                "category": posting.get("category", ""),
                "job_role": posting.get("job_title", "Unknown"),
                "job_title": posting.get("job_title", "Unknown"),
                "job_description": posting.get("job_description", ""),
                "job_skills": sorted(skills),
                "matched_skills": matched,
                "missing_skills": missing,
                "skill_match_score": round(exact_score, 2),
                "similarity_score": round(semantic_score, 2),
                "role_suitability_score": round(suitability, 2),
            }
        )

    return (
        pd.DataFrame(results)
        .sort_values("role_suitability_score", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
