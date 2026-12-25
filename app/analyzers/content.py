import re
from collections import Counter


# Phrases that can make resume statements sound weak
WEAK_PHRASES = [
    "responsible for",
    "worked on",
    "helped with",
    "involved in",
    "tasked with",
    "duties included",
    "assisted in",
    "participated in",
    "was responsible for",
    "in charge of",
    "worked with",
    "dealt with",
    "handled tasks",
    "made improvements to",
    "was involved in",
]

# Common words excluded from repeated-word analysis
STOP_WORDS = {
    "the", "and", "for", "with", "from",
    "this", "that", "was", "were", "are",
    "is", "to", "of", "in", "on", "a",
    "an", "by", "as", "at", "or", "it",
    "be", "been", "has", "have", "had",
    "their", "they", "them", "which",
}

# Common technical terms excluded from repeated-word warnings
TECHNICAL_TERMS = {
    "python", "java", "javascript", "html", "css",
    "flask", "django", "fastapi", "react", "angular",
    "sql", "mysql", "postgresql", "mongodb", "sqlite",
    "pandas", "numpy", "tensorflow", "pytorch",
    "docker", "kubernetes", "aws", "azure",
    "git", "github", "linux", "api",
}


FIRST_PERSON_PRONOUNS = {
    "i", "me", "my", "mine", "myself",
    "we", "us", "our", "ours", "ourselves"
}


def analyze_content(resume_text):
    """
    Analyze resume content for common writing issues.

    Returns:
        Dictionary containing:
        - weak_phrases
        - missing_metrics
        - long_bullets
        - repeated_words
        - first_person_pronouns
    """

    if not resume_text or not resume_text.strip():
        return {
            "weak_phrases": [],
            "missing_metrics": [],
            "long_bullets": [],
            "repeated_words": {},
            "first_person_pronouns": [],
        }

    normalized_text = resume_text.casefold()

    # 1. Identify weak phrases
    weak_phrases = [
        phrase
        for phrase in WEAK_PHRASES
        if re.search(
            r"\b" + re.escape(phrase) + r"\b",
            normalized_text
        )
    ]

    # 2. Identify bullet points without measurable results
    lines = resume_text.splitlines()

    bullet_points = [
        line.strip()
        for line in lines
        if re.match(r"^\s*[-*•]\s+", line)
    ]

    metric_pattern = re.compile(
    r"""
    \d+(?:[,.]\d+)*
    \s*
    (?:
        %|percent|percentage|
        years?|months?|weeks?|days?|
        hours?|minutes?|seconds?|
        employees?|developers?|
        clients?|users?|projects?|
        customers?|teams?|
        k|m|b
    )?
    |
    [$₹€£]\s*\d+(?:[,.]\d+)*
    """,
    re.IGNORECASE | re.VERBOSE
)

    missing_metrics = [
        bullet
        for bullet in bullet_points
        if not metric_pattern.search(bullet)
    ]

    # 3. Identify excessively long bullet points
    long_bullets = [
        bullet
        for bullet in bullet_points
        if len(bullet.split()) > 30
    ]

    # 4. Identify frequently repeated meaningful words
    words = re.findall(r"\b[a-zA-Z]{4,}\b", normalized_text)

    meaningful_words = [
        word
        for word in words
        if word not in STOP_WORDS
        and word not in TECHNICAL_TERMS
    ]

    word_frequency = Counter(meaningful_words)

    repeated_words = {
        word: frequency
        for word, frequency in word_frequency.items()
        if frequency >= 4
    }

    # 5. Identify first-person pronouns
    pronouns_found = [
        pronoun
        for pronoun in FIRST_PERSON_PRONOUNS
        if re.search(
            r"\b" + re.escape(pronoun) + r"\b",
            normalized_text
        )
    ]

    return {
        "weak_phrases": weak_phrases,
        "missing_metrics": missing_metrics,
        "long_bullets": long_bullets,
        "repeated_words": repeated_words,
        "first_person_pronouns": sorted(pronouns_found),
    }