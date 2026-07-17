"""
analyzer.py
-----------
Core analysis engine for the AI Resume Analyzer:
  - Pure-Python TF-IDF + Cosine Similarity based Resume <-> JD match score
  - Skill extraction & gap analysis against a curated skills dictionary
  - Lightweight extractive resume summary
  - Rule-based improvement suggestions

No external NLP model downloads are required (no spaCy/nltk corpora).
"""

import math
import re
from collections import Counter
from typing import List, Tuple, Set

from utils import clean_text

# ---------------------------------------------------------------------------
# A curated, extensible skills dictionary. Grouped by category for clarity.
# This is intentionally simple (keyword-based) so the app has zero external
# model dependencies. Feel free to extend these lists.
# ---------------------------------------------------------------------------
SKILLS_DB = {
    "Programming Languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "c",
        "go", "golang", "ruby", "php", "swift", "kotlin", "r", "scala",
        "rust", "matlab", "sql", "bash", "shell scripting",
    ],
    "Web & Frameworks": [
        "react", "angular", "vue", "django", "flask", "fastapi", "spring",
        "node.js", "express", "next.js", "html", "css", "bootstrap",
        "tailwind", "streamlit", "rest api", "graphql",
    ],
    "Data & Machine Learning": [
        "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "data analysis", "data science", "pandas", "numpy",
        "scikit-learn", "tensorflow", "pytorch", "keras", "opencv",
        "tf-idf", "cosine similarity", "statistics", "data visualization",
        "power bi", "tableau", "excel",
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
        "ci/cd", "jenkins", "terraform", "linux", "git", "github",
        "gitlab", "devops", "microservices",
    ],
    "Databases": [
        "mysql", "postgresql", "mongodb", "sqlite", "oracle", "redis",
        "firebase", "elasticsearch", "dynamodb",
    ],
    "Soft Skills": [
        "communication", "leadership", "teamwork", "problem solving",
        "critical thinking", "time management", "project management",
        "collaboration", "adaptability", "agile", "scrum",
    ],
}

# Flat lookup of every known skill keyword.
ALL_SKILLS: List[str] = sorted({s for group in SKILLS_DB.values() for s in group})


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "our", "that", "the", "their",
    "this", "to", "we", "with", "you", "your",
}


def _tokenize_for_tfidf(text: str) -> List[str]:
    """Return normalized content tokens for lightweight TF-IDF scoring."""
    return [
        token
        for token in clean_text(text).split()
        if len(token) > 1 and token not in STOP_WORDS
    ]


def _tfidf_vectors(documents: List[List[str]]) -> List[dict]:
    doc_count = len(documents)
    document_frequency = Counter()

    for tokens in documents:
        document_frequency.update(set(tokens))

    vectors = []
    for tokens in documents:
        total_terms = len(tokens)
        if total_terms == 0:
            vectors.append({})
            continue

        term_counts = Counter(tokens)
        vector = {}
        for term, count in term_counts.items():
            tf = count / total_terms
            idf = math.log((1 + doc_count) / (1 + document_frequency[term])) + 1
            vector[term] = tf * idf
        vectors.append(vector)

    return vectors


def _cosine_similarity(vector_a: dict, vector_b: dict) -> float:
    if not vector_a or not vector_b:
        return 0.0

    shared_terms = set(vector_a) & set(vector_b)
    dot_product = sum(vector_a[term] * vector_b[term] for term in shared_terms)
    magnitude_a = math.sqrt(sum(value * value for value in vector_a.values()))
    magnitude_b = math.sqrt(sum(value * value for value in vector_b.values()))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def compute_match_score(resume_text: str, jd_text: str) -> float:
    """
    Compute a Resume <-> Job Description match score (0-100) using
    TF-IDF vectorization and Cosine Similarity.

    Args:
        resume_text: cleaned or raw resume text
        jd_text: cleaned or raw job description text

    Returns:
        float: match score rounded to 2 decimal places, on a 0-100 scale.
    """
    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(jd_text)

    if not resume_clean or not jd_clean:
        return 0.0

    resume_tokens = _tokenize_for_tfidf(resume_clean)
    jd_tokens = _tokenize_for_tfidf(jd_clean)

    if not resume_tokens or not jd_tokens:
        return 0.0

    resume_vector, jd_vector = _tfidf_vectors([resume_tokens, jd_tokens])
    similarity = _cosine_similarity(resume_vector, jd_vector)
    score = round(float(similarity) * 100, 2)
    return max(0.0, min(100.0, score))


