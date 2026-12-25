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

def normalize_word(word):
    """
    Normalize common plural forms into singular forms.

    This is a lightweight rule-based approach.
    """

    if len(word) <= 3:
        return word

    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"

    if word.endswith(("sses", "shes", "ches", "xes", "zes")):
        return word[:-2]

    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]

    return word


def create_term_pattern(term):
    """Create a pattern that supports spaces and hyphens."""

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


def prepare_resume_candidates(resume_text, keyword):
    """
    Prepare suitable resume candidates for fuzzy matching.

    Supports common singular and plural variations.
    """

    resume_words = re.findall(
        r"[a-z0-9+#]+(?:\.[a-z0-9+#]+)*",
        resume_text
    )

    keyword_words = keyword.split()

    # Single-word keyword matching
    if len(keyword_words) == 1:

        keyword_length = len(keyword)

        candidates = []

        for word in resume_words:

            # Include original word
            if abs(len(word) - keyword_length) <= 2:
                candidates.append(word)

            # Include normalized word variation
            normalized_word = normalize_word(word)

            if normalized_word != word:
                candidates.append(normalized_word)

        return candidates

    # Multiword phrase matching
    phrase_length = len(keyword_words)

    candidates = []

    for index in range(
        len(resume_words) - phrase_length + 1
    ):

        phrase = " ".join(
            resume_words[index:index + phrase_length]
        )

        candidates.append(phrase)

    return candidates


def match_keywords(job_keywords, resume_text, threshold=85):
    """
    Match job description keywords against resume text.

    Supports:
    - Exact keyword matching
    - Recognized synonyms
    - Multiword phrases
    - Controlled fuzzy matching
    - Protection against unreliable short-keyword matches
    """

    matched_keywords = {}
    missing_keywords = {}

    if not job_keywords:

        return {
            "matched_keywords": {},
            "missing_keywords": {}
        }

    normalized_resume = (
        resume_text.casefold()
        if resume_text
        else ""
    )

    # Normalize hyphens and repeated whitespace
    normalized_resume = re.sub(
        r"[\s-]+",
        " ",
        normalized_resume
    ).strip()

    for keyword, frequency in job_keywords.items():

        variants = get_skill_variants(keyword)

        exact_match = False

        # Step 1: Check canonical names and synonyms
        for variant in variants:

            normalized_variant = re.sub(
                r"[\s-]+",
                " ",
                variant.casefold()
            )

            pattern = create_term_pattern(
                normalized_variant
            )

            if re.search(pattern, normalized_resume):

                exact_match = True
                break

        if exact_match:

            matched_keywords[keyword] = frequency
            continue

        # Step 2: Prepare fuzzy matching candidates
        normalized_keyword = re.sub(
            r"[\s-]+",
            " ",
            keyword.casefold()
        )

        # Avoid unreliable fuzzy matching for short keywords
        if len(normalized_keyword.replace(" ", "")) < 5:

            missing_keywords[keyword] = frequency
            continue

        candidates = prepare_resume_candidates(
            normalized_resume,
            normalized_keyword
        )

        # Step 3: Perform controlled fuzzy matching
        if candidates:

            normalized_candidates = [
                normalize_word(candidate)
                if " " not in candidate
                else candidate
                for candidate in candidates
            ]

            match = process.extractOne(
                normalized_keyword,
                normalized_candidates,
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