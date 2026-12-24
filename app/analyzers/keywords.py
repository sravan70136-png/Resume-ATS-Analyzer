import re
from collections import Counter

from rapidfuzz import fuzz, process


# Canonical list of technical and professional skills
SKILL_DICTIONARY = [
    # Programming languages
    "python", "java", "javascript", "c++", "c#", "php", "ruby", "go", "sql",

    # Web development
    "html", "css", "flask", "django", "fastapi", "react", "angular", "node.js",

    # Databases
    "mysql", "postgresql", "mongodb", "sqlite",

    # Data science and machine learning
    "machine learning", "deep learning", "natural language processing",
    "data analysis", "data science", "pandas", "numpy", "tensorflow", "pytorch",

    # Cloud and development tools
    "aws", "azure", "docker", "kubernetes", "git", "github",

    # Professional skills
    "communication", "problem-solving", "leadership", "teamwork",
    "project management",
]


# Maps alternative names and abbreviations to canonical skills
SKILL_SYNONYMS = {
    "postgresql": ["postgres"],
    "javascript": ["js"],
    "machine learning": ["ml"],
    "natural language processing": ["nlp"],
    "aws": ["amazon web services"],
}


def get_skill_variants(skill):
    """Return the canonical skill and its recognized synonyms."""
    return [skill] + SKILL_SYNONYMS.get(skill, [])


def create_term_pattern(term):
    """Create a pattern that supports spaces and hyphens in phrases."""
    escaped_term = re.escape(term.casefold())
    escaped_term = escaped_term.replace(r"\ ", r"[\s-]+")
    return r"(?<!\w)" + escaped_term + r"(?!\w)"


def extract_job_keywords(job_description):
    """
    Extract known skills from a job description.
    Synonyms are counted under their canonical skill names.
    """
    if not job_description or not job_description.strip():
        return {}

    normalized_text = job_description.casefold()
    keyword_frequency = Counter()

    for skill in SKILL_DICTIONARY:
        for variant in get_skill_variants(skill):
            pattern = create_term_pattern(variant)
            matches = re.findall(pattern, normalized_text)

            keyword_frequency[skill] += len(matches)

    return {
        keyword: frequency
        for keyword, frequency in keyword_frequency.items()
        if frequency > 0
    }


def match_keywords(job_keywords, resume_text, threshold=85):
    """
    Match job description keywords against resume text.

    Supports:
    - Exact keyword matching
    - Recognized synonyms
    - Multiword phrases
    - Fuzzy matching for minor spelling variations
    """
    matched_keywords = {}
    missing_keywords = {}

    if not job_keywords:
        return {
            "matched_keywords": {},
            "missing_keywords": {}
        }

    normalized_resume = resume_text.casefold() if resume_text else ""

    # Normalize hyphens and repeated whitespace for phrase matching
    normalized_resume = re.sub(r"[\s-]+", " ", normalized_resume).strip()

    # Prepare resume words for fuzzy matching
    resume_words = re.findall(r"[a-z0-9+#.]+", normalized_resume)

    for keyword, frequency in job_keywords.items():

        variants = get_skill_variants(keyword)

        exact_match = False

        # First, check canonical names and synonyms
        for variant in variants:
            normalized_variant = re.sub(
                r"[\s-]+", " ", variant.casefold()
            )

            pattern = create_term_pattern(normalized_variant)

            if re.search(pattern, normalized_resume):
                exact_match = True
                break

        if exact_match:
            matched_keywords[keyword] = frequency
            continue

        # Prepare candidate phrases with the same number of words
        normalized_keyword = re.sub(
            r"[\s-]+", " ", keyword.casefold()
        )

        keyword_words = normalized_keyword.split()

        candidates = []

        if len(keyword_words) == 1:
            candidates = resume_words
        else:
            phrase_length = len(keyword_words)

            for index in range(
                len(resume_words) - phrase_length + 1
            ):
                phrase = " ".join(
                    resume_words[index:index + phrase_length]
                )
                candidates.append(phrase)

        # Avoid unreliable fuzzy matching for very short keywords
        if len(normalized_keyword.replace(" ", "")) >= 5 and candidates:
            match = process.extractOne(
                normalized_keyword,
                candidates,
                scorer=fuzz.ratio,
                score_cutoff=threshold
            )

            if match:
                matched_keywords[keyword] = frequency
            else:
                missing_keywords[keyword] = frequency
        else:
            missing_keywords[keyword] = frequency

    return {
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords
    }