def extract_skills(text: str, skills_list: List[str] = None) -> Set[str]:
    """
    Find which known skills appear in the given text (simple substring
    matching on cleaned/normalized text, word-boundary aware).

    Args:
        text: text to search (resume or JD)
        skills_list: optional custom skill list; defaults to ALL_SKILLS

    Returns:
        set[str]: skills found in the text (original casing from SKILLS_DB)
    """
    skills_list = skills_list or ALL_SKILLS
    cleaned = clean_text(text)

    found = set()
    for skill in skills_list:
        skill_clean = clean_text(skill)
        if not skill_clean:
            continue

        # Use lookaround boundaries (instead of \b) because \b doesn't treat
        # symbols like '+', '#', '.' as word boundaries, which would cause
        # misses for skills such as "c++", "c#", or trailing punctuation
        # right after a skill mention (e.g. "...experience with AWS.").
        pattern = r"(?<![a-z0-9])" + re.escape(skill_clean) + r"(?![a-z0-9])"
        if re.search(pattern, cleaned):
            found.add(skill)

    return found


def analyze_skills(resume_text: str, jd_text: str) -> Tuple[Set[str], Set[str], Set[str]]:
    """
    Compare skills mentioned in the JD against skills found in the resume.

    Args:
        resume_text: resume text
        jd_text: job description text

    Returns:
        tuple(matched_skills, missing_skills, resume_only_skills)
    """
    jd_skills = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)

    matched = jd_skills & resume_skills
    missing = jd_skills - resume_skills
    resume_only = resume_skills - jd_skills

    return matched, missing, resume_only


def generate_summary(resume_text: str, max_sentences: int = 3) -> str:
    """
    Generate a lightweight extractive summary of the resume by picking the
    first few substantial sentences (a simple, dependency-free heuristic
    that works reasonably well for resumes with a summary/objective section).

    Args:
        resume_text: raw resume text
        max_sentences: number of sentences to include

    Returns:
        str: short summary text
    """
    if not resume_text:
        return "No resume text available to summarize."

    # Split on sentence-ending punctuation followed by whitespace.
    import re
    sentences = re.split(r"(?<=[.!?])\s+", resume_text.strip())
    # Filter out very short/noisy lines (e.g. section headers, bullet fragments).
    candidates = [s.strip() for s in sentences if len(s.strip().split()) >= 6]

    if not candidates:
        candidates = [s.strip() for s in sentences if s.strip()]

    summary = " ".join(candidates[:max_sentences])
    return summary if summary else "Unable to generate a summary from the extracted text."


def generate_suggestions(score: float, missing_skills: Set[str], word_count: int) -> List[str]:
    """
    Produce rule-based, actionable improvement suggestions based on the
    match score, missing skills, and resume length.

    Args:
        score: match score (0-100)
        missing_skills: skills present in JD but absent from resume
        word_count: total word count of the resume

    Returns:
        list[str]: suggestion bullet points
    """
    suggestions = []

    if score < 40:
        suggestions.append(
            "Your resume has low overall alignment with this job description. "
            "Consider tailoring your summary and experience bullets to mirror the JD's language."
        )
    elif score < 70:
        suggestions.append(
            "Your resume shows moderate alignment. Strengthen it by adding more JD-specific "
            "keywords and quantifiable achievements relevant to the role."
        )
    else:
        suggestions.append(
            "Great alignment with the job description! Fine-tune formatting and keep it concise."
        )

    if missing_skills:
        top_missing = ", ".join(sorted(missing_skills)[:8])
        suggestions.append(
            f"Consider highlighting or gaining experience in these missing skills: {top_missing}."
        )

    if word_count < 200:
        suggestions.append(
            "Your resume looks quite short. Add more detail on projects, achievements, and impact."
        )
    elif word_count > 900:
        suggestions.append(
            "Your resume is fairly long. Consider trimming it to focus on the most relevant, "
            "recent, and impactful experience (ideally 1-2 pages)."
        )

    suggestions.append(
        "Use strong action verbs (e.g., 'led', 'built', 'optimized') and quantify results "
        "with numbers/metrics wherever possible."
    )

    return suggestions
